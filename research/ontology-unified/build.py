# Рендер единой карты: спрос (слева) -> ЦЕННОСТЬ (центр) -> предложение -> поставщик (справа). Выход: SVG, HTML (подсветка цепочек), данные.
import sys, os, json, html, math, collections, csv
sys.path.insert(0, os.path.dirname(__file__))
from model import *
from PIL import ImageFont
esc = html.escape
OUTP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/unified"
FP = {False: "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", True: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}
_f = {}
def tw(s, fs, b=False):
    if b not in _f: _f[b] = ImageFont.truetype(FP[b], 100)
    return _f[b].getlength(s) * fs / 100 * 0.97
def wrap(s, fs, b, mw):
    out = []; cur = ""
    for w in str(s).split():
        t = (cur + " " + w) if cur else w
        if tw(t, fs, b) <= mw: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    if cur: out.append(cur)
    return out or [""]
pc = lambda w: ("%.1f" % (100 * w)).replace(".", ",") + " %"
def nk(n): return (f"{n/1000:.1f}k".replace(".0k", "k").replace(".", ",") if n >= 1000 else str(int(n)))

DC = {"D1": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "D2": ("#fde8a6", "#d9a728", "#8a6410"), "D3": ("#fad7e7", "#d46a9f", "#a8346f"), "D4": ("#fcdcc4", "#e0894a", "#b2561a"),
      "D5": ("#d6efe6", "#52a98a", "#1f7a5c"), "D6": ("#e4dcf1", "#8a6fc0", "#5b3f95"), "D7": ("#dde3ea", "#7a8aa0", "#46576f"), "D8": ("#f6d6d6", "#d06b6b", "#a83a3a"),
      "D9": ("#d5eef2", "#4fa6b6", "#2a7f8f"), "D10": ("#e8efc6", "#a3b54a", "#6b7a2a"), "D11": ("#efd8ee", "#b46fb0", "#7a3f7f")}
VC = ["#2f5aa8", "#a8346f", "#8a6410", "#b2561a", "#1f7a5c", "#5b3f95", "#46576f", "#a83a3a", "#2a7f8f", "#6b7a2a", "#7a3f7f", "#3f6f3f", "#9a5a2a", "#2a5a7f", "#7a2a4a", "#4a4a8a"]
VCOL = {g: VC[i % len(VC)] for i, g in enumerate(GORD)}
PCOL = "#27345a"
BLUE, GOLD = "#2f5aa8", "#c0a870"
G4 = max(max(FL["4"][k].values()) for k in ("wl", "wv", "wo", "wp")); GX = max(max(FL["x"][k].values()) for k in ("wl", "wv", "wo", "wp"))
G4e = max(max(FL["4"][k].values()) for k in ("lv", "vo", "op")); GXe = max(max(FL["x"][k].values()) for k in ("lv", "vo", "op"))
bar = lambda w, g, mx: max(0.0, min(1.0, math.sqrt(w / g))) * mx

# --- размеры колонок
W_D, W_L, W_V, W_O, W_P = 250, 440, 520, 430, 380
GAPS = [170, 230, 230, 230]
XS = [50]
for w, g in zip([W_D, W_L, W_V, W_O], GAPS): XS.append(XS[-1] + w + g)
X_D, X_L, X_V, X_O, X_P = XS
W = X_P + W_P + 50; TOP = 560

# --- высоты узлов
for l in LEAVES:
    l["lines"] = wrap(l["name"], 11.5, False, W_L - 16 - 78); l["h"] = 10 + 14 * len(l["lines"])
for v in VAL.values():
    v["lines"] = wrap(v["name"], 13.5, True, W_V - 24 - 150); v["h"] = 38 + 17 * len(v["lines"])
for o in OFF: pass
OFFN = {}
for oid, nm, ds, ps in OFF:
    OFFN[oid] = dict(id=oid, name=nm, desc=ds, prov=ps, nl=wrap(nm, 13.5, True, W_O - 24), dl=wrap(ds, 11, False, W_O - 24))
    OFFN[oid]["h"] = 20 + 17 * len(OFFN[oid]["nl"]) + 14 * len(OFFN[oid]["dl"]) + 16
PROVN = {}
for pid, nm, ds in PROV:
    PROVN[pid] = dict(id=pid, name=nm, desc=ds, nl=wrap(nm, 14.5, True, W_P - 24), dl=wrap(ds, 11.5, False, W_P - 24))
    PROVN[pid]["h"] = 24 + 18 * len(PROVN[pid]["nl"]) + 15 * len(PROVN[pid]["dl"]) + 34

