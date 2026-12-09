# Карта 2: онтология V4 -> ценность -> личный кабинет -> транзакция (связи многие-ко-многим). Выход: SVG, HTML с подсветкой связей.
import json, html, collections, sys, math, os, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bigmap_weights import compute, gmax, NAME, R as RR
ap = argparse.ArgumentParser(description="BigMap: онтология V4 -> ценность -> кабинет -> транзакция")
ap.add_argument("country", help="ALL или код рынка: " + " ".join(RR)); ap.add_argument("out", help="путь без расширения")
ap.add_argument("--png", action="store_true"); ap.add_argument("--pdf", action="store_true"); AR = ap.parse_args()
CTRY = AR.country; OUTP = AR.out; DD = os.path.join(HERE, "..", "data") + os.sep; X = compute(CTRY); G = gmax(); A0 = compute("ALL")
fmt = lambda w: ("%.1f" % (100 * w)).replace(".", ",") + " %"
bw = lambda w, g, mx: max(0.0, min(1.0, math.sqrt(w / g))) * mx
esc = html.escape
d = json.load(open(DD + "ontology.json")); LK = json.load(open(DD + "leaf_value_links.json"))
sch = json.load(open(DD + "ontology_v4_schema.json"))
LEAF = [(l["id"], l["name"]) for l in sch["leaves"]]; BR = {b["id"]: b["name"] for b in sch["branches"]}
DOMC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#fde8a6", "#d9a728", "#8a6410"), "C": ("#fad7e7", "#d46a9f", "#a8346f"), "D": ("#fcdcc4", "#e0894a", "#b2561a"),
        "E": ("#d6efe6", "#52a98a", "#1f7a5c"), "F": ("#e4dcf1", "#8a6fc0", "#5b3f95"), "G": ("#dde3ea", "#7a8aa0", "#46576f"), "H": ("#f6d6d6", "#d06b6b", "#a83a3a")}
BD = {"W01": "A", "W02": "B", "W03": "B", "W04": "C", "W05": "C", "W06": "D", "W07": "D", "W08": "E", "W10": "E", "W09": "F", "W11": "F", "W12": "G", "W13": "H", "W14": "H"}
VDC = ["#2f5aa8", "#a8346f", "#8a6410", "#b2561a", "#1f7a5c", "#5b3f95", "#46576f", "#a83a3a", "#2a7f8f", "#6b7a2a", "#7a3f7f", "#3f6f3f", "#9a5a2a", "#2a5a7f"]
TXC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8", "A  Конверсия без оплаты"), "B": ("#d9defa", "#4a5fc4", "#2a3a9a", "B  Платёж MainExperts"), "C": ("#d6efe6", "#52a98a", "#1f7a5c", "C  Платёж партнёру"),
       "D": ("#fcdcc4", "#e0894a", "#b2561a", "D  Обязательный внешний платёж"), "E": ("#e8d9f2", "#9a63c0", "#6a3a8a", "E  Операция над оплаченным")}
V = {v["id"]: v for v in d["values"]}; F = {f["id"]: f for f in d["functions"]}; SV = d["services"]; TX = {t["id"]: t for t in d["tx"]}
LV = LK["leaf_values"]; linked = collections.Counter(v for vs in LV.values() for v in vs)
def tr(s, n): return s if len(s) <= n else s[: n - 1].rstrip() + "…"
def fname(f): return tr(F[f]["name"], 112)
W = 3060; TOP = 470
X_L, W_L = 60, 440; X_V, W_V = 640, 560; X_C, W_C = 1380, 780; X_T, W_T = 2340, 560
# --- укладка колонок
def stack(groups, top, hh, ih, ig, gg_min, total):
    nat = sum(hh + (len(it) * (ih + ig) - ig if it else 0) for _, it in groups) + gg_min * (len(groups) - 1)
    gg = gg_min + max(0, (total - nat) / max(1, len(groups) - 1)); y = top; pos = {}; gpos = {}
    for gid, it in groups:
        gpos[gid] = y; y += hh
        for k in it: pos[k] = y; y += ih + ig
        y += -ig if it else 0; y += gg
    return pos, gpos, y - gg
