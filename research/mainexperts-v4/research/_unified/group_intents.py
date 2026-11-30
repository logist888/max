"""Склейка запросов в интент-группы по английскому тексту (внутри кластера и намерения).

Вход: uni/queries.csv, uni/query_points.csv, uni/translations.tsv (id<TAB>перевод; id = md5(текст)[:12]).
Выход: uni/groups.csv (QUERY_ID -> GROUP_ID, TEXT_EN, TRANSLATION_STATUS), uni/group_titles.csv.
Метод: нормализация (регистр, пунктуация, годы) -> точные группы -> лидерская кластеризация по
эмбеддингам all-MiniLM-L6-v2 (fastembed) с порогом внутри блока (кластер, намерение).
"""
import argparse, csv, hashlib, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("uni", type=Path)
ap.add_argument("--threshold", type=float, default=0.90)
a = ap.parse_args()
U = a.uni
queries = list(csv.DictReader((U / "queries.csv").open(encoding="utf-8")))
links = defaultdict(list)
for r in csv.DictReader((U / "query_points.csv").open(encoding="utf-8")):
    links[r["QUERY_ID"]].append(r)
tr = {}
for p in sorted((U / "batches").glob("out_*.tsv")):
    for line in p.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1].strip():
            tr[parts[0]] = parts[1].strip()
def tid(t): return hashlib.md5(t.encode()).hexdigest()[:12]
def norm(s):
    s = s.lower()
    s = re.sub(r"\b(?:19|20)\d\d\b", " ", s)
    s = re.sub(r"[^\w\s']", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s
for r in queries:
    t = r["QUERY_NORMALIZED"]
    if r["LANGUAGE_FINAL"] == "en":
        r["TEXT_EN"], r["TR_STATUS"] = t, "original_english"
    elif tid(t) in tr:
        r["TEXT_EN"], r["TR_STATUS"] = tr[tid(t)], "translated"
    else:
        r["TEXT_EN"], r["TR_STATUS"] = "", "not_translated"
    r["NORM_EN"] = norm(r["TEXT_EN"])
    ls = sorted(links[r["QUERY_ID"]], key=lambda x: (x["POINT"], x["CLUSTER"]))
    prim = ls[0] if ls else {"CLUSTER": "", "INTENT_ID": ""}
    r["BUCKET"] = prim["CLUSTER"] + "|" + prim["INTENT_ID"]
# объём для выбора заголовка
def vol(r):
    try: return float(r["VOLUME"] or 0)
    except ValueError: return 0.0
from fastembed import TextEmbedding
model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
by_bucket = defaultdict(list)
for r in queries:
    if r["NORM_EN"]:
        by_bucket[r["BUCKET"]].append(r)
gid = 0
group_of = {}
titles = {}
for bucket, rows in sorted(by_bucket.items(), key=lambda kv: -len(kv[1])):
    exact = defaultdict(list)
    for r in rows: exact[r["NORM_EN"]].append(r)
    strings = sorted(exact, key=lambda s: -sum(vol(r) for r in exact[s]))
    emb = np.array(list(model.embed(strings, batch_size=256)), dtype=np.float32)
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9
    heads = np.zeros((len(strings), emb.shape[1]), dtype=np.float32)
    head_gid = []
    nh = 0
    for i, s in enumerate(strings):
        if nh:
            sims = heads[:nh] @ emb[i]
            j = int(np.argmax(sims))
            if sims[j] >= a.threshold:
                g = head_gid[j]
                for r in exact[s]: group_of[r["QUERY_ID"]] = g
                continue
        gid += 1; g = f"G{gid:06d}"
        heads[nh] = emb[i]; nh += 1; head_gid.append(g)
        titles[g] = (s, bucket)
        for r in exact[s]: group_of[r["QUERY_ID"]] = g
    print(bucket, len(rows), len(strings), nh, flush=True)
with (U / "groups.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["QUERY_ID", "GROUP_ID", "TEXT_EN", "TR_STATUS"])
    for r in queries: w.writerow([r["QUERY_ID"], group_of.get(r["QUERY_ID"], ""), r["TEXT_EN"], r["TR_STATUS"]])
with (U / "group_titles.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["GROUP_ID", "TITLE_EN", "BUCKET"])
    for g, (s, b) in titles.items(): w.writerow([g, s, b])
print("groups", len(titles), "queries grouped", len(group_of), "of", len(queries), Counter(r["TR_STATUS"] for r in queries))
