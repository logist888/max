#!/usr/bin/env python3
"""Карта соответствия «сайт ↔ ценности ↔ личный кабинет ↔ транзакции» на одном листе (A0 по ширине, высота по содержимому).

Вход: docs/site-lk/ontology.json, mapping.json, leaf-mapping-clean.json, docs/site-tree/unified-ext.json.
Запуск: python3 scripts/build_site_lk_poster.py [выход.pdf]
"""
import html, json, math, os, subprocess, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
BRD = L("docs/site-lk/demand-by-branch.json")
O, AGG, LEAF, UNI = L("docs/site-lk/ontology.json"), L("docs/site-lk/mapping.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-tree/unified-ext.json")
LV = {l["code"]: l for l in UNI["leaves"]}
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "vault/40-reports/2026-12-02-karta-sajt-lk-A0.pdf")
esc = lambda s: html.escape(str(s if s is not None else ""))
num = lambda v: f"{int(round(float(v))):,}".replace(",", " ")
def cut(s, n): s = str(s); return s if len(s) <= n else s[: n - 1].rstrip() + "…"

W = 4494
NAVY, BLUE, LIGHT, LINE, MUT = "#14213d", "#2b4eac", "#eaf0fd", "#d8e1f4", "#5b6b8c"
SECCOL = {"choose": "#2a5ea6", "careers": "#9a2f63", "study": "#8a6612", "exams": "#2f6d2a", "admission": "#a2511b", "recognition": "#1f6e5d", "money": "#5b3f9a", "life": "#7c5a1e", "studying": "#3c5a76", "help": "#9a3a3a"}
SECBG = {"choose": "#dbe8fb", "careers": "#f8dcea", "study": "#fde6a8", "exams": "#d8ebd6", "admission": "#fde0cc", "recognition": "#d9efe9", "money": "#e6dff3", "life": "#f3e6cf", "studying": "#dfe6ec", "help": "#f6d9d9"}
TXCOL = {"A": "#7f95c4", "B": "#2b4eac", "C": "#7b5cc4", "D": "#4a5570", "E": "#2f8f6a"}
GAPC = {"none": "#2b4eac", "lk_partial": "#9bb3e8", "lk_missing": "#e4572e"}

# ------------------------------------------------------------------ раскладка колонок
def stack(items, top, total):
    """items: [(key, height, gap_before)] → {key: y}; лишнее место распределяется по зазорам."""
    nat = sum(h for _, h, _ in items) + sum(g for _, _, g in items)
    extra = max(0, total - nat)
    gaps = sum(1 for _, _, g in items if g > 0)
    y = top; pos = {}
    for k, h, g in items:
        if g > 0: y += g + (extra / gaps if gaps else 0)
        pos[k] = (y, h); y += h
    return pos

SECS = O["sections"]; BRS = {b["code"]: b for b in O["branches"]}
VALS = O["values"]; VAL = {v["id"]: v for v in VALS}
SVCS = O["services"]; FUN = {f["id"]: f for f in O["functions"]}
TXS = O["tx"]
HMAIN = 3330; TOP = 420  # пересчитывается ниже по естественной высоте колонок
BRH, SECGAP, BRGAP = 78, 34, 9
site_items = []
for s in SECS:
    for i, c in enumerate(s["branches"]): site_items.append((c, BRH, SECGAP if i == 0 else BRGAP))
def _nat(items): return sum(h for _, h, _ in items) + sum(g for _, _, g in items)
val_items = []
DOMS = []
for v in VALS:
    if v["domain"] not in DOMS: DOMS.append(v["domain"])
for d in DOMS:
    vs = [v for v in VALS if v["domain"] == d]
    val_items.append(("D:" + d, 44, 28))
    for v in vs: val_items.append((v["id"], 66, 8))
# ЛК: сервис — заголовок, затем функции
lk_items = []
svc_funcs = defaultdict(list)
for f in O["functions"]: svc_funcs[f["service"]].append(f)
tasks_by_svc = defaultdict(list)
from collections import OrderedDict
core = L("docs/site-lk/core.json")
for t in core["tasks_parent"]: tasks_by_svc[core["task_service"][t["id"]]].append(t["id"])
for s in SVCS:
    lk_items.append(("S:" + s["id"], 52, 26))
    if tasks_by_svc.get(s["id"]): lk_items.append(("T:" + s["id"], 30, 6))
    for f in svc_funcs.get(s["id"], []): lk_items.append((f["id"], 30, 5))