gl = [(b, [l for l, _ in LEAF if l.startswith(b + ".")]) for b in BR]
vd = collections.OrderedDict()
for v in d["values"]: vd.setdefault((v["domain"], v["domain_name"]), []).append(v["id"])
gv = [(k, it) for k, it in vd.items()]
gc = [(s["id"], [f for f in F if F[f]["service"] == s["id"]]) for s in SV]
gt = [(c, [t["id"] for t in d["tx"] if t["cls"] == c]) for c in "ABCDE"]
HEAD, FUNC = 28, 17.5
nat = lambda g, hh, ih, ig, gg: sum(hh + (len(it) * (ih + ig) - ig if it else 14) for _, it in g) + gg * (len(g) - 1)
TOTAL = max(nat(gl, 30, 25, 3, 16), nat(gv, 30, 50, 6, 16), nat(gc, 30, FUNC, 2, 12), nat(gt, 30, 56, 6, 16)) + 20
pl, gpl, el = stack(gl, TOP, 30, 25, 3, 16, TOTAL); pv, gpv, ev = stack(gv, TOP, 30, 50, 6, 16, TOTAL)
pc, gpc, ec = stack([(s, it or []) for s, it in gc], TOP, 30, FUNC, 2, 12, TOTAL); pt, gpt, et = stack(gt, TOP, 30, 56, 6, 16, TOTAL)
BOT = TOP + TOTAL; H = int(BOT + 330)
o = []; A = o.append
# --- узлы
nodes = {}  # id -> (x_left, x_right, y_mid)
def node(i, xl, xr, ym): nodes[i] = (xl, xr, ym)
for b, it in gl:
    dk = DOMC[BD[b]]; y = gpl[b]
    A(f'<g class="n" data-id="{b}"><rect x="{X_L}" y="{y}" width="{W_L}" height="28" rx="7" fill="{dk[2]}"/><text x="{X_L+12}" y="{y+19}" font-size="13.5" font-weight="700" fill="#fff">{b}  {esc(tr(BR[b], 46))}</text></g>')
    for l in it:
        nm = dict(LEAF)[l]; yy = pl[l]; n = len(LV[l])
        A(f'<g class="n" data-id="{l}"><rect x="{X_L}" y="{yy}" width="{W_L}" height="25" rx="6" fill="{dk[0]}" stroke="{dk[1]}" stroke-width="1.6"/><text x="{X_L+8}" y="{yy+17}" font-size="11" font-family="Liberation Mono, monospace" font-weight="700" fill="{dk[2]}">{l}</text><text x="{X_L+62}" y="{yy+16}" font-size="12.3" font-weight="600" fill="#1c2b2f">{esc(tr(nm, 40))}</text><text x="{X_L+W_L-8}" y="{yy+16}" text-anchor="end" font-size="11.5" font-weight="700" fill="{dk[2]}">{fmt(X["wl"][l])}</text><rect x="{X_L+62}" y="{yy+20}" width="{bw(X["wl"][l], G["wl"], 340):.1f}" height="3" rx="1.5" fill="{dk[2]}"/></g>')
        node(l, X_L + W_L, X_L + W_L, yy + 12.5)
for i, ((vid_, vname), it) in enumerate(gv):
    c = VDC[i % len(VDC)]; y = gpv[(vid_, vname)]
    A(f'<g class="n" data-id="{vid_}"><rect x="{X_V}" y="{y}" width="{W_V}" height="28" rx="7" fill="{c}"/><text x="{X_V+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{vid_}  {esc(vname)}</text></g>')
    for v in it:
        yy = pv[v]; n = linked[v]; dash = '' if n else ' stroke-dasharray="6 4"'; bg = "#ffffff" if n else "#f6f3fa"
        A(f'<g class="n" data-id="{v}" opacity="{1 if X["wv"].get(v, 0) > 0 else 0.5}"><rect x="{X_V}" y="{yy}" width="{W_V}" height="50" rx="8" fill="{bg}" stroke="{c}" stroke-width="2"{dash}/><text x="{X_V+12}" y="{yy+20}" font-size="13.8" font-weight="700" fill="#16313a"><tspan font-family="Liberation Mono, monospace" fill="{c}">{v}</tspan>  {esc(tr(V[v]["name"], 46))}</text><text x="{X_V+12}" y="{yy+38}" font-size="11.3" fill="#4a5a56">{esc(tr(V[v]["result"], 78))}</text>'
          + (f'<text x="{X_V+W_V-10}" y="{yy+19}" text-anchor="end" font-size="13" font-weight="700" fill="{c}">{fmt(X["wv"].get(v, 0))}</text><rect x="{X_V+12}" y="{yy+43}" width="{bw(X["wv"].get(v, 0), G["wv"], W_V-24):.1f}" height="4" rx="2" fill="{c}"/>' if n else f'<text x="{X_V+W_V-10}" y="{yy+18}" text-anchor="end" font-size="10.5" fill="#7a6a90">нет листа</text>') + '</g>')
        node(v, X_V, X_V + W_V, yy + 25)
