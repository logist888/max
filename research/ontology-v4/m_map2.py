import json, math, pandas as pd, numpy as np, html
tree = json.load(open("tree_v1.json")); LEAF = {l["id"]: l for l in tree["leaves"]}; BR = {b["id"]: b["name"] for b in tree["branches"]}; EXTRA = dict(tree["extra"])
C = pd.read_csv("map_leaf_country_phrases.csv", index_col=0); R = ["AE", "AU", "CA", "CH", "CN", "DE", "ES", "FR", "HK", "IT", "RU", "SG", "UK", "US"]; C = C[R]
D = json.load(open("report_data.json")); ac = D["ac3"]
CAB = {r["leaf"]: r for r in json.load(open("leaf_value_cabinet_tx.json"))}
TXC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#d9defa", "#4a5fc4", "#2a3a9a"), "C": ("#d6efe6", "#52a98a", "#1f7a5c"), "D": ("#fcdcc4", "#e0894a", "#b2561a"), "E": ("#e8d9f2", "#9a63c0", "#6a3a8a")}
sch = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json")); weak = {l["id"] for l in sch["leaves"] if l["status"] == "weak_support"}
DOM = [("A", "Цель и маршрут", ["W01"], ["Определить направление", "Изучить профессию", "Узнать зарплату и путь"], "#dbe7fb", "#6f93d6", "#2f5aa8"),
       ("B", "Устройство системы", ["W02", "W03"], ["Понять ступени и календарь", "Узнать условия в стране", "Выбрать школу или сад"], "#fde8a9", "#d4a73a", "#9a7413"),
       ("C", "Поиск предложения", ["W04", "W05"], ["Найти организацию", "Подобрать программу", "Сравнить варианты"], "#fad7e7", "#d46a9f", "#a8346f"),
       ("D", "Допуск", ["W06", "W07"], ["Узнать условия и баллы", "Подготовиться к экзамену", "Подать заявку"], "#fcdcc4", "#e0894a", "#b2561a"),
       ("E", "Право и статус", ["W08", "W10"], ["Признать документ", "Получить визу", "Остаться и работать"], "#d6efe6", "#52a98a", "#1f7a5c"),
       ("F", "Ресурсы и жизнь", ["W09", "W11"], ["Рассчитать цену", "Получить финансирование", "Найти жильё и поддержку"], "#e4dcf1", "#8a6fc0", "#5b3f9a"),
       ("G", "Прохождение пути", ["W12"], ["Составить расписание", "Понять оценки", "Знать правила учёбы"], "#dde3ea", "#7a8aa0", "#46576f"),
       ("H", "Содержание и сопровождение", ["W13", "W14"], ["Освоить предмет", "Выучить язык", "Найти консультанта"], "#f6d6d6", "#d06b6b", "#a83a3a")]
W = 4070; esc = html.escape
o = []; A = o.append
# геометрия
X_ROOT, W_ROOT = 70, 232; X_DOM, W_DOM = 340, 290; X_BR, W_BR = 700, 300; X_LF = 1070; COLW = 0; PILL_W = 400; CELL = 12.2; GAP_BR = 26; GAP_DOM = 30; TOP = 440; BOT = 3800
X_V, W_V = 1700, 560; X_C, W_C = 2290, 700; X_T, W_T = 3020, 540
rows_of = lambda b: len([l for l in LEAF if l.startswith(b + ".")])
brs = [b for d in DOM for b in d[2]]; need = sum(max(rows_of(b), 2 if rows_of(b) == 1 else rows_of(b)) for b in brs)
avail = BOT - TOP - GAP_BR * (len(brs) - len(DOM)) - GAP_DOM * (len(DOM) - 1) ; PITCH = 41
while True:
    PILL_H = PITCH - 9
    y = TOP; layout = {}; doml = {}
    for d in DOM:
        y0 = y
        for bi, b in enumerate(d[2]):
            r = rows_of(b); h = max(r, 2.1) * PITCH; layout[b] = (y, h); y += h + (GAP_BR if bi < len(d[2]) - 1 else 0)
        if y - y0 < 150:
            ex = 150 - (y - y0); lb = d[2][-1]; layout[lb] = (layout[lb][0], layout[lb][1] + ex); y += ex
        doml[d[0]] = (y0, y - y0); y += GAP_DOM
    if y - GAP_DOM <= BOT: break
    PITCH *= 0.985
