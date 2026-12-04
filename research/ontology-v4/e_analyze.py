import pandas as pd, numpy as np, json, glob
tree = json.load(open("tree_v1.json")); LEAF = {l["id"]: l for l in tree["leaves"]}; BR = {b["id"]: b["name"] for b in tree["branches"]}
EXTRA = dict(tree["extra"]); codes = list(LEAF) + list(EXTRA)
t = pd.read_parquet("exact_region.parquet"); assert (t.ei.values == np.arange(len(t))).all()
P = pd.read_parquet("ml_pred.parquet"); assert (P.ei.values == t.ei.values).all()
R = [c[2:] for c in t.columns if c.startswith("o_")]
# --- итоговая метка на уровне точного интента: разметка агента (14 000) приоритетнее модели
M = P.copy(); M["p1"] = M.p1.astype("float64"); M["src"] = "model"; M["rule"] = "эмбеддинг→классификатор"
al = pd.read_parquet("agent_labels_t.parquet"); sm = pd.read_parquet("sample_t.parquet")[["id", "row"]]; al = al.merge(sm, on="id")
al["main"] = al.main.map(lambda x: "UNK" if x.startswith("NEW:") else x)
al["cr"] = al.conf.map({"high": 0, "medium": 1, "low": 2}); al = al.sort_values("cr").drop_duplicates("row").set_index("row")
ix = al.index.values; M.loc[ix, "l1"] = al.main.values; M.loc[ix, "src"] = "agent"; M.loc[ix, "rule"] = al.rule.values
M.loc[ix, "p1"] = al.conf.map({"high": 0.95, "medium": 0.75, "low": 0.5}).values
def sec(x, k):
    z = [y for y in x.sec.split(",") if y in codes and y != x.main] if x.sec != "-" else []
    return z[k] if len(z) > k else None
M.loc[ix, "l2"] = [sec(x, 0) for x in al.itertuples()]; M.loc[ix, "l3"] = [sec(x, 1) for x in al.itertuples()]
M["conf"] = np.where(M.p1 >= 0.8, "high", np.where(M.p1 >= 0.6, "medium", "low")); M.loc[ix, "conf"] = al.conf.values
M["title"] = t.title.values; M["D"] = t.D.values; M["obs"] = t.obs.values; M["nreg"] = t.nreg.values
M.to_parquet("markup_intents.parquet")
# --- наблюдения (фраза × страна)
pr = pd.read_parquet("phrase_region.parquet"); pr["leaf"] = M.l1.values[pr.ei.values]; pr["conf"] = M.conf.values[pr.ei.values]; pr["p1"] = M.p1.values[pr.ei.values]
pr.to_parquet("markup_observations.parquet")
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
uni = pd.DataFrame({"leaf": edu, "countries_ge_0.5pct": (es[edu] >= 0.005).sum(1).values, "countries_present": (lc.loc[edu] >= 5).sum(1).values, "obs": lc.loc[edu].sum(1).values})
uni["name"] = [LEAF[c]["name"] for c in uni.leaf]; uni.to_csv("leaf_universality.csv", index=False)
print("косинус между странами по долям листьев образовательной части: медиана", np.median(list(cos.values())).round(3), "мин", min(cos.values()).round(3), "макс", max(cos.values()).round(3))
print("Спирмен: медиана", np.nanmedian(sp.values[np.triu_indices(len(R), 1)]).round(3))
print("листья с присутствием ≥5 наблюдений менее чем в 10 странах:", uni[uni.countries_present < 10][["leaf", "countries_present"]].values.tolist())
print("доля наблюдений вне дерева по странам:\n", share.loc[[c for c in codes if c not in LEAF]].sum().round(2).to_dict())
d = pd.DataFrame({"obs": lc.sum(1), "share": lc.sum(1) / N}); d["name"] = [LEAF[c]["name"] if c in LEAF else EXTRA[c] for c in d.index]; d.to_csv("leaf_demand.csv")
print(d.sort_values("obs", ascending=False).head(12))
b = bshare.sum(1) / len(R); print("ветви (среднее по странам):", b.round(3).to_dict())
json.dump({"chk": chk, "cos_median": float(np.median(list(cos.values()))), "cos_min": min(cos.values()), "cos_max": max(cos.values())}, open("checks.json", "w"), ensure_ascii=False, default=str)
print(chk, mainmet.to_dict())
