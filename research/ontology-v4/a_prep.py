"""Шаг A: таблица «точный интент × страна»: наблюдения, нормированный вес, объёмы по метрикам."""
import sys, re, json, numpy as np, pandas as pd, duckdb
sys.path.insert(0, "onto")
STOP = set("the a an of in for to and at on is are was be what how do does can i my me you your with by from about it this that or as into".split())
def lem(w):
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 4 and w.endswith("es") and w[-3] in "sxz": return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss") and not w.endswith("us"): return w[:-1]
    return w
SYN = {"univ": "university", "uni": "university", "th": "", "st": "", "nd": "", "rd": ""}
def key(e):
    s = re.sub(r"[^\w\s]", " ", e.lower().replace("’", "'")); s = re.sub(r"\b(19|20)\d\d\b", " ", s)
    toks = [SYN.get(lem(w), lem(w)) for w in s.split() if w not in STOP]
    return " ".join(sorted({w for w in toks if w}))
c = duckdb.connect()
d = c.sql("""select phrase_en, source_region r, sum(obs) obs, max(volume) vmax, any_value(engine) eng, any_value(volume_metric) met
 from 'out/semantics_en_full.parquet' where phrase_en is not null group by 1,2""").df()
print(len(d), flush=True)
u = pd.Series(d.phrase_en.unique()); km = {p: (key(p) or p.lower().strip()) for p in u}
d["ek"] = d.phrase_en.map(km)
ex = pd.read_parquet("work/exact_order.parquet"); kidx = {k: i for i, k in enumerate(ex.exact_key)}
d["ei"] = d.ek.map(kidx); print("нет эмбеддинга", d.ei.isna().mean(), flush=True)
d = d[d.ei.notna()].copy(); d["ei"] = d.ei.astype(int)
d.to_parquet("o3/phrase_region.parquet")
R = sorted(d.r.unique()); N = d.groupby("r").obs.sum()
piv = d.pivot_table(index="ei", columns="r", values="obs", aggfunc="sum", fill_value=0)
w = sum(piv[r] / N[r] for r in R) / len(R)
t = pd.DataFrame({"ei": piv.index, "D": w.values, "nreg": (piv > 0).sum(1).values, "obs": piv.sum(1).values})
for r in R: t["o_" + r] = piv[r].values
t["title"] = ex.title.values[t.ei.values]
t.to_parquet("o3/exact_region.parquet"); print(t.describe().T.head(8)); print(t.nreg.value_counts())