tx_items = []
for c in "ABCDE":
    tx_items.append(("C:" + c, 46, 30))
    for t in TXS:
        if t["cls"] == c: tx_items.append((t["id"], 70, 8))
HMAIN = max(HMAIN, _nat(site_items) + 40, _nat(val_items) + 40, _nat(lk_items) + 40, _nat(tx_items) + 40)
site_pos = stack(site_items, TOP, HMAIN); val_pos = stack(val_items, TOP, HMAIN); lk_pos = stack(lk_items, TOP, HMAIN); tx_pos = stack(tx_items, TOP, HMAIN)
XS, WS = 60, 1010
XV, WV = 1540, 880
XL, WL = 2880, 900
XT, WT = 4040, 400

svg = []
def rect(x, y, w, h, fill, stroke=None, r=10, extra=""):
    svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="2"' if stroke else "") + f" {extra}/>")
def text(x, y, s, size=22, fill=NAVY, weight=400, anchor="start", extra=""):
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')
def curve(x1, y1, x2, y2, color, w, op):
    dx = (x2 - x1) * 0.5
    svg.append(f'<path d="M{x1:.1f},{y1:.1f} C{x1+dx:.1f},{y1:.1f} {x2-dx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" stroke-width="{w:.1f}" stroke-opacity="{op}"/>')

# --- рёбра (под узлами)
svg.append('<g id="edges">')
for b in O["branches"]:
    yb = site_pos[b["code"]][0] + BRH / 2
    for vid, n in b["values"].items():
        yv = val_pos[vid][0] + 33
        curve(XS + WS, yb, XV, yv, SECCOL[b["section"]], 1.2 + 1.5 * math.sqrt(n), 0.34)
for v in VALS:
    yv = val_pos[v["id"]][0] + 33
    for f, n in v["lk_functions"].items():
        if f in lk_pos:
            curve(XV + WV, yv, XL, lk_pos[f][0] + 15, BLUE, 1 + 0.9 * math.sqrt(n), 0.22)
svc_tx = AGG["service_tx"]
for sid, d in svc_tx.items():
    if "S:" + sid not in lk_pos: continue
    ys = lk_pos["S:" + sid][0] + 26
    for t, n in d.items():
        cls = next(x["cls"] for x in TXS if x["id"] == t)
        curve(XL + WL, ys, XT, tx_pos[t][0] + 35, TXCOL[cls], 1 + 0.5 * math.sqrt(n), 0.28)
svg.append("</g>")

# --- колонка сайта
text(XS, 392, "КАРТА САЙТА", 34, BLUE, 800); text(XS + 330, 392, "% от 3 661 094 запросов корпуса · вне карты: организации " + str(BRD["queries"]["ORG"]["share"]).replace(".", ",") + "% · вне ветвей " + str(BRD["queries"]["OTH"]["share"]).replace(".", ",") + "% · не про образование " + str(BRD["queries"]["X"]["share"]).replace(".", ",") + "%", 18, MUT)
for s in SECS:
    ys = [site_pos[c][0] for c in s["branches"]]; ye = [site_pos[c][0] + BRH for c in s["branches"]]
    y0, y1 = min(ys) - 6, max(ye) + 6
    rect(XS, y0, 182, y1 - y0, SECBG[s["slug"]], SECCOL[s["slug"]], 12)
    svg.append(f'<g transform="translate({XS+22},{(y0+y1)/2}) rotate(-90)"><text text-anchor="middle" font-size="26" font-weight="800" fill="{SECCOL[s["slug"]]}">{esc(cut(s["name"], 26))}</text></g>')
    for c in s["branches"]:
        b = BRS[c]; y = site_pos[c][0]
        rect(XS + 196, y, WS - 196, BRH, "#ffffff", SECCOL[s["slug"]], 10)
        text(XS + 214, y + 30, c, 24, SECCOL[s["slug"]], 800); text(XS + 290, y + 30, cut(b["name"], 52) + (" (новая)" if b["new"] else ""), 22, NAVY, 600)
        mk_b = {x['cc'] for l2 in LV.values() if l2['branch'] == c for x in l2['countries']}; mk_t = ', '.join(n for k_, n in (('RU', 'РФ'), ('AE', 'ОАЭ'), ('US', 'США')) if k_ in mk_b) + (f' +{len(mk_b - {"RU", "AE", "US"})}' if len(mk_b - {'RU', 'AE', 'US'}) else '')
        qv = BRD["queries"].get(c); text(XS + 214, y + 62, (f'{b["leaves"]} стр. · ≈{num(qv["queries"] / 1000)} тыс. запр. · {str(qv["share"]).replace(".", ",")}%' if qv else f'{b["leaves"]} стр. · локальная ветвь, запросы не размечены'), 19, MUT); text(XS + WS - 14, y + 30, mk_t or "—", 18, MUT, 400, "end")
        g = b["gap"]; tot = max(1, sum(g.values())); bx = XS + 560; bw = 400; cx = bx
        for key in ("none", "lk_partial", "lk_missing"):
            w = bw * g.get(key, 0) / tot
            if w > 0: rect(cx, y + 48, w, 16, GAPC[key], None, 3); cx += w
