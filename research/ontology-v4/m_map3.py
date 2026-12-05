# Карта 2: онтология V4 -> ценность -> личный кабинет -> транзакция (связи многие-ко-многим). Выход: SVG, HTML с подсветкой связей.
import json, html, collections, sys
esc = html.escape
d = json.load(open("/home/user/max/docs/site-lk/ontology.json")); LK = json.load(open("/home/user/max/data/ontology-v4/leaf_value_links.json"))
sch = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json"))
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
        A(f'<g class="n" data-id="{l}"><rect x="{X_L}" y="{yy}" width="{W_L}" height="25" rx="6" fill="{dk[0]}" stroke="{dk[1]}" stroke-width="1.6"/><text x="{X_L+8}" y="{yy+17}" font-size="11" font-family="Liberation Mono, monospace" font-weight="700" fill="{dk[2]}">{l}</text><text x="{X_L+62}" y="{yy+17}" font-size="12.3" font-weight="600" fill="#1c2b2f">{esc(tr(nm, 52))}</text></g>')
        node(l, X_L + W_L, X_L + W_L, yy + 12.5)
for i, ((vid_, vname), it) in enumerate(gv):
    c = VDC[i % len(VDC)]; y = gpv[(vid_, vname)]
    A(f'<g class="n" data-id="{vid_}"><rect x="{X_V}" y="{y}" width="{W_V}" height="28" rx="7" fill="{c}"/><text x="{X_V+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{vid_}  {esc(vname)}</text></g>')
    for v in it:
        yy = pv[v]; n = linked[v]; dash = '' if n else ' stroke-dasharray="6 4"'; bg = "#ffffff" if n else "#f6f3fa"
        A(f'<g class="n" data-id="{v}"><rect x="{X_V}" y="{yy}" width="{W_V}" height="50" rx="8" fill="{bg}" stroke="{c}" stroke-width="2"{dash}/><text x="{X_V+12}" y="{yy+20}" font-size="13.8" font-weight="700" fill="#16313a"><tspan font-family="Liberation Mono, monospace" fill="{c}">{v}</tspan>  {esc(tr(V[v]["name"], 52))}</text><text x="{X_V+12}" y="{yy+38}" font-size="11.3" fill="#4a5a56">{esc(tr(V[v]["result"], 92))}</text>'
          + (f'<rect x="{X_V+W_V-54}" y="{yy+6}" width="44" height="17" rx="8.5" fill="{c}"/><text x="{X_V+W_V-32}" y="{yy+18.5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{n} лист.</text>' if n else f'<text x="{X_V+W_V-10}" y="{yy+18}" text-anchor="end" font-size="10.5" fill="#7a6a90">нет листа</text>') + '</g>')
        node(v, X_V, X_V + W_V, yy + 25)
for s, it in gc:
    sv = next(x for x in SV if x["id"] == s); y = gpc[s]
    A(f'<g class="n" data-id="{s}"><rect x="{X_C}" y="{y}" width="{W_C}" height="28" rx="7" fill="#27345a"/><text x="{X_C+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{s}  {esc(tr(sv["name"], 40))}</text><text x="{X_C+W_C-12}" y="{y+19}" text-anchor="end" font-size="11" fill="#c5cdea">{esc(tr(sv["desc"], 78))}</text></g>')
    node(s, X_C, X_C + W_C, y + 14)
    if not it: A(f'<text x="{X_C+12}" y="{y+44}" font-size="11.2" fill="#7a8696" font-style="italic">в образце группа без показанной функции</text>')
    for f in it:
        yy = pc[f]; prop = not F[f]["status"].startswith("Работает"); st = ' stroke="#e0894a" stroke-dasharray="5 3"' if prop else ' stroke="#9aa6c4"'
        A(f'<g class="n" data-id="{f}"><rect x="{X_C}" y="{yy}" width="{W_C}" height="{FUNC}" rx="4" fill="{"#fff6ee" if prop else "#f4f6fb"}"{st} stroke-width="1.2"/><text x="{X_C+8}" y="{yy+12.4}" font-size="10.8" font-family="Liberation Mono, monospace" font-weight="700" fill="#27345a">{f}</text><text x="{X_C+54}" y="{yy+12.4}" font-size="11.2" fill="#2b3b3f">{esc(fname(f))}</text></g>')
        node(f, X_C, X_C + W_C, yy + FUNC / 2)