for s, it in gc:
    sv = next(x for x in SV if x["id"] == s); y = gpc[s]
    A(f'<g class="n" data-id="{s}"><rect x="{X_C}" y="{y}" width="{W_C}" height="28" rx="7" fill="#27345a"/><text x="{X_C+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{s}  {esc(tr(sv["name"], 56))}</text><text x="{X_C+W_C-12}" y="{y+19}" text-anchor="end" font-size="13" font-weight="700" fill="#e7ebff">{fmt(X["ws"].get(s, 0))}</text></g>')
    node(s, X_C, X_C + W_C, y + 14)
    if not it: A(f'<text x="{X_C+12}" y="{y+44}" font-size="11.2" fill="#7a8696" font-style="italic">в образце группа без показанной функции</text>')
    for f in it:
        yy = pc[f]; prop = not F[f]["status"].startswith("Работает"); st = ' stroke="#e0894a" stroke-dasharray="5 3"' if prop else ' stroke="#9aa6c4"'
        A(f'<g class="n" data-id="{f}"><rect x="{X_C}" y="{yy}" width="{W_C}" height="{FUNC}" rx="4" fill="{"#fff6ee" if prop else "#f4f6fb"}"{st} stroke-width="1.2"/><text x="{X_C+8}" y="{yy+12.4}" font-size="10.8" font-family="Liberation Mono, monospace" font-weight="700" fill="#27345a">{f}</text><text x="{X_C+54}" y="{yy+12.4}" font-size="11.2" fill="#2b3b3f">{esc(tr(F[f]["name"], 80))}</text><rect x="{X_C+W_C-215}" y="{yy+6}" width="{bw(X["wf"].get(f, 0), G["wf"], 150):.1f}" height="4.5" rx="2" fill="#27345a"/><text x="{X_C+W_C-8}" y="{yy+12.4}" text-anchor="end" font-size="10.8" font-weight="700" fill="#27345a">{fmt(X["wf"].get(f, 0)) if X["wf"].get(f, 0) >= 0.0005 else "—"}</text></g>')
        node(f, X_C, X_C + W_C, yy + FUNC / 2)
for c, it in gt:
    k = TXC[c]; y = gpt[c]
    A(f'<g class="n" data-id="{c}"><rect x="{X_T}" y="{y}" width="{W_T}" height="28" rx="7" fill="{k[2]}"/><text x="{X_T+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{esc(k[3])}</text></g>')
    for t in it:
        yy = pt[t]; tx = TX[t]; pay = "Получатель: " + (tx["payee"] if tx["payee"] != "—" else "нет оплаты") + " · " + tx["rev"]
        A(f'<g class="n" data-id="{t}"><rect x="{X_T}" y="{yy}" width="{W_T}" height="56" rx="9" fill="{k[0]}" stroke="{k[1]}" stroke-width="2"/><text x="{X_T+12}" y="{yy+22}" font-size="14" font-weight="700" fill="{k[2]}"><tspan font-family="Liberation Mono, monospace">{t}</tspan>  {esc(tr(tx["name"], 38))}</text><text x="{X_T+W_T-10}" y="{yy+22}" text-anchor="end" font-size="13" font-weight="700" fill="{k[2]}">{fmt(X["wt"].get(t, 0))}</text><text x="{X_T+12}" y="{yy+39}" font-size="11.3" fill="#3a4a46">{esc(tr(pay, 84))}</text><rect x="{X_T+12}" y="{yy+46}" width="{bw(X["wt"].get(t, 0), G["wt"], W_T-24):.1f}" height="4" rx="2" fill="{k[2]}"/></g>')
        node(t, X_T, X_T + W_T, yy + 28)
# --- связи
E = []
def edge(s, t, col, w, op, kind):
    x1 = nodes[s][1]; y1 = nodes[s][2]; x2 = nodes[t][0]; y2 = nodes[t][2]; m = (x1 + x2) / 2
    E.append(f'<path class="e" data-s="{s}" data-t="{t}" d="M{x1:.1f},{y1:.1f} C{m:.1f},{y1:.1f} {m:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{w:.2f}" opacity="{op}"/>')
for (l, v), fl in X["lv"].items():
    if fl > 0: edge(l, v, DOMC[BD[l[:3]]][1], 0.4 + 6.5 * math.sqrt(fl / G["lv"]), 0.5, "lv")
