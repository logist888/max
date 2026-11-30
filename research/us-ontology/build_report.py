"""Сборка отчёта v2.0 из одного набора данных: Markdown, PDF, автономный HTML, машиночитаемая схема.
Запуск: python3 build_report.py <work> <out_dir>
Вход (в work): tree.json, stats.json, passport.csv, audit_final.csv. Все представления строятся из одних и тех же структур."""
import html, json, math, os, re, sys
import pandas as pd
import content as C

W, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
tree = json.load(open(f"{W}/tree.json", encoding="utf-8"))
st = json.load(open(f"{W}/stats.json", encoding="utf-8"))
passport = pd.read_csv(f"{W}/passport.csv")
audit = pd.read_csv(f"{W}/audit_final.csv")
cu, co, ex, chk = st["counts_unique"], st["counts_obs"], st["examples"], st["checks"]
DATE = "30 ноября 2026 года"
VERSION = "2.0"
def n(x): return f"{int(x):,}".replace(",", " ")
def pct(x, d=1): return f"{100*x:.{d}f}".replace(".", ",") + "%"

branches = tree["branches"]
n_leaves = sum(len(b["leaves"]) for b in branches)
n_groups = sum(len(b["groups"]) for b in branches)
tot_u, tot_o = sum(cu.values()), sum(co.values())
in_tree_u = sum(v for k, v in cu.items() if k.startswith("US"))
in_tree_o = sum(v for k, v in co.items() if k.startswith("US"))

# --- сводные числа по источникам ---
agg = passport[passport.geo == "Top location"]
dirc = passport[passport.geo == "Country"]
dom = lambda f: f.split("-organic")[0]
# --- контрольная проверка ---
ev = audit[audit.verdict.notna()]
def wilson(k, nn, z=1.96):
    p = k / nn; d = 1 + z * z / nn; c = p + z * z / (2 * nn); r = z * math.sqrt(p * (1 - p) / nn + z * z / (4 * nn * nn)); return (c - r) / d, (c + r) / d
k_strict = int((ev.verdict == 1).sum()); lo, hi = wilson(k_strict, len(ev))
by_group = ev.groupby("group").agg(n=("verdict", "size"), strict=("verdict", lambda v: (v == 1).mean()), soft=("verdict", "mean"))
by_conf = ev.groupby("conf").agg(n=("verdict", "size"), strict=("verdict", lambda v: (v == 1).mean()), soft=("verdict", "mean"))
unk_ctrl = int(audit.verdict.isna().sum())

# =============== ДОКУМЕНТ КАК СПИСОК БЛОКОВ ===============
D = []
def h1(t): D.append(("h1", t))
def h2(t): D.append(("h2", t))
def h3(t): D.append(("h3", t))
def p(t): D.append(("p", t))
def tb(head, rows, widths=None, align=None): D.append(("table", head, rows, widths, align))
def bullets(items): D.append(("bullets", items))
def pb(): D.append(("pagebreak",))

# ---- 1 ----
h1("1. Основание и границы выборки")
p(f"Источник: {chk['файлов']} выгрузок органических ключей Semrush от 23 и 30 ноября 2026 года. Это сайты College Board и BigFuture, The Princeton Review, Peterson’s, "
  "StudyUSA, порталов Studyportals, Tomorrow University, U.S. News, Niche, GreatSchools, SchoolDigger, Private School Review, Boarding School Review, NAIS, EdReports, "
  "NCES, College Scorecard, EducationUSA, государственных и вузовских сайтов (Harvard, Yale, MIT, Stanford, Princeton, Columbia, Caltech, Berkeley, UPenn, CMU, SUNY, Cal State, CCCCO), "
  "а также сайтов по дошкольному уходу (Winnie, Brightwheel, NAEYC, Child Care Aware, Childcare.gov).")
p("Назначение карты (допущение, цель выведена из материала). Карта поддерживает решения семьи или абитуриента США: какую школу, колледж, программу или центр ухода выбрать, "
  "как сдать экзамены, подать заявку, оплатить обучение и переехать. В центре области стоит человек, который выбирает осуществимый образовательный путь. "
  "Границы: поисковый рынок США, образование от дошкольного ухода до докторской степени, плюс международный маршрут в США. Исходы вне области названы явно (раздел 7).")
tb(["Единица учёта", "Результат"], [
    ["Исходные строки в папке", n(chk["строк в выгрузках"])],
    ["Выгрузки с геопризнаком Country", f"{len(dirc)} файлов, {n(dirc.total.sum())} строк"],
    ["Выгрузки с геосрезом Top location (агрегированные)", f"{len(agg)} файла, {n(agg.total.sum())} строк"],
    ["Строки с кодом страны US", n(dirc.us.sum())],
    ["Строки агрегированных выгрузок с ведущим рынком US", n(agg.us.sum())],
    ["Исключённые строки по коду страны", n(chk["исключено"])],
    ["Строки, допущенные к анализу (наблюдения)", n(chk["допущено (US)"])],
    ["Уникальные формулировки после нормализации", n(chk["уникальных формулировок"])],
    ["Повторных наблюдений при подсчёте формулировок", n(tot_o - tot_u)],
    ["Формулировок, отнесённых к дереву", f"{n(in_tree_u)} ({pct(in_tree_u/tot_u)})"],
    ["Формулировок с явным исходом вне дерева или NAV", f"{n(tot_u - in_tree_u - cu.get('UNK', 0))} ({pct((tot_u - in_tree_u - cu.get('UNK', 0))/tot_u)})"],
    ["Формулировок без назначения (UNK)", f"{n(cu.get('UNK', 0))} ({pct(cu.get('UNK', 0)/tot_u)})"],
], widths=[100, 70])
p(f"Как отобраны строки. Для {len(dirc)} выгрузок использовано значение Country. Для {len(agg)} агрегированных выгрузок использован код Top location вместе с показателем объёма Top location’s volume. "
  "Если в агрегированной строке ведущим оказался другой рынок, вся строка исключена. Глобальные показатели не использованы. Пустых и неопределённых кодов не обнаружено.")
