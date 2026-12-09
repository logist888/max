# Глубокая карта онтологии V4, версия 2: без сокращений текста (перенос внутри ячейки, высота узла по тексту).
# 12 уровней: домен > ветвь > лист > объект > формулировка > тема | группа ценностей > ценность > результат > сервис > функция | транзакция.
# Выход: единый SVG и HTML (все домены) и по SVG на домен (для постраничного PDF). Аргумент 1 — каталог вывода.
import json, html, collections, sys, os
import pandas as pd
from PIL import ImageFont
esc = html.escape
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
K = 6
D = json.load(open("/home/user/max/docs/site-lk/ontology.json"))
LK = json.load(open("/home/user/max/data/ontology-v4/leaf_value_links.json"))
SCH = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json"))
# Маршрут «интент»: лист фразы берётся из разметки интента (leaf_by_intent); кластер даёт только объект/задачу/тему.
_M = pd.read_csv("/home/user/max/data/ontology-v4/cluster_leaf_matrix.csv")
_C = pd.read_parquet("/home/user/max/data/ontology-v4/cluster_leaf_country.parquet")
CL = _M.rename(columns={"leaf_by_intent": "leaf"})
_cs = _C.groupby(["leaf_by_intent", "cluster", "country"], as_index=False).obs.sum()
_cs = _cs.sort_values(["leaf_by_intent", "cluster", "obs"], ascending=[True, True, False])
def _fmt(g):
    t = g.obs.sum(); return " ".join(f"{c}{round(100*o/t)}" for c, o in zip(g.country.head(8), g.obs.head(8)) if round(100*o/t) >= 1)
_cs = _cs.groupby(["leaf_by_intent", "cluster"]).apply(_fmt).rename("country_shares").reset_index().rename(columns={"leaf_by_intent": "leaf"})
CL = CL.merge(_cs, on=["leaf", "cluster"], how="left")
CL["country_shares"] = CL.country_shares.fillna("")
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

COLS = [("Домен", 168), ("Ветвь", 206), ("Задача посетителя (лист)", 318), ("Объект спроса", 138), ("Формулировка задачи", 236), ("Тема, число фраз, страны", 300),
        ("Группа ценностей", 176), ("Ценность посетителя", 236), ("Результат для посетителя", 310), ("Сервис кабинета", 184), ("Функция кабинета", 360), ("Транзакция", 250)]
GAP = 36; X0 = 40; XS = []; x = X0
for _, w in COLS: XS.append(x); x += w + GAP
WTOT = int(x - GAP + 40); CW = [w for _, w in COLS]
cx = lambda i: XS[i]; cr = lambda i: XS[i] + CW[i]

