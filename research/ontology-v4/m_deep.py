# Карта «глубокая»: дерево онтологии V4 -> кластеры спроса (объект > задача > тема) -> ценности -> результат -> сервис -> функция / транзакция.
# Двенадцать уровней, один лист на строку-полосу. Выход: SVG (аргумент 1) и HTML с подсветкой пути (аргумент 2).
import json, html, collections, sys
import pandas as pd
esc = html.escape
OUT_SVG = sys.argv[1] if len(sys.argv) > 1 else "map_deep.svg"
OUT_HTML = sys.argv[2] if len(sys.argv) > 2 else "map_deep.html"
K = 6                                   # кластеров спроса на лист; остальные сворачиваются в одну строку
RH = 22                                 # высота строки
D = json.load(open("/home/user/max/docs/site-lk/ontology.json"))
LK = json.load(open("/home/user/max/data/ontology-v4/leaf_value_links.json"))
SCH = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json"))
CL = pd.read_csv("/home/user/max/data/ontology-v4/clusters_bottom_up.csv")
LEAF = {l["id"]: l for l in SCH["leaves"]}; BR = {b["id"]: b["name"] for b in SCH["branches"]}
DOMN = {"A": "Цель и маршрут", "B": "Устройство системы", "C": "Поиск предложения", "D": "Допуск", "E": "Право и статус", "F": "Ресурсы и жизнь", "G": "Прохождение пути", "H": "Содержание и сопровождение"}
BD = {"W01": "A", "W02": "B", "W03": "B", "W04": "C", "W05": "C", "W06": "D", "W07": "D", "W08": "E", "W10": "E", "W09": "F", "W11": "F", "W12": "G", "W13": "H", "W14": "H"}
DOMC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#fde8a6", "#d9a728", "#8a6410"), "C": ("#fad7e7", "#d46a9f", "#a8346f"), "D": ("#fcdcc4", "#e0894a", "#b2561a"),
        "E": ("#d6efe6", "#52a98a", "#1f7a5c"), "F": ("#e4dcf1", "#8a6fc0", "#5b3f95"), "G": ("#dde3ea", "#7a8aa0", "#46576f"), "H": ("#f6d6d6", "#d06b6b", "#a83a3a")}
VDC = ["#2f5aa8", "#a8346f", "#8a6410", "#b2561a", "#1f7a5c", "#5b3f95", "#46576f", "#a83a3a", "#2a7f8f", "#6b7a2a", "#7a3f7f", "#3f6f3f", "#9a5a2a", "#2a5a7f"]
TXC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#d9defa", "#4a5fc4", "#2a3a9a"), "C": ("#d6efe6", "#52a98a", "#1f7a5c"), "D": ("#fcdcc4", "#e0894a", "#b2561a"), "E": ("#e8d9f2", "#9a63c0", "#6a3a8a")}
V = {v["id"]: v for v in D["values"]}; F = {f["id"]: f for f in D["functions"]}; SV = {s["id"]: s for s in D["services"]}; TX = {t["id"]: t for t in D["tx"]}
VDIDX = {}
for v in D["values"]: VDIDX.setdefault(v["domain"], len(VDIDX))
LV = LK["leaf_values"]
VF = collections.defaultdict(list)
for v, f, w in LK["value_function"]: VF[v].append((f, w))
STX = collections.defaultdict(list)
for s, t, w in LK["service_tx"]: STX[s].append((t, w))

# --- колонки
COLS = [("Домен", 168), ("Ветвь", 206), ("Задача посетителя (лист)", 318), ("Объект спроса", 138), ("Формулировка задачи", 236), ("Тема и страны", 286),
        ("Группа ценностей", 176), ("Ценность посетителя", 232), ("Результат для посетителя", 300), ("Сервис кабинета", 178), ("Функция кабинета", 336), ("Транзакция", 238)]