def col(n, base):  # насыщенность по числу фраз (логарифм)
    if n < 3: return "#f3f4f1"
    t = min(1.0, math.log10(n) / 4.2); a = (0xf6, 0xe6, 0xb4); b = (0xa8, 0x82, 0x1c)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def wrap(s, n):
    if len(s) <= n: return [s]
    sp = [i for i, c in enumerate(s) if c == " "]
    if not sp: return [s]
    k = min(sp, key=lambda i: abs(i - len(s) / 2)); return [s[:k], s[k + 1:]]
# заголовок
A(f'<text x="70" y="108" font-size="21" letter-spacing="3.4" fill="#4b5a55" font-weight="700">MAINEXPERTS / КАРТА ОНТОЛОГИИ ОБРАЗОВАТЕЛЬНОГО ВЫБОРА V4 (ВЫВЕДЕНА СНИЗУ ВВЕРХ)</text>')
A(f'<text x="70" y="205" font-size="68" font-weight="700" fill="#16313a">Онтология образовательного выбора V4 → ценность → кабинет → транзакция</text>')
tot = int(C.values.sum()); univ = int((C.gt(2).sum(1) >= 10).loc[[l for l in LEAF]].sum())
import textwrap
sub1 = f"Основа: английская семантика (2 697 891 уникальная формулировка, 14 рынков-источников), размечено {tot:,} пар «фраза × рынок». Полоса справа от листа — число фраз листа по рынкам; точка — не менее 30 фраз.".replace(",", " ")
sub2 = f"Лист — задача по ответу, который нужен человеку; страна, ступень, язык и формат — признаки, не листья. Универсальных листьев (≥ 3 фраз на ≥ 10 рынках): {univ} из 70. Домены — авторская группировка ветвей по стадиям пути, в схеме онтологии не заданы. Разметка не независимая, перевод машинный."
sub3 = "Справа три слоя из карты сайта и личного кабинета (docs/34, редакция от 02.12.2026): ценность — какой результат получает человек; кабинет — какой сервис и какие функции его дают; транзакция — какое действие завершает сценарий (классы A–E). Привязка листа к ценности — разметка автора, не измерена; кабинет и транзакция выведены из ценности по таблицам карты."
yy_ = 250
for t in textwrap.wrap(sub1, 290) + textwrap.wrap(sub2, 290) + textwrap.wrap(sub3, 290):
    A(f'<text x="70" y="{yy_}" font-size="24" fill="#4b5a55">{esc(t)}</text>'); yy_ += 30
A(f'<text x="70" y="{TOP-26}" font-size="30" font-weight="700" fill="#16313a">01   Дерево вопросов · 70 листьев</text>')
# корень
BOT = y - GAP_DOM; H = int(BOT + 130); ry, rh = TOP, BOT - TOP; cy = TOP + (BOT - TOP) / 2
A(f'<rect x="{X_ROOT}" y="{cy-60}" width="{W_ROOT}" height="120" rx="12" fill="#f4b87a" stroke="#d98e45" stroke-width="2.5"/><text x="{X_ROOT+16}" y="{cy-8}" font-size="23.5" font-weight="700" fill="#2a1c0e">Образовательный</text><text x="{X_ROOT+16}" y="{cy+22}" font-size="23.5" font-weight="700" fill="#2a1c0e">выбор</text><text x="{X_ROOT+16}" y="{cy+48}" font-size="15" fill="#6b4a25" font-family="Liberation Mono, monospace">онтология V4</text>')
# колонки стран над листьями
for ci in range(1):
    x0 = X_LF + ci * COLW + PILL_W + 12
    for k, r in enumerate(R): A(f'<text transform="translate({x0 + k*CELL + CELL/2 + 3},{TOP-8}) rotate(-90)" font-size="11.5" fill="#4b5a55">{r}</text>')
