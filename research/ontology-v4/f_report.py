import pandas as pd, numpy as np, json, glob, datetime
OUT = "/home/user/max/data/ontology-v4"
tree = json.load(open("tree_v1.json")); LEAF = {l["id"]: l for l in tree["leaves"]}; BR = {b["id"]: b["name"] for b in tree["branches"]}; EXTRA = dict(tree["extra"])
leaves = [l["id"] for l in tree["leaves"]]; codes = leaves + list(EXTRA)
M = pd.read_parquet("markup_intents.parquet"); t = pd.read_parquet("exact_region.parquet"); R = [c[2:] for c in t.columns if c.startswith("o_")]
lc = pd.read_csv("leaf_by_country_obs.csv", index_col=0); share = pd.read_csv("leaf_by_country_share.csv", index_col=0)
tot_c = lc.sum(); N = int(lc.values.sum()); dem = pd.read_csv("leaf_demand.csv", index_col=0); uni = pd.read_csv("leaf_universality.csv").set_index("leaf")
vol = pd.read_csv("leaf_by_country_volshare.csv", index_col=0); a = pd.read_pickle("audit_df.pkl")
tt = pd.read_parquet("sample_t.parquet"); a["leak"] = a.ei.isin(set(t.ei.values[tt.row.values])); ac = a[~a.leak]
cl = pd.read_csv(OUT + "/clusters_bottom_up.csv"); ev_cl = cl[cl.edu_flag != "N"].groupby("leaf").agg(k=("cluster", "size"), ci=("intents", "sum"))
al = pd.read_csv(OUT + "/agent_labels_train.csv"); n_al = al.leaf.value_counts()
# --- примеры
Mx = M[(M.p1 >= 0.6) & M.l1.isin(leaves)].copy(); Mx = Mx.join(t[["o_" + r for r in R]])
ex = {c: [] for c in leaves}
for c, g in Mx.sort_values("D", ascending=False).groupby("l1"):
    for r in g.head(8).itertuples(): ex[c].append((int(r.ei), r.title))
byc = {}
for r in R:
    s = Mx[Mx["o_" + r] > 0].sort_values("o_" + r).groupby("l1").tail(1)
    for x in s.itertuples(): byc.setdefault(x.l1, []).append((r, int(x.ei), x.title, int(getattr(x, "o_" + r))))
edu_tot = lc.loc[leaves].values.sum()
# --- по странам
cnt = {"rows_raw": 3443702, "unique_src": 3001473, "unique_en": 2697891, "intents_sem": 1917417, "intents_exact": len(t), "obs": N}
ctry = pd.DataFrame({"obs": tot_c, "share_obs": tot_c / N, "outside": share.loc[list(EXTRA)].sum(), "edu_obs": lc.loc[leaves].sum()})
ctry["audit_leaf"] = ac.groupby("r").ok_leaf.mean(); ctry["audit_branch"] = ac.groupby("r").ok_branch.mean(); ctry["audit_n"] = ac.groupby("r").size()
mm = {"RU": "keys_exact", **{r: "ahrefs_volume" for r in R if r != "RU"}}; ctry["metric"] = [mm[r] for r in ctry.index]
bs = pd.read_csv("branch_by_country_share.csv", index_col=0)
ac3 = {"leaf": ac.ok_leaf.mean(), "branch": ac.ok_branch.mean(), "top3": ac.ok_top3.mean(), "n": len(ac)}
ac["edu_g"] = ~ac.gold.str.startswith(("OUT", "UNK", "NAV")); ac["edu_p"] = ~ac.pred1.str.startswith(("OUT", "UNK", "NAV")) if "pred1" in ac else ~ac.l1.str.startswith(("OUT", "UNK", "NAV"))
ac3["edu"] = (ac.edu_g == ac.edu_p).mean()
bins = pd.cut(ac.p1, [0, .6, .8, 1.01], labels=["low", "medium", "high"]); cb = ac.groupby(bins, observed=True).agg(n=("ok_leaf", "size"), leaf=("ok_leaf", "mean"), branch=("ok_branch", "mean"))
# --- итоговые структуры
out = {"cnt": cnt, "ctry": ctry.reset_index().rename(columns={"index": "r"}).to_dict("records"), "ac3": ac3, "cb": cb.reset_index().to_dict("records"), "edu_tot": int(edu_tot), "N": N,
       "cos": json.load(open("checks.json"))}
leaf_rows = []
for c in leaves:
    l = LEAF[c]; o = int(lc.loc[c].sum()); pc = (share.loc[c] * 100).round(2).to_dict()
    leaf_rows.append({**l, "obs": o, "share_all": o / N, "share_edu": o / edu_tot, "countries_present": int(uni.loc[c, "countries_present"]), "clusters": int(ev_cl.k.get(c, 0)), "agent_n": int(n_al.get(c, 0)),
                      "by_country": pc, "examples": ex.get(c, []), "country_examples": sorted(byc.get(c, []), key=lambda x: -x[3])[:4]})
out["leaves"] = leaf_rows; out["branches"] = [{"id": k, "name": v, "obs": int(lc.loc[[x for x in leaves if x.startswith(k)]].values.sum())} for k, v in BR.items()]
json.dump(out, open("report_data.json", "w"), ensure_ascii=False, default=float)
print(ac3); print(cb); print(ctry.round(3).to_string()); print("слабые листья:", [(c, int(uni.loc[c, "countries_present"]), int(lc.loc[c].sum())) for c in leaves if uni.loc[c, "countries_present"] < 10])
print("без кластерной опоры:", [c for c in leaves if ev_cl.k.get(c, 0) == 0])
