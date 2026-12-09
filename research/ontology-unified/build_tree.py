# Дерево от ценности в обе стороны: слева ценность <- задача <- домен, справа ценность -> предложение -> поставщик.
# У каждого узла один родитель: лист привязан к основной ценности (первой в списке), повторы узлов допустимы, как в глубокой карте репетиторов.
import sys, os, json, html, math, collections
sys.path.insert(0, os.path.dirname(__file__))
from model import *
from PIL import ImageFont
esc = html.escape
OUTP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/unified-tree"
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
DORD = [d[0] for d in DOM]
VC = ["#2f5aa8", "#a8346f", "#8a6410", "#b2561a", "#1f7a5c", "#5b3f95", "#46576f", "#a83a3a", "#2a7f8f", "#6b7a2a", "#7a3f7f", "#3f6f3f", "#9a5a2a", "#2a5a7f", "#7a2a4a", "#4a4a8a"]
VCOL = {g: VC[i % len(VC)] for i, g in enumerate(GORD)}
PCOL = {"P1": "#2f5aa8", "P2": "#8a6410", "P3": "#a8346f", "P4": "#1f7a5c", "P5": "#b2561a", "P9": "#5b3f95", "P7": "#46576f", "P8": "#a83a3a", "P6": "#6b7a2a", "P10": "#27345a"}
PSHORT = {"P1": "Вузы и колледжи", "P2": "Школы и детские центры", "P3": "Репетиторы и преподаватели", "P4": "Эксперты и наставники", "P5": "Онлайн-школы и платформы курсов",
          "P9": "Агентства и посредники", "P7": "Государство и регуляторы", "P8": "Фонды, банки, страховщики", "P6": "Работодатели", "P10": "Платформа MainExperts"}
BLUE, GOLD = "#2f5aa8", "#9a7f3a"
OFFD = {o[0]: o for o in OFF}

X_D, W_D = 50, 190; X_L, W_L = 270, 500; X_V, W_V = 814, 380; X_O, W_O = 1238, 330; X_P, W_P = 1612, 270
W = X_P + W_P + 50; TOP = 420
for l in LEAVES:
    l["prim"] = l["vals"][0]; l["more"] = l["vals"][1:]
    l["lines"] = wrap(l["name"], 11.5, False, W_L - 58 - 124); l["h"] = 10 + 14 * len(l["lines"])
BL = {}
y = TOP; blocks = []
for g in GORD:
    y += 36; gy = y - 36
    for v in VGRP[g]:
        r = VAL[v]; r["lines"] = wrap(r["name"], 13, True, W_V - 24 - 44); vh = 18 + 17 * len(r["lines"]) + 22
        lv = sorted([l for l in LEAVES if l["prim"] == v], key=lambda l: (DORD.index(l["dom"]), l["id"]))
        runs = []
        for l in lv:
            if runs and runs[-1]["dom"] == l["dom"]: runs[-1]["leaves"].append(l)
            else: runs.append(dict(dom=l["dom"], leaves=[l]))
        for i, ru in enumerate(runs):
            ru["dl"] = wrap(DOMN[ru["dom"]], 11.5, True, W_D - 20); dth = 14 + 14 * len(ru["dl"])
            sh = sum(l["h"] for l in ru["leaves"]) + 3 * (len(ru["leaves"]) - 1); ru["h"] = max(sh, dth); ru["sh"] = sh
        left_h = sum(ru["h"] for ru in runs) + 6 * max(0, len(runs) - 1)
        offs = []
        for oid in VO[v]:
            od = OFFD[oid]; nl = wrap(od[1], 12.5, True, W_O - 20); ps = od[3]
            ho = 14 + 15 * len(nl) + 14; kp = len(ps) * 24 + 3 * (len(ps) - 1)
            offs.append(dict(id=oid, nl=nl, ps=ps, ho=ho, kp=kp, h=max(ho, kp)))
        right_h = sum(o["h"] for o in offs) + 6 * max(0, len(offs) - 1)
        bh = max(left_h, right_h, vh) + 14
        blocks.append(dict(v=v, g=g, y=y, h=bh, vh=vh, runs=runs, left_h=left_h, offs=offs, right_h=right_h)); y += bh + 4
    y += 6
