"""Выгрузка: разметка, счётчики, примеры, структурные проверки. Один набор данных для всех представлений."""
import json, os, sys
import pandas as pd

W, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
tree = json.load(open(os.path.join(W, "tree.json"), encoding="utf-8"))
df = pd.read_pickle(os.path.join(W, "corpus.pkl"))
u = pd.read_pickle(os.path.join(W, "markup_unique.pkl"))
passport = pd.read_csv(os.path.join(W, "passport.csv"))

leaves = {k: dict(branch=b["code"], **v) for b in tree["branches"] for k, v in b["leaves"].items()}
outs = {o["code"]: o for o in tree["outcomes"]}
valid = set(leaves) | set(outs)

# --- построчная разметка наблюдений ---
m = df.merge(u[["kw", "leaf", "rule", "conf"]], on="kw", how="left")
m["needs_review"] = (m.conf == "low") | (m.leaf == "UNK")
cols = ["obs_id", "src", "row", "keyword_raw", "volume", "url", "leaf", "rule", "conf", "needs_review"]
m[cols].to_csv(os.path.join(OUT, "markup_observations.csv.gz"), index=False, compression="gzip")
u2 = u[["kw", "leaf", "rule", "conf", "nobs", "vol", "first_obs", "url"]].copy()
u2["needs_review"] = (u2.conf == "low") | (u2.leaf == "UNK")
u2.to_csv(os.path.join(OUT, "markup_phrases.csv.gz"), index=False, compression="gzip")
passport.to_csv(os.path.join(OUT, "passport_sources.csv"), index=False)

# --- счётчики ---
cnt_u = u.leaf.value_counts().to_dict()
cnt_o = m.leaf.value_counts().to_dict()
# --- примеры: по объёму, из прямой выгрузки (с URL), по разным началам фразы ---
direct = u[u.url != ""].copy()
ex = {}
for leaf, g in u[u.leaf.isin(leaves)].groupby("leaf"):
    g = g[g.conf.isin(["high", "medium"])]
    gd = g[g.url != ""] if (g.url != "").any() else g
    gd = gd.sort_values("vol", ascending=False)
    picked, seen = [], set()
    for _, r in gd.iterrows():
        key = " ".join(r.kw.split()[:2])
        if key in seen: continue
        seen.add(key); picked.append(dict(text=r.kw, obs=r.first_obs, volume=None if pd.isna(r.vol) else int(r.vol)))
        if len(picked) == 3: break
    ex[leaf] = picked

# --- структурные проверки ---
chk = {}
chk["файлов"] = int(len(passport))
chk["строк в выгрузках"] = int(passport.total.sum())
chk["допущено (US)"] = int(passport.us.sum())
chk["исключено"] = int(passport.excluded.sum())
chk["сверка: всего = допущено + исключено"] = bool(passport.total.sum() == passport.us.sum() + passport.excluded.sum())
chk["наблюдений в разметке"] = int(len(m))
chk["наблюдений = допущено"] = bool(len(m) == passport.us.sum())
chk["ID наблюдений уникальны"] = bool(m.obs_id.is_unique)
chk["уникальных формулировок"] = int(u.kw.nunique())
chk["сумма назначений по листьям и исходам = уникальные"] = bool(sum(cnt_u.values()) == len(u))
chk["все коды существуют в дереве"] = bool(set(u.leaf) <= valid)
chk["листьев в дереве"] = len(leaves)
chk["листьев без формулировок"] = sorted(set(leaves) - set(cnt_u))
chk["листьев без примеров"] = sorted(set(leaves) - set(ex))
chk["ветвей"] = len(tree["branches"])
chk["родитель у каждого листа один"] = bool(all(sum(k in g["leaves"] for b in tree["branches"] for g in b["groups"]) == 1 for k in leaves))
chk["групп"] = sum(len(b["groups"]) for b in tree["branches"])
chk["формулировок без правила (UNK)"] = int(cnt_u.get("UNK", 0))
json.dump(dict(counts_unique=cnt_u, counts_obs=cnt_o, examples=ex, checks=chk), open(os.path.join(W, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in chk.items(): print(k, ":", v)