GAP = 36; X0 = 40; XS = []; x = X0
for _, w in COLS: XS.append(x); x += w + GAP
WTOT = int(x - GAP + 40)
CW = [w for _, w in COLS]
def cx(i): return XS[i]
def cr(i): return XS[i] + CW[i]
def tr(s, n): s = str(s); return s if len(s) <= n else s[: max(1, n - 1)].rstrip() + "…"
def wrap(s, n, lines):
    w = str(s).split(); out = []; cur = ""
    for t in w:
        if len(cur) + len(t) + (1 if cur else 0) <= n: cur = (cur + " " + t) if cur else t
        else:
            out.append(cur); cur = t
    if cur: out.append(cur)
    if len(out) > lines:
        out = out[:lines]; out[-1] = tr(out[-1] + " …", n)
    return out
def nk(n):
    if n >= 1e6: return f"{n/1e6:.1f} млн".replace(".", ",")
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(int(n))
def chars(w, fs, bold=False): return max(6, int((w - 14) / (fs * (0.60 if bold else 0.54))))

# --- данные: спрос
def demand(leaf):
    c = CL[CL.leaf == leaf].sort_values("obs", ascending=False)
    top = c.head(K); rest = c.iloc[K:]
    objs = collections.OrderedDict()
    for _, r in top.iterrows():
        objs.setdefault(r["object"], collections.OrderedDict()).setdefault(r["task"], []).append(r)
    return objs, len(rest), int(rest.obs.sum()) if len(rest) else 0, len(c), int(c.obs.sum())

# --- данные: ценности
def value_tree(leaf):
    out = []
    for v in LV[leaf]:
        fs = sorted(VF.get(v, []), key=lambda a: -a[1])[:2]
        groups = collections.OrderedDict()
        for f, w in fs: groups.setdefault(F[f]["service"], []).append((f, w))
        gl = []
        for s, fl in groups.items():
            tl = sorted(STX.get(s, []), key=lambda a: -a[1])[:2]
            gl.append((s, fl, tl))
        out.append((v, gl))
    return out

nodes = []; edges = []; ids = collections.Counter()
def nid(base): ids[base] += 1; return f"{base}#{ids[base]}"
def add(i, parent, col, y, h, svg, tip=""): nodes.append((i, parent, col, y, h, svg, tip))

def box(col, y, h, fill, stroke, sw=1.6, dash=False, rx=6):
    return f'<rect x="{cx(col)}" y="{y:.1f}" width="{CW[col]}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (' stroke-dasharray="5 3"' if dash else '') + '/>'
def txt(col, y, s, fs=11, fill="#1c2b2f", bold=False, dx=8, mono=False, anchor="start"):
    x = cx(col) + dx if anchor == "start" else cr(col) - dx
    fam = ' font-family="Liberation Mono, monospace"' if mono else ''
    return f'<text x="{x}" y="{y:.1f}" font-size="{fs}"{fam}' + (' font-weight="700"' if bold else '') + f' fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>'
def ml(col, y, lines, fs, lh, fill, bold=False, dx=8):
    return "".join(txt(col, y + i * lh, s, fs, fill, bold, dx) for i, s in enumerate(lines))

y = 232  # верх первой полосы (под заголовком)
BANDS = []; STAT = collections.Counter()
domspan = collections.OrderedDict(); brspan = collections.OrderedDict()
order = []
for dm in "ABCDEFGH":
    for b in [b for b in BR if BD[b] == dm]:
        for l in [l for l in LEAF if l.startswith(b + ".")]: order.append((dm, b, l))