curve = lambda x1, y1, x2, y2, c: f'<path d="M{x1},{y1} C{(x1+x2)/2},{y1} {(x1+x2)/2},{y2} {x2},{y2}" fill="none" stroke="{c}" stroke-width="1.6" opacity="0.7"/>'
for (dk, dn, bl, acts, f, s, dk2) in DOM:
    y0, h = doml[dk]; dy = y0 + h / 2
    A(curve(X_ROOT + W_ROOT, cy, X_DOM, dy, "#58706a"))
    dph = int(C.loc[[l for l in LEAF if l[:3] in bl]].values.sum())
    A(f'<rect x="{X_DOM}" y="{y0}" width="{W_DOM}" height="{h}" rx="12" fill="{f}" stroke="{s}" stroke-width="2.2"/>')
    dn_l = wrap(dn, 20); tot_h = len(dn_l) * 27 + 3 * 21 + 26; ty = dy - tot_h / 2 + 20
    for i, t in enumerate(dn_l): A(f'<text x="{X_DOM+16}" y="{ty+i*27}" font-size="23" font-weight="700" fill="#16313a">{esc(t)}</text>')
    A(f'<text x="{X_DOM+W_DOM-16}" y="{ty}" text-anchor="end" font-size="15" fill="{dk2}" font-weight="700">{dk}</text>')
    for i, t in enumerate(acts): A(f'<text x="{X_DOM+16}" y="{ty+len(dn_l)*27-4+i*21}" font-size="15.5" fill="#3a4a46">· {esc(t)}</text>')
    A(f'<text x="{X_DOM+16}" y="{ty+len(dn_l)*27+3*21+4}" font-size="15" fill="{dk2}" font-family="Liberation Mono, monospace" font-weight="700">{dph:,} фраз'.replace(",", " ") + '</text>')
    for b in bl:
        by, bh = layout[b]; bcy = by + bh / 2; A(curve(X_DOM + W_DOM, dy, X_BR, bcy, s))
        ls = sorted([l for l in LEAF if l.startswith(b + ".")]); bph = int(C.loc[ls].values.sum()); bm = int((C.loc[ls].sum() >= 3).sum())
        bhh = min(bh, max(66, bh)) 
        A(f'<rect x="{X_BR}" y="{by}" width="{W_BR}" height="{bh-4}" rx="10" fill="{f}" stroke="{s}" stroke-width="2"/>')
        nm = wrap(BR[b], 24); th = len(nm) * 24 + 22; t0 = by + (bh - 4) / 2 - th / 2 + 18
        for i, t in enumerate(nm): A(f'<text x="{X_BR+16}" y="{t0+i*24}" font-size="21" font-weight="700" fill="#16313a">{esc(t)}</text>')
        A(f'<text x="{X_BR+16}" y="{t0+len(nm)*24+2}" font-size="14.5" fill="{dk2}" font-family="Liberation Mono, monospace" font-weight="700">{b} · {bph:,} фраз · рынков {bm}/14'.replace(",", " ") + '</text>')
        for i, l in enumerate(ls):
            r_, c_ = i, 0; px = X_LF; py = by + r_ * PITCH + 2
            A(curve(X_BR + W_BR, bcy - 2, px, py + PILL_H / 2, s) if c_ == 0 else "")
            n = C.loc[l]; mk = int((n >= 3).sum()); dash = ' stroke-dasharray="6 4"' if mk < 10 else ""
            A(f'<rect x="{px}" y="{py}" width="{PILL_W}" height="{PILL_H}" rx="9" fill="{f}" stroke="{s}" stroke-width="2"{dash}/>')
            A(f'<text x="{px+10}" y="{py+PILL_H/2+4.5}" font-size="13" fill="{dk2}" font-family="Liberation Mono, monospace" font-weight="700">{l}</text>')
            nm = wrap(LEAF[l]["name"], 36); fs = 14 if len(nm) == 1 else 12.5
            for j, t in enumerate(nm): A(f'<text x="{px+66}" y="{py+PILL_H/2+4.5+(j-(len(nm)-1)/2)*15}" font-size="{fs}" fill="#1c2b2f" font-weight="600">{esc(t)}</text>')
            A(f'<rect x="{px+PILL_W-40}" y="{py+PILL_H/2-11}" width="32" height="22" rx="11" fill="{dk2}"/><text x="{px+PILL_W-24}" y="{py+PILL_H/2+5}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{mk}</text>')
            for k, r in enumerate(R):
                v = int(n[r]); cx = px + PILL_W + 12 + k * CELL
                A(f'<rect x="{cx:.1f}" y="{py+2}" width="{CELL-1.6:.1f}" height="{PILL_H-4}" rx="2" fill="{col(v, dk2)}" stroke="#d9d4c2" stroke-width="0.5"/>')
                if v >= 30: A(f'<circle cx="{cx+(CELL-1.6)/2:.1f}" cy="{py+PILL_H/2}" r="1.7" fill="#4a3b0c"/>')
            # --- ценность, кабинет, транзакция
            cb = CAB[l]; mid = py + PILL_H / 2; vc = cb["values"].split(); vn = cb["value_names"].split(" | ")
            A(f'<rect x="{X_V}" y="{py}" width="{W_V}" height="{PILL_H}" rx="8" fill="#fff" stroke="{s}" stroke-width="1.8"/>')
            t1 = " · ".join(f"{a} {b}" for a, b in zip(vc, vn)); t1 = t1 if len(t1) <= 62 else t1[:61] + "…"
            A(f'<text x="{X_V+10}" y="{mid-3}" font-size="13.2" font-weight="700" fill="#16313a">{esc(t1)}</text>')
            r2 = cb["value_result"]; r2 = r2 if len(r2) <= 86 else r2[:85] + "…"
            A(f'<text x="{X_V+10}" y="{mid+12}" font-size="11.3" fill="#4a5a56">{esc(r2)}</text>')
            A(f'<line x1="{px+PILL_W+12+14*CELL+4}" y1="{mid}" x2="{X_V}" y2="{mid}" stroke="{s}" stroke-width="1.2" opacity="0.6"/>')
            A(f'<rect x="{X_C}" y="{py}" width="{W_C}" height="{PILL_H}" rx="8" fill="#fff" stroke="#44537a" stroke-width="1.8"/>')
            sc = cb["services"].split(); sn = cb["service_names"].split(" | "); l1 = " · ".join(f"{a} {b}" for a, b in zip(sc, sn))
            fc = cb["functions"].split(); fnn = cb["function_names"].split(" | "); fst = cb["function_status"].split(" | ")
            l2 = " · ".join(f"{a} {b}" + ("" if st.startswith("Работает") else " (предл.)") for a, b, st in zip(fc, fnn, fst)); l2 = l2 if len(l2) <= 112 else l2[:111] + "…"
            A(f'<text x="{X_C+10}" y="{mid-3}" font-size="13.2" font-weight="700" fill="#22305a">{esc(l1)}</text><text x="{X_C+10}" y="{mid+12}" font-size="11.3" fill="#4a5a56">{esc(l2)}</text>')
            A(f'<line x1="{X_V+W_V}" y1="{mid}" x2="{X_C}" y2="{mid}" stroke="#44537a" stroke-width="1.2" opacity="0.5"/>')
            tc = cb["tx"].split(); tn = cb["tx_names"].split(" | "); k0 = TXC[cb["tx_class"][0]]
            A(f'<rect x="{X_T}" y="{py}" width="{W_T}" height="{PILL_H}" rx="8" fill="{k0[0]}" stroke="{k0[1]}" stroke-width="1.8"/>')
            ta = " · ".join(f"{a} {b}" for a, b in list(zip(tc, tn))[:2]); ta = ta if len(ta) <= 80 else ta[:79] + "…"
            tb = " · ".join(f"{a} {b}" for a, b in list(zip(tc, tn))[2:3]); tb = (tb if len(tb) <= 80 else tb[:79] + "…") or " "
            A(f'<text x="{X_T+10}" y="{mid-3}" font-size="13.2" font-weight="700" fill="{k0[2]}">{esc(ta)}</text><text x="{X_T+10}" y="{mid+12}" font-size="11.3" fill="#4a5a56">{esc(tb)}</text>')
            A(f'<line x1="{X_C+W_C}" y1="{mid}" x2="{X_T}" y2="{mid}" stroke="{k0[1]}" stroke-width="1.2" opacity="0.6"/>')