for c, it in gt:
    k = TXC[c]; y = gpt[c]
    A(f'<g class="n" data-id="{c}"><rect x="{X_T}" y="{y}" width="{W_T}" height="28" rx="7" fill="{k[2]}"/><text x="{X_T+12}" y="{y+19}" font-size="14" font-weight="700" fill="#fff">{esc(k[3])}</text></g>')
    for t in it:
        yy = pt[t]; tx = TX[t]; pay = "Получатель: " + (tx["payee"] if tx["payee"] != "—" else "нет оплаты") + " · " + tx["rev"]
        A(f'<g class="n" data-id="{t}"><rect x="{X_T}" y="{yy}" width="{W_T}" height="56" rx="9" fill="{k[0]}" stroke="{k[1]}" stroke-width="2"/><text x="{X_T+12}" y="{yy+22}" font-size="14" font-weight="700" fill="{k[2]}"><tspan font-family="Liberation Mono, monospace">{t}</tspan>  {esc(tr(tx["name"], 44))}</text><text x="{X_T+12}" y="{yy+41}" font-size="11.3" fill="#3a4a46">{esc(tr(pay, 84))}</text></g>')
        node(t, X_T, X_T + W_T, yy + 28)
# --- связи
E = []
def edge(s, t, col, w, op, kind):
    x1 = nodes[s][1]; y1 = nodes[s][2]; x2 = nodes[t][0]; y2 = nodes[t][2]; m = (x1 + x2) / 2
    E.append(f'<path class="e" data-s="{s}" data-t="{t}" d="M{x1:.1f},{y1:.1f} C{m:.1f},{y1:.1f} {m:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{w:.2f}" opacity="{op}"/>')
for l, vs in LV.items():
    dk = DOMC[BD[l[:3]]]
    for i, v in enumerate(vs): edge(l, v, dk[1], 1.9 if i == 0 else 1.1, 0.55 if i == 0 else 0.4, "lv")
vcol = {vid_[0]: VDC[i % len(VDC)] for i, (vid_, _) in enumerate(gv)}
for v, f, n in LK["value_function"]: edge(v, f, vcol[V[v]["domain"]], min(3.6, 0.7 + 0.35 * n), 0.4, "vf")
for s, t, w in LK["service_tx"]: edge(s, t, TXC[TX[t]["cls"]][1], min(5, 0.8 + 0.12 * w), 0.45, "st")
nl = sum(len(v) for v in LV.values()); nvu = sum(1 for v in V if linked[v]); nvf = len(LK["value_function"]); nst = len(LK["service_tx"])
# --- заголовок и подписи колонок
hd = []; B = hd.append
B('<text x="60" y="84" font-size="21" letter-spacing="3.4" fill="#4b5a55" font-weight="700">MAINEXPERTS / ОНТОЛОГИЯ V4 → ЦЕННОСТЬ → ЛИЧНЫЙ КАБИНЕТ → ТРАНЗАКЦИЯ</text>')
B('<text x="60" y="160" font-size="64" font-weight="700" fill="#16313a">Карта связей: что ищет человек, что получает, где это в кабинете, чем заканчивается</text>')
for k, (n, lab) in enumerate([(70, "листьев онтологии V4"), (f"{nvu} из 36", "ценностей связаны с листьями"), (90, "функций кабинета в образце"), (20, "типов транзакций A–E"), (nl + nvf + nst, "связей на схеме")]):
    B(f'<text x="{60+k*430}" y="238" font-size="46" font-weight="700" fill="#2f5aa8">{n}</text><text x="{60+k*430}" y="266" font-size="17" fill="#4b5a55">{lab}</text>')
B('<text x="60" y="318" font-size="16.5" fill="#4b5a55">Слева направо читается как путь, но связи не линейны: лист ведёт к одной–трём ценностям, ценность — к нескольким функциям одного или разных сервисов, сервис — к нескольким транзакциям. Толщина линии — число атомов образца.</text>')
B('<text x="60" y="344" font-size="16.5" fill="#4b5a55">Лист → ценность — разметка автора (вывод, не измерена). Ценность → функция и сервис → транзакция — счёт по карте сайта и ЛК от 02.12.2026 (транзакции сервиса распределены через его ценности: вывод). Пунктир у ценности — листа в поисковой онтологии нет; пунктир у функции — предложение, в прототипе не работает.</text>')
for x, w, t1, t2 in [(X_L, W_L, "01   ОНТОЛОГИЯ V4", "Что человек ищет: 14 ветвей, 70 листьев"), (X_V, W_V, "02   ЦЕННОСТЬ", "Что получает человек: 14 групп, 36 ценностей"), (X_C, W_C, "03   ЛИЧНЫЙ КАБИНЕТ", "Где это происходит: 18 сервисов, 90 функций"), (X_T, W_T, "04   ТРАНЗАКЦИЯ", "Чем завершается действие: классы A–E")]:
    B(f'<text x="{x}" y="{TOP-52}" font-size="30" font-weight="700" fill="#16313a">{t1}</text><text x="{x}" y="{TOP-28}" font-size="16" fill="#5a6a66">{t2}</text>')