PADB = 16
for dm, b, l in order:
    objs, nrest, orest, ncl, oall = demand(l)
    vt = value_tree(l)
    # строки спроса
    drows = sum(len(ts) and sum(len(rs) for rs in ts.values()) for ts in objs.values()) + (1 if nrest else 0)
    if not objs and not nrest: drows = 1
    vrows = 0; vinfo = []
    for v, gl in vt:
        r = sum(max(len(fl), len(tl), 1) for s, fl, tl in gl) if gl else 1
        r = max(r, 2); vinfo.append(r); vrows += r
    rows = max(drows, vrows, 3)
    BANDS.append((dm, b, l, y, rows, objs, nrest, orest, ncl, oall, vt, vinfo, drows, vrows))
    domspan.setdefault(dm, [y, 0]); domspan[dm][1] = y + rows * RH
    brspan.setdefault(b, [y, 0]); brspan[b][1] = y + rows * RH
    y += rows * RH + PADB
HTOT = int(y + 230)

def orth(s, t, col="#8a96a0", w=1.4, op=0.8, xb=None):
    x1, y1 = s; x2, y2 = t; xm = xb if xb is not None else (x1 + x2) / 2
    return f'<path class="e" data-s="{{S}}" data-t="{{T}}" d="M{x1:.1f},{y1:.1f} H{xm:.1f} V{y2:.1f} H{x2:.1f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"/>'
E = []
def edge(sid, tid, p1, p2, col="#8a96a0", w=1.4, op=0.8, xb=None):
    E.append(orth(p1, p2, col, w, op, xb).replace("{S}", sid).replace("{T}", tid))

O = []; A = O.append
# --- домены и ветви
dnode = {}; bnode = {}
for dm, (y0, y1) in domspan.items():
    c = DOMC[dm]; ym = (y0 + y1) / 2; h = 58; i = f"D:{dm}"
    ln = wrap(DOMN[dm], chars(CW[0], 13, True), 2)
    A(f'<g class="n" data-id="{i}" data-p="">{box(0, ym - h/2, h, c[2], c[2], 1, False, 9)}{txt(0, ym - h/2 + 20, dm, 12, "#ffffffcc", True, 10, True)}{ml(0, ym - h/2 + 38 if len(ln) == 1 else ym - h/2 + 34, ln, 13, 15, "#fff", True, 10)}</g>')
    dnode[dm] = (i, (cr(0), ym))
for b, (y0, y1) in brspan.items():
    dm = BD[b]; c = DOMC[dm]; ym = (y0 + y1) / 2; h = 46; i = f"B:{b}"
    ln = wrap(BR[b], chars(CW[1], 12, True) - 6, 2)
    A(f'<g class="n" data-id="{i}" data-p="{dnode[dm][0]}">{box(1, ym - h/2, h, c[0], c[1], 1.8, False, 8)}{txt(1, ym - h/2 + 16, b, 11, c[2], True, 8, True)}{ml(1, ym - h/2 + 30 if len(ln) == 1 else ym - h/2 + 28, ln, 12, 13.5, "#1c2b2f", True, 40 if False else 8)}</g>')
    bnode[b] = (i, (cr(1), ym), (cx(1), ym))
    edge(dnode[dm][0], i, dnode[dm][1], (cx(1), ym), c[1], 1.8, 0.9)