p("Что означает география. US обозначает рынок поисковой базы. Гражданство, резидентство и физическое местонахождение человека из этого поля вывести нельзя. "
  "Страна назначения обучения хранится отдельно. Запрос из базы США о зарубежном образовании может войти в анализ. Язык запросов не ограничивался, поэтому в корпусе есть испаноязычные и другие формулировки с кодом US.")
p("Дедупликация. Ключ — рынок и исходная фраза после нормализации Unicode NFKC, регистра и пробелов. Порядок слов, различия по году, месту, форме квалификации и знаки пунктуации сохранены. "
  "Повторные наблюдения оставлены для трассировки. Видимое присутствие ключа у нескольких доменов не увеличивает его частотность. Объём и трафик сайтов не суммировались. "
  "Две выгрузки EducationUSA совпадают по содержимому; обе сохранены как отдельные источники.")
p(f"Ограничения. Подборка отражает выдачу по сайтам из папки. {int((passport.total == 30000).sum())} выгрузок содержат ровно 30 000 строк (предел экспорта), поэтому за их пределами могли остаться дополнительные запросы. "
  "Дерево строилось по изученным семействам запросов, а разметка выполнена правилами, а не вручную: точность оценена по контрольной выборке (раздел 8). Частота ветвей по объёму не оценивалась. "
  "Корпус отражает видимость сайтов в поиске, а не долю интересов населения: школьные каталоги и справочники по местам дают тысячи страниц-сущностей и сдвигают долю ветвей US24 и US27.")
tb(["Утверждение", "Статус", "Основание"], [list(r) for r in C.STATUS_ROWS], widths=[78, 22, 70])

# ---- 2 ----
h1("2. Первоосновы")
p("Минимум модели найден снизу вверх по повторяющимся различиям в запросах и проверен сверху вниз вопросом: что перестанет различаться без каждого кандидата. "
  "Граница разложения — решение автора карты: дальше нет смысла делить, пока ответ на практический вопрос не меняется.")
tb(["Примитив", "Что различает", "Что исчезнет без него"], [list(r) for r in C.PRIMITIVES], widths=[24, 70, 76])
p("Базовая единица записи: сущность → предикат → сущность или значение [время действия] [источник] [статус]. Иллюстрация модели (значений в корпусе нет): "
  "Школа X → имеет стоимость → 24 000 USD за учебный год [2026/27] [сайт школы] [есть в источнике]. Цена и выполненное действие требуют собственного источника: запрос о цене подтверждает только интерес к цене.")
tb(["Производное понятие", "Как выражено через примитивы"], [list(r) for r in C.DERIVED], widths=[38, 132])

# ---- 3 сводное дерево ----
h1("3. Сводное дерево")
p("Верхний уровень выделен по результату, который нужен человеку. Внутри ветви группа объединяет близкие действия, а конечный вопрос задаёт форму ответа. "
  "Коды US01–US23 сохранены из v1.1 без изменений. Ветви US24–US28 добавлены по данным 30 ноября. Счётчики даны по основному назначению: фраз (уникальных формулировок) и наблюдений (строк выгрузок).")
rows = []
for b in branches:
    u = sum(cu.get(k, 0) for k in b["leaves"]); o = sum(co.get(k, 0) for k in b["leaves"])
    rows.append([b["code"], b["title"], str(len(b["leaves"])), n(u), pct(u / tot_u), n(o)])
rows.append(["", "Итого в дереве", str(n_leaves), n(in_tree_u), pct(in_tree_u / tot_u), n(in_tree_o)])
tb(["Код", "Предметная ветвь", "Вопросов", "Фраз", "Доля фраз", "Наблюдений"], rows, widths=[13, 74, 16, 19, 20, 22], align=[0, 0, 2, 2, 2, 2])
rows = []
for o in tree["outcomes"]:
    rows.append([o["code"], o["title"], n(cu.get(o["code"], 0)), pct(cu.get(o["code"], 0) / tot_u), n(co.get(o["code"], 0))])
p("Исходы вне дерева. Это явные назначения, а не потери: запрос либо ведёт в сервис (NAV), либо лежит вне образовательного выбора (OUT), либо ждёт разметки (UNK).")
tb(["Код", "Исход", "Фраз", "Доля", "Наблюдений"], rows, widths=[22, 82, 22, 18, 26], align=[0, 0, 2, 2, 2])

