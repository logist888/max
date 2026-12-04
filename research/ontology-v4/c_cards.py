import numpy as np, pandas as pd, json
t = pd.read_parquet("o3/exact_region.parquet"); a = pd.read_parquet("o3/cluster_assign.parquet")
t = t.merge(a[["ei", "cl", "sim"]], on="ei"); R = [c[2:] for c in t.columns if c.startswith("o_")]
N = {r: t["o_" + r].sum() for r in R}
g = t.groupby("cl"); rows = []
for cl, s in g:
    sh = {r: s["o_" + r].sum() / N[r] for r in R}; tot = sum(sh.values()) or 1
    top = sorted(sh, key=sh.get, reverse=True); cs = " ".join(f"{r}{round(100*sh[r]/tot)}" for r in top if sh[r]/tot >= 0.05)
    ex = []; seen = set()
    def add(df, n):
        for x in df.sort_values("D", ascending=False).title.head(n):
            if x not in seen: seen.add(x); ex.append(x)
    add(s[s.sim >= s.sim.median()], 8)
    for r in top[:3]: add(s[s["o_" + r] > 0], 3)
    rows.append(dict(cl=cl, n=len(s), D=s.D.sum(), obs=int(s.obs.sum()), cs=cs, ex=" | ".join(ex[:16])))
c = pd.DataFrame(rows).sort_values("D", ascending=False); c.to_parquet("o3/cards.parquet")
print(len(c), c.n.describe())
with open("o3/cards.tsv", "w", encoding="utf-8") as f:
    for r in c.itertuples(): f.write(f"{r.cl}\t{r.cs}\t{r.ex}\n")
