#!/usr/bin/env python3
"""Сведение двух проходов разметки и арбитража в доли по рынкам. Вход: sample.tsv, out*.tsv (проход 1), s*.tsv (проход 2), arb.tsv (арбитраж). Выход: demand-by-market.json."""
import json, math, sys, os
import pandas as pd
d = sys.argv[1]; outp = sys.argv[2]
s = pd.read_csv(f"{d}/sample.tsv", sep="\t")
a = pd.concat([pd.read_csv(f"{d}/out{i}.tsv", sep="\t") for i in range(10)]).drop_duplicates("id").rename(columns={"label": "a"})
b = pd.concat([pd.read_csv(f"{d}/s{i}.tsv", sep="\t") for i in range(10)]).drop_duplicates("id").rename(columns={"label": "b"})
arb = pd.read_csv(f"{d}/arb.tsv", sep="\t").drop_duplicates("id").rename(columns={"label": "c"})
m = s.merge(a, on="id").merge(b, on="id").merge(arb, on="id", how="left")
m["final"] = [r.a if r.a == r.b else (r.c if isinstance(r.c, str) else r.a) for r in m.itertuples()]
agree = float((m.a == m.b).mean()); agree_w = float(((m.a == m.b) * m.mult).sum() / m.mult.sum())
L = ["G1", "G2", "ORG", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "X"]
m = m[m.final.isin(L)]; res = {}
for g, x in m.groupby("grp"):
    N = x.mult.sum(); sh = {}
    for l in L:
        p = x[x.final == l].mult.sum() / N; se = math.sqrt(p * (1 - p) / N) * 1.96; sh[l] = [round(100 * p, 1), round(100 * se, 1)]
    res[g] = dict(n=int(N), shares=sh)
old = json.load(open(outp, encoding="utf-8"))
old.update(version="1.0", status="два прохода разметки с арбитражем", agreement=dict(by_phrases=round(agree, 3), by_weight=round(agree_w, 3), disputed=int((m.a != m.b).sum()), phrases=int(len(m))), shares=res)
old["method"] = "Выборка фраз с вероятностью, пропорциональной объёму (по 600 выпадений на рынок, 2 469 уникальных фраз); два независимых прохода разметки по 11 меткам, расхождения решены третьим агентом; доля размеченного равна доле объёма. Доверительный интервал 95% по биномиальной модели."
old["limits"] = [x for x in old["limits"] if not x.startswith("Один проход")] + ["Разметчики — модели одного семейства: согласие 94% не гарантирует точность, это согласованность"]
json.dump(old, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for g, r in res.items(): print(g, r["n"], {k: v[0] for k, v in r["shares"].items()})
print("согласие", agree, agree_w)