# --- колонка ценностей
text(XV, 392, "ЦЕННОСТИ", 34, BLUE, 800); text(XV + 230, 392, "результат для человека, который ведёт к транзакции", 22, MUT)
for d in DOMS:
    vs = [v for v in VALS if v["domain"] == d]; y = val_pos["D:" + d][0]
    rect(XV, y, WV, 44, NAVY, None, 8); text(XV + 18, y + 31, f'{d} · {vs[0]["domain_name"]}', 24, "#ffffff", 700)
    for v in vs:
        y = val_pos[v["id"]][0]
        site_only = v["lk_atoms"] == 0; lk_only = v["site_leaves"] == 0
        rect(XV, y, WV, 66, LIGHT if not (site_only or lk_only) else "#ffffff", BLUE if not (site_only or lk_only) else ("#e4572e" if site_only else "#7b5cc4"), 10, 'stroke-dasharray="8 6"' if (site_only or lk_only) else "")
        text(XV + 16, y + 28, v["id"], 22, BLUE, 800); text(XV + 78, y + 28, cut(v["name"], 46), 22, NAVY, 700)
        text(XV + 78, y + 54, f'сайт {v["site_leaves"]} стр.  ·  ЛК {v["lk_atoms"]} частей', 18, MUT)
        cx = XV + WV - 14
        txs = sorted(set(v["tx_site"]) | set(v["tx_lk"]) | set(v["tx_registry"]), reverse=True)
        for t in txs[:6]:
            cls = t[0]; tw = 44
            cx -= tw + 5; rect(cx, y + 16, tw, 30, TXCOL[cls], None, 6); text(cx + tw / 2, y + 38, t, 18, "#ffffff", 700, "middle")
# --- колонка ЛК
text(XL, 392, "ЛИЧНЫЙ КАБИНЕТ", 34, BLUE, 800); text(XL + 330, 392, f"{len(SVCS)} групп · {len(O['functions'])} функций · 15 задач · 87 экранов · 53 листа · 156 действий прототипа v2 + {sum(1 for f in O['functions'] if f.get('proposed'))} предложенных", 21, MUT)
SVCSHADE = ["#14213d", "#1b3a7a", "#2b4eac", "#3a62c4", "#1f5a8c", "#2d6f9e", "#4a5570", "#3d4f8a", "#5b6fb0", "#7f95c4", "#26466d", "#34588f", "#1d3c63", "#4a6fa5", "#2f4b7c", "#586a8f", "#3e5c8a", "#6b83b5"]
for i, s in enumerate(SVCS):
    y = lk_pos["S:" + s["id"]][0]
    rect(XL, y, WL, 52, SVCSHADE[i], None, 10); text(XL + 18, y + 35, f'{s["id"]} · {s["name"]}', 24, "#ffffff", 700)
    if "T:" + s["id"] in lk_pos:
        yt = lk_pos["T:" + s["id"]][0]; text(XL + 18, yt + 22, "Задачи семьи: " + "  ".join(tasks_by_svc[s["id"]]), 19, MUT)
    for f in svc_funcs.get(s["id"], []):
        y = lk_pos[f["id"]][0]; linked = f["id"] in AGG["func_values"]
        rect(XL, y, WL, 30, "#ffffff" if linked else "#fbf3ee", LINE if linked else "#e4572e", 6)
        text(XL + 12, y + 21, f["id"], 17, BLUE, 800); text(XL + 74, y + 21, cut(f["name"], 62), 17, NAVY)
        text(XL + WL - 10, y + 21, f["lever"], 15, MUT, 400, "end")