HH, IG, GG = 30, 3, 14
def nat(groups): return sum(HH + sum(h + IG for h in hs) - IG for _, hs in groups) + GG * (len(groups) - 1)
gl = [(d[0], [l["h"] for l in LEAVES if l["dom"] == d[0]]) for d in DOM]
gv = [(g, [VAL[v]["h"] for v in vs]) for g, vs in VGRP.items()]
TOTAL = max(nat(gl), nat(gv), sum(OFFN[o]["h"] for o in OFFN) + 8 * len(OFFN), sum(PROVN[p]["h"] for p in PROVN) + 8 * len(PROVN)) + 10
def stack(groups, ids):
    gg = GG + max(0, (TOTAL - nat(groups)) / max(1, len(groups) - 1)); y = TOP; pos = {}; gpos = {}; gend = {}
    for (gid, hs), idl in zip(groups, ids):
        gpos[gid] = y; y += HH
        for i, h in zip(idl, hs): pos[i] = y; y += h + IG
        y -= IG; gend[gid] = y; y += gg
    return pos, gpos, gend
pl, gpl, gel = stack(gl, [[l["id"] for l in LEAVES if l["dom"] == d[0]] for d in DOM])
pv, gpv, gev = stack(gv, [vs for vs in VGRP.values()])
def flat(items):
    tot = sum(h for _, h in items); gap = (TOTAL - tot) / (len(items) - 1); y = TOP; pos = {}
    for i, h in items: pos[i] = y; y += h + gap
    return pos
po = flat([(o, OFFN[o]["h"]) for o in OFFN]); pp = flat([(p, PROVN[p]["h"]) for p, _, _ in PROV])
BOT = TOP + TOTAL; H = int(BOT + 340)

# --- узлы
o = []; A = o.append; nodes = {}
def node(i, xl, xr, ym): nodes[i] = (xl, xr, ym)
LVD = {l["id"]: l for l in LEAVES}
for did, dn, brs, tl in DOM:
    k = DC[did]; y0 = gpl[did]; y1 = gel[did]; dl = [l for l in LEAVES if l["dom"] == did]
    n4 = sum(1 for l in dl if l["src"] == "V4"); nx = len(dl) - n4
    w4 = sum(l["w4"] for l in dl); rx = sum(l["rows"] for l in dl)
    A(f'<g class="n" data-id="{did}"><rect x="{X_D}" y="{y0}" width="{W_D}" height="{y1-y0:.1f}" rx="10" fill="{k[0]}" stroke="{k[1]}" stroke-width="2"/>')
    ty = y0 + 24
    for ln in wrap(dn, 15, True, W_D - 24): A(f'<text x="{X_D+12}" y="{ty}" font-size="15" font-weight="700" fill="{k[2]}">{esc(ln)}</text>'); ty += 19
    ln2 = [f"{n4} листьев V4" if n4 else "", f"{nx} листьев экспертов" if nx else ""]
    ty += 4
    for t in [x for x in ln2 if x]: A(f'<text x="{X_D+12}" y="{ty}" font-size="12" fill="{k[2]}">{t}</text>'); ty += 15
    if w4: A(f'<text x="{X_D+12}" y="{ty}" font-size="12" font-weight="700" fill="{BLUE}">спрос V4 {pc(w4)}</text>'); ty += 15
    if rx: A(f'<text x="{X_D+12}" y="{ty}" font-size="12" font-weight="700" fill="#8a6f2a">строк экспертов {nk(rx)}</text>'); ty += 15
    A('</g>')
    A(f'<text x="{X_L}" y="{y0+20}" font-size="12.5" font-weight="700" fill="{k[2]}" letter-spacing="1">{esc(dn.upper())}</text>')
    for l in dl:
        yy = pl[l["id"]]; x = "V4" == l["src"]
        A(f'<g class="n" data-id="{l["id"]}"><rect x="{X_L}" y="{yy}" width="{W_L}" height="{l["h"]}" rx="5" fill="{k[0]}" stroke="{k[1]}" stroke-width="1.4"/>'
          + ('' if x else f'<rect x="{X_L}" y="{yy}" width="5" height="{l["h"]}" rx="2" fill="{GOLD}"/>')
          + f'<text x="{X_L+10}" y="{yy+13.5}" font-size="10.5" font-family="Liberation Mono, monospace" font-weight="700" fill="{k[2]}">{l["id"]}</text>')
        for i, ln in enumerate(l["lines"]): A(f'<text x="{X_L+10+(46 if i == 0 else 0)}" y="{yy+13.5+14*i}" font-size="11.5" fill="#1d2b33">{esc(ln)}</text>') if i == 0 else A(f'<text x="{X_L+10}" y="{yy+13.5+14*i}" font-size="11.5" fill="#1d2b33">{esc(ln)}</text>')
        wtxt = pc(l["w4"]) if x else nk(l["rows"]) + " строк"
        bw_ = bar(l["w4"], G4, 60) if x else bar(l["rows"] / SCOPE, GX, 60)
        A(f'<text x="{X_L+W_L-8}" y="{yy+13}" text-anchor="end" font-size="10.5" font-weight="700" fill="{k[2]}">{wtxt}</text><rect x="{X_L+W_L-8-bw_:.1f}" y="{yy+l["h"]-6}" width="{bw_:.1f}" height="3" rx="1.5" fill="{BLUE if x else GOLD}"/></g>')
        node(l["id"], X_L + W_L, X_L + W_L, yy + l["h"] / 2)