# ---- 4 полное дерево ----
h1("4. Полное дерево вопросов")
p("Коды связывают вопрос с моделью данных и будущими страницами. Примеры взяты из исходных выгрузок США: каждый пример — дословная формулировка в синем цвете. "
  "Адрес в скобках: S19/42 означает строку 42 в таблице источника S19 с учётом строки заголовков. Число в конце — формулировок в листе. "
  "Примеры отобраны по объёму запросов в поле Volume одной выгрузки, из строк с уровнем уверенности high или medium и по разным началам фраз.")
for b in branches:
    u = sum(cu.get(k, 0) for k in b["leaves"])
    D.append(("branch", f"{b['code']} · {b['title']}", f"{n(u)} фраз · {b['origin']}"))
    for t in b["intro"]: p(t)
    for g in b["groups"]:
        h3(g["title"])
        items = []
        for code in g["leaves"]:
            lf = b["leaves"][code]
            e = ex.get(code, [])
            items.append(dict(code=code, title=lf["title"].rstrip(".") + ".", spec=lf["spec"], count=cu.get(code, 0),
                              ex=[(x["text"], x["obs"]) for x in e]))
        D.append(("leaves", items))
    for t in b["notes"]: p(t)

# ---- 5 сущности ----
h1("5. Сущности, связи и проверяемые факты")
p("Поисковая формулировка описывает намерение. Вопрос о минимальном GPA связывает конкретную программу, цикл приёма и показатель школьной успеваемости. "
  "Для ответа нужна опубликованная запись о правиле. Тип ответа, справочники и факты хранятся отдельно, чтобы изменение правил приёма не меняло дерево намерений.")
h2("5.1. Сущности")
tb(["Семейство", "Самостоятельные типы", "Как различать"], [list(r) for r in C.ENTITIES], widths=[32, 66, 72])
h2("5.2. Отношения")
tb(["Откуда", "Отношение", "Куда", "Ограничение"], [list(r) for r in C.RELATIONS], widths=[34, 32, 40, 64])
h2("5.3. Неделимые поля")
tb(["Поле", "Значение и тип", "Что сохраняется рядом"], [list(r) for r in C.FIELDS], widths=[44, 62, 64])
p("Изменчивое значение связывается с источником, датой проверки и периодом действия. В выдачу попадает версия для соответствующих цикла, территории и категории.")
h2("5.4. Жизненные циклы")
tb(["Объект", "Последовательность", "Развилки"], [list(r) for r in C.LIFECYCLES], widths=[34, 70, 66])

# ---- 6 динамика ----
h1("6. Состояния и переходы")
p("Носитель состояния — человек или домохозяйство, заявка, место в наборе, экзамен, пакет помощи, центр ухода. Человек может вести несколько заявок и параллельно собирать документы, "
  "искать финансирование и готовиться к экзамену. Каждый переход привязан к носителю, событию и проверяемому условию. Проверка условия имеет три исхода: выполнено, не выполнено, неизвестно.")
p("Статус всех переходов ниже — гипотеза. Корпус состоит из отдельных запросов и не содержит траекторий, поэтому порядок событий не наблюдался. "
  "Подтвердят журналы сессий платформы с последовательностью действий пользователя, данные подачи и обратной связи от организаций.")
tb(["Исходное состояние (носитель)", "Событие", "Проверяемое условие", "Новое состояние"], [list(r) for r in C.TRANSITIONS], widths=[40, 28, 52, 50])
p("Возвраты и параллельные процессы. Недостаточный бюджет возвращает к выбору варианта или поиску помощи. Новый результат экзамена возвращает к повторной оценке соответствия. "
  "Условия приёма, выставленные организацией, возвращают к подготовке по конкретной заявке. Изменение цели человека запускает новый выбор. Процессы по разным заявкам идут независимо.")

# ---- 7 применение ----
h1("7. Как применять и обновлять карту")
h2("7.1. Разметка и уточнение")
D.append(("numbered", C.APPLY_STEPS))
tb(["Технический исход", "Когда применять", "Что вернуть"], [list(r) for r in C.OUTCOMES_TECH], widths=[24, 90, 56])
h2("7.2. Порядок применения правил")
p("Правила применяются сверху вниз, срабатывает первое: 1) вход в сервис (NAV); 2) школа по названию и типу; 3) дошкольный уход; 4) ядро US01–US23 по явной формулировке "
  "(финансы, экзамены, подача, школьная успеваемость, допуск, аккредитация, короткие программы, итоги, кампус, международный маршрут, степени, форматы, профессии, специальности, заведения); "
  "5) общие правила школ K-12; 6) исходы вне области; 7) сущность вуза по названию; 8) контекст URL; 9) явный исход вне области при отсутствии образовательной лексики; 10) UNK. "
  "Явный смысл фразы имеет приоритет над URL. Контекст используется только там, где текст допускает такое прочтение, и всегда с уровнем уверенности low. "
  "Коллизии разрешает порядок правил: более специфичное правило стоит раньше общего. Полный перечень правил — файлы rules_core.py и rules_ext.py.")