BOT = y; H = int(BOT + 640)
o = []; A = o.append; E = []; uid = [0]
def U(): uid[0] += 1; return f"u{uid[0]}"
def bracket(xa, ya, xb, ys, a, b_list, col, dash=""):
    """скобка: от узла (xa,ya) к дочерним (xb, ys[i]); a и b_list - uid концов"""
    if not ys: return
    xm = xa + (xb - xa) / 2 if xb > xa else xa + (xb - xa) / 2
    for b, yb in zip(b_list, ys):
        d = f"M{xa:.1f},{ya:.1f} H{xm:.1f} V{yb:.1f} H{xb:.1f}"
        E.append(f'<path class="e" data-a="{a}" data-b="{b}" d="{d}" fill="none" stroke="{col}" stroke-width="1.3" opacity="0.8"{dash}/>')
bandc = ["#f8fafc", "#eef2f6"]
bi = 0
last_g = None
for b in blocks:
    v = b["v"]; g = b["g"]; r = VAL[v]; c = VCOL[g]; y0 = b["y"]
    if g != last_g:
        A(f'<g><rect x="{X_V}" y="{y0-34}" width="{W_V}" height="28" rx="7" fill="{c}"/><text x="{X_V+12}" y="{y0-15}" font-size="14" font-weight="700" fill="#fff">{esc(VGN[g])}</text></g>')
        A(f'<line x1="{X_D}" y1="{y0-20}" x2="{X_V-8}" y2="{y0-20}" stroke="{c}" stroke-width="1.2" opacity=".45"/><line x1="{X_V+W_V+8}" y1="{y0-20}" x2="{X_P+W_P}" y2="{y0-20}" stroke="{c}" stroke-width="1.2" opacity=".45"/>')
        last_g = g
    A(f'<rect x="{X_D-10}" y="{y0}" width="{X_P+W_P-X_D+20}" height="{b["h"]}" rx="8" fill="{bandc[bi%2]}"/>'); bi += 1
    # ценность
    vy = y0 + (b["h"] - b["vh"]) / 2; vu = U(); w4 = FL["4"]["wv"].get(v, 0); wx = FL["x"]["wv"].get(v, 0)
    sk = ' stroke-dasharray="6 4"' if (r["new"] or (w4 == 0 and wx == 0)) else ""
    A(f'<g class="n" data-u="{vu}" data-t="v" data-k="{v}" data-v="{v}" data-o="" data-r=""><title>{esc(r["result"])}</title>'
      f'<rect x="{X_V}" y="{vy:.1f}" width="{W_V}" height="{b["vh"]}" rx="9" fill="{"#fffdf3" if r["new"] else "#fff"}" stroke="{c}" stroke-width="2.6"{sk}/>'
      f'<text x="{X_V+12}" y="{vy+21:.1f}" font-size="13" font-weight="700" fill="{c}" font-family="Liberation Mono, monospace">{v}</text>')
    for i, ln in enumerate(r["lines"]): A(f'<text x="{X_V+56}" y="{vy+21+17*i:.1f}" font-size="13" font-weight="700" fill="#16313a">{esc(ln)}</text>')
    if r["new"]: A(f'<text x="{X_V+W_V-10}" y="{vy+14:.1f}" text-anchor="end" font-size="9.5" font-weight="700" fill="#8a6f2a">НОВАЯ</text>')
    A(f'<text x="{X_V+12}" y="{vy+b["vh"]-8:.1f}" font-size="10.5" font-weight="700"><tspan fill="{BLUE}">V4 {pc(w4) if w4 else "—"}</tspan><tspan fill="#9a7f3a" dx="14">эксперты {pc(wx) if wx else "—"}</tspan></text></g>')
    vmid = vy + b["vh"] / 2
    # левая сторона: домен -> лист -> ценность
    ly = y0 + (b["h"] - b["left_h"]) / 2; leaf_uids = []; leaf_ys = []
    for ri, ru in enumerate(b["runs"]):
        k = DC[ru["dom"]]; rid = f"{v}|{ri}"; du = U()
        A(f'<g class="n" data-u="{du}" data-t="d" data-k="{ru["dom"]}" data-v="{v}" data-o="" data-r="{rid}"><rect x="{X_D}" y="{ly:.1f}" width="{W_D}" height="{ru["h"]:.1f}" rx="7" fill="{k[0]}" stroke="{k[1]}" stroke-width="1.6"/>')
        for i, ln in enumerate(ru["dl"]): A(f'<text x="{X_D+10}" y="{ly+18+14*i:.1f}" font-size="11.5" font-weight="700" fill="{k[2]}">{esc(ln)}</text>')
        A('</g>')
        ty = ly + (ru["h"] - ru["sh"]) / 2; ys = []; us = []
        for l in ru["leaves"]:
            lu = U(); x4 = l["src"] == "V4"
            A(f'<g class="n" data-u="{lu}" data-t="l" data-k="{l["id"]}" data-v="{v}" data-o="" data-r="{rid}"><rect x="{X_L}" y="{ty:.1f}" width="{W_L}" height="{l["h"]}" rx="5" fill="#fff" stroke="{k[1]}" stroke-width="1.4"/>'
              + ('' if x4 else f'<rect x="{X_L}" y="{ty:.1f}" width="5" height="{l["h"]}" rx="2" fill="#c0a870"/>')
              + f'<text x="{X_L+10}" y="{ty+13.5:.1f}" font-size="10.5" font-family="Liberation Mono, monospace" font-weight="700" fill="{k[2]}">{l["id"]}</text>')
            for i, ln in enumerate(l["lines"]): A(f'<text x="{X_L+58}" y="{ty+13.5+14*i:.1f}" font-size="11.5" fill="#1d2b33">{esc(ln)}</text>')
            wt = pc(l["w4"]) if x4 else nk(l["rows"]) + " строк"
            A(f'<text x="{X_L+W_L-8}" y="{ty+13:.1f}" text-anchor="end" font-size="10.5" font-weight="700"><tspan fill="{BLUE if x4 else GOLD}">{wt}</tspan>' + (f'<tspan fill="#7a8696" font-weight="400" font-size="9.5"> · +{" ".join(l["more"])}</tspan>' if l["more"] else '') + '</text>')
            A('</g>'); ys.append(ty + l["h"] / 2); us.append(lu); ty += l["h"] + 3
        bracket(X_D + W_D, ly + ru["h"] / 2, X_L, ys, du, us, k[1])
        leaf_uids += us; leaf_ys += ys; ly += ru["h"] + 6
    # скобка лист -> ценность (направление к центру)
    if leaf_ys:
        xm = X_L + W_L + (X_V - X_L - W_L) / 2
        for lu, yy in zip(leaf_uids, leaf_ys): E.append(f'<path class="e" data-a="{lu}" data-b="{vu}" d="M{X_L+W_L},{yy:.1f} H{xm:.1f} V{vmid:.1f} H{X_V}" fill="none" stroke="{c}" stroke-width="1.5" opacity="0.8"/>')
    else:
        A(f'<text x="{X_L+W_L-8}" y="{vmid+4:.1f}" text-anchor="end" font-size="11" font-style="italic" fill="#7a8696">листьев нет: ценность задаётся продуктом</text>')
    # правая сторона: ценность -> предложение -> поставщик
    ry = y0 + (b["h"] - b["right_h"]) / 2; ouids = []; oys = []
    for od in b["offs"]:
        ou = U(); oid = od["id"]; key = f"{v}|{oid}"; oy = ry + (od["h"] - od["ho"]) / 2
        w4o = FL["4"]["vo"].get((v, oid), 0); wxo = FL["x"]["vo"].get((v, oid), 0)
        A(f'<g class="n" data-u="{ou}" data-t="o" data-k="{oid}" data-v="{v}" data-o="{key}" data-r=""><title>{esc(OFFD[oid][2])}</title>'
          f'<rect x="{X_O}" y="{oy:.1f}" width="{W_O}" height="{od["ho"]}" rx="8" fill="#eef1f8" stroke="#27345a" stroke-width="1.6" stroke-dasharray="6 3"/>')
        for i, ln in enumerate(od["nl"]): A(f'<text x="{X_O+10}" y="{oy+18+15*i:.1f}" font-size="12.5" font-weight="700" fill="#27345a">{esc(ln)}</text>')
        A(f'<text x="{X_O+10}" y="{oy+od["ho"]-6:.1f}" font-size="10" font-weight="700"><tspan fill="{BLUE}">V4 {pc(w4o) if w4o else "—"}</tspan><tspan fill="#9a7f3a" dx="12">эксперты {pc(wxo) if wxo else "—"}</tspan></text></g>')
        ouids.append(ou); oys.append(oy + od["ho"] / 2)
        py = ry + (od["h"] - od["kp"]) / 2; pys = []; pus = []
        for pi, p in enumerate(od["ps"]):
            pu = U()
            A(f'<g class="n" data-u="{pu}" data-t="p" data-k="{p}" data-v="{v}" data-o="{key}" data-r=""><rect x="{X_P}" y="{py:.1f}" width="{W_P}" height="24" rx="6" fill="{PCOL[p]}"/>'
              f'<text x="{X_P+10}" y="{py+16:.1f}" font-size="11.5" font-weight="700" fill="#fff">{esc(PSHORT[p])}</text>'
              + (f'<circle cx="{X_P+W_P-12}" cy="{py+12:.1f}" r="4" fill="#f2d98a"/>' if pi == 0 and len(od["ps"]) > 1 else '') + '</g>')
            pys.append(py + 12); pus.append(pu); py += 27
        bracket(X_O + W_O, oy + od["ho"] / 2, X_P, pys, ou, pus, "#5a6f9a", ' stroke-dasharray="6 4"')
        ry += od["h"] + 6
    if ouids: bracket(X_V + W_V, vmid, X_O, oys, vu, ouids, c, ' stroke-dasharray="6 4"')