for g, vs in VGRP.items():
    c = VCOL[g]; y = gpv[g]
    A(f'<g class="n" data-id="{g}"><rect x="{X_V}" y="{y}" width="{W_V}" height="28" rx="7" fill="{c}"/><text x="{X_V+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{esc(VGN[g])}</text></g>')
    for v in vs:
        r = VAL[v]; yy = pv[v]; w4 = FL["4"]["wv"].get(v, 0); wx = FL["x"]["wv"].get(v, 0); nol = (w4 == 0 and wx == 0)
        stroke = ' stroke-dasharray="6 4"' if (r["new"] or nol) else ''
        A(f'<g class="n" data-id="{v}"><rect x="{X_V}" y="{yy}" width="{W_V}" height="{r["h"]}" rx="8" fill="{"#fffdf3" if r["new"] else "#fff"}" stroke="{c}" stroke-width="2.2"{stroke}/>'
          f'<text x="{X_V+12}" y="{yy+20}" font-size="13.5" font-weight="700" fill="{c}"><tspan font-family="Liberation Mono, monospace">{v}</tspan>')
        A(f'</text>')
        for i, ln in enumerate(r["lines"]): A(f'<text x="{X_V+58}" y="{yy+20+17*i}" font-size="13.5" font-weight="700" fill="#16313a">{esc(ln)}</text>')
        if r["new"]: A(f'<text x="{X_V+W_V-10}" y="{yy+18}" text-anchor="end" font-size="10.5" font-weight="700" fill="#8a6f2a">НОВАЯ · из онтологии экспертов</text>')
        elif nol: A(f'<text x="{X_V+W_V-10}" y="{yy+18}" text-anchor="end" font-size="10.5" fill="#7a8696">листьев нет: задаётся продуктом</text>')
        by = yy + r["h"] - 17
        A(f'<text x="{X_V+12}" y="{by+9}" font-size="10.5" fill="{BLUE}" font-weight="700">V4 {pc(w4) if w4 else "—"}</text><rect x="{X_V+84}" y="{by+2}" width="{bar(w4, G4, 150):.1f}" height="5" rx="2" fill="{BLUE}"/>'
          f'<text x="{X_V+262}" y="{by+9}" font-size="10.5" fill="#8a6f2a" font-weight="700">эксперты {pc(wx) if wx else "—"}</text><rect x="{X_V+366}" y="{by+2}" width="{bar(wx, GX, 140):.1f}" height="5" rx="2" fill="{GOLD}"/></g>')
        node(v, X_V, X_V + W_V, yy + r["h"] / 2)
