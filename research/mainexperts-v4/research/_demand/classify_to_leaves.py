#!/usr/bin/env python3
"""Привязка фраз корпуса к 436 страницам карты сайта по смысловой близости (многоязычная модель) для пересчёта спроса по рынкам.

Вход: корпус DuckDB (queries), docs/site-tree/unified.json. Выход: <out>/assign.parquet (фраза, группа рынка, объём, три ближайших листа с близостью).
Группы: RU_YA (Яндекс, Россия), RU_G (Google, выгрузки России), CIS (Google, прочие страны СНГ), MENA (Google, страны Ближнего Востока и Северной Африки), US (Google, США, для сравнения).
Ограничение: объём — оценка из выгрузок Semrush, Ahrefs, Keys; корпус собран под темы точек P01–P26, это не весь рынок.
Запуск: python3 classify_to_leaves.py --db corpus.duckdb --out out_dir [--n-ru-ya 120000 ...]
"""
import argparse, json, os, sys, time
import duckdb, numpy as np, pandas as pd
from fastembed import TextEmbedding
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--unified", default=os.path.join(os.path.dirname(__file__), "../../../../docs/site-tree/unified.json"))
ap.add_argument("--n-ru-ya", type=int, default=120000); ap.add_argument("--n-ru-g", type=int, default=80000); ap.add_argument("--n-us", type=int, default=100000)
ap.add_argument("--model", default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"); ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
CIS = "'UA','BY','KZ','UZ','AM','AZ','GE','KG','TJ','TM','MD'"
MENA = "'AE','SA','QA','KW','BH','OM','JO','LB','EG','MA','DZ','TN','LY','IQ','PS','IL'"
c = duckdb.connect(a.db, read_only=True)
def grp(name, where, n):
    lim = f"limit {n}" if n else ""
    return c.execute(f"select '{name}' as grp, t.query_normalized as q, sum(t.volume) as vol, count(*) as obs from queries t join sources s using(source_id) where t.query_normalized is not null and length(t.query_normalized) between 3 and 120 and ({where}) group by t.query_normalized order by vol desc {lim}").df()
parts = [grp("RU_YA", "t.search_engine='Yandex'", a.n_ru_ya), grp("RU_G", "t.search_engine='Google' and (t.search_market='RU' or (t.search_market is null and s.region='RU'))", a.n_ru_g),
         grp("CIS", f"t.search_engine='Google' and t.search_market in ({CIS})", 0), grp("MENA", f"t.search_engine='Google' and t.search_market in ({MENA})", 0), grp("US", "t.search_engine='Google' and t.search_market='US'", a.n_us)]
df = pd.concat(parts, ignore_index=True)
if a.limit: df = df.groupby("grp").head(a.limit).reset_index(drop=True)
print(df.groupby("grp").agg(n=("q", "size"), vol=("vol", "sum")), flush=True)
U = json.load(open(a.unified, encoding="utf-8")); leaves = U["leaves"]
texts = [f'{l["name"]}. {l.get("action") or ""} {l.get("result") or ""}'.strip() for l in leaves]
m = TextEmbedding(model_name=a.model, threads=os.cpu_count())
t0 = time.time(); LE = np.array(list(m.embed(texts, batch_size=64)), dtype="float32"); LE /= np.linalg.norm(LE, axis=1, keepdims=True)
print("листья", LE.shape, round(time.time() - t0), "с", flush=True)
qs = df["q"].tolist(); out_i = np.zeros((len(qs), 3), dtype="int16"); out_s = np.zeros((len(qs), 3), dtype="float32"); B = 4096; t0 = time.time()
for i in range(0, len(qs), B):
    E = np.array(list(m.embed(qs[i:i + B], batch_size=128)), dtype="float32"); E /= np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)
    S = E @ LE.T; idx = np.argsort(-S, axis=1)[:, :3]; out_i[i:i + B] = idx; out_s[i:i + B] = np.take_along_axis(S, idx, axis=1)
    if (i // B) % 10 == 0: print(f"{i + B}/{len(qs)} {round(time.time() - t0)} с", flush=True)
codes = [l["code"] for l in leaves]
df["l1"] = [codes[j] for j in out_i[:, 0]]; df["s1"] = out_s[:, 0]; df["l2"] = [codes[j] for j in out_i[:, 1]]; df["s2"] = out_s[:, 1]; df["l3"] = [codes[j] for j in out_i[:, 2]]; df["s3"] = out_s[:, 2]
df.to_parquet(os.path.join(a.out, "assign.parquet")); print("готово", len(df), round(time.time() - t0), "с", flush=True)