# --- шапка и выводы
PN = PSHORT
top4 = sorted(FL["4"]["wp"].items(), key=lambda a: -a[1]); topx = sorted(FL["x"]["wp"].items(), key=lambda a: -a[1])
hd = []; B = hd.append
B('<text x="50" y="78" font-size="20" letter-spacing="3.2" fill="#4b5a55" font-weight="700">MAINEXPERTS / ЕДИНАЯ КАРТА СПРОСА И ПРЕДЛОЖЕНИЯ / ДЕРЕВО ОТ ЦЕННОСТИ</text>')
B('<text x="50" y="140" font-size="52" font-weight="700" fill="#16313a">Ценность в центре, спрос слева, предложение справа</text>')
B('<text x="50" y="176" font-size="17" fill="#4b5a55">Читать от центра наружу. Налево: ценность ← задача пользователя ← домен спроса. Направо: ценность → предложение → поставщик.</text>')
for i, t in enumerate([
    "Дерево показывает основную ценность каждой задачи (первую в списке, она несёт половину веса). Остальные ценности листа — после веса, со знаком «+». Полная сетка связей — на карте связей (docs/45).",
    "Повторяющиеся узлы — не ошибка: одно и то же предложение или поставщик стоит под каждой ценностью, которую обслуживает. Жёлтая точка у поставщика — основной поставщик предложения.",
    "Синий — спрос V4 (доля фраз в дереве, среднее 14 рынков). Золотой — онтология экспертов (строки охвата 154 374, в основном США). Корпуса разные, доли не складываются.",
    "Сплошные скобки слева взяты из данных. Пунктир справа (ценность → предложение → поставщик) задан автором: в источниках стороны предложения нет, это гипотеза. Наведите курсор на узел: подсветится цепочка."]):
    B(f'<text x="50" y="{214+i*23}" font-size="14.5" fill="#2b3b3f">{esc(t)}</text>')
