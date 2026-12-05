import pandas as pd, numpy as np, json, glob
tree = json.load(open("tree_v1.json")); LEAF = {l["id"]: l for l in tree["leaves"]}; BR = {b["id"]: b["name"] for b in tree["branches"]}
EXTRA = dict(tree["extra"]); codes = list(LEAF) + list(EXTRA)
t = pd.read_parquet("exact_region.parquet"); assert (t.ei.values == np.arange(len(t))).all()
P = pd.read_parquet("ml_pred.parquet"); assert (P.ei.values == t.ei.values).all()
R = [c[2:] for c in t.columns if c.startswith("o_")]
M = pd.read_parquet("markup_intents.parquet"); pr = pd.read_parquet("markup_observations.parquet")
N = pr.obs.sum()
chk = {"наблюдений": int(N), "строк фраза×страна": len(pr), "интентов": len(t), "сумма по исходам и листьям = наблюдения": int(pr.groupby("leaf").obs.sum().sum()) == int(N),
       "листьев в дереве": len(LEAF), "ветвей": len(BR), "все назначенные коды существуют": bool(set(pr.leaf.unique()) <= set(codes))}
tot = pr.groupby("r").obs.sum(); N = pr.obs.sum()
# --- проверки сумм
chk = {"наблюдений": int(N), "строк фраза×страна": len(pr), "интентов": len(t), "сумма по исходам и листьям = наблюдения": int(pr.groupby("leaf").obs.sum().sum()) == int(N),
       "листьев в дереве": len(LEAF), "ветвей": len(BR), "все назначенные коды существуют": bool(set(pr.leaf.unique()) <= set(codes))}
# --- спрос лист × страна (доля наблюдений внутри страны) и объёмы по основной метрике страны
lc = pr.pivot_table(index="leaf", columns="r", values="obs", aggfunc="sum", fill_value=0).reindex(codes, fill_value=0)
share = lc / tot; share.to_csv("leaf_by_country_share.csv"); lc.to_csv("leaf_by_country_obs.csv")
mainmet = pr.groupby(["r", "met"]).size().reset_index(name="n").sort_values("n").groupby("r").tail(1).set_index("r").met
vol = pd.DataFrame(index=codes, columns=R, dtype=float)
for r in R:
    s = pr[(pr.r == r) & (pr.met == mainmet[r])]; v = s.groupby("leaf").vmax.sum(); vol[r] = (v / v.sum()).reindex(codes).fillna(0)
vol.to_csv("leaf_by_country_volshare.csv")
bm = lambda c: c[:3] if c.startswith("W") else c
bshare = share.groupby(bm).sum(); bshare.to_csv("branch_by_country_share.csv")
# --- универсальность: ядро (образовательное) нормируем на образовательную часть
edu = [c for c in codes if c in LEAF]; es = share.loc[edu] / share.loc[edu].sum()
cos = {}
for a in R:
    for b in R:
        if a < b: cos[(a, b)] = float(np.dot(es[a], es[b]) / np.linalg.norm(es[a]) / np.linalg.norm(es[b]))
sp = es.corr(method="spearman")
uni = pd.DataFrame({"leaf": edu, "countries_ge_0.5pct": (es >= 0.005).sum(1).values, "countries_present": (lc.loc[edu] >= 5).sum(1).values, "obs": lc.loc[edu].sum(1).values})
uni["name"] = [LEAF[c]["name"] for c in uni.leaf]; uni.to_csv("leaf_universality.csv", index=False)
print("косинус между странами по долям листьев образовательной части: медиана", round(float(np.median(list(cos.values()))),3), "мин", round(min(cos.values()),3), "макс", round(max(cos.values()),3))
print("Спирмен: медиана", round(float(np.nanmedian(sp.values[np.triu_indices(len(R), 1)])),3))
print("листья с присутствием ≥5 наблюдений менее чем в 10 странах:", uni[uni.countries_present < 10][["leaf", "countries_present"]].values.tolist())
print("доля наблюдений вне дерева по странам:\n", share.loc[[c for c in codes if c not in LEAF]].sum().round(2).to_dict())
d = pd.DataFrame({"obs": lc.sum(1), "share": lc.sum(1) / N}); d["name"] = [LEAF[c]["name"] if c in LEAF else EXTRA[c] for c in d.index]; d.to_csv("leaf_demand.csv")
print(d.sort_values("obs", ascending=False).head(12))
b = bshare.sum(1) / len(R); print("ветви (среднее по странам):", b.round(3).to_dict())
json.dump({"chk": chk, "cos_median": float(np.median(list(cos.values()))), "cos_min": min(cos.values()), "cos_max": max(cos.values())}, open("checks.json", "w"), ensure_ascii=False, default=str)
print(chk, mainmet.to_dict())