# --- колонка транзакций
text(XT, 392, "ТРАНЗАКЦИИ", 34, BLUE, 800)
CLSN = {"A": "Конверсия без оплаты", "B": "Платёж MainExperts", "C": "Платёж партнёру", "D": "Обязательный внешний платёж", "E": "Операция над оплаченным"}
for c in "ABCDE":
    y = tx_pos["C:" + c][0]; rect(XT, y, WT, 46, TXCOL[c], None, 8); text(XT + 16, y + 32, f"{c} · {CLSN[c]}", 22, "#ffffff", 700)
    for t in TXS:
        if t["cls"] != c: continue
        y = tx_pos[t["id"]][0]; rect(XT, y, WT, 70, "#ffffff", TXCOL[c], 10)
        text(XT + 14, y + 28, t["id"], 21, TXCOL[c], 800); text(XT + 66, y + 28, cut(t["name"], 28), 20, NAVY, 700)
        text(XT + 14, y + 56, f'сайт {t["site_leaves"]} стр. · ЛК {t["lk_atoms"]} частей', 17, MUT)
MAIN_END = TOP + HMAIN + 20
svg_main = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{MAIN_END}" viewBox="0 0 {W} {MAIN_END}" style="font-family:Inter,sans-serif">' + "".join(svg) + "</svg>"

# ------------------------------------------------------------------ нижние панели
st = O["stats"]
def panel(title, body, cls=""):
    return f'<div class="panel {cls}"><h3>{esc(title)}</h3>{body}</div>'
def table(heads, rows, w=None):
    th = "".join(f"<th>{esc(h)}</th>" for h in heads); tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"
tx_cls = st["tx_class_counts"]
p_sum = panel("Что показывает карта", f"""<ul><li><b>{st['leaves']}</b> страниц сайта размечены по ценностям: в ЛК полностью покрыто <b>{st['gap_none']}</b>, частично <b>{st['gap_partial']}</b>, пары нет у <b>{st['gap_missing']}</b>.</li>
<li><b>{len(AGG['values_without_leaves'])}</b> ценностей ЛК не имеют страниц на сайте (клубные механики, курсы, сторона эксперта); у <b>13</b> ценностей сайта нет частей ЛК.</li>
<li>К платежам MainExperts (класс B) могут привести <b>{sum(1 for r in LEAF.values() if any(t.startswith('B') for t in r['tx']))}</b> страниц из {st['leaves']}; к бесплатным конверсиям (A) — <b>{tx_cls.get('A',0)}</b> связей; к платежам партнёрам (C) — <b>{tx_cls.get('C',0)}</b>; к обязательным внешним (D) — <b>{tx_cls.get('D',0)}</b>.</li>
<li>Сайт в основном заканчивает путь бесплатным результатом или выходом к оператору. Деньги появляются там, где ЛК даёт то, чего сайт не даёт: профиль детей, эксперт, пакет, курс, карта клуба.</li></ul>""")
gv = sorted(AGG["gap_by_value"].items(), key=lambda x: -x[1])[:12]
p_gap = panel("Где ценность сайта не принимается в ЛК (страниц без пары)", table(["Ценность", "Страниц без пары"], [[f'{v} · {esc(cut(VAL[v]["name"], 46))}', n] for v, n in gv]))
fu = AGG["lk_functions_without_site"]
p_lk = panel("Функции ЛК без пары на сайте", "<p class='mut'>Клубные механики, курсы и сторона эксперта: у них нет страницы-ответа на сайте. Это не недостаток, но им нужен собственный вход и объяснение на сайте.</p><p>" + "  ".join(f"<b>{f}</b> {esc(cut(FUN[f]['name'], 38))}" for f in fu[:24]) + "</p>")
cab = O["cabinet_site"]
def verdict(n): return ("нет", "#e4572e") if n == 0 else (("частично", "#9bb3e8") if n < 8 else ("есть", BLUE))
p_cab = panel("Кабинет сайта (13 разделов) ↔ ЛК", table(["Раздел кабинета сайта", "Динамика объекта", "Частей ЛК", "Итог"], [[esc(c["name"]), f'<small>{esc(c["dyn"])}</small>', c["lk_atoms"], f'<span class="tag" style="background:{verdict(c["lk_atoms"])[1]}">{verdict(c["lk_atoms"])[0]}</span>'] for c in cab]))
# пути конверсии
SCEN = [("Поиск и поступление", ["Q06.02a", "Q04.01", "Q06.02b", "Q09.01", "Q09.02", "Q11.01", "Q11.06", "Q12.01"]),
        ("Бюджет и финансирование", ["Q14.01", "Q14.05", "Q14.06", "Q15.01", "Q15.02", "Q15.04", "Q14.07", "Q06.05"]),
        ("Оффер и въезд", ["Q12.01", "Q12.02", "Q12.09", "Q12.04a", "Q12.06", "Q16.02", "Q16.05", "Q16.09"]),
        ("Признание документа", ["Q13.01", "Q13.04", "Q13.08", "Q13.05a", "Q09.03", "Q09.02"]),
        ("От цели к маршруту", ["Q01.01", "Q01.03", "Q01.04", "Q01.05", "Q06.01", "Q06.04", "Q01.06"]),
        ("От учёбы к работе", ["Q19.01", "Q19.06", "Q19.04", "Q19.07", "Q22.05a", "Q22.07b"])]