# --- нижняя полоса: как читать, пробелы
by = BOT + 60
B(f'<text x="60" y="{by}" font-size="22" font-weight="700" fill="#16313a">Что видно по карте</text>')
unl = [v for v in V if not linked[v]]
lines = [f"Ценности без листа онтологии ({len(unl)}): " + ", ".join(unl) + " — клубные, семейные и экспертные слои; они не вытекают из поисковых запросов, их создаёт продукт.",
         f"Листья ведут в среднем к {nl/70:.1f} ценности; больше всего листьев у ценностей: " + ", ".join(f"{v} ({n})" for v, n in linked.most_common(4)) + ".",
         "Сервисы SV04 (Экзамены), SV11 (Виза и жизнь), SV14 (Стажировки) в образце — группы без показанной функции: у них в образце нет экрана, хотя тема экзаменов, визы и стажировок есть в листьях онтологии (W07, W10, W01.05).",
         "Транзакции класса D и C (платёж организации, партнёру) в образце получатель — не MainExperts; кабинет фиксирует переход и результат (по образцу от 02.12.2026).",
         "Привязка лист → ценность не проверена независимо; кабинет и транзакции выведены из ценности. Цены, лимиты и баллы в образце не заданы."]
for i, t in enumerate(lines): B(f'<text x="60" y="{by+34+i*27}" font-size="15.5" fill="#2b3b3f">· {esc(t)}</text>')
B(f'<line x1="60" y1="{H-62}" x2="{W-60}" y2="{H-62}" stroke="#c4cdc9"/><text x="60" y="{H-30}" font-size="16" fill="#5a6a66">Источники: схема онтологии V4 (data/ontology-v4), карта сайта и личного кабинета от 02.12.2026 (docs/34, docs/site-lk/ontology.json). Версия 2.0 · 04.12.2026</text>')
svg_head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#f4f6f8"/>'
body = svg_head + "\n".join(hd) + "\n" + "\n".join(E) + "\n" + "\n".join(o) + "</svg>"
open("map_v6.svg", "w", encoding="utf-8").write(body)
js = """<script>
const S=document.querySelector('svg');const ES=[...S.querySelectorAll('.e')];const NS=[...S.querySelectorAll('.n')];
const fw={},bw={};ES.forEach(e=>{const s=e.dataset.s,t=e.dataset.t;(fw[s]=fw[s]||[]).push(e);(bw[t]=bw[t]||[]).push(e)});
function reach(id,m,k){const seen=new Set([id]),es=new Set(),q=[id];while(q.length){const x=q.pop();(m[x]||[]).forEach(e=>{es.add(e);const y=e.dataset[k];if(!seen.has(y)){seen.add(y);q.push(y)}})}return [seen,es]}
function on(id){const [a,ea]=reach(id,fw,'t'),[b,eb]=reach(id,bw,'s');const ns=new Set([...a,...b]);const es=new Set([...ea,...eb]);
ES.forEach(e=>{e.style.opacity=es.has(e)?0.95:0.04;if(es.has(e))e.style.strokeWidth=Math.max(2,parseFloat(e.getAttribute('stroke-width')))});NS.forEach(n=>n.style.opacity=ns.has(n.dataset.id)?1:0.15)}
function off(){ES.forEach(e=>{e.style.opacity='';e.style.strokeWidth=''});NS.forEach(n=>n.style.opacity='')}
NS.forEach(n=>{n.style.cursor='pointer';n.addEventListener('mouseenter',()=>on(n.dataset.id));n.addEventListener('mouseleave',off)});
</script>"""
open("map_v6.html", "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Карта: онтология V4, ценность, кабинет, транзакция</title><style>body{margin:0;background:#f4f6f8}svg{display:block;max-width:100%;height:auto}.n,.e{transition:opacity .12s}</style></head><body>' + body + js + "</body></html>")
print("H", H, "связей", len(E), "листьев->ценность", nl, "v->f", nvf, "s->t", nst, "natural total", round(TOTAL))