h2("7.3. Проверки на границах")
tb(["Ситуация", "Основное правило", "Чем дополнить"], [list(r) for r in C.BOUNDARIES], widths=[50, 72, 48])
h2("7.4. Публикация и расширение")
bullets([
    "Карточка представляет устойчивый объект с собственными данными, например заведение, школу, программу, экзамен или меру поддержки.",
    "Каталог помогает отобрать несколько предложений. Состояние списка определяется объектом, фильтрами, сортировкой и доступными предложениями.",
    "Справка отвечает на объяснение, сравнение, подготовку документа или процедуру.",
    "Инструмент рассчитывает результат по введённым данным, например GPA или индивидуальную чистую цену.",
    "Индексируемая страница требует покрытия данными, отличия от других страниц и самостоятельного ответа.",
])
h2("7.5. Правила обновления")
tb(["Случай", "Что делать"], [list(r) for r in C.UPDATE_RULES], widths=[44, 126])

# ---- 8 аудит ----
h1("8. Проверка карты")
h2("8.1. Структурная проверка")
chk_rows = [
    ["Строк в выгрузках = допущено + исключено", f"{n(chk['строк в выгрузках'])} = {n(chk['допущено (US)'])} + {n(chk['исключено'])}", "Сходится" if chk["сверка: всего = допущено + исключено"] else "Не сходится"],
    ["Наблюдений в разметке = допущено", f"{n(chk['наблюдений в разметке'])}", "Сходится" if chk["наблюдений = допущено"] else "Не сходится"],
    ["ID наблюдений уникальны", f"{n(chk['наблюдений в разметке'])} ID", "Да" if chk["ID наблюдений уникальны"] else "Нет"],
    ["Сумма назначений = число уникальных формулировок", f"{n(tot_u)}", "Сходится" if chk["сумма назначений по листьям и исходам = уникальные"] else "Не сходится"],
    ["Все назначенные коды существуют в дереве", f"{n_leaves} листьев, {len(tree['outcomes'])} исходов", "Да" if chk["все коды существуют в дереве"] else "Нет"],
    ["У каждого листа один основной родитель, циклов нет", f"{len(branches)} ветвей, {n_groups} групп", "Да" if chk["родитель у каждого листа один"] else "Нет"],
    ["Листья без формулировок", "—", "Нет" if not chk["листьев без формулировок"] else ", ".join(chk["листьев без формулировок"])],
    ["Листья без примеров", "—", "Нет" if not chk["листьев без примеров"] else ", ".join(chk["листьев без примеров"])],
    ["Совпадение счётчиков между отчётом, схемой и разметкой", "Все представления строятся из одного набора данных", "Да"],
]
tb(["Проверка", "Значение", "Результат"], chk_rows, widths=[84, 58, 28])
thin = [f"{k} ({cu.get(k, 0)})" for b in branches for k in b["leaves"] if cu.get(k, 0) < 10]
p("Листья с малым числом формулировок (меньше 10) стоит читать как редкие категории, а не как оценённые: " + ", ".join(thin) + ".")
h2("8.2. Смысловая проверка")
p(f"Метод. Из {n(tot_u)} уникальных формулировок взята простая случайная выборка из 250 фраз (seed 2027). Правила были заморожены до выборки, после неё не менялись. "
  "Предыдущая выборка (300 фраз) использовалась для настройки правил и в оценку точности не входит. Каждую фразу размечал автор карты вручную по определениям листьев: "
  "верно (1), допустимо (0,5: правдоподобный соседний лист) или неверно (0). Файл с вердиктами: audit_control_sample.csv.")
tb(["Показатель", "Значение"], [
    ["Размер контрольной выборки", "250 фраз"],
    ["Фраз без назначения (UNK)", f"{unk_ctrl} ({pct(unk_ctrl/250)})"],
    ["Размечено правилами и оценено", str(len(ev))],
    ["Строгая точность (только «верно»)", f"{pct(k_strict/len(ev))} (95%-й интервал Уилсона {pct(lo)}–{pct(hi)})"],
    ["Мягкая точность («верно» и «допустимо»)", pct(ev.verdict.mean())],
], widths=[100, 70])
rows = [[g, str(int(r.n)), pct(r.strict), pct(r.soft)] for g, r in by_group.iterrows()]
tb(["Группа назначений", "Фраз", "Строго", "Мягко"], rows, widths=[96, 22, 26, 26], align=[0, 2, 2, 2])
cname = {"high": "high (явное правило)", "medium": "medium (по имени или типу)", "low": "low (контекст URL или источник)"}
rows = [[cname.get(c, c), str(int(r.n)), pct(r.strict), pct(r.soft)] for c, r in by_conf.loc[[x for x in ["high", "medium", "low"] if x in by_conf.index]].iterrows()]
tb(["Уровень уверенности", "Фраз", "Строго", "Мягко"], rows, widths=[96, 22, 26, 26], align=[0, 2, 2, 2])
p("Что показала проверка. Точность выше всего у школ K-12 по названию и у исходов вне области. Слабее ядро US01–US23: там названия вузов с общими словами "
  "(«X tuition», «X sat», «best Y colleges») иногда уходят в карточку заведения US02.01. Назначения с уровнем low (контекст URL) ошибаются примерно в каждом втором случае, "
  "поэтому в разметке они помечены признаком needs_review. Типичные ошибки: запросы с опечатками, названия вузов без слов-маркеров, составные запросы, по которым в одной фразе два вопроса.")