def chain(name, codes):
    cells = ""
    for c in codes:
        r = LEAF.get(c)
        if not r: continue
        g = r["gap"]; tx = "".join(f'<span class="chip" style="background:{TXCOL[t[0]]}">{t}</span>' for t in r["tx"][:3])
        cells += f'<div class="step" style="border-color:{GAPC[g]}"><b>{c}</b> {esc(cut(LV[c]["name"], 36))}<br><span class="mut">{r["value"]} · {esc(" ".join(r["lk"][:3]) or "нет в ЛК")}</span><br>{tx}</div>'
    return f'<div class="chain"><div class="cname">{esc(name)}</div>{cells}</div>'
p_paths = panel("Пути конверсии: шесть сквозных сценариев сайта в ЛК и транзакциях", "".join(chain(n, c) for n, c in SCEN) + '<p class="mut">Рамка шага: синяя — ЛК принимает, голубая — частично, оранжевая — пары в ЛК нет. Метки: ценность, функции ЛК, транзакции.</p>', "wide2")
H = L("docs/site-lk/home.json")
MENU = L("docs/site-lk/menu.json"); DEM = L("docs/site-lk/demand-by-market.json"); LOC = L("docs/site-lk/local-leaves.json")
MKS = {"RU_YA": "РФ-Я", "RU_G": "РФ-G", "CIS": "СНГ", "MENA": "MENA", "US": "США"}
p_nav = panel("Меню ЛК по образцу Careem: корень и сервисы, вес по рынкам", "<p><b>Корень.</b> Главная · Активность · Корзина · Профиль. <b>В сервисе</b> своя статичная панель: Главная · вкладки сервиса · Корзина, где есть покупки; в другой сервис панель не ведёт (P-02).</p>" + table(["Сервис", "Нижнее меню"] + list(MKS.values()) + ["Фаза"], [[f"<b>{s['id']}</b> {esc(s['name'])}", f"<small>{esc(' · '.join(s['menu'][1:-1]))}</small>"] + [("—" if s["weights"][m] is None else s["weights"][m]) for m in MKS] + [s["phase"]] for s in MENU["services"]]) + f"<p class='mut'>Вес — % объёма запросов рынка (два прохода разметки, согласие {DEM['agreement']['by_phrases']*100:.0f}%, интервал ±1–4 п.п.). Прежние доли по фразам США сняты как недостоверные. Фаза 2 — отложено созвоном, не удалено. СНГ без РФ и MENA: малый или шумный пул.</p>", "wide2")
p_loc = panel(f"Метки рынка и кандидаты из корпуса ({len(LOC)})", f"<p>Страницы с метками национальных онтологий: РФ {sum(1 for l in LV.values() if any(c['cc']=='RU' for c in l['countries']))}, ОАЭ {sum(1 for l in LV.values() if any(c['cc']=='AE' for c in l['countries']))}, США {sum(1 for l in LV.values() if any(c['cc']=='US' for c in l['countries']))}. K-12 сохранён. Кандидаты в карту не внесены, проверены одним проходом.</p>" + table(["Рынок", "Кандидат", "Ветвь", "Объём"], [[{"RU": "РФ", "CIS": "СНГ", "MENA": "MENA"}[c["market"]], f"<small>{esc(cut(c['name'], 60))}</small>", esc(cut(c['branch'], 22)), num(c.get('total_volume', 0))] for c in sorted(LOC, key=lambda c: -c.get('total_volume', 0))[:22]]))
p_home = panel("Главная как витрина конверсий: состояние клиента → следующий шаг → оффер", table(["Состояние", "Дальше по делу (L1)", "Оффер (L3)", "Транз.", "Запрещено"], [[f"<b>{s['id']}</b> {esc(cut(s['name'], 30))}", f"<small>{esc(cut(s['l1'], 70))}</small>", f"<small>{esc(cut(s['offer'], 80))}</small>", " ".join(s["offer_tx"]) or "—", f"<small>{esc(cut(s['ban'], 70))}</small>"] for s in H["states"]]) + "<p><b>Правила:</b> " + "; ".join(f"{r['id']} {esc(r['name'].lower())}" for r in H["rules"]) + ".</p>", "wide2")
prop = O["proposals"]
pr = [p for p in prop if p.get("priority") == "high"][:18] or prop[:18]
p_prop = panel(f"Предложения ЛК+ (высокий приоритет, {len(prop)} после критики)", table(["Часть", "Тип", "Ценность", "Что делает", "Транзакции"], [[f'<b>{esc(cut(p["name"], 44))}</b>', esc(p["kind"]), p["value"], f'<small>{esc(cut(p["summary"], 150))}</small>', " ".join(p["tx"][:3])] for p in pr]), "wide2")
CRITIQUE = [
 "Названия тестов Big Five и RIASEC показаны клиентам открыто (лицензии нет): заменить рабочими названиями.",
 "У эксперта есть задача «ответить на отзыв», хотя текстовых отзывов в клубе нет (D-26): убрать или заменить ответом на оценку.",
 "Тариф «Старт» назван бесплатным, а клуб закрыт по приглашениям (D-16): гость без кода упирается в вход перед ключевым действием «Подать заявку».",
 "Подача заявки требует вступления в клуб перед простым переходом на сайт вуза: лишнее трение, на сайте это бесплатный выход к оператору.",
 "Гость на сайте видит сроки подачи, в ЛК не видит: правило доступа не совпадает с матрицей v9.",
 "Скрининг в ЛК доступен только после входа; на сайте он должен быть доступен без регистрации (вход в воронку).",
 "Нет раздела «Дела»: финансирование, признание, виза, жильё, экзамены есть на сайте, но не имеют состояний в ЛК.",
 "Центральная гипотеза (скрининг ведёт к покупке диагностики) не проверена: пакеты и разбор опираются на неё.",
 "Баллы, лимиты и цены не утверждены: монетизацию клуба нельзя оценить, пока открыты вопросы 1–10."]