# --- измерение текста
FP = {(False, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", (True, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
      (False, True): "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", (True, True): "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"}
_fc = {}
def tw(s, fs, bold=False, mono=False):
    k = (bold, mono)
    if k not in _fc: _fc[k] = ImageFont.truetype(FP[k], 100)
    return _fc[k].getlength(s) * fs / 100 * 1.03
def wrapx(s, fs, bold, mono, maxw):
    out = []; cur = ""
    for w in str(s).split():
        t = (cur + " " + w) if cur else w
        if tw(t, fs, bold, mono) <= maxw: cur = t; continue
        if cur: out.append(cur); cur = ""
        while tw(w, fs, bold, mono) > maxw:       # слово длиннее ячейки: рвём по символам
            n = len(w)
            while n > 1 and tw(w[:n], fs, bold, mono) > maxw: n -= 1
            out.append(w[:n]); w = w[n:]
        cur = w
    if cur: out.append(cur)
    return out or [""]
def nk(n):
    if n >= 1e6: return f"{n/1e6:.1f} млн".replace(".", ",")
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(int(n))

class N:
    def __init__(s, nid, parent, col, blocks, fill, stroke, sw=1.5, dash=False, rx=6, w=None, tip="", pad=5):
        s.id = nid; s.parent = parent; s.col = col; s.blocks = blocks; s.fill = fill; s.stroke = stroke; s.sw = sw; s.dash = dash; s.rx = rx
        s.w = w or CW[col]; s.tip = tip; s.kids = []; s.pad = pad; s.terms = []
        # blocks: (text, fs, bold, fill, mono, indent, right_text)
        s.lines = []; h = pad
        for (t, fs, bold, fill, mono, ind, *rt) in blocks:
            lh = fs * 1.25; right = rt[0] if rt else None
            rw = tw(right, fs * 0.92) + 10 if right else 0
            ls = wrapx(t, fs, bold, mono, s.w - 16 - ind - (rw if not mono and right else 0))
            for j, l in enumerate(ls):
                s.lines.append((h + fs * 0.98, l, fs, bold, fill, mono, ind, right if j == 0 else None)); h += lh
            h += 1.5
        s.h = h - 1.5 + pad
        if parent: parent.kids.append(s)
    def svg(s):
        o = [f'<g class="n" data-id="{esc(s.id)}" data-p="{esc(s.parent.id) if s.parent else ""}">' + (f'<title>{esc(s.tip)}</title>' if s.tip else "")
             + f'<rect x="{s.x}" y="{s.y:.1f}" width="{s.w}" height="{s.h:.1f}" rx="{s.rx}" fill="{s.fill}" stroke="{s.stroke}" stroke-width="{s.sw}"' + (' stroke-dasharray="5 3"' if s.dash else '') + '/>']
        for (dy, t, fs, bold, fill, mono, ind, right) in s.lines:
            fam = ' font-family="Liberation Mono, monospace"' if mono else ''
            o.append(f'<text x="{s.x + 8 + ind}" y="{s.y + dy:.1f}" font-size="{fs}"{fam}' + (' font-weight="700"' if bold else '') + f' fill="{fill}">{esc(t)}</text>')
            if right: o.append(f'<text x="{s.x + s.w - 8}" y="{s.y + dy:.1f}" font-size="{fs*0.92:.1f}" fill="#5a6a66" text-anchor="end">{esc(right)}</text>')
        o.append('</g>'); return "".join(o)

def gapfor(ch): return 16 if ch.kind == "leaf" else 4
def layout(n):
    groups = collections.OrderedDict()
    for c in n.kids: groups.setdefault(c.col, []).append(c)
    n.groups = groups; gt = 0
    for col, cs in groups.items():
        for c in cs: layout(c)
        tot = sum(c.sub for c in cs) + sum(gapfor(c) for c in cs[:-1]); gt = max(gt, tot)
    n.sub = max(n.h, gt); n.gt = gt
def place(n, ytop):
    n.y = ytop + (n.sub - n.h) / 2
    for col, cs in n.groups.items():
        tot = sum(c.sub for c in cs) + sum(gapfor(c) for c in cs[:-1]); yy = ytop + (n.sub - tot) / 2
        for c in cs: place(c, yy); yy += c.sub + gapfor(c)
def leaves_of(n): return [n] if not n.kids else [t for c in n.kids for t in leaves_of(c)]

def clean(s): return "без уточнения" if s in ("-", "nan", None) else str(s)
def build_tree(domains):
    root = N("ROOT", None, 0, [("", 1, False, "#000", False, 0)], "#fff", "#fff"); root.kind = "root"; root.x = 0
    STAT = collections.Counter(); leafnodes = []
    for dm in domains:
        c = DOMC[dm]
        dn = N(f"D:{dm}", root, 0, [(dm, 11, True, "#ffffffcc", True, 0), (DOMN[dm], 13, True, "#ffffff", False, 0)], c[2], c[2], 1, False, 9); dn.kind = "dom"
        for b in [b for b in BR if BD[b] == dm]:
            bn = N(f"B:{b}", dn, 1, [(b, 10.5, True, c[2], True, 0), (BR[b], 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 8); bn.kind = "br"
            for l in [l for l in LEAF if l.startswith(b + ".")]:
                lf = LEAF[l]; st = lf["stats"]
                cl = CL[CL.leaf == l].sort_values("obs", ascending=False); top = cl.head(K); rest = cl.iloc[K:]
                ln = N(f"L:{l}", bn, 2, [(l, 10.5, True, c[2], True, 0, f"{nk(st['observations'])} фраз · тем {len(cl)}"), (lf["name"], 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 7,
                       tip=l + " " + lf["name"] + " · " + lf.get("definition", "")); ln.kind = "leaf"
                # спрос
                dem = []
                if len(cl) == 0:
                    n0 = N(f"X:{l}", ln, 3, [("нет кластеров в разметке: лист опирается на агентную разметку", 10.5, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.2, True, 4, w=cr(5) - cx(3)); n0.kind = "noc"; dem.append(n0); STAT["без кластеров"] += 1
                else:
                    objs = collections.OrderedDict()
                    for _, r in top.iterrows(): objs.setdefault(r["object"], collections.OrderedDict()).setdefault(r["task"], []).append(r)
                    for obj, tasks in objs.items():
                        oo = sum(int(r["obs"]) for rs in tasks.values() for r in rs)
                        on = N(f"O:{l}:{obj}", ln, 3, [(obj, 11, True, c[2], False, 0)], c[0], c[1], 1.4, False, 6, tip=f"{obj} · {oo} фраз"); on.kind = "obj"
                        for task, rs in tasks.items():
                            ot = sum(int(r["obs"]) for r in rs)
                            tn = N(f"T:{l}:{obj}:{task}", on, 4, [(task, 10.8, False, "#26363a", False, 0)], "#ffffff", c[1], 1.3, False, 5, tip=f"{task} · {ot} фраз"); tn.kind = "task"
                            for r in rs:
                                mn = N(f"M:{l}:{obj}:{task}:{clean(r['feature'])}:{int(r['cluster'])}", tn, 5, [(clean(r["feature"]), 10.8, False, "#26363a", False, 0), (f"{nk(int(r['obs']))} фраз · {str(r['country_shares'])}" + ("" if r["cluster_leaf"] == l else f" · кластер → {r['cluster_leaf']}"), 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4); mn.kind = "theme"
                    if len(rest):
                        rn = N(f"R:{l}", ln, 3, [(f"ещё {len(rest)} тем · {nk(int(rest.obs.sum()))} фраз", 10, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.1, True, 4, tip="темы сверх лимита"); rn.kind = "rest"; STAT["свёрнуто кластеров"] += len(rest)
                # ценности
                vdn = {}
                for v in LV[l]:
                    vd = V[v]["domain"]
                    if vd not in vdn:
                        k = VDC[VDIDX[vd] % len(VDC)]
                        vdn[vd] = N(f"G:{l}:{vd}", ln, 6, [(vd, 9, True, "#ffffffcc", True, 0), (V[v]["domain_name"], 10.8, True, "#ffffff", False, 0)], k, k, 1, False, 7); vdn[vd].kind = "vd"
                    k = VDC[VDIDX[vd] % len(VDC)]
                    vn = N(f"V:{l}:{v}", vdn[vd], 7, [(v, 9.5, True, k, True, 0), (V[v]["name"], 11.2, True, "#16313a", False, 0)], "#ffffff", k, 1.8, False, 7); vn.kind = "v"
                    N(f"RS:{l}:{v}", vn, 8, [(V[v]["result"], 10.5, False, "#33423e", False, 0)], "#fbfaf6", k, 1.2, False, 6).kind = "rs"
                    fs = sorted(VF.get(v, []), key=lambda a: -a[1])[:2]; groups = collections.OrderedDict()
                    for f, w in fs: groups.setdefault(F[f]["service"], []).append(f)
                    for s, fl in groups.items():
                        sn = N(f"S:{l}:{v}:{s}", vn, 9, [(s, 9, True, "#c5cdea", True, 0), (SV[s]["name"] if s in SV else s, 11, True, "#ffffff", False, 0)], "#27345a", "#27345a", 1, False, 6, tip=(s + " " + SV[s]["name"] + ": " + SV[s].get("desc", "")) if s in SV else s); sn.kind = "sv"
                        for f in fl:
                            prop = not F[f]["status"].startswith("Работает")
                            fn = N(f"F:{l}:{v}:{f}", sn, 10, [(F[f]["name"], 10.6, False, "#2b3b3f", False, 44)], "#fff6ee" if prop else "#f4f6fb", "#e0894a" if prop else "#9aa6c4", 1.1, prop, 4, tip=f + " " + F[f]["name"] + " · " + F[f]["status"]); fn.kind = "f"
                            fn.code = f; STAT["функций показано"] += 1
                        for t, w in sorted(STX.get(s, []), key=lambda a: -a[1])[:2]:
                            k2 = TXC[TX[t]["cls"]]; pay = TX[t]["payee"] if TX[t]["payee"] != "—" else "без оплаты"
                            tn2 = N(f"X:{l}:{v}:{s}:{t}", sn, 11, [(TX[t]["name"], 10.6, False, "#26363a", False, 34)], k2[0], k2[1], 1.2, False, 5, tip=f"{t} {TX[t]['name']} · {TX[t]['cls_name']} · {pay}"); tn2.kind = "tx"; tn2.code = t; STAT["транзакций показано"] += 1
                        STAT["ценностных вхождений"] += 0
                    STAT["ценностных вхождений"] += 1
                STAT["листьев"] += 1
    return root, STAT

def code_text(n):  # код функции/транзакции слева от имени
    fam = ' font-family="Liberation Mono, monospace"'
    col = "#27345a" if n.kind == "f" else TXC[TX[n.code]["cls"]][2]
    return f'<text x="{n.x + 6}" y="{n.y + n.pad + 10.6 * 0.98:.1f}" font-size="9.8"{fam} font-weight="700" fill="{col}">{n.code}</text>'

def render(domains, fname_svg, fname_html=None):
    root, STAT = build_tree(domains); layout(root); TOP = 232
    place(root, TOP)
    allN = []
    def walk(n):
        for c in n.kids: allN.append(c); walk(c)
    walk(root)
    for n in allN: n.x = cx(n.col)
    E = []; O = []
    def edge(sid, tid, p1, p2, col, w, op):
        x1, y1 = p1; x2, y2 = p2; xm = (x1 + x2) / 2
        E.append(f'<path class="e" data-s="{esc(sid)}" data-t="{esc(tid)}" d="M{x1:.1f},{y1:.1f} H{xm:.1f} V{y2:.1f} H{x2:.1f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"/>')
    def ymid(n): return n.y + n.h / 2
    for n in allN:
        p = n.parent
        if p is root: continue
        if n.kind == "vd":     # шина: спрос листа целиком -> группы ценностей листа
            continue
        edge(p.id, n.id, (p.x + p.w, ymid(p)), (n.x, ymid(n)), n.stroke if n.stroke != "#ffffff" else "#8a96a0", 1.4, 0.8)
    for ln in [n for n in allN if n.kind == "leaf"]:
        vds = [c for c in ln.kids if c.kind == "vd"]; dem = [c for c in ln.kids if c.col == 3]
        terms = []
        for d in dem: terms += [(t.x + t.w, ymid(t)) for t in leaves_of(d)]
        xbus = cr(5) + GAP / 2 - 6; xv = cx(6) - GAP / 2 + 6
        for (tx_, ty_) in terms: E.append(f'<path class="eb" d="M{tx_:.1f},{ty_:.1f} H{xbus:.1f}" fill="none" stroke="#b9b49a" stroke-width="1" stroke-dasharray="3 3"/>')
        if terms:
            ys = [t[1] for t in terms]; lo, hi = min(ys), max(ys); ymb = (lo + hi) / 2
            E.append(f'<path class="eb" d="M{xbus:.1f},{lo:.1f} V{hi:.1f}" fill="none" stroke="#b9b49a" stroke-width="1.2" stroke-dasharray="3 3"/>')
            for vd in vds:
                E.append(f'<path class="e" data-s="{esc(ln.id)}" data-t="{esc(vd.id)}" d="M{xbus:.1f},{ymb:.1f} H{xv:.1f} V{ymid(vd):.1f} H{cx(6):.1f}" fill="none" stroke="{vd.stroke}" stroke-width="1.5" opacity="0.8"/>')
    for n in allN:
        O.append(n.svg())
        if getattr(n, "code", None): O.append(code_text(n))
    HT = int(max(n.y + n.h for n in allN) + 24)
    leg_y = HT + 20
    notes = ["Каждая полоса — один лист онтологии (уровень 3). Текст в ячейках не сокращён: длинные формулировки переносятся, высота ячейки растёт.",
             "Уровни 4–6: объект, формулировка задачи, тема. Маршрут «интент»: лист каждой фразы взят из разметки интента (как в сводках по странам и весам), кластер даёт объект, задачу и тему. Во второй строке темы — число фраз кластера внутри этого листа и страны с долями по фразам; если лист кластера по его карточке другой, указано «кластер → W0x.xx».",
             f"Пунктирная шина между уровнями 6 и 7: спрос листа целиком ведёт к ценностям листа. Привязка лист → ценность — разметка автора (вывод), независимо не проверена; ценности и функции повторяются у разных листьев.",
             "Уровни 9–12: результат, сервис, функция, транзакция — из карты сайта и ЛК от 02.12.2026; функции с оранжевой пунктирной рамкой предложенные, не работающие. Функций и транзакций показано до двух на ценность по весу связи.",
             f"Ограничение: на лист показано до {K} тем (пара «кластер × лист») по числу фраз, остальные свёрнуты в строку «ещё N тем». Фразы, отнесённые интентом к «вне области» и «неопределённым», не показаны. Суммы кластеров под листом сходятся с плашкой листа. Источники: docs/38, docs/39, cluster_leaf_matrix.csv, leaf_value_links.json, docs/site-lk/ontology.json."]
    foot = [f'<text x="{X0}" y="{leg_y}" font-size="13" font-weight="700" fill="#16313a">Как читать</text>'] + [f'<text x="{X0}" y="{leg_y + 22 + i * 19}" font-size="12.5" fill="#44524e">{esc(s)}</text>' for i, s in enumerate(notes)]
    H = int(leg_y + 22 + len(notes) * 19 + 30)
    foot.append(f'<text x="{WTOT-40}" y="{H-14}" font-size="12" text-anchor="end" fill="#6a756f">Версия 4.0 · 07.12.2026 · глубокая карта, без сокращений текста</text>')
    sub = " + ".join(f"{d} {DOMN[d]}" for d in domains) if len(domains) < 8 else "8 доменов, 14 ветвей, 70 листьев"
    hdr = [f'<text x="{X0}" y="40" font-size="13" font-weight="700" letter-spacing="1.5" fill="#6a756f">MAINEXPERTS / ОНТОЛОГИЯ ОБРАЗОВАТЕЛЬНОГО ВЫБОРА V4 / ГЛУБОКАЯ КАРТА (12 УРОВНЕЙ)</text>',
           f'<text x="{X0}" y="88" font-size="38" font-weight="800" fill="#16313a">От домена до транзакции: {esc(sub)}</text>',
           f'<text x="{X0}" y="116" font-size="14" fill="#44524e">Слева направо: дерево онтологии (уровни 1–3) → из чего состоит спрос на лист, кластеры в разрезе маршрута «интент» (4–6, измерено) → какие ценности закрывает лист и как это реализуется в кабинете (7–12, разметка автора, независимо не проверена).</text>',
           f'<text x="{X0}" y="136" font-size="14" fill="#44524e">Тем на лист показано до {K}, остальные свёрнуты в одну строку. Ценности привязаны к листу, а не к кластеру: к кластерам они приходят по наследству. Функции и транзакции: до 2 на ценность по весу связи.</text>']
    for a, b, t, col in [(0, 2, "ДЕРЕВО ОНТОЛОГИИ", "#46576f"), (3, 5, "СПРОС: ЧТО ИМЕННО ИЩУТ (измерено, маршрут «интент»)", "#8a6410"), (6, 11, "ЦЕННОСТИ И РЕАЛИЗАЦИЯ В КАБИНЕТЕ (разметка автора)", "#5b3f95")]:
        hdr.append(f'<rect x="{cx(a)}" y="196" width="{cr(b)-cx(a)}" height="6" rx="3" fill="{col}"/><text x="{cx(a)}" y="190" font-size="12.5" font-weight="800" letter-spacing="1" fill="{col}">{esc(t)}</text>')
    for i, (nm, w) in enumerate(COLS): hdr.append(f'<text x="{cx(i)}" y="222" font-size="12" font-weight="700" fill="#16313a"><tspan fill="#c0a870" font-size="15" font-weight="800">{i+1}</tspan>  {esc(nm)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WTOT} {H}" width="{WTOT}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">'
           f'<rect width="{WTOT}" height="{H}" fill="#f8f8f6"/>' + "".join(hdr) + '<g id="edges">' + "".join(E) + '</g><g id="nodes">' + "".join(O) + '</g>' + "".join(foot) + '</svg>')
    open(fname_svg, "w").write(svg)
    if fname_html:
        tpl = open("/home/user/max/research/ontology-v4/m_deep_tpl.html").read()
        open(fname_html, "w").write(tpl.replace("<!--SVG-->", svg))
    return WTOT, H, STAT, len(allN)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    r = render(list("ABCDEFGH"), f"{OUT}/all.svg", f"{OUT}/all.html"); print("ALL", r[0], r[1], dict(r[2]), r[3])
    for d in "ABCDEFGH":
        r = render([d], f"{OUT}/d{d}.svg"); print(d, r[0], r[1])