p("Ограничения проверки. Размечал тот же автор, который писал правила, поэтому оценка, вероятно, завышена. Выборка в 250 фраз даёт интервал около ±6 пунктов на общую точность "
  "и не позволяет оценить точность отдельных листьев. Выборка простая по фразам, а не по объёму запросов: частые фразы весят так же, как редкие. "
  "Для листа можно утверждать только то, что в нём есть реальные примеры (раздел 4). Перед использованием в продукте нужна независимая разметка не менее 300 фраз вторым человеком.")
h2("8.3. Открытые вопросы")
bullets([
    "Нужна ли платформе (подростки 10–18 лет) ветвь US27 с дошкольным уходом. Она составляет заметную долю корпуса и построена, чтобы решение принималось по данным, а не по умолчанию.",
    "Брать ли в основную модель названия школ как самостоятельные экземпляры: корпус содержит десятки тысяч названий школ, а не их типов.",
    "UNK-очередь (около 4% фраз) требует ручной разметки или новых правил. Каждое изменение правил требует новой контрольной выборки.",
    "Динамика (раздел 6) остаётся гипотезой до появления журналов сессий.",
    "Поисковая видимость сайтов не равна интересу населения. Для оценки веса ветвей нужны данные о посещаемости или опросы.",
])

# ---- 9 изменения ----
h1("9. Что изменилось относительно v1.1")
tb(["Что", "v1.1 (23 ноября 2026)", "v2.0 (30 ноября 2026)"], [list(r) for r in C.CHANGES], widths=[28, 68, 74])

# ---- приложение ----
h1("Приложение A. Паспорт выгрузок")
p("Строка паспорта: код источника, файл (имя усечено), геопризнак, число строк в таблице, строк US и исключённых. Код S01–S20 совпадает с v1.1, S21–S76 присвоены по времени выгрузки.")
rows = []
for _, r in passport.iterrows():
    fn = r.file; m = re.search(r"_(\d{4})-(\d{2})-(\d{2})_(\d{2})-(\d{2})-(\d{2})", fn)
    stamp = f"{m.group(3)}.{m.group(2)} {m.group(4)}:{m.group(5)}:{m.group(6)}" if m else ""
    name = fn.split("-organic")[0] if fn.startswith("sheet_") is False else fn.replace(".csv", "")
    rows.append([r.src, name[:44], stamp, "Country" if r.geo == "Country" else "Top location", n(r.total), n(r.us), n(r.excluded)])
tb(["Код", "Источник", "Выгрузка", "Геопризнак", "Всего", "US", "Исключено"], rows, widths=[11, 58, 25, 22, 14, 14, 26], align=[0, 0, 0, 0, 2, 2, 2])
p("Два источника S19 и S20 — таблицы Google Sheets collegeboard.org из v1.1, выгруженные в CSV; остальные — CSV UTF-16 с разделителем табуляция.")

DOC = D

# ===================== MARKDOWN =====================
def md_escape(s): return s.replace("|", "\\|")
def to_md():
    L = [f"# Онтология образовательного выбора США", "", f"MainExperts · Версия {VERSION} · {DATE}", "",
         f"{len(branches)} ветвей · {n_groups} групп · {n_leaves} конечных вопросов", ""]
    for b in D:
        t = b[0]
        if t == "h1": L += ["", f"## {b[1]}", ""]
        elif t == "h2": L += ["", f"### {b[1]}", ""]
        elif t == "h3": L += ["", f"**{b[1]}**", ""]
        elif t == "p": L += [b[1], ""]
        elif t == "branch": L += ["", f"### {b[1]}", "", f"*{b[2]}*", ""]
        elif t == "bullets": L += [f"- {x}" for x in b[1]] + [""]
        elif t == "numbered": L += [f"{i}. {x}" for i, x in enumerate(b[1], 1)] + [""]
        elif t == "table":
            head, rows = b[1], b[2]
            L += ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
            L += ["| " + " | ".join(md_escape(str(c)) for c in r) + " |" for r in rows] + [""]
        elif t == "leaves":
            for it in b[1]:
                exs = ", ".join(f"`{e}` ({o})" for e, o in it["ex"])
                L.append(f"- **{it['code']}** {it['title']} {it['spec']} Фраз: {n(it['count'])}. Примеры: {exs}.")
            L.append("")
    return "\n".join(L)
open(f"{OUT}/ontology_us_v2.md", "w", encoding="utf-8").write(to_md())

