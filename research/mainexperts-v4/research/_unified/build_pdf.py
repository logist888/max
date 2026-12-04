"""PDF-атлас сквозной семантики P01–P26 в стиле онтологии MainExperts (синяя палитра, Inter).

    python build_pdf.py --uni uni2 --extras extras2 --repo research --us-schema schema.json --mapping leaf_to_p.json --out outdir
Два прохода: первый определяет страницы разделов, второй вставляет номера в оглавление.
Страницы: A4 книжная для текста и паспортов точек, A3 альбомная для матриц и сводных таблиц.
"""
import argparse, base64, csv, html, json, re, subprocess
from collections import Counter, defaultdict
from pathlib import Path
import pandas as pd

csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("--uni", type=Path, required=True)
ap.add_argument("--extras", type=Path, required=True)
ap.add_argument("--repo", type=Path, required=True)
ap.add_argument("--us-schema", type=Path, required=True)
ap.add_argument("--mapping", type=Path, required=True)
ap.add_argument("--dirs", type=Path, required=True)
ap.add_argument("--inventory", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--no-shots", action="store_true")
ap.add_argument("--date", default="1 декабря 2026 года")
a = ap.parse_args()
OUT = a.out; OUT.mkdir(parents=True, exist_ok=True)
(TH := OUT / "thumbs").mkdir(exist_ok=True)
esc = lambda s: html.escape(str(s if s is not None else ""))
def num(v):
    try: return f"{int(round(float(v))):,}".replace(",", " ")
    except (TypeError, ValueError): return "—"

# ------------------------------------------------------------------ данные
Q = pd.read_csv(a.uni / "queries.csv", dtype=str, keep_default_na=False)
L = pd.read_csv(a.uni / "query_points.csv", dtype=str, keep_default_na=False)
G = pd.read_csv(a.uni / "groups.csv", dtype=str, keep_default_na=False)
GT = pd.read_csv(a.uni / "group_titles.csv", dtype=str, keep_default_na=False).set_index("GROUP_ID")
Q["VOL"] = pd.to_numeric(Q["VOLUME"], errors="coerce")
Q = Q.merge(G[["QUERY_ID", "GROUP_ID", "TEXT_EN", "TR_STATUS"]], on="QUERY_ID", how="left")
Q["MARKET"] = Q["SEARCH_MARKET"].replace("", "—")
Q["AG"] = Q["VOL"].where((Q["VOLUME_METRIC"] == "ahrefs_volume") & (Q["SEARCH_ENGINE"] == "Google"), 0).fillna(0)
Q["KX"] = Q["VOL"].where(Q["VOLUME_METRIC"] == "keys_exact", 0).fillna(0)
X = json.loads((a.extras / "extras.json").read_text(encoding="utf-8"))
X["obs"] = None
points = X["points"]
sch = json.loads(a.us_schema.read_text(encoding="utf-8"))
leafmap = json.loads(a.mapping.read_text(encoding="utf-8"))
SERV = {r["SERVICE_ID"]: r for r in csv.DictReader((a.repo.parent / "pipeline/config/services.tsv").open(encoding="utf-8"), delimiter="\t")}
CAT = {r["CLUSTER_BASE_ID"]: r["CLUSTER_NAME"] for r in csv.DictReader((a.repo.parent / "pipeline/config/cluster_catalog.tsv").open(encoding="utf-8"), delimiter="\t")}
for p in sorted(a.repo.glob("P*/spec.json")):
    for k, v in json.loads(p.read_text(encoding="utf-8"))["families"].items(): CAT.setdefault(k, v[1])
dirs = json.loads(a.dirs.read_text())
for p, d in dirs.items():
    f = Path(d) / "data/clusters.csv"
    if f.exists():
        for r in csv.DictReader(f.open(encoding="utf-8-sig")):
            CAT.setdefault(r.get("Кластер", ""), r.get("Название", ""))
for b in sch["branches"]:
    for l in b["leaves"]: CAT[l["id"]] = l["title"]
INT = {"": "не задано (онтология США)", "I01": "Узнать и разобраться", "I02": "Найти варианты", "I03": "Сопоставить варианты", "I04": "Проверить соответствие", "I05": "Получить персональную оценку", "I06": "Выполнить расчёт", "I07": "Получить инструмент", "I08": "Получить документ или результат", "I09": "Найти специалиста", "I10": "Узнать цену услуги", "I11": "Заказать или оплатить", "I12": "Найти конкретную организацию", "I13": "Отслеживать изменения", "I14": "Продолжить начатое действие", "I15": "Подать заявку или совершить действие"}
MECH = {"none_observed": "Без зафиксированной цены или оплаты", "public_answer": "Публичный ответ", "free_result_observed": "Бесплатная выдача наблюдалась", "official_free_channel": "Официальный бесплатный канал", "public_referral": "Публичный переход", "official_paid_operation": "Официальный внешний сбор", "checkout_observed": "Экран оформления наблюдался", "priced_precondition": "Цена опубликована, оплата не наблюдалась", "priced_lead": "Цена и контакт", "adjacent_monetization": "Оплата смежной услуги", "adjacent_content": "Смежная задача", "partner_lead": "Партнёрский переход", "public_lead": "Публичная заявка или контакт", "access_limited": "Доступ ограничен", "registration_gate": "Требуется вход", "buy_cta_only": "Кнопка покупки без оформления", "institutional_paid": "Платит организация"}
METRIC = {"keys_exact": "Keys · точная (рынок не задан)", "ahrefs_volume": "Ahrefs · рыночная", "ahrefs_top_location_volume": "Ahrefs · ведущий рынок", "vendor_unspecified": "методика не указана"}
LANG = {"ru": "русский", "en": "английский", "es": "испанский", "fr": "французский", "de": "немецкий", "it": "итальянский", "zh": "китайский", "ar": "арабский", "pt": "португальский", "nl": "нидерландский", "id": "индонезийский", "tr": "турецкий", "vi": "вьетнамский", "ja": "японский", "ko": "корейский", "pl": "польский", "und": "не определён"}

# связи и групповая сводка
LQ = L.merge(Q[["QUERY_ID", "GROUP_ID", "AG", "KX", "MARKET", "LANGUAGE_FINAL"]], on="QUERY_ID", how="left")
QG = Q[Q["GROUP_ID"].notna() & (Q["GROUP_ID"] != "")]
gstat = QG.groupby("GROUP_ID").agg(n=("QUERY_ID", "size"), ag=("AG", "sum"), kx=("KX", "sum"), langs=("LANGUAGE_FINAL", "nunique"), markets=("MARKET", lambda s: len({x for x in s if x != "—"})))
gp = L.merge(Q[["QUERY_ID", "GROUP_ID"]], on="QUERY_ID").groupby("GROUP_ID")["POINT"].agg(lambda s: ", ".join(sorted(set(s))))
gstat["points"] = gp
gstat["title"] = GT["TITLE_EN"]; gstat["bucket"] = GT["BUCKET"]
print("данные загружены", len(Q), len(L), len(gstat), flush=True)

# ------------------------------------------------------------------ вёрстка
CSS = """
@page { size: A4; margin: 17mm 15mm 20mm 15mm; }
@page wide { size: A3 landscape; margin: 15mm 14mm 18mm 14mm; }
:root{--navy:#14213d;--blue:#2b4eac;--light:#eaf0fd;--band:#f3f6fe;--line:#d8e1f4;--mut:#5b6b8c;--ink:#1b2a4a}
*{box-sizing:border-box}
html{font-family:Inter,'DejaVu Sans',sans-serif;color:var(--ink);font-size:9.4pt;line-height:1.45}
body{margin:0}
.wide{page:wide}
section.part{break-before:page}
h1{font-size:22pt;line-height:1.12;margin:0 0 4mm;color:var(--navy);font-weight:800;padding-top:5mm;border-top:3pt solid var(--blue)}
h2{font-size:14pt;color:var(--blue);margin:7mm 0 2.5mm;font-weight:700;break-after:avoid}
h3{font-size:10.5pt;color:var(--navy);margin:5mm 0 1.5mm;font-weight:700;break-after:avoid}
p{margin:1.6mm 0;orphans:3;widows:3}
.lead{font-size:10pt;color:#324a78}
.mut{color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:7.8pt;line-height:1.32;margin:2mm 0 4mm}
.wide table{font-size:8.6pt}
th{background:var(--light);color:var(--navy);text-align:left;font-weight:700;padding:1.6mm 2mm;border-bottom:.5pt solid var(--line)}
td{padding:1.4mm 2mm;border-bottom:.4pt solid var(--line);vertical-align:top;overflow-wrap:anywhere}
tbody tr:nth-child(even) td{background:var(--band)}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
thead{display:table-header-group}tr{break-inside:avoid}
.kpis{display:flex;gap:7mm;background:var(--light);border-left:2.2pt solid var(--blue);padding:3mm 4mm;margin:3mm 0 4mm;flex-wrap:wrap}
.kpi b{display:block;font-size:15pt;color:var(--blue);line-height:1.1}.kpi span{font-size:7.4pt;color:var(--mut)}
.cover{height:255mm;display:flex;flex-direction:column;justify-content:flex-start}
.cover .brand{font-weight:800;color:var(--blue);font-size:13pt;margin-top:6mm}
.cover .ver{color:var(--mut);font-size:8.5pt;margin-top:1mm}
.cover h1{border:0;font-size:38pt;line-height:1.1;margin-top:20mm;padding:0}.cover h1 em{font-style:normal;color:var(--blue)}
.cover p.lead{font-size:11.5pt;margin-top:3mm;max-width:150mm}
.toc{margin-top:8mm}.toc div{display:flex;justify-content:space-between;border-bottom:.4pt solid var(--line);padding:2.2mm 0;font-size:10pt}
.toc .sub{padding-left:6mm;font-size:8.8pt;color:var(--mut)}
.bar{display:inline-block;height:2.6mm;background:var(--blue);border-radius:1pt;vertical-align:middle}
.tag{display:inline-block;padding:0 1.6mm;border-radius:2mm;background:var(--light);color:var(--blue);font-size:7pt;font-weight:700}
.flow{display:flex;align-items:stretch;gap:2mm;margin:4mm 0}
.flow div{flex:1;border:.6pt solid var(--line);border-radius:2mm;padding:2.5mm;background:#fff;font-size:8pt}
.flow div b{display:block;color:var(--blue);margin-bottom:1mm;font-size:8.6pt}
.flow i{align-self:center;color:var(--blue);font-style:normal;font-weight:800}
.defs{border:.6pt solid var(--line);border-radius:2mm;padding:3mm 4mm;background:var(--band);margin:3mm 0}
.defs p{margin:1mm 0;font-size:8.6pt}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}
.grid figure{margin:0;border:.5pt solid var(--line);border-radius:1.5mm;overflow:hidden;break-inside:avoid}
.grid img{width:100%;height:38mm;object-fit:cover;object-position:top;display:block;background:#e6ecfb}
.grid figcaption{padding:1.4mm 1.8mm;font-size:6.8pt;line-height:1.3}
.pt-head{display:flex;gap:4mm;align-items:baseline}.pt-head .code{font-size:11pt;font-weight:800;color:var(--blue)}
code{font-family:'DejaVu Sans Mono',monospace;font-size:.88em;color:var(--blue)}
"""
sections = []   # (id, title, level)
def sec(title, body, wide=False, sid=None, toc=True):
    sid = sid or f"s{len(sections)}"
    if toc: sections.append((sid, title, 1))
    return f'<section class="part{" wide" if wide else ""}" id="{sid}"><h1>{esc(title)}</h1>{body}</section>'
def table(heads, rows, nums=()):
    th = "".join(f'<th class="{"n" if i in nums else ""}">{esc(h)}</th>' for i, h in enumerate(heads))
    tr = "".join("<tr>" + "".join(f'<td class="{"n" if i in nums else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"
def bar(v, mx, w=26):
    return f'<span class="bar" style="width:{max(0.4, w * v / mx if mx else 0):.1f}mm"></span>'
def kpis(items):
    return '<div class="kpis">' + "".join(f'<div class="kpi"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for k, v in items) + "</div>"

# ----- вычисления по точкам
pq = LQ.groupby("POINT")["QUERY_ID"].nunique()
pstat = {}
for p in points:
    sub = LQ[LQ["POINT"] == p]
    d = sub["EVIDENCE_LEVEL"].value_counts()
    pstat[p] = dict(q=pq.get(p, 0), g=sub["GROUP_ID"].nunique(), D1=d.get("D1", 0), D2=d.get("D2", 0), D3=d.get("D3", 0),
                    us=int((sub["LINK_SRC"] == "us_ontology").sum()), lex=int((sub["LINK_SRC"] == "lexical").sum()),
                    ag=sub.drop_duplicates("QUERY_ID")["AG"].sum(), kx=sub.drop_duplicates("QUERY_ID")["KX"].sum(),
                    mk=sub[sub["MARKET"] != "—"]["MARKET"].nunique())
proj = defaultdict(list); routes = defaultdict(list); shots = defaultdict(list); steps = Counter()
for r in X["projects"]: proj[points[r[0]]].append(r)
for r in X["routes"]: routes[points[r[0]]].append(r)
for r in X["shots"]: shots[points[r[0]]].append(r)
for r in X["steps"]: steps[points[r[0]]] += 1

# ====================================================================== разделы
parts = []
# --- титул
tot_q, tot_l, tot_g = len(Q), len(L), len(gstat)
cover = f"""<section class="cover"><div class="brand">MainExperts</div><div class="ver">Версия 2.0 · {esc(a.date)}</div>
<h1>Сквозная семантика образовательного выбора <em>P01–P26</em></h1>
<p class="lead">Атлас поисковых запросов 14 рынков, сгруппированных по точкам оплаты, намерениям и задачам пользователя. Основан на корпусе из 301 выгрузки и онтологии образовательного выбора США v2.0. Версия документа к общему интерактивному файлу mainexperts-unified-all-v2.html.</p>
{kpis([("запросов", num(tot_q)), ("интент-групп", num(tot_g)), ("связей запрос × точка", num(tot_l)), ("точек оплаты", "26")])}
<div class="toc" id="toc">__TOC__</div></section>"""

# --- 1 основание
files_by_region = Counter(r["region"] for r in json.loads(a.inventory.read_text(encoding="utf-8")))
mk = Q["MARKET"].value_counts()
b1 = f"""<p class="lead">Источник: выгрузки органических ключей по сайтам образовательных проектов 14 рынков. Каждая строка выгрузки — одно наблюдение выдачи; ключом запроса служит нормализованная фраза, рынок и поисковик.</p>
{table(["Единица учёта","Результат"],[
 ["Выгрузок в корпусе", "301 (14 папок)"],
 ["Исходных строк", "7 553 216"],
 ["Уникальных ключей корпуса (фраза × рынок × поисковик)", "3 661 094"],
 ["Запросов в этом документе (приняты хотя бы одной точкой)", num(tot_q)],
 ["Различных нормализованных фраз среди них", num(Q["QUERY_NORMALIZED"].nunique())],
 ["Связей «запрос × точка»", num(tot_l)],
 ["— из них по лексическим правилам точек", num((L["LINK_SRC"]=="lexical").sum())],
 ["— из них по онтологии США v2.0", num((L["LINK_SRC"]=="us_ontology").sum())],
 ["Интент-групп (английский смысл, склейка по языкам)", num(tot_g)],
 ["Точек оплаты", "26 (P01–P26)"]])}
<h2>Файлы по папкам-рынкам</h2>
{table(["Папка","Выгрузок","Запросов в атласе (рынок поиска = код папки)"],[[k,v,num(mk.get({"UK":"GB"}.get(k,k),0))] for k,v in sorted(files_by_region.items(), key=lambda x:-x[1])],nums=(1,2))}
<h2>Что означает география</h2>
<p>Рынок поиска (колонка «Рынок») — страна поисковой базы, из которой взята оценка частотности. Он не равен стране размещения сайта, гражданству пользователя и стране обучения. У выгрузок формата Keys рынок не задан: на них приходится {num(mk.get("—",0))} запросов, их частотности нельзя складывать с рыночными оценками Ahrefs.</p>
<h2>Как считается объём</h2>
<p>Размер рынка по группе — сумма частотностей запросов с метрикой «Ahrefs · рыночная» в поисковике Google. Частотности Keys (точные, без рынка), Yandex и ведущего рынка Ahrefs не суммируются с ней и показываются отдельно. Повторные оценки одной фразы в одном рынке не складываются: ключ уникален по фразе, рынку и поисковику.</p>
<h2>Ограничения</h2>
<p>Поисковый спрос не доказывает готовность платить. Уровни D1–D3 присвоены по формулировке запроса: D1 — справка, D2 — запрос инструмента или действия, D3 — явный запрос платной помощи. У связей по онтологии США уровень D не оценивался. Перевод на английский машинный; на выборке из 1 800 фраз найдено 1,3 % ошибок. Склейка групп машинная: чистыми признаны 84 % групп (выборка 1 001 группа с тремя и более формулировками), смешение организаций 9,6 %, смешение задач 6,4 %. Разметки классификатора v4 нет: отбор запросов по точкам сделан лексическими правилами, поэтому охват зависит от языков, для которых правила составлены. Маршруты и скриншоты P15–P26 получены автоматическим чтением первого экрана без входа, форм и оплаты; для P01–P14 маршруты проверялись вручную.</p>"""
parts.append(sec("1. Основание и границы выборки", b1))

# --- 2 онтология (слои и связи)
flow = """<div class="flow"><div><b>Запрос</b>фраза × рынок × поисковик, исходный язык</div><i>→</i><div><b>Интент-группа</b>одинаковый смысл на английском, разные языки</div><i>→</i><div><b>Кластер / лист</b>семейство K или лист US онтологии США</div><i>→</i><div><b>Задача</b>конечный вопрос ветви Q или US</div><i>→</i><div><b>Точка P</b>гипотеза платной услуги</div><i>→</i><div><b>Проект и маршрут</b>что делает сайт: ответ, шаги, цена</div></div>"""
rel = [("Запрос","выражает","Намерение (I01–I15)","Одно основное намерение; у связей по онтологии США намерение не задано"),
 ("Запрос","входит в","Интент-группу","Группа строится внутри пары «кластер · намерение»; язык не ограничивает"),
 ("Запрос","относится к","Кластеру или листу онтологии США","Основная и смежные связи; у запроса может быть несколько точек"),
 ("Кластер","принадлежит","Точке P","Семейство K закреплено за точкой каталогом v4 или спецификацией точки"),
 ("Лист онтологии США","отображается на","Точку P","Роль main или secondary; 203 листа, 4 без связи с P"),
 ("Точка P","опирается на","Ветвь Q глобальной онтологии v2","P01–P26 задают гипотезы услуг; Q — классы задач"),
 ("Проект (домен)","публикует","Маршрут","Маршрут привязан к адресу посадочной страницы"),
 ("Маршрут","состоит из","Шагов","Шаг: элемент, действие, результат, цена, статус проверки"),
 ("Шаг","подтверждён","Скриншотом","Кадр хранится в миниатюре; оригиналы в архивах точек"),
 ("Выгрузка","наблюдает","Запрос","Строка и лист сохраняются; присутствие у нескольких сайтов не увеличивает частотность")]
fields = [("Рынок поиска","Код страны или «—»","Файл выгрузки и тип геосреза"),("Поисковик","Google, Yandex","Метрика оценки"),("Частотность","Число или пропуск","Метрика: Ahrefs, Keys, ведущий рынок"),("Язык запроса","Код языка","Основание: источник, письменность, статистика"),("Перевод","Английская формулировка","Статус: исходный, переведён, термин без изменений"),("Доказательность D","D1, D2, D3 или не оценивалась","Основание — формулировка запроса"),("Источник связи","lexical или us_ontology","Роль листа и уверенность разметки"),("Намерение","I01–I15 или не задано","—")]
b2 = f"""<p class="lead">Модель описывает путь от поискового запроса до точки оплаты и проверенного маршрута. Слои развязаны: изменение правил отбора точки не меняет дерево намерений, а новая выгрузка добавляет наблюдения, не меняя понятия.</p>
{flow}
<h2>2.1. Отношения</h2>{table(["Откуда","Отношение","Куда","Ограничение"],[[esc(x) for x in r] for r in rel])}
<h2>2.2. Неделимые поля</h2>{table(["Поле","Значение","Что сохраняется рядом"],[[esc(x) for x in r] for r in fields])}
<h2>2.3. Уровни доказательности запроса</h2>
{table(["Код","Что подтверждает","Чего не подтверждает"],[["D1","Информационный спрос: справка о задаче","Готовность платить"],["D2","Спрос на инструмент, расчёт, проверку или переход к действию","Оплату и конверсию"],["D3","Явный запрос платной помощи или специалиста","Цену, оформление и прибыльность"],["—","У связей по онтологии США D не оценивался","—"]])}
<h2>2.4. Намерения</h2>
{table(["Код","Намерение","Запросов (основное намерение в точках)"],[[k,esc(v),num(L[L["INTENT_ID"]==k]["QUERY_ID"].nunique())] for k,v in INT.items() if k], nums=(2,))}"""
parts.append(sec("2. Онтология: слои и связи", b2))

# --- 3 каталог точек (wide)
rows = []
for p in points:
    s = SERV.get(p, {}); st = pstat[p]
    rows.append([f"<b>{p}</b>", esc(s.get("SERVICE_NAME", "")), esc(s.get("Q_ID", "")), esc(s.get("ASSESSMENT", "")), num(st["q"]), num(st["g"]), f'{num(st["D1"])} / {num(st["D2"])} / {num(st["D3"])}', num(st["us"]), num(st["ag"]), num(len(proj[p])), num(len(routes[p])), num(len(shots[p]))])
b3 = f"""<p class="lead">Каталог точек: определение гипотезы, оценка каталога v4 и объём найденного спроса. Суммы по точкам больше числа уникальных запросов ({num(tot_q)}), потому что один запрос может относиться к нескольким точкам.</p>
{table(["Точка","Услуга","Ветвь Q","Оценка гипотезы в каталоге v4","Запросов","Групп","D1 / D2 / D3","Связей онтологии США","Σ Ahrefs·Google","Проектов","Маршрутов","Кадров"],rows,nums=(4,5,7,8,9,10,11))}"""
parts.append(sec("3. Каталог точек P01–P26", b3, wide=True))

# --- 4 матрицы (wide)
top_m = [m for m in mk.index if m != "—"][:18]
pm = LQ.drop_duplicates(["POINT", "QUERY_ID"]).groupby(["POINT", "MARKET"])["QUERY_ID"].nunique().unstack(fill_value=0)
def matrix(title, getter, cols, fmt=num):
    heads = ["Точка"] + cols
    rows = []
    mx = max([getter(p, c) for p in points for c in cols] + [1])
    for p in points:
        cells = []
        for c in cols:
            v = getter(p, c)
            op = 0 if not v else .12 + .78 * (v / mx) ** .5
            cells.append(f'<span style="display:block;background:rgba(43,78,172,{op:.2f});color:{"#fff" if op>.5 else "#1b2a4a"};padding:.6mm 1.2mm;border-radius:1mm;text-align:right">{fmt(v) if v else ""}</span>')
        rows.append([f"<b>{p}</b> {esc(SERV.get(p,{}).get('SERVICE_NAME','')[:42])}"] + cells)
    return f"<h2>{esc(title)}</h2>" + table(heads, rows, nums=tuple(range(1, len(heads))))
imat = LQ.drop_duplicates(["POINT", "QUERY_ID", "INTENT_ID"]).groupby(["POINT", "INTENT_ID"])["QUERY_ID"].nunique().unstack(fill_value=0)
ints = [k for k in INT if k in imat.columns or k == ""]
lmat = LQ.drop_duplicates(["POINT", "QUERY_ID"]).groupby(["POINT", "LANGUAGE_FINAL"])["QUERY_ID"].nunique().unstack(fill_value=0)
langs = [l for l in lmat.sum().sort_values(ascending=False).index][:10]
mmat_vol = LQ.drop_duplicates(["POINT", "QUERY_ID"]).groupby(["POINT", "MARKET"])["AG"].sum().unstack(fill_value=0)
b4 = f"""<p class="lead">Матрицы показывают, где ищут задачу каждой точки: по рынкам, намерениям и языкам. Интенсивность заливки пропорциональна значению. Данные считаются по запросам с учётом того, что запрос может входить в несколько точек.</p>
{matrix("4.1. Точка × рынок поиска · число запросов", lambda p,c:int(pm.loc[p,c]) if p in pm.index and c in pm.columns else 0, top_m)}
{matrix("4.2. Точка × рынок · Σ Ahrefs·Google (размер рынка по сопоставимой метрике)", lambda p,c:float(mmat_vol.loc[p,c]) if p in mmat_vol.index and c in mmat_vol.columns else 0, top_m)}
{matrix("4.3. Точка × намерение · число запросов", lambda p,c:int(imat.loc[p,c]) if p in imat.index and c in imat.columns else 0, ints)}
{matrix("4.4. Точка × язык запроса · число запросов", lambda p,c:int(lmat.loc[p,c]) if p in lmat.index and c in lmat.columns else 0, langs)}"""
b4 = b4.replace("<th", "<th", 1)
parts.append(sec("4. Матрицы: точка × рынок, намерение, язык", b4, wide=True))

# --- 5 онтология США
leaf_q = LQ[LQ["LINK_SRC"] == "us_ontology"].drop_duplicates(["CLUSTER", "QUERY_ID"]).groupby("CLUSTER")["QUERY_ID"].nunique()
leaf_ag = LQ[LQ["LINK_SRC"] == "us_ontology"].drop_duplicates(["CLUSTER", "QUERY_ID"]).groupby("CLUSTER")["AG"].sum()
rows5 = []
for b in sch["branches"]:
    rows5.append([f'<b>{b["id"]}</b>', f'<b>{esc(b["title"])}</b>', "", "", num(sum(l["count_phrases"] for l in b["leaves"])), num(sum(leaf_q.get(l["id"], 0) for l in b["leaves"])), ""])
    for l in b["leaves"]:
        mp = leafmap.get(l["id"], [])
        pts = ", ".join(f'{x["p"]}{"★" if x["role"]=="main" else ""}' for x in mp) or "—"
        ex = "; ".join(e["text"] for e in l.get("examples", [])[:3])
        rows5.append([l["id"], esc(l["title"]), esc(l["spec"]), f'<small class="mut">{esc(ex)}</small>', num(l["count_phrases"]), num(leaf_q.get(l["id"], 0)), pts])
b5 = f"""<p class="lead">Онтология образовательного выбора США v2.0: 28 ветвей и 203 конечных вопроса, построенные по 76 выгрузкам поискового рынка США. Здесь каждый лист сопоставлен с точками P (две независимых оценки и арбитраж расхождений). ★ — основная роль листа для точки, без звезды — смежная.</p>
{table(["Код","Лист онтологии","Форма ответа","Примеры из выгрузок","Фраз в онтологии","Запросов в атласе","Точки P"],rows5,nums=(4,5))}"""
parts.append(sec("5. Онтология США v2.0 и точки P", b5, wide=True))

# --- 6 сквозные интент-группы (wide)
gt = gstat.sort_values("ag", ascending=False).head(400)
def grow(gid, r):
    return [esc(r["title"]), f'<small>{esc(str(r["bucket"]).replace("|"," · "))}</small>', f'<small>{esc(r["points"])}</small>', num(r["n"]), num(r["langs"]), num(r["markets"]), num(r["ag"]), num(r["kx"])]
GH = ["Интент-группа (English)", "Кластер · намерение", "Точки", "Запросов", "Языков", "Рынков", "Σ Ahrefs·Google", "Σ Keys"]
b6 = f"""<p class="lead">Группы с наибольшим размером рынка по сопоставимой метрике (Ahrefs, Google). Одинаковый смысл формулировок из разных языков суммируется в одну строку; Σ Keys — точные частотности без рынка, отдельная метрика.</p>
{table(GH,[grow(g,r) for g,r in gt.iterrows()],nums=(3,4,5,6,7))}"""
parts.append(sec("6. Сквозные интент-группы: топ-400 по размеру рынка", b6, wide=True))
# по намерениям
bi = ""
gi = QG.merge(L.drop_duplicates(["QUERY_ID"])[["QUERY_ID", "INTENT_ID"]], on="QUERY_ID")
for k, v in INT.items():
    if not k: continue
    ids = gi[gi["INTENT_ID"] == k]["GROUP_ID"].unique()
    sub = gstat.loc[gstat.index.intersection(ids)].sort_values("ag", ascending=False).head(25)
    if len(sub): bi += f"<h2>{k} · {esc(v)}</h2>" + table(GH, [grow(g, r) for g, r in sub.iterrows()], nums=(3, 4, 5, 6, 7))
parts.append(sec("7. Интент-группы по намерениям: топ-25 каждого", bi, wide=True))

# --- 8 паспорта точек
def passport(p):
    s = SERV.get(p, {}); st = pstat[p]
    sub = LQ[LQ["POINT"] == p]
    body = f"""<div class="defs"><p><b>{esc(s.get("SERVICE_NAME",""))}</b> · ветвь {esc(s.get("Q_ID",""))} · продукт {esc(s.get("PRODUCT_ID","—"))} · состояние пути {esc(s.get("CJM_ID","—"))}</p>
<p><b>Оценка гипотезы.</b> {esc(s.get("ASSESSMENT",""))}</p><p><b>Самостоятельный путь пользователя.</b> {esc(s.get("SELF_SERVICE",""))}</p><p><b>Когда делегируют.</b> {esc(s.get("DELEGATION_TRIGGER",""))}</p><p><b>Платный результат по гипотезе.</b> {esc(s.get("PAID_VALUE",""))} · {esc(s.get("PAYMENT_TYPE",""))}</p><p><b>Бесплатный конкурент.</b> {esc(s.get("FREE_COMPETITOR",""))} · <b>Риск.</b> {esc(s.get("RISK",""))}</p></div>
{kpis([("запросов", num(st["q"])), ("интент-групп", num(st["g"])), ("D1 / D2 / D3", f'{num(st["D1"])}/{num(st["D2"])}/{num(st["D3"])}'), ("по онтологии США", num(st["us"])), ("Σ Ahrefs·Google", num(st["ag"])), ("рынков", st["mk"]), ("проектов", len(proj[p])), ("маршрутов", len(routes[p])), ("кадров", len(shots[p]))])}"""
    # кластеры
    cl = sub.groupby("CLUSTER").agg(n=("QUERY_ID", "nunique")).sort_values("n", ascending=False)
    d = sub.pivot_table(index="CLUSTER", columns="EVIDENCE_LEVEL", values="QUERY_ID", aggfunc="nunique", fill_value=0)
    mx = cl["n"].max() if len(cl) else 1
    crow = []
    for c, r in cl.head(25).iterrows():
        dd = d.loc[c] if c in d.index else {}
        crow.append([esc(c), esc(CAT.get(c, "")), f'{bar(r["n"], mx)} {num(r["n"])}', f'{num(dd.get("D1",0))} / {num(dd.get("D2",0))} / {num(dd.get("D3",0))}'])
    body += "<h3>Кластеры и задачи</h3>" + table(["Код", "Название", "Запросов", "D1 / D2 / D3"], crow)
    # рынки и языки
    m = sub.drop_duplicates("QUERY_ID").groupby("MARKET").agg(n=("QUERY_ID", "size"), ag=("AG", "sum")).sort_values("n", ascending=False).head(10)
    l_ = sub.drop_duplicates("QUERY_ID")["LANGUAGE_FINAL"].value_counts().head(8)
    body += "<h3>Рынки и языки</h3>" + table(["Рынок поиска", "Запросов", "Σ Ahrefs·Google"], [[k, num(r["n"]), num(r["ag"])] for k, r in m.iterrows()], nums=(1, 2)) + "<p class='mut'>Языки запросов: " + ", ".join(f"{LANG.get(k,k)} — {num(v)}" for k, v in l_.items()) + "</p>"
    # намерения
    it = sub.drop_duplicates(["QUERY_ID", "INTENT_ID"])["INTENT_ID"].value_counts()
    mxi = it.max() if len(it) else 1
    body += "<h3>Намерения</h3>" + table(["Код", "Намерение", "Запросов"], [[k or "—", esc(INT.get(k, k)), f"{bar(v, mxi)} {num(v)}"] for k, v in it.items()])
    # группы
    ids = sub["GROUP_ID"].dropna().unique()
    gs = gstat.loc[gstat.index.intersection(ids)].sort_values("ag", ascending=False).head(40)
    body += "<h3>Интент-группы с наибольшим размером рынка</h3>" + table(["Интент-группа (English)", "Кластер · намерение", "Запросов", "Языков", "Рынков", "Σ Ahrefs·Google"], [[esc(r["title"]), f'<small>{esc(str(r["bucket"]).replace("|"," · "))}</small>', num(r["n"]), num(r["langs"]), num(r["markets"]), num(r["ag"])] for g, r in gs.iterrows()], nums=(2, 3, 4, 5))
    # запросы
    qq = Q[Q["QUERY_ID"].isin(sub["QUERY_ID"])].sort_values("VOL", ascending=False).head(30)
    body += "<h3>Показательные запросы по оценке частотности</h3>" + table(["Запрос", "English", "Язык", "Рынок", "Поисковик", "Оценка", "Метрика"], [[esc(r["QUERY_NORMALIZED"]), esc(r["TEXT_EN"]), esc(LANG.get(r["LANGUAGE_FINAL"], r["LANGUAGE_FINAL"])), esc(r["MARKET"]), esc(r["SEARCH_ENGINE"]), num(r["VOL"]), f'<small>{esc(METRIC.get(r["VOLUME_METRIC"], r["VOLUME_METRIC"]))}</small>'] for _, r in qq.iterrows()], nums=(5,))
    # онтология США
    us = sub[sub["LINK_SRC"] == "us_ontology"].drop_duplicates(["CLUSTER", "QUERY_ID"]).groupby(["CLUSTER", "ROLE"]).agg(n=("QUERY_ID", "size"), ag=("AG", "sum")).reset_index().sort_values("ag", ascending=False).head(15)
    if len(us): body += "<h3>Листья онтологии США, связанные с точкой (по размеру рынка)</h3>" + table(["Лист", "Название", "Роль", "Запросов", "Σ Ahrefs·Google"], [[esc(r["CLUSTER"]), esc(CAT.get(r["CLUSTER"], "")), "основная" if r["ROLE"] == "main" else "смежная", num(r["n"]), num(r["ag"])] for _, r in us.iterrows()], nums=(3, 4))
    # проекты
    pj = sorted(proj[p], key=lambda r: -r[8])[:15]
    if pj: body += "<h3>Проекты с наибольшим числом принятых ключей</h3>" + table(["Проект", "Домен", "Статус", "Ключей", "Маршрутов", "Кадров"], [[esc(r[2]), esc(r[3] if not str(r[3]).startswith("unresolved-sha") else "не установлен"), f"<small>{esc(r[4])}</small>", num(r[8]), num(r[9]), num(r[10])] for r in pj], nums=(3, 4, 5))
    # маршруты
    rt = routes[p]
    if rt:
        mc = Counter(MECH.get(r[13], r[13]) for r in rt)
        body += "<h3>Маршруты: что делает сайт</h3>" + table(["Механизм монетизации", "Маршрутов"], [[esc(k), num(v)] for k, v in mc.most_common()], nums=(1,))
        top = sorted(rt, key=lambda r: -r[17])[:15]
        body += table(["Проект", "CTA", "Бесплатный результат", "Предложение и цена", "Механизм", "Ключей"], [[esc(r[2]), esc(r[8]) + (f"<br><small class='mut'>{esc(r[9])}</small>" if r[9] else ""), f"<small>{esc(r[10][:170])}</small>", f"<small>{esc(r[11][:120])} {('<b>'+esc(r[12][:50])+'</b>') if r[12] else ''}</small>", f"<small>{esc(MECH.get(r[13], r[13]))}</small>", num(r[17])] for r in top], nums=(5,))
    sections.append((f"p-{p}", f"{p} · {SERV.get(p,{}).get('SERVICE_NAME','')}", 2))
    return f'<section class="part" id="p-{p}"><div class="pt-head"><span class="code">{p}</span></div><h1>{esc(SERV.get(p,{}).get("SERVICE_NAME",""))}</h1>{body}</section>'
sections.append(("pp", "8. Паспорта точек", 1))
pass_html = '<section class="part" id="pp"><h1>8. Паспорта точек</h1><p class="lead">Каждая точка: определение гипотезы из каталога v4, объём спроса, кластеры, рынки, намерения, интент-группы, показательные запросы, связи с онтологией США, проекты и маршруты.</p>' + "".join(f"<p><a href='#p-{p}' style='color:#2b4eac'>{p}</a> · {esc(SERV.get(p,{}).get('SERVICE_NAME',''))} · {num(pstat[p]['q'])} запросов</p>" for p in points) + "</section>"
parts.append(pass_html)
for p in points:
    parts.append(passport(p))
    print("паспорт", p, flush=True)

# --- 9 скриншоты
if not a.no_shots:
    thumbs = json.loads((a.extras / "thumbs.json").read_text(encoding="utf-8"))
    sections.append(("sh", "9. Скриншоты публичных экранов", 1))
    gal = '<section class="part" id="sh"><h1>9. Скриншоты публичных экранов</h1><p class="lead">Первые экраны публичных страниц проектов (миниатюры). Полностью пустые кадры исключены. Оригиналы лежат в архивах доказательств точек.</p></section>'
    parts.append(gal)
    for p in points:
        items = [r for r in shots[p] if not r[10] and r[9] >= 0]
        if not items: continue
        cells = []
        for r in items:
            fn = TH / f"{r[9]}.jpg"
            if not fn.exists(): fn.write_bytes(base64.b64decode(thumbs[r[9]]))
            try: dom = re.sub(r"^www\.", "", re.search(r"//([^/]+)", r[4]).group(1))
            except Exception: dom = ""
            cells.append(f'<figure><img src="thumbs/{r[9]}.jpg"><figcaption><b>{esc(r[2])}</b><br>{esc(dom)}</figcaption></figure>')
        pages = [cells[i:i + 16] for i in range(0, len(cells), 16)]
        for j, pg in enumerate(pages):
            parts.append(f'<section class="part"><h2 style="margin-top:0">{p} · {esc(SERV.get(p,{}).get("SERVICE_NAME",""))} <span class="mut">({j+1}/{len(pages)})</span></h2><div class="grid">{"".join(pg)}</div></section>')
        print("кадры", p, len(items), flush=True)

# --- 10 источники
inv = json.loads(a.inventory.read_text(encoding="utf-8"))
srcrows = Counter(); srckeys = defaultdict(set)
src_idx = {s[0]: i for i, s in enumerate(X["srcs"])}
src_stat = defaultdict(lambda: [0, 0])
for r in X["sources"]:
    s = X["srcs"][r[1]]
    e = src_stat[s[0]]; e[0] = max(e[0], r[2]); e[1] += r[4]
rows10 = []
for r in sorted(inv, key=lambda x: (x["region"], x["title"])):
    e = src_stat.get(r["id"], [0, 0])
    rows10.append([esc(r["region"]), esc(r["title"]), num(e[0]), num(e[1])])
b10 = f"""<p class="lead">Реестр 301 выгрузки корпуса. «Строк» — число строк выгрузки с запросом (по данным сводки точек); «Принято ключей» — сумма принятых точками ключей из этой выгрузки по всем точкам (один ключ может считаться несколько раз).</p>
{table(["Папка","Файл выгрузки","Строк запросов","Принято ключей (сумма по точкам)"],rows10,nums=(2,3))}"""
parts.append(sec("10. Реестр выгрузок", b10))

# --- 11 словарь
b11 = f"""<h2>Точки оплаты</h2>{table(["Код","Название","Ветвь Q","Платёжный тип","Продукт"],[[p,esc(SERV[p]["SERVICE_NAME"]),esc(SERV[p]["Q_ID"]),esc(SERV[p]["PAYMENT_TYPE"]),esc(SERV[p].get("PRODUCT_ID","—"))] for p in points])}
<h2>Метрики оценки</h2>{table(["Код","Что означает"],[[k,esc(v)] for k,v in METRIC.items()])}
<h2>Механизмы монетизации маршрута</h2>{table(["Код","Подпись"],[[k,esc(v)] for k,v in MECH.items()])}
<h2>Ветви онтологии США</h2>{table(["Код","Название","Листьев","Фраз"],[[b["id"],esc(b["title"]),len(b["leaves"]),num(sum(l["count_phrases"] for l in b["leaves"]))] for b in sch["branches"]],nums=(2,3))}"""
parts.append(sec("11. Словарь кодов", b11))

# ------------------------------------------------------------------ сборка
def render(toc_html):
    return f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{cover.replace('__TOC__', toc_html)}{''.join(parts)}</body></html>"
def toc(pages):
    out = ""
    for sid, title, lvl in sections:
        cls = "sub" if lvl == 2 else ""
        if lvl == 2: continue     # паспорта показываются списком внутри раздела 8
        out += f'<div class="{cls}"><span>{esc(title)}</span><span>{pages.get(sid, "")}</span></div>'
    return out
from playwright.sync_api import sync_playwright
def to_pdf(htmlfile, pdffile):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        pg = b.new_page(); pg.set_default_timeout(0)
        pg.goto(htmlfile.resolve().as_uri(), wait_until="load", timeout=600000)
        pg.pdf(path=str(pdffile), prefer_css_page_size=True, print_background=True, display_header_footer=True,
               header_template="<div></div>",
               footer_template='<div style="font-family:Inter,sans-serif;font-size:7pt;color:#5b6b8c;width:100%;padding:0 15mm;display:flex;justify-content:space-between"><span>MainExperts&nbsp;&nbsp;/&nbsp;&nbsp;Сквозная семантика образовательного выбора · P01–P26</span><span class="pageNumber"></span></div>',
               margin={"top": "17mm", "bottom": "20mm", "left": "15mm", "right": "15mm"})
        b.close()
hf = OUT / "atlas.html"; hf.write_text(render(toc({})), encoding="utf-8")
pdf1 = OUT / "atlas-pass1.pdf"; to_pdf(hf, pdf1)
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf1)], capture_output=True, text=True).stdout).group(1))
print("страниц в первом проходе", n, flush=True)
pages = {}
texts = {}
for sid, title, lvl in sections:
    if lvl == 2: continue
    key = re.sub(r"\s+", " ", title)[:40]
    for pgno in range(2, n + 1):
        if pgno not in texts:
            texts[pgno] = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-f", str(pgno), "-l", str(pgno), "-layout", str(pdf1), "-"], capture_output=True, text=True).stdout)[:400]
        if key in texts[pgno]:
            pages[sid] = pgno; break
hf.write_text(render(toc(pages)), encoding="utf-8")
final = OUT / "mainexperts-unified-atlas.pdf"; to_pdf(hf, final)
print("готово", final, subprocess.run(["pdfinfo", str(final)], capture_output=True, text=True).stdout.split("Pages:")[1].split("\n")[0].strip(), "стр.")