for x_, w_, t_, u_ in [(X_V, W_V, "02   ЦЕННОСТЬ", "Что получает человек (ценности V карты сайта и ЛК)"), (X_C, W_C, "03   ЛИЧНЫЙ КАБИНЕТ", "Какой сервис и какие функции это дают (SV, F)"), (X_T, W_T, "04   ТРАНЗАКЦИЯ", "Где завершается действие (классы A–E)")]:
    A(f'<text x="{x_}" y="{TOP-52}" font-size="30" font-weight="700" fill="#16313a">{t_}</text><text x="{x_}" y="{TOP-24}" font-size="16" fill="#5a6a66">{u_}</text>')
# правая панель
PX, PW = 3610, 370; py = TOP - 52
A(f'<text x="{PX}" y="{py-218}" font-size="21" font-weight="700" fill="#16313a">Домены (стадии пути)</text>')
for i, d in enumerate(DOM):
    cy2 = py - 188 + i * 22
    A(f'<rect x="{PX}" y="{cy2-13}" width="20" height="15" rx="3" fill="{d[4]}" stroke="{d[5]}" stroke-width="1.5"/><text x="{PX+28}" y="{cy2}" font-size="14" fill="#2b3b3f">{d[0]}. {esc(d[1])}</text>')
A(f'<text x="{PX}" y="{py+0}" font-size="26" font-weight="700" fill="#16313a">Вне дерева задач</text><text x="{PX}" y="{py+24}" font-size="15" fill="#5a6a66" font-weight="700">Исходы вне дерева</text>')
oph = {k: int(C.loc[k].sum()) for k in EXTRA if k in C.index}
desc = {"OUT.GEN": "Общее знание, имена, бытовые темы", "OUT.WORK": "Работа и резюме без связи с обучением", "OUT.ENT": "Бренды, игры, сервисы", "NAV": "Навигация на сайт источника", "UNK": "Смысл не определяется"}
for i, (k, v) in enumerate(oph.items()):
    yy = py + 40 + i * 58
    A(f'<rect x="{PX}" y="{yy}" width="{PW-10}" height="48" rx="9" fill="#f6e9c1" stroke="#d2a94a" stroke-width="1.8" stroke-dasharray="5 3"/><text x="{PX+12}" y="{yy+20}" font-size="14.5" font-weight="700" fill="#2b2410">{esc(desc[k])}</text><text x="{PX+12}" y="{yy+38}" font-size="13" fill="#8a5a10" font-family="Liberation Mono, monospace">{k} · {v:,} фраз · {v/tot*100:.0f} %'.replace(",", " ") + '</text>')