for oid, r in OFFN.items():
    yy = po[oid]; w4 = FL["4"]["wo"].get(oid, 0); wx = FL["x"]["wo"].get(oid, 0)
    A(f'<g class="n" data-id="{oid}"><rect x="{X_O}" y="{yy}" width="{W_O}" height="{r["h"]}" rx="9" fill="#eef1f8" stroke="{PCOL}" stroke-width="1.8" stroke-dasharray="6 3"/>')
    ty = yy + 19
    for ln in r["nl"]: A(f'<text x="{X_O+12}" y="{ty}" font-size="13.5" font-weight="700" fill="{PCOL}">{esc(ln)}</text>'); ty += 17
    for ln in r["dl"]: A(f'<text x="{X_O+12}" y="{ty-1}" font-size="11" fill="#4b5a70">{esc(ln)}</text>'); ty += 14
    A(f'<text x="{X_O+12}" y="{yy+r["h"]-6}" font-size="10.5" font-weight="700" fill="{BLUE}">V4 {pc(w4)}</text><rect x="{X_O+78}" y="{yy+r["h"]-13}" width="{bar(w4, G4, 120):.1f}" height="5" rx="2" fill="{BLUE}"/>'
      f'<text x="{X_O+224}" y="{yy+r["h"]-6}" font-size="10.5" font-weight="700" fill="#8a6f2a">эксперты {pc(wx)}</text><rect x="{X_O+316}" y="{yy+r["h"]-13}" width="{bar(wx, GX, 100):.1f}" height="5" rx="2" fill="{GOLD}"/></g>')
    node(oid, X_O, X_O + W_O, yy + r["h"] / 2)
for pid, r in PROVN.items():
    yy = pp[pid]; w4 = FL["4"]["wp"].get(pid, 0); wx = FL["x"]["wp"].get(pid, 0)
    A(f'<g class="n" data-id="{pid}"><rect x="{X_P}" y="{yy}" width="{W_P}" height="{r["h"]}" rx="11" fill="{PCOL}"/>')
    ty = yy + 25
    for ln in r["nl"]: A(f'<text x="{X_P+14}" y="{ty}" font-size="14.5" font-weight="700" fill="#fff">{esc(ln)}</text>'); ty += 18
    for ln in r["dl"]: A(f'<text x="{X_P+14}" y="{ty-1}" font-size="11.5" fill="#c8d0e6">{esc(ln)}</text>'); ty += 15
    A(f'<text x="{X_P+14}" y="{yy+r["h"]-12}" font-size="11.5" font-weight="700" fill="#9fc0ff">V4 {pc(w4)}</text><rect x="{X_P+86}" y="{yy+r["h"]-20}" width="{bar(w4, G4, 100):.1f}" height="6" rx="3" fill="#9fc0ff"/>'
      f'<text x="{X_P+200}" y="{yy+r["h"]-12}" font-size="11.5" font-weight="700" fill="{GOLD}">эксперты {pc(wx)}</text><rect x="{X_P+300}" y="{yy+r["h"]-20}" width="{bar(wx, GX, 66):.1f}" height="6" rx="3" fill="{GOLD}"/></g>')
    node(pid, X_P, X_P, yy + r["h"] / 2)

# --- связи
E = []
def edge(s, t, col, w, op, kind, dash=""):
    x1 = nodes[s][1]; y1 = nodes[s][2]; x2 = nodes[t][0]; y2 = nodes[t][2]; m = (x1 + x2) / 2
    E.append(f'<path class="e" data-s="{s}" data-t="{t}" data-k="{kind}" d="M{x1:.1f},{y1:.1f} C{m:.1f},{y1:.1f} {m:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{w:.2f}" opacity="{op}"{dash}/>')
for l in LEAVES:  # лист -> ценность: данные; вес V4 или экспертов
    for v, a in alloc(l["vals"]).items():
        if l["src"] == "V4":
            w = FL["4"]["lv"].get((l["id"], v), 0); edge(l["id"], v, DC[l["dom"]][1], 0.5 + 6 * math.sqrt(w / G4e), 0.5, "lv4")
        else:
            w = FL["x"]["lv"].get((l["id"], v), 0); edge(l["id"], v, "#c0a870" if l["rows"] else "#d9c9a0", 0.6 + 6 * math.sqrt(w / GXe), 0.65, "lvx")
for v, os_ in VO.items():
    for oid, a in alloc(os_).items():
        w = max(FL["4"]["vo"].get((v, oid), 0) / G4e, FL["x"]["vo"].get((v, oid), 0) / GXe)
        edge(v, oid, VCOL[VAL[v]["grp"]], 0.6 + 5 * math.sqrt(min(1, w)), 0.42, "vo", ' stroke-dasharray="8 5"')