for x, w, t1, t2 in [(X_D, W_D, "ДОМЕН", "11 доменов спроса"), (X_L, W_L, "ЗАДАЧА ПОЛЬЗОВАТЕЛЯ", "70 листьев V4 и 25 листьев экспертов (золотая полоса)"), (X_V, W_V, "ЦЕННОСТЬ", "42 ценности в 16 группах"),
                     (X_O, W_O, "ПРЕДЛОЖЕНИЕ", "22 типа услуг"), (X_P, W_P, "ПОСТАВЩИК", "10 областей")]:
    B(f'<text x="{x}" y="{TOP-62}" font-size="22" font-weight="700" fill="#16313a">{t1}</text><text x="{x}" y="{TOP-42}" font-size="12.5" fill="#5a6a66">{esc(t2)}</text>')
B(f'<text x="{X_D}" y="{TOP-88}" font-size="12" font-weight="700" fill="{BLUE}" letter-spacing="2">СТОРОНА ПОЛЬЗОВАТЕЛЯ</text><text x="{X_P+W_P}" y="{TOP-88}" text-anchor="end" font-size="12" font-weight="700" fill="#27345a" letter-spacing="2">СТОРОНА ПРЕДЛОЖЕНИЯ</text>')
by = BOT + 50
B(f'<text x="50" y="{by}" font-size="22" font-weight="700" fill="#16313a">Куда уходит спрос, по поставщикам</text>')
for i, (p, w4) in enumerate(top4):
    wx = FL["x"]["wp"].get(p, 0); yy = by + 30 + i * 26
    B(f'<rect x="50" y="{yy-12}" width="14" height="14" rx="3" fill="{PCOL[p]}"/><text x="72" y="{yy}" font-size="14" fill="#16313a">{esc(PN[p])}</text>'
      f'<rect x="380" y="{yy-11}" width="{w4*520/0.4:.1f}" height="9" rx="3" fill="{BLUE}"/><text x="{390+w4*520/0.4:.1f}" y="{yy}" font-size="12.5" font-weight="700" fill="{BLUE}">V4 {pc(w4)}</text>'
      f'<rect x="1000" y="{yy-11}" width="{wx*520/0.4:.1f}" height="9" rx="3" fill="#c0a870"/><text x="{1010+wx*520/0.4:.1f}" y="{yy}" font-size="12.5" font-weight="700" fill="{GOLD}">эксперты {pc(wx)}</text>')