fy = py + 40 + len(oph) * 58 + 22
A(f'<text x="{PX}" y="{fy}" font-size="20" font-weight="700" fill="#16313a">Грани (ортогональные признаки)</text>')
facets = [("ступень", "дошк.; школа; колледж; бак.; маг.; докт.", 7), ("формат", "очно; заочно; онлайн", 3), ("язык обучения", "по языкам", 0), ("год цикла", "по годам", 0), ("валюта и период", "по валютам", 0), ("возраст или класс", "по возрасту", 0), ("тип организации", "вуз; колледж; школа; сад; сервис", 5), ("страна и рынок", "14 рынков-источников", 14)]
for i, (a, b, n) in enumerate(facets):
    yy = fy + 14 + i * 48
    A(f'<rect x="{PX}" y="{yy}" width="{PW-10}" height="42" rx="8" fill="#e7ebea" stroke="#9aa8a4" stroke-width="1.4"/><text x="{PX+12}" y="{yy+18}" font-size="14.5" font-weight="700" fill="#16313a">{esc(a)}</text><text x="{PX+12}" y="{yy+34}" font-size="11.5" fill="#5a6a66" font-family="Liberation Mono, monospace">{esc(b[:46])}</text>')
    if n: A(f'<rect x="{PX+PW-48}" y="{yy+10}" width="30" height="20" rx="10" fill="#6a7a76"/><text x="{PX+PW-33}" y="{yy+25}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">{n}</text>')
# расхождение профилей рынков (Йенсен–Шеннон, лист-профиль образовательной части)
E = C.loc[[l for l in LEAF]]; P = (E / E.sum()).T.values; M = P.mean(0)
def js(p, q):
    m = (p + q) / 2; kl = lambda a, b: np.sum([x * math.log2(x / y) for x, y in zip(a, b) if x > 0]); return (kl(p, m) + kl(q, m)) / 2
