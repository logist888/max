#!/usr/bin/env python3
"""Распределение запросов корпуса по ветвям карты сайта.
Вход: br_lab/uniform.tsv (равномерная выборка строк корпуса), br_lab/sample.tsv (выборка с вероятностью, пропорциональной объёму, по рынкам),
результат разметки workflow (JSON со списком пакетов {name, lines}), общее число строк корпуса.
Выход: demand-by-branch.json: доли по числу запросов (с доверительным интервалом, экстраполяция на весь корпус) и по объёму на каждом рынке.
Запуск: python3 aggregate_branches.py --lab br_lab --labels result.json --total 3661094 --out demand-by-branch.json
"""
import argparse, json, math
import pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("--lab", required=True); ap.add_argument("--labels", required=True); ap.add_argument("--total", type=int, default=3661094); ap.add_argument("--out", required=True)
a = ap.parse_args()
res = json.load(open(a.labels, encoding="utf-8"))
rows = []
for ch in res:
    for ln in (ch.get("lines") or "").split("\n"):
        p = ln.split("\t")
        if len(p) >= 5: rows.append((int(p[0]), p[1], p[2], p[3], int(p[4])))
lab = pd.DataFrame(rows, columns=["id", "final", "a", "b", "disp"]).drop_duplicates("id")
uni = pd.read_csv(f"{a.lab}/uniform.tsv", sep="\t").merge(lab, on="id"); pps = pd.read_csv(f"{a.lab}/sample.tsv", sep="\t").merge(lab, on="id")
U = json.load(open("docs/site-tree/unified.json", encoding="utf-8")); codes = [b["code"] for b in U["branches"]]; ok = set(codes) | {"ORG", "OTH", "X"}
bad = lab[~lab.final.isin(ok)]; uni = uni[uni.final.isin(ok)]; pps = pps[pps.final.isin(ok)]
def shares(df, w=None):
    N = (df[w].sum() if w else len(df)); out = {}
    for l in codes + ["ORG", "OTH", "X"]:
        k = (df[df.final == l][w].sum() if w else (df.final == l).sum()); p = k / N if N else 0; out[l] = [round(100 * p, 2), round(100 * 1.96 * math.sqrt(p * (1 - p) / max(N, 1)), 2)]
    return int(N), out
n, sh = shares(uni)
for l, (p, e) in sh.items(): sh[l] = dict(share=p, ci=e, queries=int(round(p / 100 * a.total)), queries_ci=int(round(e / 100 * a.total)))
by_grp_u = {g: dict(n=int(len(x)), share_of_corpus=round(100 * len(x) / n, 1)) for g, x in uni.groupby("grp")}
mk = {}
for g, x in pps.groupby("grp"):
    N, s = shares(x, "mult"); mk[g] = dict(n=N, shares=s)
agree = float((lab.a == lab.b).mean()); agw = float(((lab.a == lab.b) * 1).sum() / len(lab))
out = dict(version="1.0", total_queries=a.total, uniform_sample=n, labelled=int(len(lab)), disputed=int(lab.disp.sum()), agreement=round(agree, 3), unknown_labels=sorted(set(bad.final)),
           queries=sh, uniform_by_market=by_grp_u, volume_by_market=mk,
           note="queries: строки таблицы запросов корпуса (фраза × рынок × поисковик); доля по равномерной выборке строк, экстраполяция на весь корпус. volume_by_market: выборка с вероятностью, пропорциональной объёму, по рынку. Разметка: два прохода и арбитраж.")
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("размечено", len(lab), "спорных", int(lab.disp.sum()), "согласие", round(agree, 3), "неизвестные метки", out["unknown_labels"])
top = sorted(sh.items(), key=lambda x: -x[1]["share"])[:12]
for l, v in top: print(l, v["share"], "±", v["ci"], v["queries"])