# --- листья и всё правее
def clean(s): return "без уточнения" if s in ("-", "nan", None) else str(s)
for dm, b, l, y0, rows, objs, nrest, orest, ncl, oall, vt, vinfo, drows, vrows in BANDS:
    c = DOMC[dm]; hb = rows * RH; ym = y0 + hb / 2; lf = LEAF[l]; i = f"L:{l}"; st = lf["stats"]
    h = min(hb, 52) if hb >= 52 else hb - 4
    nm = wrap(lf["name"], chars(CW[2], 12, True) - 7, 2)
    A(f'<g class="n" data-id="{i}" data-p="{bnode[b][0]}"><title>{esc(l + " " + lf["name"] + " · " + lf.get("definition", ""))}</title>{box(2, ym - h/2, h, c[0], c[1], 1.8, False, 7)}'
      + txt(2, ym - h/2 + 14, l, 10.5, c[2], True, 8, True) + txt(2, ym - h/2 + 14, f"{nk(st['observations'])} фраз · кластеров {ncl}", 10, "#4a5a56", False, 8, False, "end")
      + ml(2, ym - h/2 + 28, nm, 12, 12.5, "#1c2b2f", True, 8) + '</g>')
    edge(bnode[b][0], i, bnode[b][1], (cx(2), ym), c[1], 1.5, 0.85)
    leafR = (cr(2), ym)
    # --- спрос
    dsh = (hb - drows * RH) / 2; r0 = y0 + dsh; term = []   # терминалы колонки 5 (центры по y)
    if not objs and not nrest:
        yy = r0; h2 = RH - 4; ii = f"X:{l}"
        A(f'<g class="n" data-id="{ii}" data-p="{i}"><rect x="{cx(3)}" y="{yy+2}" width="{cr(5)-cx(3)}" height="{h2}" rx="4" fill="#f4f4f2" stroke="#b5b5ad" stroke-width="1.2" stroke-dasharray="5 3"/>' + txt(3, yy + 15, "нет кластеров в разметке: лист опирается на агентную разметку", 10.5, "#6a6a62", False, 8) + '</g>')
        edge(i, ii, leafR, (cx(3), yy + RH / 2), c[1], 1.2, 0.8)
        term.append((cr(5), yy + RH / 2, ii))
        STAT["без кластеров"] += 1
    else:
        yy = r0
        for obj, tasks in objs.items():
            nrow_o = sum(len(rs) for rs in tasks.values()); oo = sum(int(r["obs"]) for rs in tasks.values() for r in rs)
            ym_o = yy + nrow_o * RH / 2; io = nid(f"O:{l}:{obj}")
            A(f'<g class="n" data-id="{io}" data-p="{i}"><title>{esc(obj)} · {oo} фраз</title>{box(3, ym_o - 11, 22, c[0], c[1], 1.4, False, 6)}' + txt(3, ym_o + 4, tr(obj, chars(CW[3], 11, True) - 4), 11, c[2], True, 7) + '</g>')
            edge(i, io, leafR, (cx(3), ym_o), c[1], 1.3, 0.8)
            for task, rs in tasks.items():
                nrow_t = len(rs); ym_t = yy + nrow_t * RH / 2; ot = sum(int(r["obs"]) for r in rs); it = nid(f"T:{l}:{task}")
                tl = wrap(task, chars(CW[4], 10.8) - 8, 2) if len(rs) > 1 else [tr(task, chars(CW[4], 10.8) - 8)]
                one = len(tl) == 1
                body = (txt(4, ym_t + 3.8, tl[0], 10.8, "#26363a", False, 7) if one else ml(4, ym_t - 4, tl, 10.5, 12, "#26363a", False, 7))
                A(f'<g class="n" data-id="{it}" data-p="{io}"><title>{esc(task)} · {ot} фраз</title>{box(4, ym_t - 11 if nrow_t == 1 else ym_t - 14, 22 if nrow_t == 1 else 28, "#ffffff", c[1], 1.3, False, 5)}' + body + '</g>')
                edge(io, it, (cr(3), ym_o), (cx(4), ym_t), c[1], 1.2, 0.8)
                for r in rs:
                    ym_f = yy + RH / 2; ob = int(r["obs"]); ie = nid(f"M:{l}:{clean(r['feature'])}")
                    cs = " ".join(str(r["country_shares"]).split()[:3])
                    label = tr(clean(r["feature"]), chars(CW[5], 10.8) - 18)
                    A(f'<g class="n" data-id="{ie}" data-p="{it}"><title>{esc(clean(r["feature"]) + " · " + str(ob) + " фраз · " + str(r["country_shares"]))}</title>{box(5, ym_f - 10, 20, "#fffdf6", c[1], 1.1, False, 4)}'
                      + txt(5, ym_f + 3.8, label, 10.8, "#26363a", False, 7) + txt(5, ym_f + 3.8, f"{nk(ob)} · {cs}", 9.3, "#6a7a76", False, 6, False, "end") + '</g>')
                    edge(it, ie, (cr(4), ym_t), (cx(5), ym_f), c[1], 1.0, 0.7)
                    term.append((cr(5), ym_f, ie)); yy += RH
        if nrest:
            ym_f = yy + RH / 2; ir = f"R:{l}"
            A(f'<g class="n" data-id="{ir}" data-p="{i}"><title>ещё {nrest} кластеров, {orest} фраз</title>{box(3, ym_f - 10, 20, "#f4f4f2", "#b5b5ad", 1.1, True, 4)}' + txt(3, ym_f + 3.8, f"ещё {nrest} кластеров · {nk(orest)} фраз", 10, "#6a6a62", False, 7) + '</g>')
            edge(i, ir, leafR, (cx(3), ym_f), "#b5b5ad", 1.0, 0.7)
            term.append((cr(3), ym_f, ir)); STAT["свёрнуто кластеров"] += nrest
    # --- шина «спрос -> ценность»
    ys = [t[1] for t in term]; xbus = cr(5) + GAP / 2 - 6
    vsh = (hb - vrows * RH) / 2; yv = y0 + vsh
    # группы ценностей: VD
    vd_order = collections.OrderedDict()
    for (v, gl), r in zip(vt, vinfo): vd_order.setdefault(V[v]["domain"], []).append((v, gl, r))
    vdy = {}
    yy = yv
    for vdid, items in vd_order.items():
        rr = sum(r for _, _, r in items); ymid = yy + rr * RH / 2
        k = VDC[VDIDX[vdid] % len(VDC)]; iv = f"G:{l}:{vdid}"; vdy[vdid] = (iv, ymid)
        vn = V[items[0][0]]["domain_name"]
        ln = wrap(vn, chars(CW[6], 11, True) - 8, 2)
        hg = 40
        A(f'<g class="n" data-id="{iv}" data-p="{i}"><title>{esc(vdid + " " + vn)}</title>{box(6, ymid - hg/2, hg, k, k, 1, False, 7)}' + txt(6, ymid - hg/2 + 11, vdid, 9, "#ffffffcc", True, 8, True) + ml(6, ymid - hg/2 + 24, ln, 10.8, 11, "#fff", True, 8) + '</g>')
        yy += rr * RH
        # шина: от спроса к группе
        for t in term:
            pass
    # линии шины: вертикаль + отводы
    if ys:
        lo, hi = min(ys), max(ys); xv = cx(6) - GAP / 2 + 6
        for (tx_, ty_, tid) in term:
            E.append(f'<path class="eb" d="M{tx_:.1f},{ty_:.1f} H{xbus:.1f}" fill="none" stroke="#b9b49a" stroke-width="1" stroke-dasharray="3 3" opacity="0.9"/>')
        E.append(f'<path class="eb" d="M{xbus:.1f},{lo:.1f} V{hi:.1f}" fill="none" stroke="#b9b49a" stroke-width="1.2" stroke-dasharray="3 3"/>')
        ymb = (lo + hi) / 2
        for vdid, (iv, ymid) in vdy.items():
            E.append(f'<path class="e" data-s="{i}" data-t="{iv}" d="M{xbus:.1f},{ymb:.1f} H{xv:.1f} V{ymid:.1f} H{cx(6):.1f}" fill="none" stroke="{VDC[VDIDX[vdid] % len(VDC)]}" stroke-width="1.5" opacity="0.8"/>')
    # ценности -> результат -> сервис -> функция / транзакция
    yy = yv
    for vdid, items in vd_order.items():
        k = VDC[VDIDX[vdid] % len(VDC)]
        for v, gl, rr in items:
            ymid = yy + rr * RH / 2; iv = nid(f"V:{l}:{v}"); hh = min(rr * RH - 4, 56)
            vn = V[v]["name"]; ln = wrap(vn, chars(CW[7], 11.2, True) - 8, 3 if rr >= 3 else 2)
            A(f'<g class="n" data-id="{iv}" data-p="{vdy[vdid][0]}"><title>{esc(v + " " + vn)}</title>{box(7, ymid - hh/2, hh, "#fff", k, 1.8, False, 7)}' + txt(7, ymid - hh/2 + 12, v, 9.5, k, True, 8, True) + ml(7, ymid - hh/2 + 24, ln, 11.2, 12, "#16313a", True, 8) + '</g>')
            edge(vdy[vdid][0], iv, (cr(6), vdy[vdid][1]), (cx(7), ymid), k, 1.4, 0.8)
            res = V[v]["result"]; rl = wrap(res, chars(CW[8], 10.5) - 4, 4 if rr >= 3 else 3)
            ir = nid(f"RS:{l}:{v}"); hr = min(rr * RH - 4, 56)
            A(f'<g class="n" data-id="{ir}" data-p="{iv}"><title>{esc(res)}</title>{box(8, ymid - hr/2, hr, "#fbfaf6", k, 1.2, False, 6)}' + ml(8, ymid - hr/2 + 13, rl, 10.5, 12, "#33423e", False, 7) + '</g>')
            edge(iv, ir, (cr(7), ymid), (cx(8), ymid), k, 1.2, 0.7)
            # сервисные группы
            y_sv = yy + (rr - sum(max(len(fl), len(tl), 1) for s, fl, tl in gl)) * RH / 2 if gl else yy
            for s, fl, tl in gl:
                ng = max(len(fl), len(tl), 1); ymg = y_sv + ng * RH / 2; isv = nid(f"S:{l}:{v}:{s}")
                sn = SV[s]["name"] if s in SV else s
                A(f'<g class="n" data-id="{isv}" data-p="{ir}"><title>{esc(s + " " + sn + ": " + SV[s].get("desc", "") if s in SV else s)}</title>{box(9, ymg - 15, 30, "#27345a", "#27345a", 1, False, 6)}' + txt(9, ymg - 3, s, 9.5, "#c5cdea", True, 8, True) + txt(9, ymg + 9, tr(sn, chars(CW[9], 11, True) - 3), 11, "#fff", True, 8) + '</g>')
                edge(ir, isv, (cr(8), ymid), (cx(9), ymg), "#27345a", 1.2, 0.7)
                fsh = (ng - len(fl)) * RH / 2
                for n_, (f, w) in enumerate(fl):
                    yf = y_sv + fsh + n_ * RH + RH / 2; prop = not F[f]["status"].startswith("Работает"); iff = nid(f"F:{l}:{v}:{f}")
                    A(f'<g class="n" data-id="{iff}" data-p="{isv}"><title>{esc(f + " " + F[f]["name"] + " · " + F[f]["status"])}</title>{box(10, yf - 10, 20, "#fff6ee" if prop else "#f4f6fb", "#e0894a" if prop else "#9aa6c4", 1.1, prop, 4)}' + txt(10, yf + 3.8, f, 9.8, "#27345a", True, 6, True) + txt(10, yf + 3.8, tr(F[f]["name"], chars(CW[10], 10.6) - 6), 10.6, "#2b3b3f", False, 44) + '</g>')
                    edge(isv, iff, (cr(9), ymg), (cx(10), yf), "#9aa6c4", 1.0, 0.7)
                tsh = (ng - len(tl)) * RH / 2
                for n_, (t, w) in enumerate(tl):
                    yt = y_sv + tsh + n_ * RH + RH / 2; k2 = TXC[TX[t]["cls"]]; it2 = nid(f"X:{l}:{v}:{s}:{t}")
                    pay = TX[t]["payee"] if TX[t]["payee"] != "—" else "без оплаты"
                    A(f'<g class="n" data-id="{it2}" data-p="{isv}"><title>{esc(t + " " + TX[t]["name"] + " · " + TX[t]["cls_name"] + " · " + pay)}</title>{box(11, yt - 10, 20, k2[0], k2[1], 1.2, False, 5)}' + txt(11, yt + 3.8, t, 10, k2[2], True, 6, True) + txt(11, yt + 3.8, tr(TX[t]["name"], chars(CW[11], 10.6) - 6), 10.6, "#26363a", False, 30) + '</g>')
                    edge(isv, it2, (cr(9), ymg), (cx(11), yt), k2[1], 1.0, 0.7)
                    STAT["транзакций показано"] += 1
                y_sv += ng * RH
                STAT["функций показано"] += len(fl)
            yy += rr * RH
            STAT["ценностных вхождений"] += 1
    STAT["листьев"] += 1