jd = sorted([(R[i], js(P[i], M)) for i in range(14)], key=lambda x: -x[1])
my = fy + 14 + len(facets) * 48 + 24
A(f'<text x="{PX}" y="{my}" font-size="19" font-weight="700" fill="#16313a">Расхождение профиля рынка</text><text x="{PX}" y="{my+22}" font-size="19" font-weight="700" fill="#16313a">со средним</text><text x="{PX}" y="{my+42}" font-size="12.5" fill="#5a6a66">0 — совпадение; расстояние Йенсена–Шеннона</text><text x="{PX}" y="{my+58}" font-size="12.5" fill="#5a6a66">по долям 70 листьев</text>')
for i, (r, v) in enumerate(jd):
    yy = my + 68 + i * 29
    A(f'<rect x="{PX}" y="{yy}" width="{PW-10}" height="26" rx="6" fill="#dbe7fb" stroke="#7aa0dc" stroke-width="1.4"/><text x="{PX+12}" y="{yy+18}" font-size="14.5" font-weight="700" fill="#16313a">{r}</text><text x="{PX+PW-22}" y="{yy+18}" text-anchor="end" font-size="13.5" fill="#2f5aa8" font-family="Liberation Mono, monospace">{v:.3f}</text>')
hy = my + 68 + 14 * 29 + 26
A(f'<text x="{PX}" y="{hy}" font-size="20" font-weight="700" fill="#16313a">Как читать</text>')
tips = ["Столбцы справа: ценность (V), кабинет (SV, F) и транзакция (A–E) взяты из карты сайта и ЛК от 02.12.2026; (предл.) — функция из предложений, в прототипе её нет или она не показана.", "Цвет рамки транзакции — класс: A без оплаты, B платёж MainExperts, C платёж партнёру, D внешний платёж, E операция над оплаченным.", "Число в метке листа — рынков из 14, где у листа не менее 3 фраз.", "Сплошная рамка — универсальный лист (≥ 10 рынков), пунктир — региональный.", "Полоса из 14 клеток: рынки AE, AU, CA, CH, CN, DE, ES, FR, HK, IT, RU, SG, UK, US;", "насыщенность — число фраз листа на рынке (логарифм), точка — не менее 30 фраз.", f"Слепая выборка {ac['n']} фраз: лист верен в {ac['leaf']*100:.0f} %, ветвь в {ac['branch']*100:.0f} %, лист в топ-3 в {ac['top3']*100:.0f} %.", "Эталон не человеческий: цифры — верхняя граница.", "Рынок — страна источника выгрузки; Россия даёт 64 % наблюдений."]
ty_ = hy + 22
for t in tips:
    for ln in textwrap.wrap(t, 54): A(f'<text x="{PX}" y="{ty_}" font-size="12.8" fill="#3a4a46">{esc(ln)}</text>'); ty_ += 18
    ty_ += 3
A(f'<line x1="70" y1="{H-86}" x2="{W-70}" y2="{H-86}" stroke="#c4cdc9"/><text x="70" y="{H-52}" font-size="18" fill="#5a6a66">Источники: английская семантика (docs/36, docs/38, ветка research/mainexperts-cjm-v4), схема data/ontology-v4. Рынок — страна источника выгрузки. Метки листьев — вывод агентов и классификатора, независимой полной проверки человеком нет.</text><text x="{W-70}" y="{H-52}" text-anchor="end" font-size="18" fill="#5a6a66">Версия 4.0 · 04.12.2026</text>')
A("</svg>")
o[0:0] = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif">',
          '<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#d5dcd9"/></pattern></defs>',
          f'<rect width="{W}" height="{H}" fill="#eef2ef"/><rect width="{W}" height="{H}" fill="url(#dots)"/>']
svg = "\n".join(o)
open("map_v5.svg", "w", encoding="utf-8").write(svg); print(len(svg) // 1024, "КБ", "PITCH", round(PITCH, 1), "универсальных", univ, "JS", jd[:3], jd[-2:], "нижний край", round(y, 0))
