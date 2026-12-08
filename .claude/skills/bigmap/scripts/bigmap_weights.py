# Веса ценностей, функций, сервисов и транзакций по странам. Вывод по цепочке лист -> ценность -> функция/сервис -> транзакция.
import json, collections, pandas as pd
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
d = json.load(open(D + "ontology.json")); LK = json.load(open(D + "leaf_value_links.json"))
R = ["AE", "AU", "CA", "CH", "CN", "DE", "ES", "FR", "HK", "IT", "RU", "SG", "UK", "US"]
NAME = {"AE": "ОАЭ", "AU": "Австралия", "CA": "Канада", "CH": "Швейцария", "CN": "Китай", "DE": "Германия", "ES": "Испания", "FR": "Франция", "HK": "Гонконг", "IT": "Италия", "RU": "Россия", "SG": "Сингапур", "UK": "Великобритания", "US": "США", "ALL": "Все 14 рынков"}
OBS = pd.read_csv(D + "leaf_by_country_obs.csv", index_col=0); SH = pd.read_csv(D + "leaf_by_country_share.csv", index_col=0)
LEAVES = [i for i in SH.index if i.startswith("W")]
V = {v["id"]: v for v in d["values"]}; F = {f["id"]: f for f in d["functions"]}; LV = LK["leaf_values"]
def alloc(vs): return {v: (1.0 if len(vs) == 1 else (0.5 if i == 0 else 0.5 / (len(vs) - 1))) for i, v in enumerate(vs)}
VF = collections.defaultdict(dict)
for v, f, n in LK["value_function"]: VF[v][f] = n
ST = collections.defaultdict(dict)
for s, t, w in LK["service_tx"]: ST[s][t] = w
def leafshare(c):
    if c == "ALL": s = sum(SH.loc[LEAVES, r] / SH.loc[LEAVES, r].sum() for r in R) / len(R)
    else: s = SH.loc[LEAVES, c] / SH.loc[LEAVES, c].sum()
    return s.to_dict()
def compute(c):
    wl = leafshare(c); wv = collections.Counter(); lv = {}
    for l, vs in LV.items():
        for v, a in alloc(vs).items(): wv[v] += wl[l] * a; lv[(l, v)] = wl[l] * a
    wf = collections.Counter(); vf = {}; ws = collections.Counter()
    for v, w in wv.items():
        fs = VF.get(v, {}); tot = sum(fs.values())
        for f, n in fs.items(): x = w * n / tot; wf[f] += x; vf[(v, f)] = x
        ss = V[v]["lk_services"]; ts = sum(ss.values())
        for s, n in ss.items(): ws[s] += w * n / ts
    wt = collections.Counter(); st = {}
    for s, w in ws.items():
        ts = sum(ST[s].values()) if s in ST else 0
        for t, k in ST.get(s, {}).items(): x = w * k / ts; wt[t] += x; st[(s, t)] = x
    # доля спроса, у которой есть работающая функция кабинета
    work = 0.0
    for v, w in wv.items():
        fs = VF.get(v, {}); tot = sum(fs.values())
        if tot: work += w * sum(n for f, n in fs.items() if F[f]["status"].startswith("Работает")) / tot
    nofn = sum(w for v, w in wv.items() if not VF.get(v))
    obs = int(OBS.loc[LEAVES, c].sum()) if c != "ALL" else int(OBS.loc[LEAVES].values.sum())
    out = 1 - (SH.loc[LEAVES, c].sum() if c != "ALL" else sum(SH.loc[LEAVES, r].sum() for r in R) / len(R))
    return dict(wl=wl, wv=dict(wv), wf=dict(wf), ws=dict(ws), wt=dict(wt), lv=lv, vf=vf, st=st, work=work, nofn=nofn, obs=obs, out=out)
if __name__ == "__main__":
    for c in ["ALL"] + R:
        x = compute(c); top = sorted(x["wv"].items(), key=lambda a: -a[1])[:4]
        print(c, x["obs"], "вне дерева %.0f%%" % (100 * x["out"]), "раб.функция %.0f%%" % (100 * x["work"]), "без функции %.1f%%" % (100 * x["nofn"]), [(v, round(w * 100, 1)) for v, w in top], "tx", {t: round(w * 100, 1) for t, w in sorted(x["wt"].items(), key=lambda a: -a[1])[:3]})

_G = None
def gmax():
    global _G
    if _G is None:
        xs = [compute(c) for c in R]
        _G = dict(wl=max(max(x["wl"].values()) for x in xs), wv=max(max(x["wv"].values()) for x in xs), wf=max(max(x["wf"].values()) for x in xs),
                  ws=max(max(x["ws"].values()) for x in xs), wt=max(max(x["wt"].values()) for x in xs), lv=max(max(x["lv"].values()) for x in xs),
                  vf=max(max(x["vf"].values()) for x in xs), st=max(max(x["st"].values()) for x in xs))
    return _G
