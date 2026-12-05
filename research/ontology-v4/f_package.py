import pandas as pd, numpy as np, json, os, shutil, glob
OUT = "/home/user/max/data/ontology-v4"; os.makedirs(OUT + "/markup_observations", exist_ok=True)
tree = json.load(open("tree_v1.json")); LEAF = {l["id"]: l for l in tree["leaves"]}; EXTRA = dict(tree["extra"]); codes = list(LEAF) + list(EXTRA)
M = pd.read_parquet("markup_intents.parquet"); pr = pd.read_parquet("markup_observations.parquet")
# --- облегчённая разметка интентов
m = M[["ei", "title", "l1", "l2", "l3", "p1", "conf", "src", "rule", "nreg", "obs"]].copy(); m["p1"] = m.p1.round(3).astype("float32")
m.loc[m.src == "model", "rule"] = None
for c in ["l1", "l2", "l3", "conf", "src"]: m[c] = m[c].astype("category")
m.to_parquet(OUT + "/markup_intents.parquet", compression="zstd", compression_level=15, index=False)
for r, g in pr.groupby("r"):
    g = g[["phrase_en", "obs", "vmax", "eng", "met", "ei", "leaf", "conf", "p1"]].rename(columns={"phrase_en": "phrase", "eng": "engine", "met": "metric"}); g["p1"] = g.p1.round(3).astype("float32")
    for c in ["engine", "metric", "leaf", "conf"]: g[c] = g[c].astype("category")
    g.to_parquet(f"{OUT}/markup_observations/{r}.parquet", compression="zstd", compression_level=15, index=False)
print({f: round(os.path.getsize(f) / 1e6, 1) for f in glob.glob(OUT + "/*.parquet")}, round(sum(os.path.getsize(f) for f in glob.glob(OUT + "/markup_observations/*")) / 1e6, 1))
# --- аудит
A = pd.read_parquet("sample_a.parquet"); t = pd.read_parquet("exact_region.parquet")
rows = []
for f in glob.glob("lab/pout_a*.tsv"):
    for l in open(f, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 4: rows.append((p[0], p[1], p[2], p[3], p[4] if len(p) > 4 else ""))
L = pd.DataFrame(rows, columns=["id", "gold", "gold_sec", "gold_conf", "gold_rule"]); L["gold"] = L.gold.map(lambda x: "UNK" if x.startswith("NEW:") else x)
P = pd.read_parquet("ml_pred.parquet").set_index("ei"); d = A.merge(L, on="id"); d["ei"] = t.ei.values[d.row.values]; d = d.join(P, on="ei")
d["ok_leaf"] = d.gold == d.l1; d["ok_branch"] = d.gold.str[:3] == d.l1.str[:3]; d["ok_top3"] = (d.gold == d.l1) | (d.gold == d.l2) | (d.gold == d.l3)
d[["id", "r", "phrase", "gold", "gold_sec", "gold_conf", "l1", "l2", "l3", "p1", "ok_leaf", "ok_branch", "ok_top3"]].rename(columns={"r": "country", "l1": "pred1", "l2": "pred2", "l3": "pred3"}).to_csv(OUT + "/audit_control_sample.csv", index=False)
d.to_pickle("audit_df.pkl")
# --- метки агентов (14 000) с правилами
al = pd.read_parquet("agent_labels_t.parquet")[["id", "r", "phrase", "main", "sec", "conf", "rule"]].rename(columns={"r": "country", "main": "leaf", "sec": "secondary"}); al.to_csv(OUT + "/agent_labels_train.csv", index=False)
# --- кластеры (дно снизу вверх)
cl = pd.read_parquet("cluster_labels.parquet"); tin = pd.read_csv("lab/tin.tsv", sep="\t", header=None, names=["i", "task", "obj", "sub"]); tout = pd.read_csv("lab/tout.tsv", sep="\t", header=None, names=["i", "leaf", "conf"])
tm = tin.merge(tout, on="i")[["task", "leaf", "conf"]].rename(columns={"conf": "map_conf"}); cl = cl.merge(tm, on="task", how="left"); cl["leaf"] = cl.leaf.fillna("OUT.GEN")
cl.rename(columns={"cl": "cluster", "edu": "edu_flag", "obj": "object", "sub": "feature", "n": "intents", "cs": "country_shares"}).drop(columns=["D"]).to_csv(OUT + "/clusters_bottom_up.csv", index=False)
for f in ["leaf_demand.csv", "leaf_by_country_share.csv", "leaf_by_country_obs.csv", "leaf_by_country_volshare.csv", "branch_by_country_share.csv", "leaf_universality.csv", "checks.json", "tree_v1.json"]: shutil.copy(f, OUT + "/" + f)
print("ok", len(cl), cl.leaf.nunique())