for oid, ps in OP.items():
    for pid, a in alloc(ps).items():
        w = max(FL["4"]["op"].get((oid, pid), 0) / G4e, FL["x"]["op"].get((oid, pid), 0) / GXe)
        edge(oid, pid, "#5a6f9a", 0.8 + 6 * math.sqrt(min(1, w)), 0.5, "op", ' stroke-dasharray="8 5"')

# --- шапка
n4 = sum(1 for l in LEAVES if l["src"] == "V4"); nx = len(LEAVES) - n4
top4 = sorted(FL["4"]["wp"].items(), key=lambda a: -a[1]); topx = sorted(FL["x"]["wp"].items(), key=lambda a: -a[1])
PN = {p[0]: p[1] for p in PROV}
hd = []; B = hd.append
B('<text x="50" y="78" font-size="21" letter-spacing="3.4" fill="#4b5a55" font-weight="700">MAINEXPERTS / ЕДИНАЯ КАРТА ОБРАЗОВАТЕЛЬНОГО СПРОСА И ПРЕДЛОЖЕНИЯ</text>')
B('<text x="50" y="152" font-size="62" font-weight="700" fill="#16313a">Спрос слева, предложение справа, ценность в центре</text>')
stats = [(f"{n4} + {nx}", "листьев спроса: онтология V4 и онтология экспертов"), (f"{len(VAL)}", f"ценностей: 36 из канона и {len(NEWV)} добавлено из онтологии экспертов"), (f"{len(OFF)}", "типов предложения (задано автором)"), (f"{len(PROV)}", "областей поставщиков: вузы, школы, репетиторы, эксперты, платформы и др.")]
for k, (n, lab) in enumerate(stats):
    B(f'<text x="{50+k*620}" y="236" font-size="46" font-weight="700" fill="#2f5aa8">{esc(n)}</text><text x="{50+k*620}" y="264" font-size="16.5" fill="#4b5a55">{esc(lab)}</text>')
for i, t in enumerate([
    "Читать слева направо и справа налево: наведите курсор на любой узел, подсветится вся цепочка спроса, ценности, предложения и поставщика.",
    "Синий — спрос из V4 (доля фраз в дереве, среднее 14 рынков с равным весом); золотой — онтология экспертов (доля строк охвата 154 374, в основном США). Корпуса разные, их доли не складываются и не сравниваются по высоте.",
    "Сплошные линии лист → ценность взяты из данных и канона. Пунктир (ценность → предложение → поставщик) задан автором: в источниках стороны предложения нет, это гипотеза для проверки на каталоге, а не измерение.",
    "Доля у предложения и поставщика — спрос, прошедший по пунктирным связям. Первая связь несёт половину веса, остальные делят вторую половину. При равном делении веса цифры меняются, но порядок крупнейших блоков сохраняется (платформа, затем государство в V4; платформа, репетиторы, эксперты у экспертов), ниже по списку места меняются."]):
    B(f'<text x="50" y="{312+i*24}" font-size="15.5" fill="#2b3b3f">{esc(t)}</text>')
heads = [(X_D, W_D, "01   ДОМЕН СПРОСА", "что человек ищет: 11 доменов"), (X_L, W_L, "02   ЗАДАЧА ПОЛЬЗОВАТЕЛЯ", "70 листьев V4 и 25 листьев экспертов; золотая полоса — онтология экспертов"),
         (X_V, W_V, "03   ЦЕННОСТЬ (ЦЕНТР)", "что человек получает: 42 ценности, 16 групп"), (X_O, W_O, "04   ПРЕДЛОЖЕНИЕ", "какую услугу поставщик отдаёт: 22 типа"), (X_P, W_P, "05   ПОСТАВЩИК", "кто отдаёт: 10 областей")]
for x, w, t1, t2 in heads:
    B(f'<text x="{x}" y="{TOP-48}" font-size="29" font-weight="700" fill="#16313a">{t1}</text><text x="{x}" y="{TOP-24}" font-size="15" fill="#5a6a66">{esc(t2)}</text>')
B(f'<rect x="{X_V-14}" y="{TOP-96}" width="{W_V+28}" height="{TOTAL+110}" rx="16" fill="none" stroke="#c0a870" stroke-width="2.5" stroke-dasharray="3 6"/>')
B(f'<text x="{X_D}" y="{TOP-76}" font-size="13" font-weight="700" fill="#2f5aa8" letter-spacing="2">СТОРОНА ПОЛЬЗОВАТЕЛЯ ←</text><text x="{X_P+W_P}" y="{TOP-76}" text-anchor="end" font-size="13" font-weight="700" fill="{PCOL}" letter-spacing="2">→ СТОРОНА ПРЕДЛОЖЕНИЯ</text>')

