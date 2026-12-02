#!/usr/bin/env python3
"""Документ «Онтология соответствия: карта сайта ↔ ценности ↔ личный кабинет ↔ транзакции» (PDF A4/A3 и Markdown).

Вход: docs/site-lk/{ontology,core,atoms,atom-mapping-flat,leaf-mapping-clean,mapping,proposals}.json, docs/site-tree/unified-ext.json.
Выход: vault/40-reports/2026-12-02-ontologiya-sajt-lk.pdf и docs/34-karta-sajt-lk.md.
Запуск: python3 scripts/build_site_lk_doc.py
"""
import html, json, os, re, subprocess, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
O, CORE, ATOMS, AREC, LEAF, AGG, UNI = L("docs/site-lk/ontology.json"), L("docs/site-lk/core.json"), L("docs/site-lk/atoms.json"), L("docs/site-lk/atom-mapping-flat.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-lk/mapping.json"), L("docs/site-tree/unified-ext.json")
PROP = O["proposals"]
PDF = os.path.join(ROOT, "vault/40-reports/2026-12-02-ontologiya-sajt-lk.pdf"); MD = os.path.join(ROOT, "docs/34-karta-sajt-lk.md")
esc = lambda s: html.escape(str(s if s is not None else ""))
num = lambda v: f"{int(round(float(v))):,}".replace(",", " ")
def cut(s, n): s = str(s); return s if len(s) <= n else s[: n - 1].rstrip() + "…"
VAL = {v["id"]: v for v in O["values"]}; TXD = {t["id"]: t for t in O["tx"]}; BRD = L("docs/site-lk/demand-by-branch.json"); LV = {l["code"]: l for l in UNI["leaves"]}; BR = {b["code"]: b for b in O["branches"]}
AT = {a["id"]: a for a in ATOMS["atoms"]}; AR = {r["atom"]: r for r in AREC}; FUN = {f["id"]: f for f in O["functions"]}; SVC = {s["id"]: s for s in O["services"]}
WN = ATOMS["world_names"]; WORLD = ATOMS["world_of"]
def aname(a):
    x = AT[a]
    if x["kind"] == "action": return (x["labels"][0] if x.get("labels") else x["name"])
    return x["name"]
def home(a):
    x = AT[a]
    return x.get("world") or "root"
SEC = {s["slug"]: s for s in UNI["sections"]}
ROLE = {"discover": "найти тему", "answer": "бесплатный ответ", "tool": "инструмент", "convert": "точка перехода", "track": "состояние дела", "hand_off": "выход к оператору", "entry": "вход", "commit": "фиксация", "retention": "возврат", "social": "рекомендации", "supply": "сторона эксперта", "admin": "служебное"}
CLS = {"A": "Конверсия без оплаты", "B": "Платёж MainExperts", "C": "Платёж партнёру", "D": "Обязательный внешний платёж", "E": "Операция над оплаченным"}
PRIO = {"high": "высокий", "medium": "средний", "low": "низкий"}
GAP = {"none": "ЛК принимает", "lk_partial": "частично", "lk_missing": "пары в ЛК нет"}
KIND = {"proposed": "предложено", "screen": "экран", "sheet": "лист", "action": "действие", "rule": "правило", "entity": "сущность", "module": "модуль"}

# ====================================================================== вспомогательное
sections = []
def sec(title, body, wide=False, sid=None):
    sid = sid or f"s{len(sections)}"; sections.append((sid, title))
    return f'<section class="part{" wide" if wide else ""}" id="{sid}"><h1>{esc(title)}</h1>{body}</section>'
