#!/usr/bin/env python3
"""Карта сайта «Главная → разделы → ветви → страницы» с этапом приложения и слоями: веб, приложение, мобайл, десктоп.

Форма — как у карт сайта по странам на Диске (Главная, группы навигации, ключевые страницы, стрелки), но на общей онтологии
(10 разделов, 29 ветвей, 499 страниц) и с продолжением в приложение: вход, сервисы с их статичной нижней панелью, устройства.

Вход: docs/site-tree/unified-ext.json, docs/site-lk/{leaf-mapping-clean,menu,ontology,additions}.json.
Выход: vault/40-reports/2026-12-03-karta-sajta-sloi.html (слои переключаются) и .pdf (A0: все слои и по странице на слой).
Запуск: python3 scripts/build_site_layers_map.py

Что известно: разделы, ветви, страницы, привязка страниц к сервисам, состав панелей сервисов (docs/site-lk).
Что допущено (не из источников): отнесение к десктопу. Страницы типов CMP, CALC, REG, PLAN, CAT и сервисы с тяжёлой работой
(сравнение, заявка с документами, деньги, документы, календарь эксперта) помечены как «десктоп предпочтителен»; остальное — мобайл основной.
Подтвердить по аналитике устройств после запуска.
"""
import html, json, math, os, subprocess, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
U, LEAF, MENU, ONT, ADD = L("docs/site-tree/unified-ext.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-lk/menu.json"), L("docs/site-lk/ontology.json"), L("docs/site-lk/additions.json")
OUT_HTML = os.path.join(ROOT, "vault/40-reports/2026-12-03-karta-sajta-sloi.html")
OUT_PDF = OUT_HTML[:-5] + ".pdf"
esc = lambda s: html.escape(str(s if s is not None else ""))
def cut(s, n): s = str(s); return s if len(s) <= n else s[: n - 1].rstrip() + "…"

# ------------------------------------------------------------------ данные
SEC = U["sections"]; BR = {b["code"]: b for b in U["branches"]}; LV = {l["code"]: l for l in U["leaves"]}
SVC = {s["id"]: s for s in MENU["services"]}; NAV = ADD["nav"]["services"]
HEAVY_TYPES = {"CMP", "CALC", "REG", "PLAN", "CAT"}                      # допущение: десктоп предпочтителен
DESK_SV = {"SV02": "таблица сравнения вузов", "SV03": "заявка с документами", "SV08": "сравнение пакетов", "SV09": "загрузка и сверка документов",
           "SV10": "калькулятор бюджета и финансирование", "SV06": "календарь и подбор эксперта"}   # допущение
branch_rows = {}                                                         # код ветви → статистика
for code, b in BR.items():
    ls = [l for l in U["leaves"] if l["branch"] == code]
    sv = Counter(s for l in ls for s in (LEAF.get(l["code"]) or {}).get("services", []))
    gap = Counter((LEAF.get(l["code"]) or {}).get("gap", "none") for l in ls)
    paid = sum(1 for l in ls if any(t[0] in "BC" for t in (LEAF.get(l["code"]) or {}).get("tx", [])))
    heavy = sum(1 for l in ls if l["type"] in HEAVY_TYPES)
    pref = [l for l in ls if l["type"] in ("CAT", "CARD", "FLOW", "CMP")] or ls
    branch_rows[code] = dict(n=len(ls), sv=sv, gap=gap, paid=paid, heavy=heavy, sample=[l["name"] for l in pref[:2]], new=b.get("new"))

# ------------------------------------------------------------------ раскладка
W = 4494
X0, W0 = 60, 330                 # Главная
X1, W1 = 460, 430                # разделы
X2, W2 = 960, 930                # ветви
X3, W3 = 1930, 380               # веб-слой (чипы)
XG, WG = 2370, 150               # вход
X4, W4 = 2580, 760               # сервисы
X5, W5 = 3380, 560               # устройства
X6, W6 = 3990, 450               # корень приложения и роли
TOP = 520
BRH, BRG, SECG = 78, 8, 26
svg = []
def rect(x, y, w, h, fill, stroke=None, r=10, layers="", extra="", sw=2):
    svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "") + (f' data-l="{layers}"' if layers else "") + f" {extra}/>")
