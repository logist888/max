#!/usr/bin/env python3
"""Древо сайта MainExperts по онтологии: данные docs/site-tree/*.json -> реестр Markdown, JSON, интерактивный HTML.

Источники: docs/site-tree/global-tree.json (глобальная онтология v2.0, 22 ветви, 327 листьев),
us-tree.json (онтология США v2.0, 28 ветвей, 203 листа, число фраз), pages-global.json и pages-us.json
(адрес, название, тип страницы и элементы ответа каждого листа).
Запуск: python3 scripts/build_site_tree.py
Выход: docs/33-derevo-sajta.md, docs/html/site-tree.html, docs/site-tree/site-tree.json
"""
import json, os, re, html, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs", "site-tree")
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf8"))
GT, UT, PG, PU = J("global-tree.json"), J("us-tree.json"), J("pages-global.json"), J("pages-us.json")

# ---------------------------------------------------------------- типы страниц
TYPES = {
    "CAT": ("Каталог", "Список объектов с фильтрами", True),
    "CARD": ("Карточка", "Одна сущность, поля со своим источником и датой", True),
    "GUIDE": ("Справка", "Правило или порядок с источником и датой", True),
    "HAND": ("Выход", "Переход к официальному оператору с пояснением", True),
    "REG": ("Проверка в реестре", "Статус или запись, ответ по запросу", False),
    "CHECK": ("Проверка", "Условие по профилю человека: выполнено, не выполнено, неизвестно, конфликт данных", False),
    "CALC": ("Расчёт", "Формула с входными данными и результатом", False),
    "CMP": ("Сравнение", "Таблица вариантов по выбранным критериям", False),
    "FLOW": ("Процедура", "Пошаговое действие с подтверждением", False),
    "PLAN": ("План", "Персональный маршрут или шаг", False),
    "TRACK": ("Состояние дела", "Статус личного объекта в кабинете", False),
}

# ---------------------------------------------------------------- разделы верхнего уровня
SECTIONS = [
    ("choose", "Выбрать путь", "Цель, ограничения, устройство систем и ступеней", ["Q01", "Q02"]),
    ("careers", "Профессии и работа", "Профессия, допуск к ней, стажировка, труд", ["Q19"]),
    ("study", "Найти и сравнить", "Организации, программы, наборы, поиск, показатели, статус", ["Q03", "Q04", "Q05", "Q06", "Q07", "Q08"]),
    ("exams", "Экзамены и подготовка", "Испытания, результаты, материалы и план подготовки", ["Q10", "Q20"]),
    ("admission", "Поступить", "Допуск, подача заявки, решение и зачисление", ["Q09", "Q11", "Q12"]),
    ("recognition", "Квалификации и признание", "Что подтверждает документ и где он признаётся", ["Q13"]),
    ("money", "Деньги", "Цена, бюджет, финансирование", ["Q14", "Q15"]),
    ("life", "Виза и жизнь", "Въезд и пребывание, жильё, поддержка", ["Q16", "Q18"]),
    ("studying", "Учёба и переходы", "Ход обучения, перевод, пауза, завершение", ["Q17", "Q22"]),
    ("help", "Помощь и контакты", "Приёмные, события, пробные занятия, консультации", ["Q21"]),
]
QBR = {  # код ветви -> (адрес ветви внутри раздела, основной объект выдачи по главе 10 онтологии)
    "Q01": ("goal-and-route", "Профиль человека и маршрут"),
    "Q02": ("systems-and-levels", "Система образования, ступень, переход"),
    "Q03": ("institutions", "Организация, подразделение, кампус"),
    "Q04": ("programmes", "Программа с реализациями"),
    "Q05": ("intakes", "Реализация, набор, расписание"),
    "Q06": ("search-and-compare", "Реализация, набор или занятие"),
    "Q07": ("outcomes-and-rankings", "Показатель, свидетельство, рейтинг"),
    "Q08": ("status-and-accreditation", "Регуляторный статус и запись реестра"),
    "Q09": ("eligibility", "Результаты критериев для набора"),
    "Q10": ("assessment-and-results", "Испытание, попытка, результат"),
    "Q11": ("application", "Индивидуальное дело и варианты"),
    "Q12": ("offers-and-enrolment", "Решение, оффер, зачисление"),
    "Q13": ("qualifications", "Квалификация, документ, признание"),
    "Q14": ("costs-and-budget", "Статьи маршрута, начисления, платежи"),
    "Q15": ("funding", "Инструмент финансирования и дело"),
    "Q16": ("visa-and-stay", "Разрешение и условия пребывания"),
    "Q17": ("progress", "Участие и прогресс в обучении"),
    "Q18": ("living-and-support", "Условия жизни и поддержка"),
    "Q19": ("professions-and-work", "Профессия, допуск, рабочая возможность"),
    "Q20": ("preparation", "Материал и план подготовки"),
    "Q21": ("contacts-and-events", "Контакт, событие, консультация"),
    "Q22": ("transfer-and-completion", "Перевод, смена, завершение"),
}
SEC_OF = {b: s[0] for s in SECTIONS for b in s[3]}
SEC_NAME = {s[0]: s[1] for s in SECTIONS}