# --- выводы (из расчёта)
by = BOT + 56
B(f'<text x="50" y="{by}" font-size="24" font-weight="700" fill="#16313a">Что видно по карте</text>')
seg = lambda top, n: ", ".join(f"{PN[p]} {pc(w)}" for p, w in top[:n])
no4 = [v for v in VAL if FL["4"]["wv"].get(v, 0) == 0 and FL["x"]["wv"].get(v, 0) == 0]
only_x = [v for v in VAL if FL["4"]["wv"].get(v, 0) == 0 and FL["x"]["wv"].get(v, 0) > 0]
w_p10_4 = FL["4"]["wp"]["P10"]; w_p10_x = FL["x"]["wp"]["P10"]
w_d8 = sum(FL["4"]["wl"][l["id"]] for l in LEAVES if l["dom"] == "D8" and l["src"] == "V4")
fin = [
 f"Спрос V4 по поставщикам: {seg(top4, 5)}. Спрос экспертов: {seg(topx, 5)}.",
 f"Доля платформы ({pc(w_p10_4)} в V4 и {pc(w_p10_x)} у экспертов) — это спрос, который закрывают данные, подбор и кабинет самой платформы, а не внешний поставщик: этот слой строится, а не привлекается.",
 f"Профили разные: после платформы V4 тянет к государству и регуляторам (P7 {pc(FL['4']['wp']['P7'])}: реестры, экзамены, признание, виза), эксперты — к репетиторам (P3 {pc(FL['x']['wp']['P3'])}) и экспертам (P4 {pc(FL['x']['wp']['P4'])}). Вузы (P1 {pc(FL['4']['wp']['P1'])}) и эксперты в V4 меняются местами при равном делении веса: этот порядок не устойчив.",
 f"Репетиторы в V4 почти не видны: домен «Найти персональную помощь» даёт {pc(w_d8)} дерева, а в корпусе экспертов ветка I2 одна — 88 153 строки. Разница в составе выгрузок, а не обязательно в реальном спросе: корпуса собраны под разные запросы.",
 f"Ценности без листьев в обоих корпусах: {', '.join(no4)}. Это клубный и семейный слой, он задаётся продуктом. Ценности только в корпусе экспертов: {', '.join(only_x)} — запись, оплата, возврат, заказы и закупка организаций."]
for i, t in enumerate(fin):
    ls = wrap(t, 15.5, False, W - 140)
    for j, ln in enumerate(ls): B(f'<text x="{50 if j == 0 else 64}" y="{by+36+sum(len(wrap(x,15.5,False,W-140)) for x in fin[:i])*24+j*24}" font-size="15.5" fill="#2b3b3f">{"· " if j == 0 else ""}{esc(ln)}</text>')