def text(x, y, s, size=22, fill="#101010", weight=400, anchor="start", layers="", extra=""):
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}"' + (f' data-l="{layers}"' if layers else "") + f" {extra}>{esc(s)}</text>")
def chip(x, y, label, color, w=None, h=28, size=17, layers="", fg="#fff"):
    w = w or (len(label) * size * 0.58 + 22)
    rect(x, y, w, h, color, None, 7, layers); text(x + w / 2, y + h * 0.72, label, size, fg, 700, "middle", layers); return w
edges = []
def curve(x1, y1, x2, y2, color, w=2, op=0.45, layers="", dash=""):
    dx = (x2 - x1) * 0.5
    edges.append(f'<path d="M{x1:.1f},{y1:.1f} C{x1+dx:.1f},{y1:.1f} {x2-dx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" stroke-width="{w}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + (f' data-l="{layers}"' if layers else "") + "/>")

NAVY, GOLD, GOLD2, BAND, LINE, MUT = "#101010", "#c0a870", "#9a7b2e", "#f8f8f8", "#e4dccb", "#6b6558"
LAYC = {"web": "#3a5a8c", "app": "#9a7b2e", "mob": "#2f7d5b", "desk": "#6b4a8c"}
LAYN = {"web": "Веб", "app": "Приложение", "mob": "Мобайл", "desk": "Десктоп"}
SECC = ["#3a5a8c", "#2f7d5b", "#9a7b2e", "#7a4a22", "#6b4a8c", "#a8442e", "#2b7a8a", "#5a6b2e", "#8a3a6b", "#4a5568"]

# вертикальная раскладка ветвей по разделам
y = TOP; bpos = {}; spos = {}
for i, s in enumerate(SEC):
    y0 = y
    for code in s["branches"]:
        bpos[code] = y; y += BRH + BRG
    spos[s["slug"]] = (y0, y - BRG)
    y += SECG
MAIN_END = y
# сервисы: по среднему положению ветвей, затем разведение
sv_ids = [s["id"] for s in MENU["services"]]
sv_link = {}
for sid in sv_ids:
    brs = [b for t in SVC[sid]["tabs"] for b in t["branches"] if b in bpos]
    sv_link[sid] = brs
def sv_h(sid): return 62 + 34 * math.ceil((len(NAV[sid]["items"]) + 1) / 4) + 24
linked = sorted([s for s in sv_ids if sv_link[s]], key=lambda s: sum(bpos[b] + BRH / 2 for b in sv_link[s]) / len(sv_link[s]))
spos_s = {}; cur = TOP
for sid in linked:
    want = sum(bpos[b] + BRH / 2 for b in sv_link[sid]) / len(sv_link[sid]) - sv_h(sid) / 2
    yy = max(cur, want); spos_s[sid] = yy; cur = yy + sv_h(sid) + 14
only_app = [s for s in sv_ids if not sv_link[s]]
cur += 60; ONLY_Y = cur - 40
for sid in only_app:
    spos_s[sid] = cur; cur += sv_h(sid) + 14
EXP_Y = cur + 20; cur = EXP_Y + 150
END = max(MAIN_END, cur) + 80

# ------------------------------------------------------------------ шапка и этапы
svg_head = []
def H(s): svg_head.append(s)
# --- рёбра
# Главная → разделы
hy = (TOP + MAIN_END) / 2 - 90
for i, s in enumerate(SEC):
    y0, y1 = spos[s["slug"]]; curve(X0 + W0, hy + 90, X1, (y0 + y1) / 2, SECC[i], 3, .5, "web")
    for code in s["branches"]:
        curve(X1 + W1, (y0 + y1) / 2, X2, bpos[code] + BRH / 2, SECC[i], 2, .4, "web")
# ветви → сервисы
for sid in sv_ids:
    tot = sum(branch_rows[b]["sv"].get(sid, 0) for b in sv_link[sid]) or 1
    for b in sv_link[sid]:
        n = branch_rows[b]["sv"].get(sid, 0)
        curve(X3 + W3, bpos[b] + BRH / 2, X4, spos_s[sid] + 30, LAYC["app"], 2 + min(7, n / 5), .6, "web app")

# --- Главная
rect(X0, hy, W0, 180, NAVY, GOLD, 18, "web")
text(X0 + W0 / 2, hy + 62, "Главная", 44, "#fff", 800, "middle", "web")
text(X0 + W0 / 2, hy + 100, "M01 · /{locale}/", 22, GOLD, 600, "middle", "web")
text(X0 + W0 / 2, hy + 140, "10 разделов · 29 ветвей", 22, "#d9d2c0", 400, "middle", "web")
text(X0 + W0 / 2, hy + 166, "499 страниц", 22, "#d9d2c0", 400, "middle", "web")
# --- разделы
for i, s in enumerate(SEC):
    y0, y1 = spos[s["slug"]]
    rect(X1, y0, W1, y1 - y0, "#fff", SECC[i], 14, "web", sw=3)
    rect(X1, y0, 16, y1 - y0, SECC[i], None, 8, "web")
    nl = sum(branch_rows[b]["n"] for b in s["branches"])
    text(X1 + 34, (y0 + y1) / 2 - 8, s["name"], 29, NAVY, 800, "start", "web")
    text(X1 + 34, (y0 + y1) / 2 + 24, cut(s["desc"], 42), 17, MUT, 400, "start", "web")
    text(X1 + 34, (y0 + y1) / 2 + 50, f"{len(s['branches'])} ветв. · {nl} стр.", 18, SECC[i], 700, "start", "web")
# --- ветви и веб-слой
GAPC = {"none": "#2f7d5b", "lk_partial": "#c0a870", "lk_missing": "#c8553d"}
for i, s in enumerate(SEC):
    for code in s["branches"]:
        b, r, y = BR[code], branch_rows[code], bpos[code]
        rect(X2, y, W2, BRH, "#fff", SECC[i], 10, "web")
        text(X2 + 16, y + 28, f"{code}", 20, SECC[i], 800, "start", "web")
        text(X2 + 76, y + 28, cut(b["name"], 56), 23, NAVY, 700, "start", "web")
        text(X2 + 16, y + 52, cut(" · ".join(r["sample"]), 92), 16, MUT, 400, "start", "web")
        if r["new"]: chip(X2 + W2 - 92, y + 8, "новая", "#a8442e", 80, 22, 14, "web")
        # веб-слой: счётчики
        yy = y + 8
        rect(X3, y, W3, BRH, "#f1f5fb", LAYC["web"], 10, "web", sw=1.5)
        text(X3 + 14, y + 30, f"{r['n']} стр.", 22, LAYC["web"], 800, "start", "web")
        tot = sum(r["gap"].values()) or 1; cx = X3 + 14
        for k in ("none", "lk_partial", "lk_missing"):
            wv = 200 * r["gap"].get(k, 0) / tot
            if wv > 0: rect(cx, y + 44, wv, 14, GAPC[k], None, 3, "web"); cx += wv
        text(X3 + 14, y + 72, f"платных: {r['paid']} · десктоп-тип: {r['heavy']}", 15, MUT, 400, "start", "web desk")
        if r["heavy"]: chip(X3 + W3 - 70, y + 10, "Д", LAYC["desk"], 28, 26, 16, "desk")
        chip(X3 + W3 - 36, y + 10, "М", LAYC["mob"], 28, 26, 16, "mob")
# --- вход
gy0, gy1 = TOP, MAIN_END
rect(XG, gy0, WG, gy1 - gy0, "rgba(251,247,236,.35)", GOLD, 14, "app web", sw=2.5, extra='stroke-dasharray="10 8"')
svg.append(f'<g transform="translate({XG + WG/2},{(gy0+gy1)/2}) rotate(-90)" data-l="app web"><text text-anchor="middle" font-size="34" font-weight="800" fill="{GOLD2}">ВХОД: аккаунт за минуту</text><text y="40" text-anchor="middle" font-size="22" fill="{MUT}">Google · Apple · почта · без подтверждений (демо) · затем роль</text></g>')
# --- сервисы
for sid in sv_ids:
    s = SVC[sid]; yy = spos_s[sid]; h = sv_h(sid); ph2 = s["phase"] == 2
    rect(X4, yy, W4, h, "#fff", GOLD2 if not ph2 else "#b7aa8a", 12, "app", sw=2.5 if not ph2 else 2)
    rect(X4, yy, W4, 52, GOLD2 if not ph2 else "#b7aa8a", None, 12, "app")
    text(X4 + 16, yy + 35, f"{sid} · {s['name']}", 25, "#fff", 800, "start", "app")
    if ph2: chip(X4 + W4 - 112, yy + 12, "фаза 2", "#fff", 98, 26, 15, "app", fg=GOLD2)
    nlv = sum(t["leaves"] for t in s["tabs"])
    text(X4 + 16, yy + 78, ("страниц сайта: %d" % nlv) if nlv else "только в приложении, на сайте пары нет", 16, MUT, 400, "start", "app")
    # статичная панель
    px, py = X4 + 16, yy + 92; items = ["← Главная"] + NAV[sid]["items"]
    for j, it in enumerate(items):
        col, row = j % 4, j // 4; ww = (W4 - 32 - 3 * 8) / 4
        rect(px + col * (ww + 8), py + row * 34, ww, 28, "#f6efe0" if j else "#101010", None, 7, "app")
        text(px + col * (ww + 8) + ww / 2, py + row * 34 + 20, cut(it, 14), 15, "#101010" if j else "#ddc094", 700, "middle", "app")
if only_app:
    text(X4, ONLY_Y, "Только в приложении (на сайте нет пары)", 24, GOLD2, 800, "start", "app")
# --- устройства
for sid in sv_ids:
    yy = spos_s[sid]; h = sv_h(sid)
    rect(X5, yy, W5, h, "#fff", LINE, 12, "mob desk")
    rect(X5 + 14, yy + 14, 118, 30, LAYC["mob"], None, 8, "mob"); text(X5 + 73, yy + 35, "Мобайл", 17, "#fff", 700, "middle", "mob")
    text(X5 + 144, yy + 35, "основной", 16, MUT, 400, "start", "mob")
    if sid in DESK_SV:
        rect(X5 + 14, yy + 54, 118, 30, LAYC["desk"], None, 8, "desk"); text(X5 + 73, yy + 75, "Десктоп", 17, "#fff", 700, "middle", "desk")
        text(X5 + 144, yy + 75, cut(DESK_SV[sid], 30), 16, MUT, 400, "start", "desk")
    else:
        rect(X5 + 14, yy + 54, 118, 30, "#fff", LAYC["desk"], 8, "desk", sw=1.5); text(X5 + 73, yy + 75, "Десктоп", 17, LAYC["desk"], 700, "middle", "desk")
        text(X5 + 144, yy + 75, "тот же экран, шире", 16, MUT, 400, "start", "desk")
    curve(X4 + W4, yy + h / 2, X5, yy + h / 2, LAYC["mob"], 2, .5, "app mob")
# кабинет эксперта
rect(X4, EXP_Y, W4, 130, "#fff", GOLD2, 12, "app", sw=2.5); rect(X4, EXP_Y, W4, 48, "#7a4a22", None, 12, "app")
text(X4 + 16, EXP_Y + 33, "EXP · Кабинет эксперта", 25, "#fff", 800, "start", "app")
text(X4 + 16, EXP_Y + 78, "Заявки · Календарь · Клиенты · Отзывы без текста", 19, NAVY, 600, "start", "app")
text(X4 + 16, EXP_Y + 108, "отдельная роль; видит данные семьи только с согласием", 16, MUT, 400, "start", "app")
rect(X5, EXP_Y, W5, 130, "#fff", LINE, 12, "mob desk"); rect(X5 + 14, EXP_Y + 14, 118, 30, LAYC["desk"], None, 8, "desk"); text(X5 + 73, EXP_Y + 35, "Десктоп", 17, "#fff", 700, "middle", "desk")
text(X5 + 144, EXP_Y + 35, "основной: календарь, клиенты", 16, MUT, 400, "start", "desk")
rect(X5 + 14, EXP_Y + 54, 118, 30, LAYC["mob"], None, 8, "mob"); text(X5 + 73, EXP_Y + 75, "Мобайл", 17, "#fff", 700, "middle", "mob"); text(X5 + 144, EXP_Y + 75, "ответ на заявку, уведомления", 16, MUT, 400, "start", "mob")
# --- корень приложения и роли
ry = TOP
rect(X6, ry, W6, 330, "#101010", GOLD, 18, "app")
text(X6 + W6 / 2, ry + 48, "Корень приложения", 28, GOLD, 800, "middle", "app")
for j, (a, b) in enumerate([("Главная", "плитки сервисов, поиск"), ("Активность", "дела, записи, история"), ("Корзина", "платное MainExperts; у подростка «Хочу»"), ("Аватар вверху слева", "профиль, семья, оплата")]):
    rect(X6 + 18, ry + 66 + j * 62, W6 - 36, 54, "#1e1e1e", None, 9, "app"); text(X6 + 32, ry + 90 + j * 62, a, 21, "#ddc094", 700, "start", "app"); text(X6 + 32, ry + 110 + j * 62, cut(b, 40), 15, "#b9b19c", 400, "start", "app")
ry2 = ry + 360
rect(X6, ry2, W6, 560, "#fff", GOLD2, 18, "app")
text(X6 + W6 / 2, ry2 + 46, "Роли и доступ", 27, GOLD2, 800, "middle", "app")
for j, r in enumerate(ADD["roles"]):
    yy = ry2 + 62 + j * 118
    rect(X6 + 16, yy, W6 - 32, 108, "#faf6ea", None, 10, "app"); text(X6 + 30, yy + 30, r["name"], 22, NAVY, 800, "start", "app")
    text(X6 + 30, yy + 56, cut("может: " + r["can"], 52), 14, "#2f5d44", 400, "start", "app"); text(X6 + 30, yy + 78, cut("не может: " + r["cannot"], 52), 14, "#8a3a2e", 400, "start", "app")
ry3 = ry2 + 590
rect(X6, ry3, W6, 360, "#fff", LINE, 18, "app")
text(X6 + W6 / 2, ry3 + 44, "Правила панели сервиса", 25, GOLD2, 800, "middle", "app")
for j, rl in enumerate(ADD["nav"]["rules"]):
    text(X6 + 22, ry3 + 78 + j * 46, "• " + cut(rl, 46), 16, NAVY, 400, "start", "app")
    if len(rl) > 46: text(X6 + 36, ry3 + 96 + j * 46, cut(rl[46:], 46), 16, NAVY, 400, "start", "app")
END = max(END, ry3 + 400)

# ------------------------------------------------------------------ шапка
HEAD_H = 480
hd = []
hd.append(f'<text x="60" y="78" font-size="30" font-weight="800" fill="{GOLD2}">MainExperts</text>')
hd.append(f'<text x="60" y="118" font-size="22" fill="{MUT}">Карта сайта и приложения · редакция 1.1 · 3 декабря 2026 · проект, не утверждённая архитектура</text>')
hd.append(f'<text x="60" y="230" font-size="92" font-weight="800" fill="{NAVY}">Главная → разделы → страницы →</text>')
hd.append(f'<text x="60" y="326" font-size="92" font-weight="800" fill="{GOLD2}">вход → приложение → устройства</text>')
# этапы
sx = 60; sy = 372
stages = [("Этап 1 · Веб", "сайт и поиск для гостя: 10 разделов, 499 страниц", LAYC["web"]), ("Вход", "Google · Apple · почта, выбор роли", GOLD2), ("Этап 2 · Приложение", "клуб: 14 сервисов, статичная панель у каждого", LAYC["app"]), ("Мобайл и десктоп", "мобайл основной; десктоп для тяжёлых задач (допущение)", LAYC["mob"])]
for j, (a, b, c) in enumerate(stages):
    x = sx + j * 640
    hd.append(f'<rect x="{x}" y="{sy}" width="600" height="76" rx="12" fill="#fff" stroke="{c}" stroke-width="3"/><rect x="{x}" y="{sy}" width="12" height="76" rx="6" fill="{c}"/>')
    hd.append(f'<text x="{x+28}" y="{sy+32}" font-size="24" font-weight="800" fill="{c}">{esc(a)}</text><text x="{x+28}" y="{sy+60}" font-size="17" fill="{MUT}">{esc(b)}</text>')
    if j < 3: hd.append(f'<path d="M{x+604},{sy+38} l28,0" stroke="{GOLD2}" stroke-width="4" marker-end="url(#ah)"/>')
# слои-легенда
lx = 60 + 4 * 640 + 20
hd.append(f'<text x="{lx}" y="{sy+28}" font-size="19" font-weight="800" fill="{NAVY}">Слои</text>')
for j, k in enumerate(("web", "app", "mob", "desk")):
    xx = lx + 70 + j * 0; yy = sy + 4 + (j % 2) * 34; xx = lx + 70 + (j // 2) * 170
    hd.append(f'<rect x="{xx}" y="{yy}" width="150" height="28" rx="7" fill="{LAYC[k]}"/><text x="{xx+75}" y="{yy+20}" font-size="17" font-weight="700" fill="#fff" text-anchor="middle">{LAYN[k]}</text>')
hd.append(f'<text x="60" y="478" font-size="17" fill="{MUT}">Сплошные кривые — структура сайта; золотые — какие страницы сайта питают сервис приложения (толщина — число страниц). Полоса под веткой: зелёная — приложение принимает страницу, золотая — частично, красная — пары в приложении нет. М — мобайл основной, Д — тип страницы предпочтительно для десктопа.</text>')

defs = f'<defs><marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GOLD2}"/></marker></defs>'
body_svg = f'<svg id="map" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{END}" viewBox="0 0 {W} {END}" style="font-family:Inter,\'DejaVu Sans\',sans-serif">{defs}<rect width="{W}" height="{END}" fill="#fff"/>{"".join(hd)}<g id="edges">{"".join(edges)}</g>{"".join(svg)}</svg>'

# ------------------------------------------------------------------ HTML
CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;font-family:Inter,'DejaVu Sans',sans-serif;background:#fff;color:#101010}}
#bar{{position:sticky;top:0;z-index:5;background:#101010;color:#ddc094;padding:10px 16px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}}
#bar b{{color:#fff}} #bar label{{display:flex;gap:6px;align-items:center;cursor:pointer;font-weight:700;font-size:14px;padding:4px 10px;border-radius:14px;color:#fff}}
#bar label input{{accent-color:#c0a870}} .sc{{overflow:auto;max-width:100vw}} svg text{{white-space:pre}}
@media print{{#bar{{display:none}}}}
"""
JS = """
const ON={web:1,app:1,mob:1,desk:1};
function apply(){document.querySelectorAll('[data-l]').forEach(e=>{const ls=e.dataset.l.split(' ');const vis=ls.some(l=>ON[l]);e.style.display=vis?'':'none';});}
document.querySelectorAll('#bar input').forEach(i=>i.addEventListener('change',()=>{ON[i.dataset.k]=i.checked?1:0;apply();}));
const q=new URLSearchParams(location.search).get('only'); if(q){for(const k in ON)ON[k]=(k===q)?1:0;document.querySelectorAll('#bar input').forEach(i=>i.checked=!!ON[i.dataset.k]);apply();}
"""
bar = '<div id="bar"><b>Слои</b>' + "".join(f'<label style="background:{LAYC[k]}"><input type="checkbox" data-k="{k}" checked>{LAYN[k]}</label>' for k in LAYC) + '<span style="margin-left:auto;font-size:13px">Прокрутите карту вправо и вниз; слои выключаются галочками</span></div>'
doc = f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=0.2'><title>Карта сайта и приложения MainExperts: слои</title><style>{CSS}</style></head><body>{bar}<div class='sc'>{body_svg}</div><script>{JS}</script></body></html>"
os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
open(OUT_HTML, "w", encoding="utf-8").write(doc)

# ------------------------------------------------------------------ PDF: A0 все слои + по странице на слой
from playwright.sync_api import sync_playwright
tmpd = os.path.join(os.path.dirname(OUT_HTML), "_layers"); os.makedirs(tmpd, exist_ok=True)
pdfs = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    for tag in (None, "web", "app", "mob", "desk"):
        pg = b.new_page(viewport={"width": W, "height": 1200}); pg.set_default_timeout(0)
        pg.goto("file://" + OUT_HTML + (f"?only={tag}" if tag else "")); pg.wait_for_timeout(500)
        pg.add_style_tag(content="#bar{display:none!important}body{margin:0}.sc{overflow:visible}")
        h_px = pg.evaluate("document.getElementById('map').getBoundingClientRect().height")
        h_mm = math.ceil(h_px / 96 * 25.4) + 1
        out = os.path.join(tmpd, f"p_{tag or 'all'}.pdf")
        pg.pdf(path=out, width="1189mm", height=f"{h_mm}mm", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"}, page_ranges="1")
        pdfs.append(out); pg.close()
    b.close()
subprocess.run(["pdfunite"] + pdfs + [OUT_PDF], check=True)
for f in pdfs: os.remove(f)
os.rmdir(tmpd)
print(OUT_HTML, round(os.path.getsize(OUT_HTML) / 1024), "КБ;", OUT_PDF, round(os.path.getsize(OUT_PDF) / 1e6, 2), "МБ;", f"{W}x{END}px")