vcol = {vid_[0]: VDC[i % len(VDC)] for i, (vid_, _) in enumerate(gv)}
for (v, f), fl in X["vf"].items():
    if fl > 0: edge(v, f, vcol[V[v]["domain"]], 0.3 + 5 * math.sqrt(fl / G["vf"]), 0.45, "vf")
for (s_, t), fl in X["st"].items():
    if fl > 0: edge(s_, t, TXC[TX[t]["cls"]][1], 0.4 + 7 * math.sqrt(fl / G["st"]), 0.5, "st")
nl = len(E)
# --- заголовок и подписи колонок
hd = []; B = hd.append
B('<text x="60" y="84" font-size="21" letter-spacing="3.4" fill="#4b5a55" font-weight="700">MAINEXPERTS / ОНТОЛОГИЯ V4 → ЦЕННОСТЬ → ЛИЧНЫЙ КАБИНЕТ → ТРАНЗАКЦИЯ</text>')
ttl = NAME[CTRY]
B(f'<text x="60" y="160" font-size="64" font-weight="700" fill="#16313a">{esc(ttl)}: какие ценности и пути весят больше всего</text>')
top = sorted(X["wv"].items(), key=lambda a: -a[1])
dv = sorted([(v, X["wv"].get(v, 0) / A0["wv"][v]) for v in A0["wv"] if A0["wv"][v] > 0.005 and X["wv"].get(v, 0) > 0.003], key=lambda a: -a[1])
stats = [(f"{X['obs']:,}".replace(",", " "), "наблюдений в 70 листьях" if CTRY != "ALL" else "наблюдений на 14 рынках"), (fmt(1 - X["out"]), "доля спроса, вошедшая в 70 листьев"), (f"{top[0][0]}  {fmt(top[0][1])}", V[top[0][0]]["name"][:42]), (fmt(sum(w for _, w in top[:3])), "на три главные ценности"), (fmt(X["wt"].get("A3", 0)), "транзакция A3 (сохранение) через сервисы")]
for k, (n, lab) in enumerate(stats):
    B(f'<text x="{60+k*560}" y="238" font-size="44" font-weight="700" fill="#2f5aa8">{esc(n)}</text><text x="{60+k*560}" y="266" font-size="17" fill="#4b5a55">{esc(lab)}</text>')
B('<text x="60" y="318" font-size="16.5" fill="#4b5a55">Те же четыре колонки, что на карте связей. Толщина линий и длина полосок — доля спроса рынка, дошедшая до узла; шкала общая для всех карт рынков, поэтому карты сравнимы между собой. Проценты в каждой колонке дают в сумме 100 % (транзакции — через сервисы).</text>')
low = " Внимание: наблюдений мало (менее 50 000), профиль рынка шумный." if (CTRY != "ALL" and X["obs"] < 50000) else ""
B(f'<text x="60" y="344" font-size="16.5" fill="#4b5a55">Вес ценности — доля фраз рынка в листьях, делённая между ценностями листа (первая ценность — половина, остальные поровну; разметка автора). Вес функции и транзакции — вывод по счёту атомов карты сайта и ЛК, не наблюдение. Метрики объёма источников несопоставимы, веса считаются по числу фраз, не по трафику.{esc(low)}</text>')
for x, w, t1, t2 in [(X_L, W_L, "01   ОНТОЛОГИЯ V4", "Что человек ищет: 14 ветвей, 70 листьев"), (X_V, W_V, "02   ЦЕННОСТЬ", "Что получает человек: 14 групп, 36 ценностей"), (X_C, W_C, "03   ЛИЧНЫЙ КАБИНЕТ", "Где это происходит: 18 сервисов, 90 функций"), (X_T, W_T, "04   ТРАНЗАКЦИЯ", "Чем завершается действие: классы A–E")]:
    B(f'<text x="{x}" y="{TOP-52}" font-size="30" font-weight="700" fill="#16313a">{t1}</text><text x="{x}" y="{TOP-28}" font-size="16" fill="#5a6a66">{t2}</text>')