# ===================== СХЕМА JSON =====================
schema = dict(
    version=VERSION, date="2026-11-30", market="US", language="ru",
    primitives=[dict(name=a, distinguishes=b, loss=c) for a, b, c in C.PRIMITIVES],
    derived=[dict(name=a, definition=b) for a, b in C.DERIVED],
    branches=[dict(id=b["code"], title=b["title"], origin=b["origin"], intro=b["intro"], boundary_notes=b["notes"],
                   groups=[dict(title=g["title"], leaves=g["leaves"]) for g in b["groups"]],
                   leaves=[dict(id=k, title=v["title"], spec=v["spec"], parent=b["code"], count_phrases=cu.get(k, 0), count_observations=co.get(k, 0),
                                examples=[dict(text=e["text"], obs_id=e["obs"], volume=e["volume"]) for e in ex.get(k, [])], v11_examples=v.get("v11_examples", []))
                           for k, v in b["leaves"].items()]) for b in branches],
    outcomes=[dict(id=o["code"], title=o["title"], definition=o["definition"], result=o["result"], count_phrases=cu.get(o["code"], 0), count_observations=co.get(o["code"], 0)) for o in tree["outcomes"]],
    entities=[dict(family=a, types=b, distinguish=c) for a, b, c in C.ENTITIES],
    relations=[dict(source=a, relation=b, target=c, constraint=d) for a, b, c, d in C.RELATIONS],
    fields=[dict(field=a, value=b, stored_with=c) for a, b, c in C.FIELDS],
    lifecycles=[dict(object=a, sequence=b, branches=c) for a, b, c in C.LIFECYCLES],
    transitions=[dict(state=a, event=b, condition=c, next=d, status="hypothesis") for a, b, c, d in C.TRANSITIONS],
    checks=chk,
    control_sample=dict(n=250, unk=unk_ctrl, evaluated=int(len(ev)), strict=k_strict / len(ev), soft=float(ev.verdict.mean()), wilson95=[lo, hi]),
)
json.dump(schema, open(f"{OUT}/ontology_us_v2_schema.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ===================== HTML =====================
def to_html():
    data = json.dumps(dict(branches=schema["branches"], outcomes=schema["outcomes"], total=tot_u, obs=tot_o), ensure_ascii=False)
    return """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Онтология образовательного выбора США</title>
<style>
:root{--bg:#fff;--fg:#14213d;--mut:#5a6b8c;--acc:#2d4da6;--band:#eef3ff;--line:#dbe3f5}
@media (prefers-color-scheme:dark){:root{--bg:#10151f;--fg:#e8edf8;--mut:#93a3c4;--acc:#8fb0ff;--band:#18213a;--line:#27324f}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,Segoe UI,Roboto,sans-serif}
header{padding:20px 16px;max-width:980px;margin:0 auto}h1{margin:0 0 4px;font-size:26px}.sub{color:var(--mut)}
.bar{position:sticky;top:0;background:var(--bg);padding:10px 16px;border-bottom:1px solid var(--line);z-index:5}
.bar div{max-width:980px;margin:0 auto;display:flex;gap:8px;flex-wrap:wrap}
input{flex:1;min-width:200px;padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:inherit}
button{padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--band);color:var(--fg);cursor:pointer;font:inherit}
main{max-width:980px;margin:0 auto;padding:8px 16px 60px}
details{border:1px solid var(--line);border-radius:10px;margin:10px 0;background:var(--bg)}
summary{cursor:pointer;padding:12px 14px;font-weight:600;display:flex;justify-content:space-between;gap:10px}
summary span.n{color:var(--mut);font-weight:400;white-space:nowrap}
.body{padding:0 14px 12px}.grp{margin:12px 0 4px;color:var(--acc);font-weight:600;font-size:13px;text-transform:uppercase}
.leaf{padding:8px 0;border-top:1px solid var(--line)}.code{color:var(--acc);font-weight:700}.spec{color:var(--mut)}
.ex{display:inline-block;margin:3px 6px 0 0;padding:2px 8px;border-radius:12px;background:var(--band);font-size:13px;cursor:pointer}
.ex small{color:var(--mut)}.note{color:var(--mut);font-size:13px;margin:8px 0}.hit{background:#ffe58a55}
#info{position:fixed;left:0;right:0;bottom:0;background:var(--band);border-top:1px solid var(--line);padding:10px 16px;display:none}
@media (max-width:600px){h1{font-size:21px}summary{flex-direction:column}}
</style></head><body>
<header><h1>Онтология образовательного выбора США</h1>
<div class="sub">MainExperts · версия 2.0 · 30 ноября 2026 · """ + f"{len(branches)} ветвей · {n_leaves} конечных вопросов · {n(tot_u)} формулировок · {n(tot_o)} наблюдений" + """</div></header>
<div class="bar"><div><input id="q" placeholder="Поиск по вопросам, примерам и кодам (например: fafsa, US24.01, tuition)"><button id="open">Развернуть всё</button><button id="close">Свернуть</button></div></div>
<main id="root"></main>
<div id="info"></div>
<script id="d" type="application/json">""" + data.replace("</", "<\\/") + """</script>
<script>
const D=JSON.parse(document.getElementById('d').textContent);
const root=document.getElementById('root'),info=document.getElementById('info');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(){
  let h='';
  for(const b of D.branches){
    const cnt=b.leaves.reduce((a,l)=>a+l.count_phrases,0);
    h+=`<details data-b="${b.id}"><summary><span>${b.id} · ${esc(b.title)}</span><span class="n">${cnt.toLocaleString('ru')} фраз</span></summary><div class="body">`;
    for(const t of b.intro)h+=`<p class="note">${esc(t)}</p>`;
    for(const g of b.groups){
      h+=`<div class="grp">${esc(g.title)}</div>`;
      for(const id of g.leaves){const l=b.leaves.find(x=>x.id===id);
        h+=`<div class="leaf" data-t="${esc((l.id+' '+l.title+' '+l.spec+' '+l.examples.map(e=>e.text).join(' ')).toLowerCase())}"><span class="code">${l.id}</span> ${esc(l.title)} <span class="spec">${esc(l.spec)}</span> <span class="spec">· ${l.count_phrases.toLocaleString('ru')} фраз</span><div>`+
        l.examples.map(e=>`<span class="ex" data-o="${esc(e.obs_id)}" data-v="${e.volume??''}">${esc(e.text)} <small>${esc(e.obs_id)}</small></span>`).join('')+`</div></div>`;}
    }
    for(const t of b.boundary_notes)h+=`<p class="note">${esc(t)}</p>`;
    h+='</div></details>';
  }
  h+='<details><summary><span>Исходы вне дерева</span></summary><div class="body">'+D.outcomes.map(o=>`<div class="leaf"><span class="code">${o.id}</span> ${esc(o.title)} <span class="spec">${esc(o.definition)} · ${o.count_phrases.toLocaleString('ru')} фраз</span></div>`).join('')+'</div></details>';
  root.innerHTML=h;
}
render();
root.addEventListener('click',e=>{const x=e.target.closest('.ex');if(!x)return;
  info.style.display='block';info.innerHTML=`Источник: <b>${x.dataset.o}</b> — код источника и номер строки в таблице (с учётом строки заголовков). Полная разметка: <b>markup_observations.csv.gz</b>, поле obs_id. Объём запроса: ${x.dataset.v||'нет'}.`;});
document.getElementById('q').addEventListener('input',e=>{
  const q=e.target.value.trim().toLowerCase();
  document.querySelectorAll('details[data-b]').forEach(d=>{let any=false;
    d.querySelectorAll('.leaf').forEach(l=>{const m=!q||l.dataset.t.includes(q);l.style.display=m?'':'none';if(m)any=true;});
    d.style.display=(!q||any||d.querySelector('summary').textContent.toLowerCase().includes(q))?'':'none';if(q&&any)d.open=true;});});
document.getElementById('open').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=true);
document.getElementById('close').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=false);
</script></body></html>"""
open(f"{OUT}/ontology_us_v2_explorer.html", "w", encoding="utf-8").write(to_html())

# ===================== PDF =====================
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, LongTable, KeepTogether,
                                PageBreak, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.fonts import addMapping

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DJ", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJ-B", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DJ-I", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJ-BI", FD + "DejaVuSans-Bold.ttf"))
addMapping("DJ", 0, 0, "DJ"); addMapping("DJ", 1, 0, "DJ-B"); addMapping("DJ", 0, 1, "DJ-I"); addMapping("DJ", 1, 1, "DJ-BI")
NAVY, ACC, BAND, LINE, MUT = colors.HexColor("#14213D"), colors.HexColor("#2D4DA6"), colors.HexColor("#EEF3FF"), colors.HexColor("#DBE3F5"), colors.HexColor("#5A6B8C")
S = dict(
    p=ParagraphStyle("p", fontName="DJ", fontSize=8.6, leading=12.2, textColor=NAVY, spaceAfter=5),
    h1=ParagraphStyle("h1", fontName="DJ-B", fontSize=16, leading=20, textColor=NAVY, spaceBefore=4, spaceAfter=8),
    h2=ParagraphStyle("h2", fontName="DJ-B", fontSize=11.5, leading=15, textColor=ACC, spaceBefore=8, spaceAfter=5),
    h3=ParagraphStyle("h3", fontName="DJ-B", fontSize=9, leading=12, textColor=NAVY, spaceBefore=6, spaceAfter=3),
    branch=ParagraphStyle("br", fontName="DJ-B", fontSize=12.5, leading=16, textColor=ACC, spaceBefore=10, spaceAfter=1),
    meta=ParagraphStyle("meta", fontName="DJ", fontSize=7.5, leading=10, textColor=MUT, spaceAfter=4),
    leaf=ParagraphStyle("leaf", fontName="DJ", fontSize=8.3, leading=11.6, textColor=NAVY, leftIndent=9, firstLineIndent=-9, spaceAfter=3.2),
    cell=ParagraphStyle("c", fontName="DJ", fontSize=7.3, leading=9.4, textColor=NAVY),
    cellh=ParagraphStyle("ch", fontName="DJ-B", fontSize=7.3, leading=9.4, textColor=ACC),
    cellr=ParagraphStyle("cr", fontName="DJ", fontSize=7.3, leading=9.4, textColor=NAVY, alignment=2),
    cellhr=ParagraphStyle("chr", fontName="DJ-B", fontSize=7.3, leading=9.4, textColor=ACC, alignment=2),
    toc=ParagraphStyle("toc", fontName="DJ", fontSize=10, leading=17, textColor=NAVY),
)
W_CONTENT = 170 * mm

