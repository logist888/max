# Интерактивная карта весов: вкладки (общая + 14 рынков), выбор узла показывает цепочку и разложение, рядом с процентами — количества.
import sys, json, collections, html
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from weights import compute, NAME, R, d, V, F, OBS, LEAVES
sch = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json")); LK = json.load(open("/home/user/max/data/ontology-v4/leaf_value_links.json"))
LEAF = [(l["id"], l["name"]) for l in sch["leaves"]]; LN = dict(LEAF); BR = {b["id"]: b["name"] for b in sch["branches"]}
DOMC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#fde8a6", "#d9a728", "#8a6410"), "C": ("#fad7e7", "#d46a9f", "#a8346f"), "D": ("#fcdcc4", "#e0894a", "#b2561a"), "E": ("#d6efe6", "#52a98a", "#1f7a5c"), "F": ("#e4dcf1", "#8a6fc0", "#5b3f95"), "G": ("#dde3ea", "#7a8aa0", "#46576f"), "H": ("#f6d6d6", "#d06b6b", "#a83a3a")}
BD = {"W01": "A", "W02": "B", "W03": "B", "W04": "C", "W05": "C", "W06": "D", "W07": "D", "W08": "E", "W10": "E", "W09": "F", "W11": "F", "W12": "G", "W13": "H", "W14": "H"}
VDC = ["#2f5aa8", "#a8346f", "#8a6410", "#b2561a", "#1f7a5c", "#5b3f95", "#46576f", "#a83a3a", "#2a7f8f", "#6b7a2a", "#7a3f7f", "#3f6f3f", "#9a5a2a", "#2a5a7f"]
TXC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8", "A  Конверсия без оплаты"), "B": ("#d9defa", "#4a5fc4", "#2a3a9a", "B  Платёж MainExperts"), "C": ("#d6efe6", "#52a98a", "#1f7a5c", "C  Платёж партнёру"), "D": ("#fcdcc4", "#e0894a", "#b2561a", "D  Обязательный внешний платёж"), "E": ("#e8d9f2", "#9a63c0", "#6a3a8a", "E  Операция над оплаченным")}
SV = d["services"]; TX = {t["id"]: t for t in d["tx"]}; LV = LK["leaf_values"]
# --- укладка (как в карте связей)
X_L, W_L = 40, 520; X_V, W_V = 700, 600; X_C, W_C = 1440, 800; X_T, W_T = 2420, 600; TOP = 90; W = 3100
def stack(groups, hh, ih, ig, gg_min, total):
    nat = sum(hh + (len(it) * (ih + ig) - ig if it else 0) for _, it in groups) + gg_min * (len(groups) - 1)
    gg = gg_min + max(0, (total - nat) / max(1, len(groups) - 1)); y = TOP; pos = {}; gp = {}
    for gid, it in groups:
        gp[gid] = y; y += hh
        for k in it: pos[k] = y; y += ih + ig
        y += (-ig if it else 0) + gg
    return pos, gp
gl = [(b, [l for l, _ in LEAF if l.startswith(b + ".")]) for b in BR]
vd = collections.OrderedDict()
for v in d["values"]: vd.setdefault((v["domain"], v["domain_name"]), []).append(v["id"])
gv = list(vd.items()); gc = [(s["id"], [f for f in F if F[f]["service"] == s["id"]]) for s in SV]; gt = [(c, [t["id"] for t in d["tx"] if t["cls"] == c]) for c in "ABCDE"]
FUNC = 17.5
nat = lambda g, hh, ih, ig, gg: sum(hh + (len(it) * (ih + ig) - ig if it else 14) for _, it in g) + gg * (len(g) - 1)
TOTAL = max(nat(gl, 30, 25, 3, 16), nat(gv, 30, 50, 6, 16), nat(gc, 30, FUNC, 2, 12), nat(gt, 30, 56, 6, 16)) + 20
pl, gpl = stack(gl, 30, 25, 3, 16, TOTAL); pv, gpv = stack(gv, 30, 50, 6, 16, TOTAL); pc, gpc = stack(gc, 30, FUNC, 2, 12, TOTAL); pt, gpt = stack(gt, 30, 56, 6, 16, TOTAL)
BOT = TOP + TOTAL; H = int(BOT + 40)
nodes = []  # kind, id, x, y, w, h, fill, stroke, dark, code, name, sub
def N(**k): nodes.append(k)
for b, it in gl:
    dk = DOMC[BD[b]]; N(kind="hdr", id=b, x=X_L, y=gpl[b], w=W_L, h=28, fill=dk[2], code=b, name=BR[b])
    for l in it: N(kind="leaf", id=l, x=X_L, y=pl[l], w=W_L, h=25, fill=dk[0], stroke=dk[1], dark=dk[2], code=l, name=LN[l])
