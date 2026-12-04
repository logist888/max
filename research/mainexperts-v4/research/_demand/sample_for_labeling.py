#!/usr/bin/env python3
"""Выборка фраз для ручной (агентской) разметки по потребностям: вероятность попадания пропорциональна объёму, поэтому доля размеченного равна доле объёма.

Группы рынков: RU_YA, RU_G, CIS, MENA, US (как в classify_to_leaves.py). Выход: <out>/sample.tsv (id, группа, фраза, кратность выпадений, объём).
Запуск: python3 sample_for_labeling.py --db corpus.duckdb --out dir [--n 600]
"""
import argparse, os
import duckdb, numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--out", required=True); ap.add_argument("--n", type=int, default=600); ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
CIS = "'UA','BY','KZ','UZ','AM','AZ','GE','KG','TJ','TM','MD'"; MENA = "'AE','SA','QA','KW','BH','OM','JO','LB','EG','MA','DZ','TN','LY','IQ','PS','IL'"
W = {"RU_YA": "t.search_engine='Yandex'", "RU_G": "t.search_engine='Google' and (t.search_market='RU' or (t.search_market is null and s.region='RU'))",
     "CIS": f"t.search_engine='Google' and t.search_market in ({CIS})", "MENA": f"t.search_engine='Google' and t.search_market in ({MENA})", "US": "t.search_engine='Google' and t.search_market='US'"}
c = duckdb.connect(a.db, read_only=True); rng = np.random.default_rng(a.seed); rows = []; stats = []
for g, w in W.items():
    d = c.execute(f"select t.query_normalized as q, sum(t.volume) as vol from queries t join sources s using(source_id) where t.query_normalized is not null and length(t.query_normalized)>=2 and ({w}) group by 1").df()
    d["vol"] = d["vol"].fillna(0).clip(lower=0); tot = d["vol"].sum(); p = d["vol"] / tot
    idx = rng.choice(len(d), size=a.n, replace=True, p=p.values); u, k = np.unique(idx, return_counts=True)
    stats.append((g, len(d), int(tot)))
    for i, n in zip(u, k): rows.append((g, d.iloc[i]["q"], int(n), float(d.iloc[i]["vol"])))
df = pd.DataFrame(rows, columns=["grp", "q", "mult", "vol"]); df.insert(0, "id", range(len(df)))
df.to_csv(os.path.join(a.out, "sample.tsv"), sep="\t", index=False); pd.DataFrame(stats, columns=["grp", "unique_queries", "volume"]).to_csv(os.path.join(a.out, "pool.tsv"), sep="\t", index=False)
print(df.groupby("grp").agg(unique=("q", "size"), draws=("mult", "sum"))); print(stats)