USBR = {  # код -> (раздел, адрес ветви в /us/)
    "US01": ("careers", "career-choice"), "US02": ("study", "colleges"), "US03": ("study", "majors-and-programmes"),
    "US04": ("choose", "levels-and-degrees"), "US05": ("study", "format-and-pace"), "US06": ("exams", "school-record"),
    "US07": ("exams", "exam-choice"), "US08": ("exams", "test-prep"), "US09": ("exams", "scores-and-sending"),
    "US10": ("exams", "credit-and-placement"), "US11": ("admission", "application-materials"),
    "US12": ("admission", "applying-and-decisions"), "US13": ("studying", "transfer-and-start"),
    "US14": ("money", "cost-of-attendance"), "US15": ("money", "grants-and-scholarships"),
    "US16": ("money", "financial-aid-application"), "US17": ("money", "paying-saving-loans"),
    "US18": ("life", "international-route"), "US19": ("life", "campus-and-student-life"),
    "US20": ("studying", "progress-and-graduate-outcomes"), "US21": ("study", "short-programmes-and-alternatives"),
    "US22": ("recognition", "accreditation-and-recognition"), "US23": ("admission", "admission-profile"),
    "US24": ("study", "k12-school-choice"), "US25": ("admission", "k12-enrolment"),
    "US26": ("study", "k12-programmes-and-support"), "US27": ("study", "early-childhood-care"),
    "US28": ("careers", "teaching-careers"),
}
# соответствие ветвей США глобальным по главе 8 онтологии (US01–US23); US24–US28 глобальной модели не покрыты
US2Q = {"US01": "Q01/Q19", "US02": "Q03/Q06/Q07", "US03": "Q04", "US04": "Q02/Q13", "US05": "Q05/Q06", "US06": "Q10/Q11",
        "US07": "Q10", "US08": "Q20", "US09": "Q10/Q11", "US10": "Q10/Q13/Q17", "US11": "Q11", "US12": "Q07/Q11/Q12/Q14",
        "US13": "Q12/Q17/Q22", "US14": "Q14", "US15": "Q15", "US16": "Q15", "US17": "Q14/Q15", "US18": "Q16",
        "US19": "Q03/Q18", "US20": "Q07/Q17/Q19", "US21": "Q02/Q04/Q06", "US22": "Q08/Q13", "US23": "Q07/Q09",
        "US24": "—", "US25": "—", "US26": "—", "US27": "—", "US28": "—"}