# --- заголовок, шапка уровней, подвал
hdr = []
hdr.append(f'<text x="{X0}" y="40" font-size="13" font-weight="700" letter-spacing="1.5" fill="#6a756f">MAINEXPERTS / ОНТОЛОГИЯ ОБРАЗОВАТЕЛЬНОГО ВЫБОРА V4 / ГЛУБОКАЯ КАРТА (ДО 12 УРОВНЕЙ)</text>')
hdr.append(f'<text x="{X0}" y="88" font-size="38" font-weight="800" fill="#16313a">От домена до транзакции: 8 доменов, 14 ветвей, 70 листьев, ценности и их реализация в кабинете</text>')
hdr.append(f'<text x="{X0}" y="116" font-size="14" fill="#44524e">Слева направо: дерево онтологии (уровни 1–3) → из чего состоит спрос на лист, кластеры из разметки 2,2 млн интентов (4–6, измерено) → какие ценности закрывает лист и как это реализуется в кабинете (7–12, разметка автора, независимо не проверена).</text>')
hdr.append(f'<text x="{X0}" y="136" font-size="14" fill="#44524e">Кластеров на лист показано до {K}, остальные свёрнуты в одну строку. Ценности привязаны к листу, а не к кластеру: к кластерам они приходят по наследству. Функции и транзакции: до 2 на ценность по весу связи.</text>')
groups = [(0, 2, "ДЕРЕВО ОНТОЛОГИИ", "#46576f"), (3, 5, "СПРОС: ЧТО ИМЕННО ИЩУТ (измерено по кластерам)", "#8a6410"), (6, 11, "ЦЕННОСТИ И РЕАЛИЗАЦИЯ В КАБИНЕТЕ (разметка автора)", "#5b3f95")]
for a, b, t, col in groups:
    hdr.append(f'<rect x="{cx(a)}" y="196" width="{cr(b)-cx(a)}" height="6" rx="3" fill="{col}"/><text x="{cx(a)}" y="190" font-size="12.5" font-weight="800" letter-spacing="1" fill="{col}">{esc(t)}</text>')