class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h1":
            self.notify("TOCEntry", (0, f.getPlainText(), self.page))

def footer(c, d):
    c.saveState(); c.setFont("DJ", 7); c.setFillColor(MUT)
    c.setStrokeColor(LINE); c.line(20 * mm, 14 * mm, 190 * mm, 14 * mm)
    c.drawString(20 * mm, 10 * mm, "MainExperts  /  Онтология образовательного выбора · США"); c.drawRightString(190 * mm, 10 * mm, str(d.page))
    c.restoreState()
def top_rule(c, d):
    c.saveState(); c.setStrokeColor(ACC); c.setLineWidth(2.2); c.line(20 * mm, 285 * mm, 190 * mm, 285 * mm); c.restoreState(); footer(c, d)

def esc(s): return html.escape(str(s), quote=False)
def tbl(head, rows, widths, align):
    nc = len(head); align = align or [0] * nc
    tot = sum(widths); cw = [w / tot * W_CONTENT for w in widths]
    hd = [Paragraph(esc(h), S["cellhr"] if align[i] == 2 else S["cellh"]) for i, h in enumerate(head)]
    body = [[Paragraph(esc(c), S["cellr"] if align[i] == 2 else S["cell"]) for i, c in enumerate(r)] for r in rows]
    t = LongTable([hd] + body, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E4EBFC")), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FE")])]))
    return t