ENTITIES = [  # шаблоны карточек: идентификатор, адрес, носитель идентичности, откуда ведут листья
    ("E01", "/institutions/{slug-id}", "Организация", "Q03", "Идентичность: организация, подразделение, кампус и площадка — разные объекты со своими ID"),
    ("E02", "/campuses/{slug-id}", "Кампус или площадка", "Q03, Q18", "Привязан к организации; место реализации отдельно от места регистрации"),
    ("E03", "/programmes/{slug-id}", "Программа", "Q04", "Тип программы; содержание, квалификация и учебный план — свои факты"),
    ("E04", "/programmes/{slug-id}/offerings/{id}", "Реализация программы", "Q05", "Формат, язык, площадка, период; цена и требования относятся к реализации"),
    ("E05", "/intakes/{id}", "Набор", "Q05, Q09", "Приёмный цикл: окна, правила допуска, места; требования и срок относятся к набору"),
    ("E06", "/assessments/{slug}", "Испытание", "Q10", "Спецификация испытания отдельно от попытки и от результата"),
    ("E07", "/qualifications/{slug-id}", "Квалификация", "Q13", "Три отдельных факта: требования завершены, квалификация присуждена, документ выпущен"),
    ("E08", "/funding/{slug-id}", "Инструмент финансирования", "Q15", "Программа поддержки отдельно от личного дела и решения"),
    ("E09", "/professions/{slug}", "Профессия", "Q19", "Описание, допуск, показатели труда с регионом, периодом и единицей"),
    ("E10", "/rules/{id}", "Правило допуска", "Q09", "Версия правила: область, категория, цикл, интервал действия, источник"),
]
ACCOUNT = [  # объекты состояний главы 6 онтологии -> разделы кабинета (живут вне индекса)
    ("/account/profile/", "Профиль человека", "Цель, ограничения, предпочтения, документы-подтверждения", "Q01"),
    ("/account/shortlist/", "Короткий список", "Сохранённые варианты и подписки на изменения", "Q06"),
    ("/account/dossier/", "Досье документов", "Пакет подтверждений, статусы получения", "Q11"),
    ("/account/exam-attempts/", "Попытки оценки", "Запланирована → начата → сдана → результат опубликован", "Q10"),
    ("/account/applications/", "Заявки", "Черновик → передана → получена → проверяется → рассмотрена", "Q11, Q12"),
    ("/account/offers/", "Варианты и офферы", "Рассматривается → место предложено → принято, отклонено или истекло", "Q12"),
    ("/account/enrolments/", "Зачисление и участие", "Оформление подтверждено → участие активно → приостановлено, прекращено или завершено", "Q12, Q17, Q22"),
    ("/account/recognition-cases/", "Дела о признании", "Дело открыто → комплект проверен → решение принято → пересмотрено", "Q13"),
    ("/account/funding-cases/", "Дела о финансировании", "Инструмент найден → дело передано → поддержка утверждена → действует", "Q15"),
    ("/account/permits/", "Разрешения на пребывание", "Дело передано → рассматривается → одобрено → действует → истекло", "Q16"),
    ("/account/payments/", "Начисления и платежи", "Начисление, платёж, возврат, остаток", "Q14"),
    ("/account/family/", "Роли и представительство", "Обучающийся и представитель: полномочия на отдельные операции", "Q09, Q11"),
    ("/account/settings/", "Настройки", "Язык интерфейса, рынок, уведомления, согласия", "—"),
]
FLOWS = [
    ("Поиск и поступление", "Контекст набора сохраняется до официальной подачи.",
     ["Q06.02a", "Q04.01", "Q06.02b", "Q09.01", "Q09.02", "Q11.01", "Q11.06", "Q12.01"]),
    ("Бюджет и финансирование", "Если бюджет не сходится, возврат к подбору с новыми параметрами.",
     ["Q14.01", "Q14.05", "Q14.06", "Q15.01", "Q15.02", "Q15.04", "Q14.07", "Q06.05"]),
    ("Оффер и въезд", "Условия предложения проверяются до принятия; миграционное дело ведёт официальный орган.",
     ["Q12.01", "Q12.02", "Q12.09", "Q12.04a", "Q12.06", "Q16.02", "Q16.05", "Q16.09"]),
    ("Признание документа", "Признание и допуск имеют разные основания; результат одного не подставляется в другой.",
     ["Q13.01", "Q13.04", "Q13.08", "Q13.05a", "Q09.03", "Q09.02"]),
    ("От цели к маршруту", "Личный маршрут остаётся основой для всех дальнейших подборов.",
     ["Q01.01", "Q01.03", "Q01.04", "Q01.05", "Q06.01", "Q06.04", "Q01.06"]),
    ("От учёбы к работе", "Практика и профессиональный допуск зависят от страны и профессии.",
     ["Q19.01", "Q19.06", "Q19.04", "Q19.07", "Q22.05a", "Q22.07b"]),
]
COUNTRY_HUBS = [  # профили стран: главная страны и основные узлы (по присланным картам UK 1.0 и FR 2.0 и онтологиям v4)
    ("us", "США", "онтология США v2.0 (28 ветвей, 203 листа, 501 242 формулировки)", "раскрыт полностью (раздел 5 реестра)"),
    ("uk", "Великобритания", "карта сайта UK 1.0 от 23.11.2026, 15 узлов U01–U15", "семь групп: study, choose, apprenticeships, admissions, student-life, careers, help; листья не раскрыты здесь"),
    ("fr", "Франция", "карта сайта FR 2.0 от 25.11.2026", "девять разделов: ecoles, formations-courtes, etudes-superieures, etablissements, villes, orientation, admission, diplomes, vie-etudiante; листья не раскрыты здесь"),
    ("ru", "Россия", "российская модель 1.0, 23 ветви, 238 сигнатур", "профиль не раскрыт; соответствия в главе 8 глобальной онтологии"),
    ("ca", "Канада", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("ch", "Швейцария", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("it", "Италия", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("ae", "ОАЭ", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("es", "Испания", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("sg", "Сингапур", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("hk", "Гонконг", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("cn", "Материковый Китай", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("de", "Германия", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
    ("au", "Австралия", "профиль глобальной онтологии v2.0", "профиль не раскрыт"),
]

# ---------------------------------------------------------------- сборка модели
def build():
    nodes = []  # плоский список страниц
    gleaf = {}
    for b in GT:
        sec = SEC_OF[b["code"]]
        bslug, obj = QBR[b["code"]]
        for g in b["groups"]:
            for l in g["leaves"]:
                p = PG[l["code"]]
                gleaf[l["code"]] = dict(code=l["code"], layer="global", section=sec, branch=b["code"], branch_name=b["name"],
                                        group=g["name"], url=f"/{sec}/{bslug}/{p['slug']}/", name=p["name"], type=p["type"],
                                        blocks=p["blocks"], action=l["action"], result=l["result"])
    uleaf = {}
    for b in UT:
        sec, bslug = USBR[b["code"]]
        for g in b["groups"]:
            for l in g["leaves"]:
                p = PU[l["code"]]
                uleaf[l["code"]] = dict(code=l["code"], layer="us", section=sec, branch=b["code"], branch_name=b["name"],
                                        group=g["name"], url=f"/us/{sec}/{bslug}/{p['slug']}/", name=p["name"], type=p["type"],
                                        blocks=p["blocks"], text=l["text"], phrases=l["phrases"], examples=l["examples"][:3])
    return gleaf, uleaf

def uniq_check(gleaf, uleaf):
    allu = [x["url"] for x in list(gleaf.values()) + list(uleaf.values())]
    dup = [u for u, c in collections.Counter(allu).items() if c > 1]
    assert not dup, dup
    for x in list(gleaf.values()) + list(uleaf.values()):
        assert re.fullmatch(r"[a-z0-9/\-]+", x["url"]), x["url"]

def esc(s): return (s or "").replace("|", "\\|")

def md_leaf_table(rows, us=False):
    if us:
        out = ["| Код | Страница | Адрес | Тип | Фраз | Элементы ответа |", "|---|---|---|---|---:|---|"]
    else:
        out = ["| Код | Страница | Адрес | Тип | Элементы ответа |", "|---|---|---|---|---|"]
    for r in rows:
        bl = "; ".join(r["blocks"])
        if us:
            out.append(f"| {r['code']} | {esc(r['name'])} | `{r['url']}` | {r['type']} | {r['phrases'] if r['phrases'] is not None else '—'} | {esc(bl)} |")
        else:
            out.append(f"| {r['code']} | {esc(r['name'])} | `{r['url']}` | {r['type']} | {esc(bl)} |")
    return out

def gen_md(gleaf, uleaf):
    L = []
    ng, nu = len(gleaf), len(uleaf)
    idx = lambda ls: sum(1 for x in ls if TYPES[x["type"]][2])
    cg = collections.Counter(x["type"] for x in gleaf.values()); cu = collections.Counter(x["type"] for x in uleaf.values())
    ngr = sum(len(b["groups"]) for b in GT); nur = sum(len(b["groups"]) for b in UT)
    L += ["# Древо сайта MainExperts по онтологии образовательного выбора", "",
          "Версия 1.0 от 1 декабря 2026. Проект структуры; ни одна страница не опубликована, адреса проектные. "
          "Основа: глобальная онтология v2.0 от 26.11.2026 (22 ветви, 327 листьев) и онтология США v2.0 от 30.11.2026 "
          "(28 ветвей, 203 листа, 501 242 формулировки). Интерактивная версия — `docs/html/site-tree.html`, данные — `docs/site-tree/site-tree.json`. "
          "Сборка — `scripts/build_site_tree.py`.", "",
          "Разметка: **известно** — взято из онтологий дословно (коды, формулировки, число фраз в США); **вывод** — выбор сборки (разделы, адреса, тип страницы, элементы ответа); "
          "**гипотеза** — что страницу будут искать и использовать так, как здесь описано; **пробел** — чего нет в источниках.", "",
          "## 1. Принципы построения", "",
          "1. Единица сайта — лист онтологии. Лист по правилу неделимости онтологии возвращает один тип проверяемого результата на одном носителе, поэтому ему соответствует одна страница или один рабочий экран. Дальше делить нельзя: меняется контракт ответа.",
          "2. Ниже листа лежат неделимые **элементы ответа** (каждый — отдельный проверяемый компонент страницы со своим источником, датой и статусом) и **экземпляры** (организация, программа, набор), которые получают собственные адреса по шаблонам сущностей (раздел 4).",
          "3. Дерево задач и каталог сущностей разделены. Адреса задач лежат в разделах `/{раздел}/{ветвь}/{лист}/`, адреса сущностей — в плоских пространствах `/institutions/…`, `/programmes/…`, `/intakes/…`, `/assessments/…`. Пересечений нет: пространства сущностей зарезервированы в корне и не совпадают с адресами разделов.",
          "4. Страна — слой поверх общего дерева. Общий адрес даёт общее правило и выбор страны, локальный профиль (`/{cc}/…`) отвечает по правилам и источникам своей системы. Профиль США раскрыт полностью, UK и Франция подключены по присланным картам.",
          "5. Статус знания у каждого элемента: есть в источнике, вывод, гипотеза, неизвестно. Результат без подтверждённого источника не показывается как факт.",
          "6. Рабочие экраны (проверки, расчёты, сравнения, процедуры, планы, кабинет) живут вне индекса. В индекс попадают только справки, карточки, каталоги и выходы к официальным операторам, и только после проверки содержания и источника.", "",
          "### Итог в числах", "",
          "| Показатель | Значение |", "|---|---:|",
          f"| Разделов верхнего уровня | {len(SECTIONS)} |", f"| Ветвей глобального дерева | {len(GT)} |",
          f"| Групп внутри ветвей (глобальных) | {ngr} |", f"| Листьев-страниц глобального дерева | {ng} |",
          f"| Из них индексируемых по типу | {idx(gleaf.values())} |",
          f"| Ветвей США | {len(UT)} |", f"| Групп (США) | {nur} |", f"| Листьев-страниц США | {nu} |",
          f"| Из них индексируемых по типу | {idx(uleaf.values())} |",
          f"| Шаблонов сущностей | {len(ENTITIES)} |", f"| Разделов кабинета | {len(ACCOUNT)} |",
          f"| Подключённых профилей стран | {len(COUNTRY_HUBS)} |", "",
          "Типы страниц и правило индексации:", ""]
    L += ["| Тип | Название | Что возвращает | В индекс | Глобальных | США |", "|---|---|---|---|---:|---:|"]
    for t, (n, d, i) in TYPES.items():
        L.append(f"| {t} | {n} | {d} | {'да' if i else 'нет'} | {cg.get(t, 0)} | {cu.get(t, 0)} |")
    L += ["", "## 2. Общая схема", "", "```", "/                                   выбор языка → /{язык}/",
          "/{язык}/                            главная: поиск и 10 разделов"]
    for s in SECTIONS:
        L.append(f"├─ /{s[0]}/ {' ' * (max(1, 22 - len(s[0])))}{s[1]}: {', '.join(QBR[b][0] for b in s[3])}")
    L += ["├─ /countries/                       хаб профилей стран: /{cc}/",
          "├─ /institutions/ /programmes/ /intakes/ /assessments/ /qualifications/ /funding/ /professions/ /rules/   сущности",
          "├─ /tools/                           реестр всех проверок, расчётов и сравнений",
          "├─ /account/                         кабинет (вне индекса)", "└─ /sources/                         источники, версии, статус знания", "```", "",
          "Язык страницы и язык обучения хранятся отдельно. Целевые адреса локализации: `/en/…`, `/ru/…`; корень `/` ведёт к выбору языка. Адреса ниже приведены без языкового префикса.", "",
          "### Разделы и ветви", "",
          "| Раздел | Адрес | Ветвь | Код | Основной объект выдачи | Групп | Листьев |", "|---|---|---|---|---|---:|---:|"]
    for s in SECTIONS:
        for bc in s[3]:
            b = next(x for x in GT if x["code"] == bc)
            L.append(f"| {s[1]} | `/{s[0]}/{QBR[bc][0]}/` | {b['name']} | {bc} | {QBR[bc][1]} | {len(b['groups'])} | {sum(len(g['leaves']) for g in b['groups'])} |")
    L += ["", "## 3. Глобальное дерево страниц", "",
          "Группа «Дополнительные самостоятельные задачи» в онтологии объединяет листья, которые возвращают самостоятельный результат вне двух основных групп ветви; в дереве они лежат в той же ветви без отдельного уровня адреса.", ""]
    n = 0
    for s in SECTIONS:
        L += [f"### 3.{SECTIONS.index(s) + 1}. {s[1]} (`/{s[0]}/`)", "", s[2] + ".", ""]
        for bc in s[3]:
            b = next(x for x in GT if x["code"] == bc)
            L += [f"**▸ {bc} · {b['name']}** (`/{s[0]}/{QBR[bc][0]}/`)", "", f"Страница ветви — хаб: перечень групп и листьев, общий поиск по ветви. Основной объект выдачи: {QBR[bc][1].lower()}.", ""]
            for g in b["groups"]:
                rows = [gleaf[l["code"]] for l in g["leaves"]]
                L += [f"**{g['name']}** — {len(rows)}", ""] + md_leaf_table(rows) + [""]
                n += len(rows)
    assert n == ng
    L += ["## 4. Шаблоны сущностей", "",
          "Экземпляры сущностей — страницы с устойчивым идентификатором. Задачи (раздел 3) ведут на карточки, карточки ведут на задачи. Имя и URL без контекста не доказывают тождества двух объектов.", "",
          "| Шаблон | Адрес | Сущность | Из ветвей | Правило идентичности |", "|---|---|---|---|---|"]
    for e in ENTITIES:
        L.append(f"| {e[0]} | `{e[1]}` | {e[2]} | {e[3]} | {e[4]} |")
    L += ["", "Требования, цена, наличие места и срок подачи относятся к применимому набору, а не к организации. Расписание организации, дата испытания и срок подачи — разные события и источники.", ""]

    L += ["## 5. Профиль США (`/us/`)", "",
          "Онтология США v2.0 построена на 76 выгрузках органических ключей за 23 и 30 ноября 2026; 501 242 уникальных формулировки; разметка выполнена правилами; точность оценена только по общей контрольной выборке из 250 фраз, по отдельным листьям она неизвестна. Число фраз по листу — **известно** из отчёта; оно показывает видимость в поиске по сайтам выборки, а не долю интересов населения и не спрос. Школьные каталоги и справочники по местам (US24, US27) сдвигают долю в свою сторону.", "",
          "Ветви US01–US23 покрыты глобальной моделью (глава 8, столбец «Глобальные ветви»), US24–US28 (школы K-12, дошкольный уход, педагогическая профессия) в глобальной модели не покрыты — **пробел** общей онтологии; рекомендуется добавить их в глобальную версию 2.1.", ""]
    L += ["| Ветвь | Название | Раздел | Адрес | Глобальные ветви | Листьев | Фраз |", "|---|---|---|---|---|---:|---:|"]
    for b in UT:
        sec, bs = USBR[b["code"]]
        nl = sum(len(g["leaves"]) for g in b["groups"]); ph = sum((l["phrases"] or 0) for g in b["groups"] for l in g["leaves"])
        L.append(f"| {b['code']} | {b['name']} | {SEC_NAME[sec]} | `/us/{sec}/{bs}/` | {US2Q[b['code']]} | {nl} | {ph} |")
    L.append("")
    for s in SECTIONS:
        bs = [b for b in UT if USBR[b["code"]][0] == s[0]]
        if not bs: continue
        L += [f"### 5.{SECTIONS.index(s) + 1}. {s[1]} — США", ""]
        for b in bs:
            L += [f"**▸ {b['code']} · {b['name']}** (`/us/{USBR[b['code']][0]}/{USBR[b['code']][1]}/`)", ""]
            for g in b["groups"]:
                rows = [uleaf[l["code"]] for l in g["leaves"]]
                L += [f"**{g['name']}** — {len(rows)}", ""] + md_leaf_table(rows, True) + [""]

    L += ["## 6. Кабинет (`/account/`, вне индекса)", "",
          "Состояния объектов взяты из главы 6 глобальной онтологии. Переход записывается событием: исполнитель, объект, исходное состояние, условие, момент, основание, новое состояние. Из оффера нельзя вывести дату зачисления, факт оплаты или начало обучения: каждое утверждение строится по собственному событию.", "",
          "| Адрес | Раздел | Динамика объекта | Ветви |", "|---|---|---|---|"]
    for a in ACCOUNT:
        L.append(f"| `{a[0]}` | {a[1]} | {a[2]} | {a[3]} |")
    L += ["", "## 7. Переходы между страницами", "",
          "Шесть сквозных сценариев. Пунктир в схеме — возможное действие или выход к официальному каналу; последующий шаг зависит от ответа и состояния человека.", ""]
    for i, (nm, note, codes) in enumerate(FLOWS, 1):
        L += [f"### 7.{i}. {nm}", "", note, "", "| Шаг | Код | Страница | Адрес | Тип |", "|---:|---|---|---|---|"]
        for k, c in enumerate(codes, 1):
            x = gleaf[c]
            L.append(f"| {k} | {c} | {x['name']} | `{x['url']}` | {x['type']} |")
        L.append("")
    L += ["## 8. Профили стран и согласование с картами UK и Франции", "",
          "| Адрес | Страна | Основа | Статус профиля |", "|---|---|---|---|"]
    for h in COUNTRY_HUBS:
        L.append(f"| `/{h[0]}/` | {h[1]} | {h[2]} | {h[3]} |")
    L += ["", "Соответствие разделов присланных карт UK и Франции общему дереву:", "",
          "| Карта | Узел | Общий раздел | Комментарий |", "|---|---|---|---|",
          "| UK | Find & compare `/uk/study/` | study | совпадает |",
          "| UK | Choose a path `/uk/choose/` | choose | совпадает |",
          "| UK | Apprenticeships `/uk/apprenticeships/` | study, careers | **расхождение**: в общем дереве нет раздела работы-через-обучение; это тип маршрута (фильтр каталога) и тема карьерной ветви Q19 |",
          "| UK | Admissions `/uk/admissions/` | admission, exams | объединяет два общих раздела |",
          "| UK | Costs & student life `/uk/student-life/` | money, life | объединяет два общих раздела |",
          "| UK | Careers `/uk/careers/` | careers | совпадает |",
          "| UK | Help & account `/uk/help/` | help, account | совпадает |",
          "| FR | Школы и лицеи `/fr/ecoles` | study (K-12) | в общем дереве школьный уровень глобально не раскрыт, только в США (US24–US26) |",
          "| FR | Короткие программы `/fr/formations-courtes` | study | в общем дереве короткие программы — фильтр, в США отдельная ветвь US21 |",
          "| FR | Высшее образование `/fr/etudes-superieures` | study | совпадает |",
          "| FR | Учебные заведения `/fr/etablissements` | study | совпадает |",
          "| FR | Города и регионы `/fr/villes` | — | **расхождение**: общего дерева по месту нет; предложение — хаб `/countries/{cc}/places/` |",
          "| FR | Ориентация и профессии `/fr/orientation` | choose, careers | объединяет два общих раздела |",
          "| FR | Поступление `/fr/admission` | admission, exams | объединяет два общих раздела |",
          "| FR | Дипломы и признание `/fr/diplomes` | recognition | совпадает |",
          "| FR | Студенческая жизнь `/fr/vie-etudiante` | money, life | объединяет два общих раздела |", ""]
    L += ["## 9. Ограничения и пробелы", "",
          "- **Известно.** Коды, формулировки, группы и результаты листьев (327 и 203); число фраз у листьев США; цепочки состояний главы 6; задачи портала главы 10.",
          "- **Вывод сборки.** Разбиение на 10 разделов, адреса, типы страниц, элементы ответа (получены разбором результата и формулировки листа, без добавления фактов), шаблоны сущностей, разделы кабинета, шесть сценариев. Разметку страниц выполнили параллельные проходы моделей по единым правилам; автоматическая проверка — полнота, формат адреса, уникальность. **Ручной проверки названий и типов страниц нет.**",
          "- **Гипотеза.** Что разделение «задачи / сущности» выдерживает нагрузку SEO; что рабочие экраны можно полностью держать вне индекса; что один адрес на лист достаточен в странах, где процедуры различаются сильнее общего контракта.",
          "- **Пробел.** Листья UK, Франции и остальных 12 профилей не раскрыты; нет объёмов спроса (онтологии сумм поискового спроса не агрегируют: географии и показатели источников различаются); нет данных по языкам, кроме английского и русского названий; US24–US28 отсутствуют в глобальной модели.",
          "- **Риски.** Число страниц (530 листьев плюс каталоги сущностей) превышает возможность редакторского наполнения; требуется очередь запуска по подтверждённому спросу и наличию данных. Дерево не заменяет источников: правила, цены, сроки берутся только из подтверждённых утверждений с источником и датой.", ""]
    return "\n".join(L)

# ---------------------------------------------------------------- HTML
def gen_html(gleaf, uleaf):
    def leaf_li(r, us=False):
        ph = f' <span class="ph">{r["phrases"]} фраз</span>' if us and r.get("phrases") is not None else ""
        bl = "".join(f"<li>{html.escape(b)}</li>" for b in r["blocks"])
        return (f'<li class="leaf" data-t="{r["type"]}" data-s="{html.escape((r["code"] + " " + r["name"] + " " + r["url"]).lower())}">'
                f'<span class="code">{r["code"]}</span> <b>{html.escape(r["name"])}</b> '
                f'<span class="tp tp-{r["type"]}">{r["type"]}</span>{ph}<br><code>{r["url"]}</code>'
                f'<ul class="bl">{bl}</ul></li>')
    parts = []
    for s in SECTIONS:
        inner = []
        for bc in s[3]:
            b = next(x for x in GT if x["code"] == bc)
            grp = []
            for g in b["groups"]:
                grp.append(f'<details><summary>{html.escape(g["name"])} <i>{len(g["leaves"])}</i></summary><ul>' + "".join(leaf_li(gleaf[l["code"]]) for l in g["leaves"]) + "</ul></details>")
            inner.append(f'<details class="br"><summary>{bc} · {html.escape(b["name"])} <code>/{s[0]}/{QBR[bc][0]}/</code></summary>{"".join(grp)}</details>')
        usb = [b for b in UT if USBR[b["code"]][0] == s[0]]
        us_html = ""
        if usb:
            us_in = []
            for b in usb:
                grp = []
                for g in b["groups"]:
                    grp.append(f'<details><summary>{html.escape(g["name"])} <i>{len(g["leaves"])}</i></summary><ul>' + "".join(leaf_li(uleaf[l["code"]], True) for l in g["leaves"]) + "</ul></details>")
                us_in.append(f'<details class="br us"><summary>{b["code"]} · {html.escape(b["name"])} <code>/us/{s[0]}/{USBR[b["code"]][1]}/</code></summary>{"".join(grp)}</details>')
            us_html = f'<details class="uslayer"><summary>Профиль США · {sum(len(g["leaves"]) for b in usb for g in b["groups"])} страниц</summary>{"".join(us_in)}</details>'
        n = sum(len(g["leaves"]) for bc in s[3] for b in GT if b["code"] == bc for g in b["groups"])
        parts.append(f'<details class="sec" open><summary><b>{html.escape(s[1])}</b> <code>/{s[0]}/</code> <i>{n}</i></summary><p class="muted">{html.escape(s[2])}</p>{"".join(inner)}{us_html}</details>')
    ent = "".join(f"<tr><td>{e[0]}</td><td><code>{e[1]}</code></td><td>{e[2]}</td><td>{e[3]}</td></tr>" for e in ENTITIES)
    acc = "".join(f"<tr><td><code>{a[0]}</code></td><td>{a[1]}</td><td>{a[2]}</td></tr>" for a in ACCOUNT)
    legend = "".join(f'<span class="tp tp-{t}">{t}</span> {n} — {d}<br>' for t, (n, d, i) in TYPES.items())
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MainExperts · Древо сайта</title><style>
:root{{--bg:#f8f8f8;--ink:#101010;--gold:#c0a870;--goldd:#8f7640;--card:#fff;--line:#e0e0e0;--mut:#5f5f5f}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 system-ui,"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}}
header{{background:#101010;color:#fff;padding:22px clamp(16px,4vw,48px)}}header h1{{margin:0 0 6px;font-size:26px;font-weight:600}}header p{{margin:0;color:#c8c8c8;max-width:900px}}
main{{max-width:1200px;margin:auto;padding:16px clamp(16px,4vw,48px) 60px}}.bar{{position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:5;display:flex;gap:10px;flex-wrap:wrap;border-bottom:1px solid var(--line)}}
input,select{{font:inherit;padding:8px 12px;border:1px solid #c8c8c8;border-radius:6px;background:#fff}}input{{flex:1;min-width:220px}}
details{{margin:6px 0}}summary{{cursor:pointer;padding:6px 8px;border-radius:6px}}summary:hover{{background:#efe8d8}}
.sec{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:8px;padding:6px 12px}}.sec>summary{{font-size:18px}}
.br{{margin-left:12px}}.br>summary{{font-weight:600}}.us>summary{{color:var(--goldd)}}.uslayer{{margin-left:12px;border-top:1px dashed var(--gold);margin-top:10px}}
ul{{list-style:none;padding-left:14px;margin:4px 0}}.leaf{{padding:7px 10px;margin:4px 0;background:#fcfbf8;border:1px solid #ece7da;border-radius:6px}}
.code{{font:12px ui-monospace,Menlo,monospace;color:var(--goldd)}}code{{font:12px ui-monospace,Menlo,monospace;color:#444}}
.tp{{font:11px ui-monospace,Menlo,monospace;padding:1px 6px;border-radius:4px;background:#101010;color:#fff}}.tp-CHECK,.tp-CALC,.tp-CMP,.tp-FLOW,.tp-PLAN,.tp-TRACK,.tp-REG{{background:#5f5f5f}}
.ph{{font-size:12px;color:var(--goldd)}}.bl{{padding-left:18px;margin:4px 0 0;list-style:disc;color:var(--mut);font-size:13px}}i{{color:var(--mut);font-style:normal;font-size:12px}}
.muted{{color:var(--mut);margin:2px 8px}}table{{border-collapse:collapse;width:100%;background:#fff;font-size:13px}}td,th{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
h2{{margin:28px 0 8px}}.hidden{{display:none!important}}.legend{{font-size:13px;color:var(--mut)}}
</style></head><body><header><h1>MainExperts · Древо сайта</h1>
<p>По онтологии образовательного выбора: глобальная v2.0 (22 ветви, 327 листьев) и США v2.0 (28 ветвей, 203 листа). Проект структуры от 01.12.2026; адреса проектные, страницы не опубликованы. Лист — неделимая страница; под листом — элементы ответа.</p></header>
<main><div class="bar"><input id="q" placeholder="Поиск по коду, названию или адресу: Q09.02, допуск, /money/"><select id="t"><option value="">Все типы</option>{"".join(f'<option>{t}</option>' for t in TYPES)}</select><button id="ex">Раскрыть всё</button><button id="co">Свернуть</button></div>
<p class="legend">{legend}</p>{"".join(parts)}
<h2>Шаблоны сущностей</h2><table><tr><th>Шаблон</th><th>Адрес</th><th>Сущность</th><th>Ветви</th></tr>{ent}</table>
<h2>Кабинет (вне индекса)</h2><table><tr><th>Адрес</th><th>Раздел</th><th>Динамика</th></tr>{acc}</table></main>
<script>
const q=document.getElementById('q'),t=document.getElementById('t');
function f(){{const s=q.value.trim().toLowerCase(),tp=t.value;let open=!!(s||tp);
document.querySelectorAll('.leaf').forEach(l=>{{const ok=(!s||l.dataset.s.includes(s))&&(!tp||l.dataset.t===tp);l.classList.toggle('hidden',!ok)}});
document.querySelectorAll('details').forEach(d=>{{if(open){{d.open=!!d.querySelector('.leaf:not(.hidden)')}}}})}}
q.oninput=f;t.onchange=f;
document.getElementById('ex').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=true);
document.getElementById('co').onclick=()=>document.querySelectorAll('details.br,details.uslayer').forEach(d=>d.open=false);
</script></body></html>"""

def main():
    g, u = build(); uniq_check(g, u)
    md = gen_md(g, u)
    open(os.path.join(ROOT, "docs", "33-derevo-sajta.md"), "w", encoding="utf8").write(md)
    os.makedirs(os.path.join(ROOT, "docs", "html"), exist_ok=True)
    open(os.path.join(ROOT, "docs", "html", "site-tree.html"), "w", encoding="utf8").write(gen_html(g, u))
    json.dump({"version": "1.0", "date": "2026-12-01", "sections": [dict(slug=s[0], name=s[1], branches=s[3]) for s in SECTIONS],
               "global": list(g.values()), "us": list(u.values()), "entities": ENTITIES, "account": ACCOUNT},
              open(os.path.join(D, "site-tree.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("страниц", len(g), len(u), "md строк", md.count("\n"))

if __name__ == "__main__":
    main()