by2 = by + 30 + len(top4) * 26 + 22
notes = ["Больше трети спроса (V4 36 %, эксперты 38 %) закрывает слой самой платформы: данные, подбор, кабинет. Его нужно строить, привлечь нельзя. Цифра зависит от допущения, что данные об организациях даёт платформа.",
         "Порядок крупнейших блоков устойчив при другом правиле раздела веса (платформа, затем государство в V4; платформа, репетиторы, эксперты у экспертов); места ниже меняются.",
         "Сторона предложения — вывод автора, измерений предложения нет: цифры справа — спрос, перенесённый по заданным связям."]
for i, t in enumerate(notes):
    for j, ln in enumerate(wrap(t, 14.5, False, W - 140)): B(f'<text x="50" y="{by2+i*50+j*22}" font-size="14.5" fill="#2b3b3f">{"· " if j == 0 else "  "}{esc(ln)}</text>')
B(f'<line x1="50" y1="{H-62}" x2="{W-50}" y2="{H-62}" stroke="#c4cdc9"/><text x="50" y="{H-34}" font-size="13.5" fill="#5a6a66">Источники: data/ontology-v4 и docs/38; docs/44 и PDF «Онтология спроса на тьюторов v1.0» (08.12.2026); словарь ценностей docs/site-lk/ontology.json. Предложение и поставщики — вывод автора, 09.12.2026.</text>')
head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'
svg = head + "\n".join(hd) + "\n" + "\n".join(o[:0]) + "\n".join(o_ for o_ in o if o_.startswith('<rect x="%d"' % (X_D - 10)) or o_.startswith('<g><rect') or o_.startswith('<line'))
# порядок слоёв: фон блоков, связи, узлы
bg = [s for s in o if s.startswith('<rect x="%d" y=' % (X_D - 10))]
rest = [s for s in o if s not in bg]
svg = head + "\n".join(hd) + "\n" + "\n".join(bg) + "\n" + "\n".join(E) + "\n" + "\n".join(rest) + "</svg>"
open(OUTP + ".svg", "w", encoding="utf-8").write(svg)
js = """<script>
const N=[...document.querySelectorAll('.n')],E=[...document.querySelectorAll('.e')];let pin=null;
function sel(n){const t=n.dataset.t,k=n.dataset.k;const S=new Set();const base=(t==='p'||t==='o'||t==='d')?N.filter(m=>m.dataset.k===k&&m.dataset.t===t):[n];
base.forEach(s=>{const V=s.dataset.v,O=s.dataset.o,R=s.dataset.r;S.add(s.dataset.u);
N.filter(m=>m.dataset.v===V).forEach(m=>{const mt=m.dataset.t;let ok=false;
if(mt==='v'||t==='v')ok=true;
else if(t==='l')ok=(mt==='l'?m===n:mt==='d'?m.dataset.r===R:true);
else if(t==='d')ok=(mt==='l'||mt==='d')?m.dataset.r===R:true;
else if(t==='o')ok=(mt==='l'||mt==='d')||m.dataset.o===O;
else if(t==='p')ok=(mt==='l'||mt==='d')||(mt==='o'&&m.dataset.o===O)||(mt==='p'&&m.dataset.o===O&&m.dataset.k===k);
if(ok)S.add(m.dataset.u)})});return S}
function show(S){N.forEach(n=>n.style.opacity=S.has(n.dataset.u)?1:0.12);E.forEach(e=>{const on=S.has(e.dataset.a)&&S.has(e.dataset.b);e.style.opacity=on?1:0.04;e.style.strokeWidth=on?2.2:''})}
function off(){N.forEach(n=>n.style.opacity='');E.forEach(e=>{e.style.opacity='';e.style.strokeWidth=''})}
N.forEach(n=>{n.style.cursor='pointer';n.addEventListener('mouseenter',()=>{if(!pin)show(sel(n))});n.addEventListener('mouseleave',()=>{if(!pin)off()})});
function flt(t,k,b){if(pin===t+k){pin=null;off();document.querySelectorAll('#bar button').forEach(x=>x.style.outline='');return}
const n=N.find(m=>m.dataset.t===t&&m.dataset.k===k);if(!n)return;pin=t+k;show(sel(n));document.querySelectorAll('#bar button').forEach(x=>x.style.outline='');b.style.outline='3px solid #f2d98a'}
</script>"""
PB = "".join(f'<button onclick="flt(\'p\',\'{p}\',this)" style="cursor:pointer;border:0;border-radius:6px;padding:4px 9px;font-weight:700;background:{PCOL[p]};color:#fff">{PSHORT[p]}</button>' for p in ["P1", "P2", "P3", "P4", "P5", "P9", "P7", "P8", "P6", "P10"])
DB = "".join(f'<button onclick="flt(\'d\',\'{d[0]}\',this)" style="cursor:pointer;border:0;border-radius:6px;padding:4px 9px;font-weight:700;background:{DC[d[0]][2]};color:#fff">{d[1]}</button>' for d in DOM)
bar = f'<div id="bar" style="position:sticky;top:0;z-index:5;background:#16313a;color:#fff;font:12.5px Liberation Sans,Arial,sans-serif;padding:8px 14px"><div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px"><b>Что ищут в домене:</b>{DB}</div><div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><b>Что отдаёт поставщик:</b>{PB}<span style="opacity:.7">нажать ещё раз, чтобы снять</span></div></div>'
open(OUTP + ".html", "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Единая карта: дерево от ценности</title><style>body{margin:0;background:#fff}svg{display:block}</style></head><body>' + bar + svg + js + "</body></html>")
print("W", W, "H", H, "блоков", len(blocks), "связей", len(E))