for n, (nm, w) in enumerate(COLS):
    hdr.append(f'<text x="{cx(n)}" y="222" font-size="12" font-weight="700" fill="#16313a"><tspan fill="#c0a870" font-size="15" font-weight="800">{n+1}</tspan>  {esc(nm)}</text>')
leg_y = y + 26
foot = [f'<text x="{X0}" y="{leg_y}" font-size="13" font-weight="700" fill="#16313a">Как читать</text>']
notes = ["Каждая полоса — один лист онтологии (уровень 3). Строки внутри полосы — терминальные элементы (тема спроса, функция, транзакция), высота строки одинакова.",
         "Уровни 4–6: объект, формулировка задачи, тема. Это кластеры из файла clusters_bottom_up.csv; число справа в теме — число фраз, затем три страны с наибольшей долей (код и процент).",
         "Пунктирная шина между уровнями 6 и 7: спрос листа целиком ведёт к ценностям листа. Привязка лист → ценность — разметка автора (вывод), не проверена независимо; ценности и функции повторяются у разных листьев.",
         "Уровни 9–12: результат для посетителя — формулировка из карты сайта и ЛК от 02.12.2026; сервис, функция, транзакция — из той же карты; функции с оранжевой пунктирной рамкой — предложенные, а не работающие.",
         "Источники: docs/38, data/ontology-v4/clusters_bottom_up.csv (1 499 кластеров, из них в тематических листьях 1 076), leaf_value_links.json, docs/site-lk/ontology.json. Шесть листьев без кластеров помечены серой плашкой.",
         "Не показано: кластеры вне области (OUT.GEN, 361) и неопределённые (60); кластеры сверх лимита на лист; веса по странам (см. карту весов)."]