story = []
# обложка
story += [Spacer(1, 22 * mm), Paragraph("<font color='#2D4DA6'><b>MainExperts</b></font>", ParagraphStyle("b", fontName="DJ-B", fontSize=14, leading=18)),
          Paragraph(f"Версия {VERSION} · {DATE}", S["meta"]), Spacer(1, 14 * mm),
          Paragraph("Онтология<br/>образовательного<br/>выбора <font color='#2D4DA6'>США</font>", ParagraphStyle("t", fontName="DJ-B", fontSize=34, leading=40, textColor=NAVY)),
          Spacer(1, 8 * mm),
          Paragraph("Модель поисковых задач, образовательных сущностей и связей для портала MainExperts. Основана на запросах из поисковой базы США: "
                    f"{chk['файлов']} выгрузок, {n(tot_o)} наблюдений, {n(tot_u)} уникальных формулировок.", ParagraphStyle("st", fontName="DJ", fontSize=10.5, leading=15, textColor=MUT)),
          Spacer(1, 9 * mm)]
band = Table([[Paragraph(f"<font size=20 color='#2D4DA6'><b>{len(branches)}</b></font><br/><font size=8 color='#5A6B8C'>ветвей</font>", S["p"]),
               Paragraph(f"<font size=20 color='#2D4DA6'><b>{n_groups}</b></font><br/><font size=8 color='#5A6B8C'>групп</font>", S["p"]),
               Paragraph(f"<font size=20 color='#2D4DA6'><b>{n_leaves}</b></font><br/><font size=8 color='#5A6B8C'>конечных вопроса</font>", S["p"])]],
             colWidths=[W_CONTENT / 3] * 3)
band.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BAND), ("LINEBEFORE", (0, 0), (0, 0), 3, ACC), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
story += [band, Spacer(1, 12 * mm)]
toc = TableOfContents(); toc.levelStyles = [S["toc"]]; toc.dotsMinLevel = -1
story += [toc, NextPageTemplate("body"), PageBreak()]

first_h1 = True
for b in D:
    t = b[0]
    if t == "h1":
        if not first_h1: story.append(CondPageBreak(75 * mm))
        first_h1 = False
        story.append(Paragraph(esc(b[1]), S["h1"]))
    elif t == "h2": story.append(Paragraph(esc(b[1]), S["h2"]))
    elif t == "h3": story.append(Paragraph(esc(b[1]), S["h3"]))
    elif t == "p": story.append(Paragraph(esc(b[1]), S["p"]))
    elif t == "branch":
        story.append(CondPageBreak(45 * mm)); story.append(Paragraph(esc(b[1]), S["branch"])); story.append(Paragraph(esc(b[2]), S["meta"]))
    elif t == "bullets":
        for x in b[1]: story.append(Paragraph("• " + esc(x), S["leaf"]))
    elif t == "numbered":
        for i, x in enumerate(b[1], 1): story.append(Paragraph(f"{i}. " + esc(x), S["leaf"]))
    elif t == "table":
        story.append(tbl(b[1], b[2], b[3] or [1] * len(b[1]), b[4])); story.append(Spacer(1, 6))
    elif t == "leaves":
        for it in b[1]:
            exs = ", ".join(f"<font color='#2D4DA6'>{esc(e)}</font> <font color='#5A6B8C' size=6.5>{esc(o)}</font>" for e, o in it["ex"])
            story.append(Paragraph(f"<font color='#2D4DA6'><b>{it['code']}</b></font> {esc(it['title'])} {esc(it['spec'])} "
                                   f"<font color='#5A6B8C'>Фраз: {n(it['count'])}.</font> Примеры: {exs}.", S["leaf"]))

doc = Doc(f"{OUT}/ontology_us_v2.pdf", pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=20 * mm,
          title="Онтология образовательного выбора США", author="MainExperts")
fr_c = Frame(20 * mm, 20 * mm, 170 * mm, 257 * mm, id="c", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
fr_b = Frame(20 * mm, 20 * mm, 170 * mm, 257 * mm, id="b", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [fr_c], onPage=footer), PageTemplate("body", [fr_b], onPage=top_rule)])
doc.multiBuild(story)
print("PDF", os.path.getsize(f"{OUT}/ontology_us_v2.pdf"), "MD", os.path.getsize(f"{OUT}/ontology_us_v2.md"))