for i, ((vid_, vname), it) in enumerate(gv):
    c = VDC[i % len(VDC)]; N(kind="hdr", id=vid_, x=X_V, y=gpv[(vid_, vname)], w=W_V, h=28, fill=c, code=vid_, name=vname)
    for v in it: N(kind="value", id=v, x=X_V, y=pv[v], w=W_V, h=50, fill="#fff", stroke=c, dark=c, code=v, name=V[v]["name"], sub=V[v]["result"])
for s, it in gc:
    sv = next(x for x in SV if x["id"] == s); N(kind="service", id=s, x=X_C, y=gpc[s], w=W_C, h=28, fill="#27345a", code=s, name=sv["name"], sub=sv["desc"])
    for f in it: N(kind="func", id=f, x=X_C, y=pc[f], w=W_C, h=FUNC, fill="#fff6ee" if not F[f]["status"].startswith("Работает") else "#f4f6fb", stroke="#e0894a" if not F[f]["status"].startswith("Работает") else "#9aa6c4", dark="#27345a", code=f, name=F[f]["name"], sub=F[f]["status"], svc=s)
for c, it in gt:
    k = TXC[c]; N(kind="hdr", id=c, x=X_T, y=gpt[c], w=W_T, h=28, fill=k[2], code="", name=k[3])
    for t in it: N(kind="tx", id=t, x=X_T, y=pt[t], w=W_T, h=56, fill=k[0], stroke=k[1], dark=k[2], code=t, name=TX[t]["name"], sub="Получатель: " + (TX[t]["payee"] if TX[t]["payee"] != "—" else "нет оплаты") + " · " + TX[t]["rev"])
# --- статические связи
EL = [(l, v, "lv") for l, vs in LV.items() for v in vs] + [(v, f, "vf") for v, f, n in LK["value_function"]] + [(s, t, "st") for s, t, w in LK["service_tx"]]
eidx = {(a, b): i for i, (a, b, k) in enumerate(EL)}
# --- данные по вкладкам
def pack(c):
    x = compute(c); return x
CD = {c: compute(c) for c in R}; T = {c: int(OBS.loc[LEAVES, c].sum()) for c in R}
tabs = {}
def build(c):
    if c == "ALL":
        A0 = compute("ALL"); sh = A0
        mult = lambda fam, key: sum(CD[r][fam].get(key, 0) * T[r] for r in R)
    else:
        sh = CD[c]; mult = lambda fam, key: sh[fam].get(key, 0) * T[c]
    out = dict(node={}, edge=[0.0] * len(EL), edgen=[0] * len(EL))
    for fam in ("wl", "wv", "wf", "ws", "wt"):
        for k, v in sh[fam].items(): out["node"][k] = [round(v, 5), int(round(mult(fam, k)))]
    for fam, kind in (("lv", "lv"), ("vf", "vf"), ("st", "st")):
        for key, v in sh[fam].items():
            i = eidx.get(key)
            if i is None: continue
            out["edge"][i] = round(v, 5); out["edgen"][i] = int(round(sum(CD[r][fam].get(key, 0) * T[r] for r in R) if c == "ALL" else v * T[c]))
    out["obs"] = sum(T.values()) if c == "ALL" else T[c]; out["out"] = round(sh["out"], 4)
    return out
TABS = [("ALL", NAME["ALL"])] + [(c, NAME[c]) for c in sorted(R, key=lambda c: -T[c])]
DATA = {c: build(c) for c, _ in TABS}
pay = dict(nodes=nodes, edges=[[a, b, k] for a, b, k in EL], tabs=[[c, n, (T[c] if c != "ALL" else sum(T.values()))] for c, n in TABS], data=DATA, W=W, H=H, TOP=TOP,
           vnames={v: V[v]["name"] for v in V}, domc=DOMC, bd=BD, vdc={vid_[0]: VDC[i % len(VDC)] for i, (vid_, _) in enumerate(gv)}, txc={k: v[1] for k, v in TXC.items()}, txcls={t: TX[t]["cls"] for t in TX}, nobs={c: T[c] for c in R})
tpl = open("/home/user/max/research/ontology-v4/n_html_tpl.html", encoding="utf-8").read()
open("/home/user/max/docs/html/ontology-v4-vesa.html", "w", encoding="utf-8").write(tpl.replace("/*DATA*/null", json.dumps(pay, ensure_ascii=False, separators=(",", ":"))))
print("ok", H, len(json.dumps(pay)) // 1024, "КБ")