p_crit = panel("Замечания к прототипу ЛК", "<ol>" + "".join(f"<li>{esc(c)}</li>" for c in CRITIQUE) + "</ol>")
oq = O["open_questions"][:10]
p_q = panel("Открытые вопросы, блокирующие монетизацию", "<ol start='1'>" + "".join(f"<li>{esc(cut(q['q'], 120))}</li>" for q in oq) + "</ol>")

p_v11 = panel("Редакция 1.1: решения по прототипу", table(["Код", "Решение", "Статус"], [[f"<b>{d['id']}</b>", f"<small>{esc(cut(d['decision'], 170))}</small>", f"<small>{esc(d['status'])}</small>"] for d in O["proto_decisions"]]), "wide2")
p_acc = panel("Роли и доступ: действие × роль", table(O["access_heads"], [[f"<small>{esc(c)}</small>" for c in r] for r in O["access"]]), "wide2")
p_gate = panel("Гейты оплаты и класс A7", table(["Код", "Правило", "Содержание"], [[g["id"], f"<b>{esc(g['name'])}</b>", f"<small>{esc(g['rule'])}</small>"] for g in O["gates"]]) + f"<p><b>A7 · {esc(next(t for t in O['tx'] if t['id']=='A7')['name'])}.</b> {esc(next(t for t in O['tx'] if t['id']=='A7')['v2_note'])}.</p>")
p_tar = panel("Тарифы-карты (цены прототипа придуманы)", "".join(f'<div style="display:flex;align-items:center;gap:14px;margin:8px 0"><div style="width:120px;height:76px;border-radius:10px;background:{t["color"]};flex:none"></div><div><b>{esc(t["name"])}</b> · {esc(t["card"])} · {esc(t["price"])}<br><small>{esc(cut(t["includes"], 150))}</small></div></div>' for t in O["tariffs"] if t.get("card")))
p_v11q = panel("Новые вопросы и критика редакции 1.1", "<ol>" + "".join(f"<li>{esc(cut(q['q'], 150))}</li>" for q in O["open_questions"] if q.get("v2")) + "</ol>")
legend = f"""<div class="legend"><b>Как читать.</b> Слева ветви карты сайта, цвет раздела; посередине ценности (результат для человека); справа сервисы и функции ЛК; крайний правый столбец — транзакции.
Линии: сайт → ценность (толщина = число страниц), ценность → функция ЛК, сервис ЛК → транзакция (цвет класса).
Рамка ценности: сплошная — есть и на сайте, и в ЛК; <span style="color:#e4572e">оранжевая пунктирная</span> — есть на сайте, нет в ЛК; <span style="color:#7b5cc4">фиолетовая пунктирная</span> — есть в ЛК, нет на сайте.
Полоса под ветвью: синяя — ЛК принимает, голубая — частично, оранжевая — пары нет. Класс транзакции: A без оплаты, B платёж MainExperts, C партнёру, D обязательный внешний (не MainExperts).</div>"""
CSS = f"""
@page {{ size: 1189mm {{H}}mm; margin: 0 }}
*{{box-sizing:border-box}} body{{margin:0;width:{W}px;font-family:Inter,sans-serif;color:{NAVY};background:#fff}}
.head{{padding:56px 60px 0}} .head .brand{{font-size:34px;font-weight:800;color:{BLUE}}} .head .ver{{font-size:22px;color:{MUT};margin-top:6px}}
.head h1{{font-size:104px;line-height:1.05;margin:22px 0 10px;font-weight:800}} .head h1 em{{font-style:normal;color:{BLUE}}} .head p{{font-size:26px;color:#324a78;max-width:2600px;margin:6px 0}}
.kp{{display:flex;gap:70px;background:{LIGHT};border-left:7px solid {BLUE};padding:22px 34px;margin:24px 0 0;width:max-content}} .kp div b{{display:block;font-size:56px;color:{BLUE};line-height:1}} .kp div span{{font-size:19px;color:{MUT}}}
.legend{{font-size:20px;color:#324a78;margin:16px 60px 0;max-width:4300px;line-height:1.5}}
.panels{{display:grid;grid-template-columns:repeat(4,1fr);gap:34px;padding:0 60px 70px}} .panel{{border:2px solid {LINE};border-radius:16px;padding:26px 30px;background:#fff}} .panel.wide2{{grid-column:span 2}}
.panel h3{{margin:0 0 14px;font-size:30px;color:{BLUE}}} .panel p,.panel li{{font-size:21px;line-height:1.45}} .panel ul,.panel ol{{padding-left:28px;margin:6px 0}} .mut{{color:{MUT}}}
table{{width:100%;border-collapse:collapse;font-size:19px}} th{{background:{LIGHT};text-align:left;padding:8px 10px;color:{NAVY}}} td{{padding:7px 10px;border-bottom:1.5px solid {LINE};vertical-align:top}} tbody tr:nth-child(even) td{{background:#f6f8fe}}
.tag{{display:inline-block;padding:1px 12px;border-radius:12px;color:#fff;font-size:17px;font-weight:700}}
.chain{{display:flex;gap:10px;align-items:stretch;margin:12px 0}} .cname{{width:230px;flex:none;font-weight:800;font-size:21px;color:{BLUE};padding-top:6px}}
.step{{flex:1;border:3px solid;border-radius:10px;padding:8px 10px;font-size:16px;line-height:1.3;background:#fff}} .step b{{color:{BLUE}}} .chip{{display:inline-block;color:#fff;font-size:14px;font-weight:700;border-radius:6px;padding:0 7px;margin:2px 3px 0 0}}
.foot{{padding:0 60px 40px;font-size:18px;color:{MUT}}}
"""
body = f"""<div class="head"><div class="brand">MainExperts</div><div class="ver">Версия {O["version"]} · {O["date"]} · проект соответствия, не утверждённая архитектура; редакция по решениям прототипа</div>
<h1>Карта соответствия сайта и личного кабинета: <em>ценности → транзакции</em></h1>
<p>Слева карта сайта (10 разделов, {len(O['branches'])} ветвей, {st['leaves']} страниц, из них {sum(1 for l in LV.values() if l.get('origin')=='corpus-local')} локальных кандидатов из корпуса), справа личный кабинет клуба (прототип Саши v2: 87 экранов, 53 листа, 156 действий, 67 функций; плюс {sum(1 for f in O['functions'] if f.get('proposed'))} предложенных по созвону 02.12 и прототипу v3.3). Посередине ценности, которые ведут человека от бесплатного результата к подписке, разовой покупке, партнёрской транзакции или бесплатной конверсии с данными.</p>
<div class="kp"><div><b>{st['leaves']}</b><span>страниц сайта</span></div><div><b>{len(VALS)}</b><span>ценностей</span></div><div><b>{st['lk_atoms']}</b><span>частей ЛК размечено</span></div><div><b>{len(TXS)}</b><span>типов транзакций</span></div><div><b>{st['gap_none']}/{st['gap_partial']}/{st['gap_missing']}</b><span>страниц: ЛК принимает / частично / нет пары</span></div><div><b>{len(prop)}</b><span>предложений ЛК+</span></div></div></div>
{legend}
{svg_main}
<div class="panels">{p_v11}{p_acc}{p_gate}{p_tar}{p_v11q}{p_sum}{p_gap}{p_lk}{p_cab}{p_nav}{p_loc}{p_home}{p_paths}{p_prop}{p_crit}{p_q}</div>
<div class="foot">Источники: карта сайта v3.0 (docs/33-derevo-sajta.md), документ Саши «ЛК MainExperts как клуб» от 1 декабря 2026 и код прототипа v2; разметка 436 листьев и 296 частей ЛК выполнена в два независимых прохода с арбитражем. Транзакции и ценности — выводы сборки; цены, лимиты и баллы не утверждены.</div>"""
# высота: измеряем через браузер
from playwright.sync_api import sync_playwright
html_doc = lambda H: f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><style>{CSS.replace('{H}', str(H))}</style></head><body>{body}</body></html>"
tmp = os.path.join(os.path.dirname(OUT), "_poster.html")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(tmp, "w", encoding="utf-8").write(html_doc(1500))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": W, "height": 1200}); pg.set_default_timeout(0)
    pg.goto("file://" + tmp); pg.wait_for_timeout(800)
    h_px = pg.evaluate("document.documentElement.scrollHeight")
    h_mm = math.ceil(h_px / 96 * 25.4) + 2
    open(tmp, "w", encoding="utf-8").write(html_doc(h_mm))
    pg.goto("file://" + tmp); pg.wait_for_timeout(800)
    pg.pdf(path=OUT, width="1189mm", height=f"{h_mm}mm", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    b.close()
os.remove(tmp)
print(OUT, f"1189 × {h_mm} мм", round(os.path.getsize(OUT) / 1e6, 1), "МБ")