for n_, s in enumerate(notes): foot.append(f'<text x="{X0}" y="{leg_y + 24 + n_ * 20}" font-size="12.5" fill="#44524e">{esc(s)}</text>')
foot.append(f'<text x="{WTOT-40}" y="{HTOT-20}" font-size="12" text-anchor="end" fill="#6a756f">Версия 4.0 · 06.12.2026 · глубокая карта</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WTOT} {HTOT}" width="{WTOT}" height="{HTOT}" font-family="DejaVu Sans, Arial, sans-serif">'
       f'<rect width="{WTOT}" height="{HTOT}" fill="#f8f8f6"/>' + "".join(hdr) + '<g id="edges">' + "".join(E) + '</g><g id="nodes">' + "".join(O) + '</g>' + "".join(foot) + '</svg>')
open(OUT_SVG, "w").write(svg)
tpl = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>MainExperts · глубокая карта онтологии V4</title>
<style>body{margin:0;background:#f8f8f6;font-family:DejaVu Sans,Arial,sans-serif}#bar{position:sticky;top:0;z-index:5;background:#101010;color:#f8f8f6;padding:8px 16px;font-size:13px;display:flex;gap:16px;align-items:center}
#bar b{color:#c0a870}svg{display:block}.n{cursor:pointer}.dim .n,.dim .e{opacity:.13}.dim .n.on,.dim .e.on{opacity:1}.dim .e.on{stroke-width:3}.dim .eb{opacity:.1}button{background:#c0a870;border:0;padding:4px 10px;border-radius:5px;cursor:pointer;font-weight:700}</style></head>
<body><div id="bar"><b>Глубокая карта онтологии V4</b><span>Нажмите на элемент: подсветятся путь вверх к домену и всё, что от него растёт вправо. Повторное нажатие или кнопка сбрасывают выбор.</span><button id="rs">Сбросить</button></div><!--SVG--><script>
const svg=document.querySelector('svg'),nodes=[...svg.querySelectorAll('.n')],edges=[...svg.querySelectorAll('.e')];
const par={},kids={};nodes.forEach(n=>{const id=n.dataset.id,p=n.dataset.p;par[id]=p;(kids[p]=kids[p]||[]).push(id)});
const byId={};nodes.forEach(n=>byId[n.dataset.id]=n);let cur=null;
function clear(){svg.classList.remove('dim');nodes.forEach(n=>n.classList.remove('on'));edges.forEach(e=>e.classList.remove('on'));cur=null}
function pick(id){if(cur===id){clear();return}clear();cur=id;svg.classList.add('dim');const on=new Set();let a=id;while(a){on.add(a);a=par[a]}
const st=[id];while(st.length){const x=st.pop();on.add(x);(kids[x]||[]).forEach(k=>st.push(k))}
nodes.forEach(n=>{if(on.has(n.dataset.id))n.classList.add('on')});edges.forEach(e=>{if(on.has(e.dataset.s)&&on.has(e.dataset.t))e.classList.add('on')})}
nodes.forEach(n=>n.addEventListener('click',ev=>{ev.stopPropagation();pick(n.dataset.id)}));document.getElementById('rs').onclick=clear;svg.addEventListener('click',clear);
</script></body></html>"""
open(OUT_HTML, "w").write(tpl.replace("<!--SVG-->", svg))
print("W", WTOT, "H", HTOT, dict(STAT), "узлов", len(O), "рёбер", len(E))