B(f'<line x1="50" y1="{H-70}" x2="{W-50}" y2="{H-70}" stroke="#c4cdc9"/><text x="50" y="{H-40}" font-size="15" fill="#5a6a66">Источники: data/ontology-v4 и docs/38 (спрос, 14 рынков, снимок 05.12.2026); docs/44, data/tutor-sitemap и PDF «Онтология спроса на тьюторов v1.0» (08.12.2026); словарь ценностей docs/site-lk/ontology.json. Сторона предложения — вывод автора, 09.12.2026.</text>')
head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#f4f6f8"/>'
svg = head + "\n".join(hd) + "\n" + "\n".join(E) + "\n" + "\n".join(o) + "</svg>"
open(OUTP + ".svg", "w", encoding="utf-8").write(svg)
js = """<script>
const S=document.querySelector('svg');const ES=[...S.querySelectorAll('.e')];const NS=[...S.querySelectorAll('.n')];
const fw={},bw={};ES.forEach(e=>{const s=e.dataset.s,t=e.dataset.t;(fw[s]=fw[s]||[]).push(e);(bw[t]=bw[t]||[]).push(e)});
function reach(id,m,k){const seen=new Set([id]),es=new Set(),q=[id];while(q.length){const x=q.pop();(m[x]||[]).forEach(e=>{if(e.style.display==='none')return;es.add(e);const y=e.dataset[k];if(!seen.has(y)){seen.add(y);q.push(y)}})}return [seen,es]}
function on(id){const [a,ea]=reach(id,fw,'t'),[b,eb]=reach(id,bw,'s');const ns=new Set([...a,...b]);const es=new Set([...ea,...eb]);
ES.forEach(e=>{e.style.opacity=es.has(e)?0.95:0.04;if(es.has(e))e.style.strokeWidth=Math.max(2,parseFloat(e.getAttribute('stroke-width')))});NS.forEach(n=>n.style.opacity=ns.has(n.dataset.id)?1:0.15)}
function off(){ES.forEach(e=>{e.style.opacity='';e.style.strokeWidth=''});NS.forEach(n=>n.style.opacity='')}
NS.forEach(n=>{n.style.cursor='pointer';n.addEventListener('mouseenter',()=>on(n.dataset.id));n.addEventListener('mouseleave',off)});
const hid={};function tg(k,b){hid[k]=!hid[k];ES.forEach(e=>{if(e.dataset.k===k)e.style.display=hid[k]?'none':''});b.style.opacity=hid[k]?0.4:1}
</script>"""
bar_html = '<div style="position:sticky;top:0;z-index:5;background:#16313a;color:#fff;font:14px Liberation Sans,Arial,sans-serif;padding:8px 16px;display:flex;gap:10px;align-items:center">Показывать связи: ' + "".join(f'<button onclick="tg(\'{k}\',this)" style="cursor:pointer;border:0;border-radius:6px;padding:5px 10px;font-weight:700;background:{c};color:#fff">{t}</button>' for k, t, c in [("lv4", "V4 → ценность", "#2f5aa8"), ("lvx", "эксперты → ценность", "#9a7f3a"), ("vo", "ценность → предложение (гипотеза)", "#5a6f9a"), ("op", "предложение → поставщик (гипотеза)", "#46576f")]) + '<span style="opacity:.7">наведите курсор на узел</span></div>'
open(OUTP + ".html", "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Единая карта спроса и предложения</title><style>body{margin:0;background:#f4f6f8}svg{display:block}</style></head><body>' + bar_html + svg + js + "</body></html>")

# --- данные
dd = os.path.dirname(OUTP) + "/"
def wcsv(name, rows, head):
    with open(dd + name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
if len(sys.argv) > 2:
    dd = sys.argv[2].rstrip("/") + "/"; os.makedirs(dd, exist_ok=True)
    wcsv("demand_leaves.csv", [[l["id"], l["src"], l["name"], l["dom"], DOMN[l["dom"]], round(l["w4"], 6) if l["src"] == "V4" else "", l["rows"] if l["src"] == "ЭКС" else "", " ".join(l["vals"]), "канон V4" if l["src"] == "V4" else "онтология экспертов; связь с ценностью предложена автором"] for l in LEAVES],
         ["id", "корпус", "название", "домен", "название домена", "доля спроса V4 (среднее 14 рынков)", "строк корпуса экспертов", "ценности (первая основная)", "происхождение связи"])
    wcsv("values.csv", [[v, r["name"], r["grp"], VGN[r["grp"]], r["origin"], round(FL["4"]["wv"].get(v, 0), 6), round(FL["x"]["wv"].get(v, 0), 6), " ".join(VO[v]), r["result"]] for v, r in VAL.items()],
         ["id", "ценность", "группа", "название группы", "происхождение", "вес V4", "вес экспертов", "предложения (первое основное)", "результат"])
    wcsv("offers.csv", [[o[0], o[1], o[2], " ".join(o[3]), round(FL["4"]["wo"].get(o[0], 0), 6), round(FL["x"]["wo"].get(o[0], 0), 6)] for o in OFF], ["id", "предложение", "описание", "поставщики (первый основной)", "вес V4", "вес экспертов"])
    wcsv("providers.csv", [[p[0], p[1], p[2], round(FL["4"]["wp"].get(p[0], 0), 6), round(FL["x"]["wp"].get(p[0], 0), 6)] for p in PROV], ["id", "поставщик", "примеры", "вес V4", "вес экспертов"])
    json.dump(dict(checks=checks(), tutor_value_map=TV, note="Правая сторона (ценность -> предложение -> поставщик) задана автором 09.12.2026, измерений предложения в источниках нет."), open(dd + "checks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("W", W, "H", H, "связей", len(E), "узлов", len(nodes), "TOTAL", TOTAL)