# --- нижняя полоса: как читать, пробелы
by = BOT + 60
B(f'<text x="60" y="{by}" font-size="22" font-weight="700" fill="#16313a">Что видно по карте</text>')
unl = []
lines = ["Пять главных ценностей рынка: " + ", ".join(f"{v} {V[v]['name']} ({fmt(w)})" for v, w in top[:5]) + "."]
if CTRY != "ALL":
    up = [(v, r) for v, r in dv if r >= 1.4][:4]; dn = [(v, r) for v, r in reversed(dv) if r <= 0.6][:4]
    lines.append("Заметно выше среднего по 14 рынкам: " + (", ".join(f"{v} {V[v]['name']} (в {r:.1f} раза)".replace(".", ",") for v, r in up) or "нет ценностей, превышающих среднее более чем в 1,4 раза") + ".")
    lines.append("Заметно ниже среднего: " + (", ".join(f"{v} {V[v]['name']} (в {1/r:.1f} раза реже)".replace(".", ",") for v, r in dn) or "нет ценностей, реже среднего более чем в 1,7 раза") + ".")
    lines.append(f"Среднее по рынкам — простое среднее долей 14 рынков, а не по объёму: иначе Россия (64 % наблюдений) задавала бы среднее одна.")
else:
    lines.append("Среднее — простое среднее долей 14 рынков, а не по объёму: Россия даёт 64 % наблюдений и задавала бы картину одна.")
    lines.append("Разброс между рынками смотрите на карте-матрице: общий вес скрывает, что рынки различаются (косинус профилей листьев: медиана 0,60, минимум 0,08).")
lines.append("Ценности V25–V30, V32, V33, V36 не имеют листьев, веса у них нет: клубные и экспертные слои задаются продуктом, а не спросом из поиска.")
for i, t in enumerate(lines): B(f'<text x="60" y="{by+34+i*27}" font-size="15.5" fill="#2b3b3f">· {esc(t)}</text>')
B(f'<line x1="60" y1="{H-62}" x2="{W-60}" y2="{H-62}" stroke="#c4cdc9"/><text x="60" y="{H-30}" font-size="16" fill="#5a6a66">Источники: схема онтологии V4 (data/ontology-v4), карта сайта и личного кабинета от 02.12.2026 (docs/34, docs/site-lk/ontology.json). Версия 3.0 · 05.12.2026</text>')
svg_head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#f4f6f8"/>'
body = svg_head + "\n".join(hd) + "\n" + "\n".join(E) + "\n" + "\n".join(o) + "</svg>"
open(OUTP + ".svg", "w", encoding="utf-8").write(body)
js = """<script>
const S=document.querySelector('svg');const ES=[...S.querySelectorAll('.e')];const NS=[...S.querySelectorAll('.n')];
const fw={},bw={};ES.forEach(e=>{const s=e.dataset.s,t=e.dataset.t;(fw[s]=fw[s]||[]).push(e);(bw[t]=bw[t]||[]).push(e)});
function reach(id,m,k){const seen=new Set([id]),es=new Set(),q=[id];while(q.length){const x=q.pop();(m[x]||[]).forEach(e=>{es.add(e);const y=e.dataset[k];if(!seen.has(y)){seen.add(y);q.push(y)}})}return [seen,es]}
function on(id){const [a,ea]=reach(id,fw,'t'),[b,eb]=reach(id,bw,'s');const ns=new Set([...a,...b]);const es=new Set([...ea,...eb]);
ES.forEach(e=>{e.style.opacity=es.has(e)?0.95:0.04;if(es.has(e))e.style.strokeWidth=Math.max(2,parseFloat(e.getAttribute('stroke-width')))});NS.forEach(n=>n.style.opacity=ns.has(n.dataset.id)?1:0.15)}
function off(){ES.forEach(e=>{e.style.opacity='';e.style.strokeWidth=''});NS.forEach(n=>n.style.opacity='')}
NS.forEach(n=>{n.style.cursor='pointer';n.addEventListener('mouseenter',()=>on(n.dataset.id));n.addEventListener('mouseleave',off)});
</script>"""
open(OUTP + ".html", "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Карта: онтология V4, ценность, кабинет, транзакция</title><style>body{margin:0;background:#f4f6f8}svg{display:block;max-width:100%;height:auto}.n,.e{transition:opacity .12s}</style></head><body>' + body + js + "</body></html>")
if AR.png or AR.pdf:
    import subprocess, shutil
    node = shutil.which("node")
    if not node: print("node не найден: PNG/PDF не собраны (SVG и HTML готовы)", file=sys.stderr)
    else:
        env = dict(os.environ); env.setdefault("NODE_PATH", subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
        r = subprocess.run([node, os.path.join(HERE, "render.js"), OUTP], env=env, capture_output=True, text=True)
        if r.returncode: print("ошибка рендера (нужен playwright: npm i -g playwright):", r.stderr[-300:], file=sys.stderr)
        else:
            for ext, on in (("png", AR.png), ("pdf", AR.pdf)):
                if not on: os.remove(OUTP + "." + ext)
print(CTRY, "H", H, "связей", len(E))