def table(heads, rows, nums=()):
    th = "".join(f'<th class="{"n" if i in nums else ""}">{esc(h)}</th>' for i, h in enumerate(heads))
    tr = "".join("<tr>" + "".join(f'<td class="{"n" if i in nums else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"
def chips(txs): return " ".join(f'<span class="chip c{t[0]}">{t}</span>' for t in sorted(set(txs)))
def kpis(items): return '<div class="kpis">' + "".join(f'<div class="kpi"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for k, v in items) + "</div>"
md = []
def mdt(heads, rows): md.append("| " + " | ".join(heads) + " |\n|" + "---|" * len(heads) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |" for r in rows) + "\n")

st = O["stats"]; parts = []
# ---------------------------------------------------------------------- титул
cover = f"""<section class="cover"><div class="brand">MainExperts</div><div class="ver">Версия {O["version"]} · {O["date"]} года · проект соответствия, редакция по решениям прототипа</div>
<h1>Онтология соответствия: сайт, ценности, личный кабинет, <em>транзакции</em></h1>
<p class="lead">Как задачи и ценности карты сайта находят пару в личном кабинете клуба и приводят к подписке, разовой покупке, партнёрской транзакции или бесплатной конверсии с данными. Основа: карта сайта v3.0 (436 страниц), документ Саши «ЛК MainExperts как клуб» и код прототипа v2 (87 экранов, 53 листа, 156 действий).</p>
{kpis([("страниц сайта", st["leaves"]), ("ценностей", len(O["values"])), ("частей ЛК", st["lk_atoms"]), ("типов транзакций", len(O["tx"])), ("предложений ЛК+", len(PROP))])}
<div class="toc" id="toc">__TOC__</div></section>"""

# ---------------------------------------------------------------------- 1 метод
b1 = f"""<p class="lead">Задача — связать карту сайта (слева) и личный кабинет (справа) через ценности, которые приводят к транзакциям, и разложить кабинет на неделимые части.</p>
<h2>1.1. Что сделано</h2>
{table(["Шаг","Результат"],[
 ["Разбор документа Саши и кода прототипа", f"{st['screens']} экранов, {st['sheets']} листа, {st['actions']} действия, {st['entities']} сущностей, 67 функций, 15 задач семьи в 6 циклах, 11 задач эксперта, 4 тарифа, 30 решений, 17 открытых вопросов"],
 ["Реестр ценностей и транзакций", f"{len(O['values'])} ценностей в 13 доменах; {len(O['tx'])} типов транзакций в 5 классовх по получателю денег"],
 ["Разметка страниц сайта", f"{st['leaves']} листьев по ценности, роли, функциям ЛК и транзакциям; два независимых прохода, арбитраж 285 спорных"],
 ["Разметка частей ЛК", f"{st['lk_atoms']} частей (экраны, листы, действия); два прохода, арбитраж 116 спорных"],
 ["Предложения ЛК+", f"{len(PROP)} предложений по недостающим частям и улучшениям после двух независимых критиков и слияния дублей"]])}
<h2>1.2. Что хотел сказать документ Саши</h2>
<ul><li>ЛК устроен как приложение клуба по подписке; главный пользователь — семья, которая уже платит и вернулась. Цель: удерживать клиента, за которого уже заплатили (LTV), поднимать чек и получать приглашения друзей.</li>
<li>Портал поиска обучения становится разделом «Обучение» внутри ЛК. Навигация по образцу Careem: пять вкладок корня, каждый сервис — свой мир с кнопкой «← Главная».</li>
<li>Работа семьи описана реестром из 15 задач в 6 циклах ценности; цикл равен транзакции с началом, серединой и концом. У эксперта 11 задач в 4 циклах.</li>
<li>Всё неутверждённое (цены, лимиты, баллы, состав пакетов) помечено вопросом; 17 открытых вопросов перечислены в документе.</li></ul>
<h2>1.3. Метод и ограничения</h2>
<p>Разметка выполнена агентами в два независимых прохода с разным фокусом (ценность, транзакция) и арбитражем расхождений; предложения прошли двух независимых критиков и слияние дублей. Это проект соответствия: ценности и классы транзакций — выводы сборки, а не утверждённая архитектура. Цены, лимиты и баллы не утверждены. Центральная гипотеза «скрининг ведёт к покупке диагностики» не проверена; предложения, зависящие от неё, помечены. Выборочной ручной проверки разметки не проводилось.</p>"""
parts.append(sec("1. Назначение, метод и ограничения", b1))
md.append("# Онтология соответствия: сайт, ценности, личный кабинет, транзакции\n\nВерсия 1.1 от 2 декабря 2026 (редакция по решениям прототипа: разделы 16–19 заменяют часть решений Саши; остальные разделы без изменений от 1.0). Проект соответствия карты сайта v3.0 (`docs/33-derevo-sajta.md`) и личного кабинета клуба (документ Саши от 1 декабря 2026 и код прототипа v2). Данные — `docs/site-lk/` (`ontology.json`, `leaf-mapping.csv`, `atom-mapping-flat.json`, `atoms.json`, `proposals.json`); карта на одном листе — `vault/40-reports/2026-12-02-karta-sajt-lk-A0.pdf`.\n\nРазметка: **известно** — из документа Саши, кода прототипа и карты сайта; **вывод** — ценности, классы транзакций и разметка соответствия (две независимые оценки с арбитражем); **гипотеза** — пути конверсии и предложения ЛК+; **пробел** — цены, лимиты, баллы, состав пакетов.\n")

# ---------------------------------------------------------------------- 2 онтология
LAY = '<div class="flow"><div><b>Страница сайта</b>лист карты: 499, тип CAT, CARD, GUIDE, HAND, REG, CHECK, CALC, CMP, FLOW, PLAN, TRACK</div><i>→</i><div><b>Ценность</b>результат для человека: 32 в 13 доменах</div><i>→</i><div><b>Часть ЛК</b>экран, лист, действие; функция F; задача T, E</div><i>→</i><div><b>Транзакция</b>A без оплаты; B платёж MainExperts; C партнёру; D внешний</div></div>'
REL = [("Страница сайта","приносит","Ценность","Одна основная ценность; смежные в списке (до двух)"), ("Ценность","принимается","Частью ЛК","Часть ЛК даёт тот же результат или следующий шаг; пары может не быть"),
       ("Часть ЛК","запускает","Транзакцию","Навигация транзакции не создаёт; фиксирует результат или платёж действие"), ("Транзакция","имеет","Получателя денег","MainExperts, партнёр или организация и государство; не смешивать"),
       ("Страница сайта","ведёт к","Функции ЛК","Если ценность принимается частично, пара частичная"), ("Раздел кабинета сайта","соответствует","Частям ЛК","13 разделов; три не имеют пары"),
       ("Предложение ЛК+","закрывает","Пробел","Пробел — страница без пары или замечание к существующей части")]
UNITS = [("Мир","Корень, Профориентация, Обучение, Эксперты, Курсы, Афиша, Эксперт, Гость, Подросток","9"), ("Экран (screen)","Одно состояние интерфейса с названием и вкладкой", "87"), ("Лист (sheet)","Нижний лист поверх экрана: выбор, оплата, настройка", "53"),
         ("Действие (action)","Кнопка: переход, открытие листа, фиксация результата, платёж, служебное", "156"), ("Сущность (entity)","Данные, которые модель держит в памяти: участник семьи, подписка, программа, заявка, запись, платёж…", "17"),
         ("Функция (F)","Возможность для пользователя из реестра Саши", "67"), ("Задача (T, E)","Цикл ценности: начало, середина, конец; T у родителя, E у эксперта", "26")]
ak = ATOMS["action_kinds"]
b2 = f"""<p class="lead">Модель разводит четыре слоя, чтобы изменение одного не ломало другие: страницы сайта, ценности, части ЛК и транзакции.</p>{LAY}
<h2>2.1. Отношения</h2>{table(["Откуда","Отношение","Куда","Ограничение"],[[esc(x) for x in r] for r in REL])}
<h2>2.2. Неделимые части ЛК</h2>{table(["Часть","Что это","Число"],[[esc(a),esc(b),c] for a,b,c in UNITS],nums=(2,))}
<h2>2.3. Действия ЛК по типу</h2>{table(["Тип","Что делает","Действий"],[["navigate","Только переход на экран",ak.get("navigate",0)],["open_sheet","Открывает нижний лист",ak.get("open_sheet",0)],["commit_free","Фиксирует результат без оплаты",ak.get("commit_free",0)],["commit_paid","Фиксирует платёж или трату баллов",ak.get("commit_paid",0)],["state","Меняет состояние интерфейса",ak.get("state",0)],["system","Служебное",ak.get("system",0)]],nums=(2,))}
<h2>2.4. Классы транзакций</h2>{table(["Код","Название","Класс","Получатель денег","Доход MainExperts","Повторяемость","Страниц сайта","Частей ЛК"],[[t["id"],esc(t["name"]),esc(t["cls_name"]),esc(t["payee"]),esc(t["rev"]),esc(t["recur"]),t["site_leaves"],t["lk_atoms"]] for t in O["tx"]],nums=(6,7))}"""
parts.append(sec("2. Онтология: слои, отношения, неделимые части", b2))
md.append("## 2. Онтология\n\nСлои: страница сайта → ценность → часть ЛК → транзакция. Классы транзакций по получателю денег: A — конверсия без оплаты, B — платёж MainExperts, C — платёж партнёру, D — обязательный внешний платёж (платформа не получатель).\n")
mdt(["Код", "Название", "Класс", "Получатель", "Страниц сайта", "Частей ЛК"], [[t["id"], t["name"], t["cls_name"], t["payee"], t["site_leaves"], t["lk_atoms"]] for t in O["tx"]])

# ---------------------------------------------------------------------- 3 дерево ценностей
leaves_by_val = defaultdict(list)
for c, r in LEAF.items(): leaves_by_val[r["value"]].append(c)
atoms_by_val = defaultdict(list)
for a, r in AR.items(): atoms_by_val[r["value"]].append(a)
props_by_val = defaultdict(list)
for p in PROP: props_by_val[p["value"]].append(p)
vb = ""; doms = []
for v in O["values"]:
    if v["domain"] not in doms: doms.append(v["domain"])
for d in doms:
    vs = [v for v in O["values"] if v["domain"] == d]
    vb += f'<h2>{d} · {esc(vs[0]["domain_name"])}</h2>'
    md.append(f"\n### {d} · {vs[0]['domain_name']}\n")
    for v in vs:
        lv = sorted(leaves_by_val.get(v["id"], []), key=lambda c: c)
        at = atoms_by_val.get(v["id"], [])
        br = Counter(LV[c]["branch"] for c in lv)
        gp = Counter(LEAF[c]["gap"] for c in lv)
        fl = v["lk_functions"]
        sv = v["lk_services"]
        txs = sorted(set(v["tx_site"]) | set(v["tx_lk"]) | set(v["tx_registry"]))
        scr = [a for a in at if AT[a]["kind"] == "screen"][:6]; act = [a for a in at if AT[a]["kind"] == "action"][:6]
        site_html = (f'<p><b>{len(lv)}</b> стр. сайта; ветви: ' + ", ".join(f"{b} ({n})" for b, n in br.most_common(6)) + (f". Покрытие: принимает {gp.get('none',0)}, частично {gp.get('lk_partial',0)}, нет пары {gp.get('lk_missing',0)}." if lv else "") + "</p>" if lv else "<p class='mut'>Страниц сайта нет: ценность существует только в ЛК.</p>")
        site_html += "<ul>" + "".join(f"<li><b>{c}</b> {esc(cut(LV[c]['name'], 48))} <span class='mut'>[{LV[c]['type']}]</span></li>" for c in lv[:7]) + "</ul>"
        lk_html = (f'<p><b>{len(at)}</b> частей ЛК: экранов {v["lk_screens"]}, листов {v["lk_sheets"]}, действий {v["lk_actions"]}; сервисы: ' + (", ".join(f"{s}" for s in sv) or "—") + ".</p>") if at or fl else "<p class='mut'>Частей ЛК нет: ценность сайта не принимается в кабинете.</p>"
        lk_html += "<ul>" + "".join(f"<li><b>{f}</b> {esc(cut(FUN[f]['name'], 46))}</li>" for f in list(fl)[:5]) + "".join(f"<li>{esc(AT[a]['id'])} · {esc(cut(aname(a), 40))}</li>" for a in scr[:3]) + "</ul>"
        tx_html = f"<p>{chips(txs)}</p><ul>" + "".join(f"<li><b>{t}</b> {esc(TXD[t]['name'])}: сайт {v['tx_site'].get(t,0)}, ЛК {v['tx_lk'].get(t,0)}</li>" for t in txs[:6]) + "</ul>"
        imp = "".join(f"<li>{esc(cut(i['text'], 190))}</li>" for i in v["improvements"][:3])
        pr = "".join(f"<li><b>{esc(cut(p['name'], 60))}</b> <span class='mut'>[{KIND.get(p['kind'], p['kind'])}, {PRIO.get(p['priority'], p['priority'])}]</span></li>" for p in props_by_val.get(v["id"], [])[:5])
        vb += f'<div class="vblock"><div class="vh"><span class="vid">{v["id"]}</span> {esc(v["name"])} {chips(txs)}</div><p class="vr">{esc(v["result"])}</p><div class="v3"><div class="vc"><h4>Сайт</h4>{site_html}</div><div class="vc"><h4>Личный кабинет</h4>{lk_html}</div><div class="vc"><h4>Транзакции</h4>{tx_html}</div></div>' + (f'<div class="vx"><b>Замечания к ЛК</b><ul>{imp}</ul></div>' if imp else "") + (f'<div class="vx"><b>Предложения ЛК+</b><ul>{pr}</ul></div>' if pr else "") + "</div>"
        md.append(f"#### {v['id']} · {v['name']}\n\n{v['result']}.\n\n- Сайт: {len(lv)} стр.; ветви: {', '.join(f'{b} ({n})' for b, n in br.most_common(5)) or '—'}; пробелы: принимает {gp.get('none',0)}, частично {gp.get('lk_partial',0)}, нет пары {gp.get('lk_missing',0)}.\n- ЛК: {len(at)} частей (экранов {v['lk_screens']}, листов {v['lk_sheets']}, действий {v['lk_actions']}); функции: {', '.join(list(fl)[:8]) or '—'}.\n- Транзакции: {', '.join(f'{t} (сайт {v['tx_site'].get(t,0)}, ЛК {v['tx_lk'].get(t,0)})' for t in txs) or '—'}.\n" + "".join(f"- Предложение ЛК+: {p['name']} [{p['kind']}, {p['priority']}]\n" for p in props_by_val.get(v['id'], [])[:5]) + "\n")
parts.append(sec("3. Дерево ценностей: сайт, кабинет, транзакции", f'<p class="lead">Корень — ценности платформы, сгруппированные в 13 доменов. У каждой ценности три ветви: страницы сайта, части кабинета, транзакции; ниже замечания к ЛК и предложения. Пунктирные случаи: ценность есть только на сайте или только в ЛК.</p>' + vb))

# ---------------------------------------------------------------------- 4 матрицы (wide)
tv = {}
for v in O["values"]:
    tv[v["id"]] = Counter(v["tx_site"]) + Counter(v["tx_lk"])
txids = [t["id"] for t in O["tx"]]
mx = max([n for c in tv.values() for n in c.values()] + [1])
def heat(n):
    if not n: return ""
    op = .14 + .76 * (n / mx) ** .5
    return f'<span style="display:block;background:rgba(43,78,172,{op:.2f});color:{"#fff" if op>.5 else "#1b2a4a"};padding:.5mm 1.2mm;border-radius:1mm;text-align:right">{n}</span>'
mrows = [[f"<b>{v['id']}</b> {esc(cut(v['name'], 46))}"] + [heat(tv[v["id"]].get(t, 0)) for t in txids] for v in O["values"]]
st_rows = []
for s in O["services"]:
    sx = AGG["service_tx"].get(s["id"], {})
    st_rows.append([f"<b>{s['id']}</b> {esc(s['name'])}"] + [heat(sx.get(t, 0)) for t in txids])
b4 = f"""<p class="lead">Ценность × транзакция: сколько страниц сайта и частей ЛК связывают ценность с каждым типом транзакции. Заливка пропорциональна числу.</p>
<h2>4.1. Ценность × транзакция</h2>{table(["Ценность"]+txids,mrows,nums=tuple(range(1,len(txids)+1)))}
<h2>4.2. Сервис ЛК × транзакция (по страницам сайта, ведущим в сервис)</h2>{table(["Сервис ЛК"]+txids,st_rows,nums=tuple(range(1,len(txids)+1)))}"""
parts.append(sec("4. Матрицы: ценность и сервис × транзакция", b4, wide=True))
md.append("\n## 4. Матрица ценность × транзакция\n")
mdt(["Ценность"] + txids, [[f"{v['id']} {v['name']}"] + [tv[v['id']].get(t, 0) or "" for t in txids] for v in O["values"]])

# ---------------------------------------------------------------------- 5 ветви сайта (wide)
brow = []
for b in O["branches"]:
    g = b["gap"]; tot = max(1, sum(g.values()))
    bar = f'<span class="gb"><i style="width:{100*g.get("none",0)/tot:.0f}%;background:#2b4eac"></i><i style="width:{100*g.get("lk_partial",0)/tot:.0f}%;background:#9bb3e8"></i><i style="width:{100*g.get("lk_missing",0)/tot:.0f}%;background:#e4572e"></i></span>'
    top = ", ".join(f"{v} ({n})" for v, n in list(b["values"].items())[:4])
    txs = ", ".join(f"{t} {n}" for t, n in sorted(b["tx"].items(), key=lambda x: -x[1])[:5])
    mk = sorted({{"RU": "РФ", "AE": "ОАЭ", "US": "США"}.get(x["cc"], x["cc"]) for l2 in LV.values() if l2["branch"] == b["code"] for x in l2["countries"]}); main3 = [m for m in ("РФ", "ОАЭ", "США") if m in mk]; mkc = main3 + ([f"+{len(mk) - len(main3)}"] if len(mk) > len(main3) else [])
    brow.append([f"<b>{b['code']}</b>", esc(b["name"]), esc(SEC[b["section"]]["name"]), b["leaves"], top, txs, bar, f"{g.get('none',0)} / {g.get('lk_partial',0)} / {g.get('lk_missing',0)}", " ".join(mkc), (f'{BRD["queries"][b["code"]]["share"]} ± {BRD["queries"][b["code"]]["ci"]}' if b["code"] in BRD["queries"] else "не размечено")])

mkn = {"RU_YA": "РФ, Яндекс", "RU_G": "РФ, Google", "CIS": "СНГ без РФ", "MENA": "MENA", "US": "США"}
rows5 = [[f"<b>{b['code']}</b> {esc(cut(b['name'], 40))}", f"≈ {num(BRD['queries'][b['code']]['queries'])}", f"{BRD['queries'][b['code']]['share']} ± {BRD['queries'][b['code']]['ci']}"] + [f"{BRD['volume_by_market'][m]['shares'][b['code']][0]} ± {BRD['volume_by_market'][m]['shares'][b['code']][1]}" for m in mkn] for b in O["branches"] if b["code"] in BRD["queries"]]
rows5 += [[f"<b>{k}</b> {n}", f"≈ {num(BRD['queries'][k]['queries'])}", f"{BRD['queries'][k]['share']} ± {BRD['queries'][k]['ci']}"] + [f"{BRD['volume_by_market'][m]['shares'][k][0]} ± {BRD['volume_by_market'][m]['shares'][k][1]}" for m in mkn] for k, n in (("ORG", "названия организаций"), ("OTH", "образование, но вне ветвей"), ("X", "не про образование и неясно"))]
dist5 = f"<h2>5.1. Распределение {num(BRD['total_queries'])} запросов корпуса по ветвям</h2><p>Доля по числу строк корпуса (фраза × рынок × поисковик) оценена по равномерной выборке {num(BRD['uniform_sample'])} строк; объём по рынкам — по выборке с вероятностью, пропорциональной объёму (по 1 500 выпадений на рынок). Разметка по 27 ветвям и трём внешним меткам: два независимых прохода и арбитраж, согласие {BRD['agreement']*100:.1f}% ({BRD['disputed']} спорных из {num(BRD['labelled'])}). Интервал 95%. Корпус на 57% — Россия (Яндекс 34,5%, Google 22,6%), США 14,5%, прочие страны 26,7%, MENA 1,6% и СНГ без России 0,1%: поэтому доля запросов — это структура корпуса, а не рынка; для рынков смотрите столбцы объёма.</p>" + table(["Ветвь или метка", "Запросов, ≈", "Доля запросов, %"] + [f"Объём: {mkn[m]}, %" for m in mkn], rows5, nums=(1, 2, 3, 4, 5, 6, 7))
parts.append(sec("5. Ветви сайта → ценности → покрытие в ЛК", '<p class="lead">27 ветвей карты сайта: какие ценности они приносят, к каким транзакциям ведут и как принимаются в ЛК. Полоса: синяя — принимает, голубая — частично, оранжевая — пары нет.</p>' + table(["Код", "Ветвь", "Раздел", "Стр.", "Основные ценности", "Транзакции", "Покрытие", "Принимает / частично / нет", "Рынки", "Запросов корпуса, %"], brow, nums=(3,)) + dist5, wide=True))
md.append("\n## 5. Ветви сайта и покрытие\n")
mdt(["Код", "Ветвь", "Стр.", "Ценности", "Принимает/частично/нет"], [[b["code"], b["name"], b["leaves"], ", ".join(f"{v} ({n})" for v, n in list(b["values"].items())[:4]), f"{b['gap'].get('none',0)}/{b['gap'].get('lk_partial',0)}/{b['gap'].get('lk_missing',0)}"] for b in O["branches"]])

# ---------------------------------------------------------------------- 6 части ЛК по мирам (wide)
wb = ""
md.append("\n## 6. Неделимые части ЛК\n\nПолный реестр: `docs/site-lk/atom-mapping-flat.json` и `docs/site-lk/atoms.json`.\n")
for w, name in WN.items():
    ids = [a for a in AR if home(a) == w and AT[a]["kind"] != "entity"]
    if not ids: continue
    rows = []
    for k in ("screen", "sheet", "action", "proposed"):
        for a in sorted([x for x in ids if AT[x]["kind"] == k]):
            r = AR[a]
            rows.append([KIND[k], f"<small>{esc(a.split(':',1)[1])}</small>", esc(cut(aname(a), 46)), r["value"], ROLE.get(r["role"], r["role"]), chips(r["tx"]), f"<small>{esc(', '.join(r['site'][:5]))}</small>", f"<small>{esc(cut(r.get('improve',''), 150))}</small>"])
    wb += f'<h2>{esc(name)} <span class="mut">({sum(1 for a in ids if AT[a]["kind"]=="screen")} экранов, {sum(1 for a in ids if AT[a]["kind"]=="sheet")} листов, {sum(1 for a in ids if AT[a]["kind"]=="action")} действий)</span></h2>' + table(["Часть", "Код", "Название", "Ценность", "Роль", "Транзакции", "Пара на сайте", "Замечание"], rows)
parts.append(sec("6. Неделимые части ЛК по мирам", '<p class="lead">Части прототипа v2 (296: экраны, листы и действия по мирам) и 23 предложенных частей по созвону 02.12 и прототипу v3.3; для каждой — ценность, роль, транзакции, пара на сайте и замечание.</p>' + wb, wide=True))

# ---------------------------------------------------------------------- 7 кабинет сайта
cab = O["cabinet_site"]
def verdict(n): return "нет пары" if n == 0 else ("частично" if n < 8 else "есть")
crow = []
for c in cab:
    sm = ", ".join(f"{a.split(':',1)[1]}" for a in c["sample"][:5])
    crow.append([f"<b>{esc(c['name'])}</b><br><small>{esc(c['id'])}</small>", esc(c["dyn"]), c["lk_atoms"], verdict(c["lk_atoms"]), f"<small>{esc(sm)}</small>"])
b7 = f"""<p class="lead">Кабинет сайта (`/account/`) содержит 13 разделов с состояниями объектов. Сопоставление с частями ЛК показывает, какие дела клиента ЛК уже ведёт и каких не хватает.</p>{table(["Раздел кабинета сайта","Динамика объекта","Частей ЛК","Итог","Примеры частей"],crow,nums=(2,))}
<p>Нет пары: попытки оценки, дела о признании, дела о финансировании. Почти нет пары: варианты и офферы, разрешения на пребывание. Эти состояния на сайте ведут бесплатные страницы типа TRACK; в ЛК им соответствует только заявка в портале и статус «Ответ получен».</p>"""
parts.append(sec("7. Кабинет сайта и кабинет клуба", b7))
md.append("\n## 7. Кабинет сайта и ЛК\n")
mdt(["Раздел кабинета сайта", "Частей ЛК", "Итог"], [[c["name"], c["lk_atoms"], verdict(c["lk_atoms"])] for c in cab])

# ---------------------------------------------------------------------- 8 пути конверсии
SCEN = [("9.1 Поиск и поступление", ["Q06.02a", "Q04.01", "Q06.02b", "Q09.01", "Q09.02", "Q11.01", "Q11.06", "Q12.01"]),
        ("9.2 Бюджет и финансирование", ["Q14.01", "Q14.05", "Q14.06", "Q15.01", "Q15.02", "Q15.04", "Q14.07", "Q06.05"]),
        ("9.3 Оффер и въезд", ["Q12.01", "Q12.02", "Q12.09", "Q12.04a", "Q12.06", "Q16.02", "Q16.05", "Q16.09"]),
        ("9.4 Признание документа", ["Q13.01", "Q13.04", "Q13.08", "Q13.05a", "Q09.03", "Q09.02"]),
        ("9.5 От цели к маршруту", ["Q01.01", "Q01.03", "Q01.04", "Q01.05", "Q06.01", "Q06.04", "Q01.06"]),
        ("9.6 От учёбы к работе", ["Q19.01", "Q19.06", "Q19.04", "Q19.07", "Q22.05a", "Q22.07b"])]
sb = ""; md.append("\n## 8. Пути конверсии\n")
for name, codes in SCEN:
    rows = []
    for i, c in enumerate(codes, 1):
        r = LEAF[c]
        rows.append([i, f"<b>{c}</b>", esc(LV[c]["name"]), LV[c]["type"], r["value"], esc(", ".join(r["lk"][:4]) or "нет в ЛК"), chips(r["tx"]), esc(r.get("cta", "")), GAP[r["gap"]]])
    sb += f"<h2>{name}</h2>" + table(["Шаг", "Код", "Страница сайта", "Тип", "Ценность", "Функции ЛК", "Транзакции", "CTA", "ЛК"], rows)
    md.append(f"\n### {name}\n")
    mdt(["Шаг", "Код", "Страница", "Ценность", "ЛК", "Транзакции"], [[i, c, LV[c]["name"], LEAF[c]["value"], ", ".join(LEAF[c]["lk"][:3]) or "нет", ", ".join(LEAF[c]["tx"])] for i, c in enumerate(codes, 1)])
parts.append(sec("8. Пути конверсии: шесть сквозных сценариев сайта", '<p class="lead">Сценарии карты сайта прослежены по ценностям, функциям ЛК и транзакциям. Разрыв цепочки (нет в ЛК) показывает, где человек покидает ЛК или получает результат только на сайте.</p>' + sb, wide=True))

# ---------------------------------------------------------------------- 9 пробелы
gm = [c for c, r in LEAF.items() if r["gap"] == "lk_missing"]
bybr = defaultdict(list)
for c in gm: bybr[LV[c]["branch"]].append(c)
grows = [[f"<b>{b}</b> {esc(BR[b]['name'])}", len(cs), f"<small>{esc('; '.join(f'{c} {cut(LV[c][chr(110)+chr(97)+chr(109)+chr(101)], 34)}' for c in cs[:6]))}</small>"] for b, cs in sorted(bybr.items(), key=lambda x: -len(x[1]))]
nof = [v for v in O["values"] if v["lk_atoms"] == 0]; nos = [v for v in O["values"] if v["site_leaves"] == 0]
b9 = f"""<h2>9.1. Ценности сайта без частей ЛК</h2><p>{len(nof)} из {len(O['values'])} ценностей сайта не принимаются в кабинете: {', '.join(v['id'] for v in nof)}.</p>
{table(["Ценность","Название","Страниц сайта","Типичные транзакции"],[[v["id"],esc(v["name"]),v["site_leaves"],chips(list(v["tx_site"]))] for v in nof],nums=(2,))}
<h2>9.2. Ценности ЛК без страниц сайта</h2><p>{len(nos)} ценностей существуют только в кабинете (клубные механики, курсы, сторона эксперта): {', '.join(v['id'] for v in nos)}. Им нужен вход с сайта и объяснение, иначе человек не узнает о них до вступления.</p>
{table(["Ценность","Название","Частей ЛК"],[[v["id"],esc(v["name"]),v["lk_atoms"]] for v in nos],nums=(2,))}
<h2>9.3. Страницы сайта без пары в ЛК по ветвям ({len(gm)})</h2>{table(["Ветвь","Страниц без пары","Примеры"],grows,nums=(1,))}
<h2>9.4. Функции и задачи ЛК без пары на сайте</h2><p>{len(AGG['lk_functions_without_site'])} функций и {len(AGG['lk_tasks_without_site'])} задач не имеют страниц-ответов на сайте: {', '.join(AGG['lk_functions_without_site'])}.</p>"""
parts.append(sec("9. Пробелы: что не совпадает", b9))
md.append("\n## 9. Пробелы\n\n" + f"- Ценности сайта без частей ЛК ({len(nof)}): {', '.join(v['id'] + ' ' + v['name'] for v in nof)}.\n- Ценности ЛК без страниц сайта ({len(nos)}): {', '.join(v['id'] + ' ' + v['name'] for v in nos)}.\n- Страниц сайта без пары в ЛК: {len(gm)} из {st['leaves']}; частично: {st['gap_partial']}; принимает: {st['gap_none']}.\n- Функций ЛК без пары на сайте: {len(AGG['lk_functions_without_site'])}; задач: {len(AGG['lk_tasks_without_site'])}.\n")

# ---------------------------------------------------------------------- 10 предложения (wide)
prow = []
for i, p in enumerate(sorted(PROP, key=lambda p: ({"high": 0, "medium": 1, "low": 2}[p["priority"]], p["value"])), 1):
    prow.append([f"P{i:03d}", f"<b>{esc(p['name'])}</b>", KIND.get(p["kind"], p["kind"]), p["value"], f"<small>{esc(cut(p['summary'], 330))}</small>", f"<small>{esc(cut(p.get('free_first',''), 120))}</small>", f"<small>{esc(cut(p.get('trigger',''), 140))}</small>", chips(p["tx"]), f"<small>{esc(cut(p.get('payee',''), 50))}</small>", PRIO[p["priority"]] + ("; ставка" if p.get("depends_on_bet") else ""), f"<small>{esc(cut(p.get('risks',''), 140))}</small>"])
parts.append(sec("10. Предложения ЛК+: недостающие части и улучшения", f'<p class="lead">{len(PROP)} предложений после двух независимых критиков и слияния дублей. «Ставка» — предложение опирается на непроверенную гипотезу. Цены и лимиты не названы намеренно.</p>' + table(["№", "Предложение", "Тип", "Ценность", "Что делает", "Бесплатно до платного", "Когда платное", "Транзакции", "Получатель", "Приоритет", "Риски"], prow), wide=True))
md.append("\n## 10. Предложения ЛК+\n")
mdt(["Предложение", "Тип", "Ценность", "Приоритет", "Транзакции", "Что делает"], [[p["name"], p["kind"], p["value"], p["priority"], ", ".join(p["tx"]), cut(p["summary"], 260)] for p in sorted(PROP, key=lambda p: ({"high": 0, "medium": 1, "low": 2}[p["priority"]], p["value"]))])

# ---------------------------------------------------------------------- 11 главная и навигация
H = L("docs/site-lk/home.json")
STH = {x["id"]: x for x in H["states"]}
MENU = L("docs/site-lk/menu.json"); DEM = L("docs/site-lk/demand-by-market.json"); LOC = L("docs/site-lk/local-leaves.json")
MKS = {"RU_YA": "РФ, Яндекс", "RU_G": "РФ, Google", "CIS": "СНГ без РФ", "MENA": "MENA", "US": "США"}
b11n = f"""<p class="lead">Модель меню по образцу Careem, который показал Максим: на корне четыре постоянных места, в сервисе нижнее меню меняется. Сервисы и вкладки выведены из потребностей карты сайта и привязаны к ветвям; порядок плиток на главной зависит от рынка.</p>
<h2>11.1. Модель меню</h2><p>{esc(MENU['principle'])}</p>{table(["Слой","Роль","Состав","Замечание"],[[f"<b>{esc(n['name'])}</b>",esc(n['role']),"<ul>"+"".join(f"<li>{esc(i)}</li>" for i in n['items'])+"</ul>",f"<small>{esc(n['note'])}</small>"] for n in H["nav_layers"]])}
<h2>11.2. Сервисы, вкладки и вес по рынкам</h2><p>Вес — доля объёма запросов рынка, отнесённая к сервису; для «Найти и сравнить» включены запросы по названию организации. «—» — сервис существует только в ЛК. Страницы — ветви карты, привязанные к вкладке.</p>
{table(["Сервис","Нижнее меню","Вкладки: страниц · платных · без пары"]+[MKS[m] for m in MKS]+["Фаза"],[[f"<b>{esc(s['id'])}</b> {esc(s['name'])}",esc(" · ".join(s['menu'])),"<br>".join(f"{esc(t['name'])}: {t['leaves']} · {t['paid']} · {t['no_pair']}" for t in s['tabs'])]+[("—" if s['weights'][m] is None else s['weights'][m]) for m in MKS]+[s['phase']] for s in MENU['services']],nums=(3,4,5,6,7,8))}
<h2>11.3. Порядок плиток на главной по рынку</h2>{table(["Рынок","Порядок сервисов слева направо, сверху вниз"],[[MKS[m]," → ".join(next(x['name'] for x in MENU['services'] if x['id']==i) for i in MENU['tile_order'][m])] for m in MKS])}
<h2>11.4. Спрос по рынкам: два прохода разметки с арбитражем</h2><p>Согласие двух проходов: {DEM['agreement']['by_phrases']*100:.1f}% фраз ({DEM['agreement']['by_weight']*100:.1f}% по объёму); {DEM['agreement']['disputed']} расхождений решил третий проход. Выборка с вероятностью, пропорциональной объёму: по 600 выпадений на рынок. Интервал 95%. Прежние доли по фразам США сняты как недостоверные: они считались по 167 страницам из 436.</p>
{table(["Метка"]+[MKS[m] for m in MKS],[[esc(DEM['labels'][k])]+[f"{DEM['shares'][m]['shares'][k][0]} ± {DEM['shares'][m]['shares'][k][1]}" for m in MKS] for k in DEM['labels']],nums=(1,2,3,4,5))}
<p>Ограничения: {'; '.join(esc(x) for x in DEM['limits'])}.</p>
<h2>11.5. Потребности карты и место в меню</h2>{table(["Группа","Потребность","Страниц","Без пары в ЛК","Платных","Место в меню","Основание"],[[g['id'],esc(g['name']),g['leaves'],g['no_pair'],g['paid_pages'],esc(g['place']),f"<small>{esc(g['why'])}</small>"] for g in H["need_groups"]],nums=(2,3,4))}
<h2>11.6. Что было и куда делось</h2>{table(["Было в прототипе v2","Куда идёт"],[[esc(m['item']),esc(m['where'])] for m in H["nav_moved"]])}
<h2>11.7. Слои главной</h2>{table(["Слой","Название","Смысл"],[[l['id'],f"<b>{esc(l['name'])}</b>",esc(l['text'])] for l in H["layers"]])}
<h2>11.8. Состояния клиента и что показывает главная</h2>{table(["Состояние","Кто","Условие","L1: дальше по делу","L3: оффер","Транзакции оффера","Платное","Запрещено","Ставка"],[[f"<b>{s['id']}</b> {esc(s['name'])}",esc(s['who']),f"<small>{esc(s['cond'])}</small>",esc(s['l1']),esc(s['offer']),chips(s['offer_tx']),esc(s['paid']),f"<small>{esc(s['ban'])}</small>","да" if s.get('bet') else ""] for s in H["states"]])}
<h2>11.9. Правила выбора оффера</h2>{table(["Код","Правило","Содержание"],[[r['id'],f"<b>{esc(r['name'])}</b>",esc(r['text'])] for r in H["rules"]])}
<h2>11.10. Корзина</h2><p>Корзина — четвёртое постоянное место корневого меню и последнее в меню каждого сервиса (как у Careem): одна на все сервисы. Она оправдана, когда у клиента несколько разовых покупок (курс, разбор, пакет); пока цены не утверждены, она пуста по сути.</p>{table(["Код","Правило","Содержание"],[[r['id'],f"<b>{esc(r['name'])}</b>",esc(r['text'])] for r in H["cart_rules"]])}
<h2>11.11. Метрики главной</h2>{table(["Код","Метрика","Определение","Роль"],[[m['id'],f"<b>{esc(m['name'])}</b>",esc(m['text']),esc(m['kind'])] for m in H["metrics"]])}"""
PM = H["proposal_map"]; onhome = [m for m in PM if m["surface"] != "none"]
from collections import Counter as _C
sc = _C(m["surface"] for m in PM)
srt = {"L1": 0, "L2": 1, "L3": 2, "L4": 3}
prows = [[f"<b>{esc(cut(m['name'], 58))}</b>", m["surface"], esc(", ".join(m["states"])), f"<small>{esc(cut(m['role'], 120))}</small>", chips(m["tx"]), esc(m["free_paid"]), "ставка" if m["bet"] else "", f"<small>{esc(cut(m['conflict'], 130))}</small>"] for m in sorted(onhome, key=lambda m: (srt[m["surface"]], m["value"]))]
b11n += f"<h2>11.12. Какие предложения ЛК+ выходят на главную ({len(onhome)} из {len(PM)})</h2><p>Слои: L1 — {sc.get('L1',0)}, L2 — {sc.get('L2',0)}, L3 — {sc.get('L3',0)}, L4 — {sc.get('L4',0)}; остальные {sc.get('none',0)} живут внутри разделов. На главную вышли только те, что отвечают на конверсионный запрос при входе; разметка выполнена агентами без второго прохода.</p>" + table(["Предложение","Слой","Состояния","Что видно на главной","Транзакции","Бесплатно / платно","Ставка","Конфликт"], prows)

LOCK = {"RU": "РФ", "CIS": "СНГ", "MENA": "MENA"}
b11n += f"<h2>11.13. Метки рынка: национальные онтологии и кандидаты из корпуса</h2><p>У каждой страницы карты есть метки стран, где страница найдена в национальных онтологиях: РФ — {sum(1 for l in LV.values() if any(c['cc']=='RU' for c in l['countries']))} страниц, ОАЭ — {sum(1 for l in LV.values() if any(c['cc']=='AE' for c in l['countries']))}, США — {sum(1 for l in LV.values() if any(c['cc']=='US' for c in l['countries']))}. Для остальных стран СНГ и MENA национальных онтологий нет. Ветви K-12 (N01–N04) сохранены и размечены рынками. Ниже {len(LOC)} кандидатов в новые страницы, найденных по фразам корпуса: не внесены в карту, проверены одним проходом; объём — сумма указанных фраз-свидетельств.</p>" + table(["Рынок","Кандидат","Ветвь","Тип","Объём","Страны","Фразы-основания"], [[LOCK[c['market']], f"<b>{esc(c['name'])}</b>", esc(c['branch']), "общая тема" if c.get('kind')=='gap' else "локальная", num(c.get('total_volume',0)), esc(', '.join(c.get('countries',[]))), f"<small>{esc('; '.join(c.get('evidence',[])[:4]))}</small>"] for c in sorted(LOC, key=lambda c:(c['market'], -c.get('total_volume',0)))], nums=(4,))
parts.append(sec("11. Главная как витрина конверсий и навигация", b11n, wide=True))
md.append("\n## 11. Главная и навигация\n\nМеню по образцу Careem: корень — Главная · Активность · Корзина · Профиль; в сервисе — Главная · две вкладки · Корзина. 12 сервисов выведены из потребностей карты, порядок плиток зависит от рынка. Полные таблицы — в PDF; данные — `docs/site-lk/menu.json`, `home.json`, `demand-by-market.json`, `local-leaves.json`.\n")
mdt(["Группа", "Потребность", "Страниц", "Спрос, %", "Место в меню"], [[g["id"], g["name"], g["leaves"], g["demand"], g["place"]] for g in H["need_groups"]])
mdt(["Состояние", "L1", "Оффер", "Платное"], [[f"{s['id']} {s['name']}", s["l1"], s["offer"], s["paid"]] for s in H["states"]])
mdt(["Правило", "Содержание"], [[f"{r['id']} {r['name']}", r["text"]] for r in H["rules"]])
mdt(["Предложение", "Слой", "Состояния"], [[m["name"], m["surface"], ", ".join(m["states"])] for m in onhome])

# ---------------------------------------------------------------------- 11 критика
CRITIQUE = [("Названия тестов", "Big Five и RIASEC показаны клиентам открыто. Лицензии нет, по правилу проекта нужны рабочие названия.", "высокая"),
 ("Отзывы эксперта", "В задачах эксперта есть «ответить на отзыв», хотя текстовых отзывов нет (D-26).", "средняя"),
 ("Тариф «Старт» и закрытый клуб", "Старт назван бесплатным, но вход по коду приглашения (D-16): гость без кода упирается в вход перед ключевым действием.", "высокая"),
 ("Подача заявки", "Подача заявки требует вступления в клуб перед простым переходом на сайт вуза; на сайте это бесплатный выход к оператору, лишнее трение.", "высокая"),
 ("Сроки подачи для гостя", "На сайте сроки скрыты от гостя по матрице v9, в ЛК гость их видит в выдаче: правила не совпадают.", "средняя"),
 ("Скрининг без входа", "Скрининг в ЛК доступен после входа; как вход в воронку он должен быть доступен гостю без регистрации.", "средняя"),
 ("Нет «Дел»", "Финансирование, признание, виза, жильё и экзамены есть на сайте, но не имеют состояний в ЛК.", "высокая"),
 ("Центральная гипотеза", "Пакеты профориентации и разбор опираются на непроверенную гипотезу скрининга.", "высокая"),
 ("Цены и баллы", "Цены, лимиты и баллы не утверждены; монетизацию клуба нельзя оценить, пока открыты вопросы 1–10.", "высокая"),
 ("Панорамное соответствие", f"Только {st['gap_none']} страниц сайта из {st['leaves']} полностью принимаются в ЛК; клуб покрывает путь «профориентация → подбор → заявка → эксперт», но не деньги, документы, визу, жильё и школы.", "высокая")]
b11 = f'<p class="lead">Критика прототипа Саши относительно правил проекта и карты сайта: что не совпадает и чем это опасно.</p>' + table(["Тема", "Замечание", "Серьёзность"], [[f"<b>{esc(a)}</b>", esc(b), c] for a, b, c in CRITIQUE])
parts.append(sec("12. Замечания к прототипу ЛК", b11))
md.append("\n## 12. Замечания к прототипу\n")
mdt(["Тема", "Замечание", "Серьёзность"], [[a, b, c] for a, b, c in CRITIQUE])

# ---------------------------------------------------------------------- 12 вопросы
b12 = '<p class="lead">Открытые вопросы документа Саши (17) блокируют оценку монетизации; ниже они дополнены связью с ценностями.</p>' + table(["№", "Вопрос", "Связанные ценности"], [[q["n"], esc(q["q"]), ""] for q in O["open_questions"]])
parts.append(sec("13. Открытые вопросы", b12))
md.append("\n## 13. Открытые вопросы документа Саши\n")
mdt(["№", "Вопрос"], [[q["n"], q["q"]] for q in O["open_questions"]])

# ---------------------------------------------------------------------- 13 приложения (wide)
lrows = []
for c, r in LEAF.items():
    l = LV[c]
    lrows.append([f"<b>{c}</b>", esc(cut(l["name"], 54)), l["type"], r["value"], ROLE.get(r["role"], r["role"]), f"<small>{esc(', '.join(r['lk'][:4]))}</small>", chips(r["tx"]), GAP[r["gap"]], f"<small>{esc(cut(r.get('cta',''), 40))}</small>", " ".join(sorted({{"RU":"РФ","AE":"ОАЭ","US":"США"}.get(x["cc"], x["cc"]) for x in l["countries"]}))])
parts.append(sec("14. Приложение А. Страницы сайта: ценность, ЛК, транзакции, рынки (499)", table(["Код", "Страница", "Тип", "Ценность", "Роль", "Функции ЛК", "Транзакции", "ЛК", "CTA", "Рынки"], lrows), wide=True))


# ---------------------------------------------------------------------- 15 изменения узлов
AREC_BY = {r["atom"]: r for r in AREC}; RX = L("docs/site-lk/result-ext.json"); VNEW = ["V31", "V33", "V34", "V35", "V36"]
NF = [f for f in O["functions"] if f.get("proposed")]
chg = [[f"<b>{c['leaf']}</b> {esc(cut(LV[c['leaf']]['name'], 52))}", esc(c.get("new_value") or "—"), esc(", ".join((c.get("add_lk") or []) + (c.get("add_tx") or []) + (c.get("add_values2") or [])) or "—"), esc(c.get("gap") or "—"), f"<small>{esc(c['why'])}</small>"] for c in RX["old"] if c["leaf"] in LV]
b15 = f"""<p class="lead">Версия 2.0 меняет сами узлы, а не только подписи: добавлены страницы карты, ценности, части ЛК и класс транзакций; сервисы ЛК перегруппированы под меню сервисов. Прототип Саши v3.3 (02.12.2026) использован как образец примерно на пятую часть: названия сервисов, «Нужно ваше действие», «В работе», перенос услуг между детьми, «Для кого», встречи с доской, корзина и оффер эксперта; остальное собрано самостоятельно по созвону и по корпусу. Экраны v3.3 в разбор частей ЛК не включены.</p>
<h2>15.1. Что добавлено</h2>{table(["Узел","Было","Стало"],[["Страницы карты сайта","436 (v3.0)",f"{len(LV)}: +{sum(1 for l in LV.values() if l.get('origin')=='corpus-local')} локальных кандидатов с тегом рынка (РФ, СНГ, MENA); ветви K-12 сохранены; две новые ветви Z01, Z02"],["Ценности","32",f"{len(O['values'])}: добавлены V33–V36 и домен VD14 «Подбор и распределение»; V31 расширена до «Получение результатов»"],["Типы транзакций","16 в 4 классах",f"{len(O['tx'])} в 5 классах: класс E «Операция над оплаченным» (перенос, отмена, пауза, завершение)"],["Группы ЛК (сервисы)","10 (S01–S10, по прототипу v2)",f"{len(O['services'])}: Корень, 14 сервисов меню, Подросток, Эксперт, Гость"],["Функции ЛК","67",f"{len(O['functions'])}: +{len(NF)} предложенных, из них {sum(1 for f in NF if f.get('proto_v33'))} уже есть в прототипе v3.3"],["Покрытие страниц в ЛК (принимает / частично / нет пары)","17 / 291 / 128",f"{st['gap_none']} / {st['gap_partial']} / {st['gap_missing']}"]])}
<h2>15.2. Новые ценности</h2>{table(["Код","Ценность","Домен","Результат"],[[v['id'],esc(v['name']),esc(v['domain_name']),esc(v['result'])] for v in O['values'] if v['id'] in VNEW])}
<h2>15.3. Новые функции и части ЛК</h2>{table(["Код","Функция","Сервис","Ценность","Есть в v3.3"],[[f['id'],esc(cut(f['name'], 120)),esc(f['service']),esc(AREC_BY.get('new:'+f['id'],{}).get('value','')),"да" if f.get('proto_v33') else "нет, наше предложение"] for f in NF])}
<h2>15.4. Пересмотр связей старых страниц ({len(chg)})</h2><p>Страницы, для которых новая ценность или функция прямо подходит; прочие связи не менялись.</p>{table(["Страница","Новая ценность","Добавлено","Покрытие","Основание"],chg)}"""
parts.append(sec("15. Изменения узлов версии 2.0", b15, wide=True))
md.append("\n## 15. Изменения узлов версии 2.0\n\nСтраницы карты: 499 (+63 локальных кандидата с тегом рынка, ветви K-12 сохранены); ценности 36; типы транзакций 19 в 5 классах (добавлен E); группы ЛК 18; функции ЛК 90 (+23 предложенных). Прототип v3.3 использован примерно на пятую часть. Подробные таблицы — в PDF.\n")


# ---------------------------------------------------------------------- 16–19 редакция 1.1 по решениям прототипа
PD = O["proto_decisions"]; OLD = {d["id"]: d for d in O["decisions"]}
b16 = f"""<p class="lead">Редакция 1.1 вносит решения Макса и Игоря, принятые при сборке собственного прототипа ЛК. Они заменяют часть решений Саши (D-02, D-03, D-16, правило R5 в части подростка) и добавляют роли, правила доступа, статичное меню, тарифы-карты и класс транзакции A7. Разделы 1–15 сохранены без изменений как история версии 1.0.</p>
{table(["Код","Решение","Статус","Где","Заменяет","Почему"],[[f"<b>{d['id']}</b>",esc(d['decision']),esc(d['status']),esc(d['where']),esc(d['supersedes']),esc(d['why'])] for d in PD])}
<h2>16.1. Что стало с решениями версии 1.0</h2>{table(["Решение 1.0","Что было","Чем заменено"],[[f"<b>{k}</b>",esc(cut(OLD[k]['decision'],160)),esc(', '.join(OLD[k].get('superseded_by',[])) or '—')] for k in OLD if OLD[k].get('superseded_by')])}"""
parts.append(sec("16. Редакция 1.1: решения по прототипу", b16, wide=True))
md.append("\n## 16. Редакция 1.1: решения по прототипу\n\nРешения Макса и Игоря, принятые при сборке прототипа (`vault/40-reports/2026-12-02-prototip-lk-mainexperts.html`). Они заменяют часть решений версии 1.0. «Решение» — дано пользователем; «допущено» — выбрано при сборке и не подтверждено.\n")
mdt(["Код", "Решение", "Статус", "Где", "Заменяет", "Почему"], [[d["id"], d["decision"], d["status"], d["where"], d["supersedes"], d["why"]] for d in PD])
mdt(["Решение 1.0", "Что было", "Чем заменено"], [[k, cut(OLD[k]["decision"], 160), ", ".join(OLD[k].get("superseded_by", []))] for k in OLD if OLD[k].get("superseded_by")])

b17 = f"""<p class="lead">Роль определяет, что человек может сделать, а не только что он видит. Плательщиком может быть только взрослый аккаунт; несовершеннолетний ставит сердечки и отправляет «хочу» (транзакция A7).</p>
<h2>17.1. Роли</h2>{table(["Код","Роль","Кто","Может","Не может"],[[r['id'],esc(r['name']),esc(r['who']),esc(r['can']),esc(r['cannot'])] for r in O['roles']])}
<h2>17.2. Матрица доступа: действие × роль</h2>{table(O['access_heads'],[[esc(c) for c in r] for r in O['access']])}
<h2>17.3. Правила доступа (гейты)</h2>{table(["Код","Правило","Содержание","Транзакции","Решение"],[[g['id'],esc(g['name']),esc(g['rule']),chips(g['tx']),esc(g['decision'])] for g in O['gates']])}"""
parts.append(sec("17. Роли, доступ и гейты оплаты", b17))
md.append("\n## 17. Роли, доступ и гейты оплаты\n\nПлательщик — только взрослый аккаунт; несовершеннолетний отправляет запрос A7 («Хочу»).\n")
mdt(["Код", "Роль", "Кто", "Может", "Не может"], [[r["id"], r["name"], r["who"], r["can"], r["cannot"]] for r in O["roles"]])
mdt(O["access_heads"], O["access"])
mdt(["Код", "Правило", "Содержание", "Транзакции", "Решение"], [[g["id"], g["name"], g["rule"], ", ".join(g["tx"]), g["decision"]] for g in O["gates"]])

NV = O["nav"]
b18 = f"""<p class="lead">Корень: три пункта нижнего меню и профиль через аватар в шапке. Внутри сервиса панель собственная и не меняется при работе в нём; пункты, ведущие в другой сервис, в панель не входят.</p>
<h2>18.1. Корень</h2>{table(["Пункт","Назначение"],[[esc(a),esc(b)] for a,b in NV['root']])}
<h2>18.2. Правила панели</h2><ul>{''.join(f'<li>{esc(r)}</li>' for r in NV['rules'])}</ul>
<h2>18.3. Панель каждого сервиса</h2>{table(["Сервис","Название","Пункты панели после «← Главная»"],[[k,esc(v['name']),esc(' · '.join(v['items']))] for k,v in NV['services'].items()])}"""
parts.append(sec("18. Навигация: статичная панель сервиса", b18))
md.append("\n## 18. Навигация: статичная панель сервиса\n\nКорень: Главная · Активность · Корзина, профиль через аватар в шапке. " + " ".join(f"{r}." for r in NV["rules"]) + "\n")
mdt(["Сервис", "Название", "Пункты панели после «← Главная»"], [[k, v["name"], " · ".join(v["items"])] for k, v in NV["services"].items()])

TR = [t for t in O["tariffs"] if t.get("card")]
b19 = f"""<p class="lead">Тарифы показаны картами по статусу. Суммы в фунтах придуманы для прототипа и не заменяют открытый вопрос о ценах.</p>
{table(["Тариф","Карта","Цена (прототип)","Цена в версии 1.0","Состав"],[[esc(t['name']),esc(t['card']),esc(t['price']),esc(t.get('price_v1','')),esc(t['includes'])] for t in TR])}
<h2>19.1. Новый класс транзакции A7</h2><p>{esc(next(t for t in O['tx'] if t['id']=='A7')['v2_note'])}.</p>
<h2>19.2. Пометки к существующим классам</h2>{table(["Класс","Пометка редакции 1.1"],[[t['id'],esc(t['v2_note'])] for t in O['tx'] if t.get('v2_note') and t['id']!='A7'])}
<h2>19.3. Демо-данные прототипа</h2><p>Вымышленные: {O['proto_demo']['universities']} вузов, {O['proto_demo']['colleges']} колледжей, {O['proto_demo']['schools']} школ, {O['proto_demo']['programs']} программ; предел бесплатного показа {O['proto_demo']['free_limit']} программ; валюта {esc(O['proto_demo']['currency'])}. Реальные данные заменят демо.</p>
<h2>19.4. Критика редакции 1.1</h2>{table(["Тема","Замечание","Серьёзность"],[[esc(c['topic']),esc(c['text']),esc(c['sev'])] for c in O['proto_critique']])}
<h2>19.5. Новые открытые вопросы</h2>{table(["№","Вопрос"],[[q['n'],esc(q['q'])] for q in O['open_questions'] if q.get('v2')])}"""
parts.append(sec("19. Тарифы-карты, класс A7, критика и вопросы редакции 1.1", b19))
md.append("\n## 19. Тарифы-карты, класс A7, критика и вопросы редакции 1.1\n")
mdt(["Тариф", "Карта", "Цена (прототип)", "Цена в версии 1.0", "Состав"], [[t["name"], t["card"], t["price"], t.get("price_v1", ""), t["includes"]] for t in TR])
md.append("\n**A7 — " + next(t for t in O["tx"] if t["id"] == "A7")["name"] + ".** " + next(t for t in O["tx"] if t["id"] == "A7")["v2_note"] + ".\n")
mdt(["Класс", "Пометка редакции 1.1"], [[t["id"], t["v2_note"]] for t in O["tx"] if t.get("v2_note") and t["id"] != "A7"])
md.append(f"\nДемо-данные: вымышленные, {O['proto_demo']['universities']} вузов, {O['proto_demo']['colleges']} колледжей, {O['proto_demo']['schools']} школ, {O['proto_demo']['programs']} программ; предел показа {O['proto_demo']['free_limit']}; валюта {O['proto_demo']['currency']}.\n")
mdt(["Тема", "Замечание", "Серьёзность"], [[c["topic"], c["text"], c["sev"]] for c in O["proto_critique"]])
mdt(["№", "Вопрос"], [[q["n"], q["q"]] for q in O["open_questions"] if q.get("v2")])

# ====================================================================== сборка HTML/PDF
CSS = """
@page { size: A4; margin: 17mm 15mm 20mm 15mm; } @page wide { size: A3 landscape; margin: 15mm 14mm 18mm 14mm; }
:root{--navy:#14213d;--blue:#2b4eac;--light:#eaf0fd;--band:#f3f6fe;--line:#d8e1f4;--mut:#5b6b8c;--ink:#1b2a4a}
*{box-sizing:border-box} html{font-family:Inter,'DejaVu Sans',sans-serif;color:var(--ink);font-size:9.4pt;line-height:1.45} body{margin:0} .wide{page:wide}
section.part{break-before:page} h1{font-size:22pt;line-height:1.12;margin:0 0 4mm;color:var(--navy);font-weight:800;padding-top:5mm;border-top:3pt solid var(--blue)}
h2{font-size:14pt;color:var(--blue);margin:7mm 0 2.5mm;font-weight:700;break-after:avoid} h3{font-size:10.5pt;color:var(--navy);margin:4mm 0 1.5mm} h4{margin:0 0 1mm;font-size:8.8pt;color:var(--blue);text-transform:uppercase;letter-spacing:.03em}
p{margin:1.6mm 0} .lead{font-size:10pt;color:#324a78} .mut{color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:7.8pt;line-height:1.32;margin:2mm 0 4mm} .wide table{font-size:8.4pt}
th{background:var(--light);color:var(--navy);text-align:left;font-weight:700;padding:1.6mm 2mm;border-bottom:.5pt solid var(--line)} td{padding:1.4mm 2mm;border-bottom:.4pt solid var(--line);vertical-align:top;overflow-wrap:anywhere}
tbody tr:nth-child(even) td{background:var(--band)} td.n,th.n{text-align:right;white-space:nowrap} thead{display:table-header-group} tr{break-inside:avoid}
.kpis{display:flex;gap:7mm;background:var(--light);border-left:2.2pt solid var(--blue);padding:3mm 4mm;margin:3mm 0 4mm;flex-wrap:wrap} .kpi b{display:block;font-size:15pt;color:var(--blue);line-height:1.1} .kpi span{font-size:7.4pt;color:var(--mut)}
.cover{height:255mm} .cover .brand{font-weight:800;color:var(--blue);font-size:13pt;margin-top:6mm} .cover .ver{color:var(--mut);font-size:8.5pt;margin-top:1mm}
.cover h1{border:0;font-size:32pt;line-height:1.1;margin-top:16mm;padding:0} .cover h1 em{font-style:normal;color:var(--blue)} .cover p.lead{font-size:11pt;margin-top:3mm}
.toc{margin-top:8mm} .toc div{display:flex;justify-content:space-between;border-bottom:.4pt solid var(--line);padding:2mm 0;font-size:10pt}
.chip{display:inline-block;color:#fff;font-size:6.6pt;font-weight:700;border-radius:1.4mm;padding:0 1.4mm;margin:0 .6mm} .cA{background:#7f95c4}.cB{background:#2b4eac}.cC{background:#7b5cc4}.cD{background:#4a5570}.cE{background:#2f8f6a}
.flow{display:flex;align-items:stretch;gap:2mm;margin:4mm 0}.flow div{flex:1;border:.6pt solid var(--line);border-radius:2mm;padding:2.5mm;font-size:8pt}.flow div b{display:block;color:var(--blue);margin-bottom:1mm}.flow i{align-self:center;color:var(--blue);font-style:normal;font-weight:800}
.vblock{border:.6pt solid var(--line);border-radius:2mm;padding:2.5mm 3mm;margin:3mm 0;break-inside:avoid;background:#fff} .vh{font-size:10.4pt;font-weight:800;color:var(--navy)} .vid{color:var(--blue);margin-right:2mm} .vr{color:var(--mut);margin:.5mm 0 1.5mm}
.v3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3mm} .vc{background:var(--band);border-radius:1.5mm;padding:2mm} .vc p{font-size:7.8pt;margin:.5mm 0} .vc ul{margin:1mm 0;padding-left:4mm;font-size:7.6pt} .vc li{margin:.4mm 0}
.vx{margin-top:1.6mm;font-size:7.8pt} .vx ul{margin:.5mm 0;padding-left:4mm}
.gb{display:flex;width:36mm;height:3mm;border-radius:1mm;overflow:hidden;background:#eee}.gb i{display:block;height:100%}
"""
def render(toc):
    return f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{cover.replace('__TOC__', toc)}{''.join(parts)}</body></html>"
def toc_html(pages): return "".join(f'<div><span>{esc(t)}</span><span>{pages.get(i, "")}</span></div>' for i, t in sections)
from playwright.sync_api import sync_playwright
def to_pdf(hf, pdf):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        pg = b.new_page(); pg.set_default_timeout(0); pg.goto("file://" + hf, wait_until="load")
        pg.pdf(path=pdf, prefer_css_page_size=True, print_background=True, display_header_footer=True, header_template="<div></div>",
               footer_template='<div style="font-family:Inter,sans-serif;font-size:7pt;color:#5b6b8c;width:100%;padding:0 15mm;display:flex;justify-content:space-between"><span>MainExperts&nbsp;&nbsp;/&nbsp;&nbsp;Онтология соответствия: сайт · ценности · ЛК · транзакции</span><span class="pageNumber"></span></div>',
               margin={"top": "17mm", "bottom": "20mm", "left": "15mm", "right": "15mm"})
        b.close()
os.makedirs(os.path.dirname(PDF), exist_ok=True)
hf = os.path.join(os.path.dirname(PDF), "_doc.html"); p1 = os.path.join(os.path.dirname(PDF), "_doc1.pdf")
open(hf, "w", encoding="utf-8").write(render(toc_html({}))); to_pdf(hf, p1)
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", p1], capture_output=True, text=True).stdout).group(1))
pages = {}; texts = {}
for sid, title in sections:
    key = re.sub(r"\s+", " ", title)[:36]
    for pg_ in range(2, n + 1):
        if pg_ not in texts: texts[pg_] = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-f", str(pg_), "-l", str(pg_), "-layout", p1, "-"], capture_output=True, text=True).stdout)[:300]
        if key in texts[pg_]: pages[sid] = pg_; break
open(hf, "w", encoding="utf-8").write(render(toc_html(pages))); to_pdf(hf, PDF)
os.remove(hf); os.remove(p1)
open(MD, "w", encoding="utf-8").write("\n".join(md))
print(PDF, subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout.split("Pages:")[1].split("\n")[0].strip(), "стр.;", MD, os.path.getsize(MD) // 1024, "КБ")
