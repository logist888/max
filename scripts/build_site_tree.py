#!/usr/bin/env python3
"""Единая онтологическая карта сайта MainExperts: реестр Markdown, интерактивный HTML.

Источник — docs/site-tree/unified.json (собирается scripts/site_tree_unify.py из глобальной онтологии v2.0, онтологии США v2.0
и сопоставления листьев us-to-q.json).
Запуск: python3 scripts/site_tree_unify.py && python3 scripts/build_site_tree.py
Выход: docs/33-derevo-sajta.md, docs/html/site-tree.html
"""
import json, os, re, html, collections
import site_tree_unify as U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = U.D
SECTIONS, QBR, SEC_OF = U.SECTIONS, U.QBR, U.SEC_OF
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
    ("us", "США", "онтология США v2.0 (501 242 формулировки)", "сведён в единое дерево: данные США — в листьях, 5 новых ветвей N01–N05"),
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


# ---------------------------------------------------------------- модель
def load():
    d = json.load(open(os.path.join(D, "unified.json"), encoding="utf8"))
    leaves = {x["code"]: x for x in d["leaves"]}
    return d["branches"], leaves

ORIG = {"global": "Г", "us-added": "Д", "us-branch": "Н"}
CONF = {"high": "высокая", "medium": "средняя", "low": "низкая", "source": "—"}

def esc(s): return (s or "").replace("|", "\\|")
def sec_name(code): return next(s[1] for s in SECTIONS if s[0] == code)
def burl(b): return f"/{b['section']}/{b['slug']}/"

def us_cell(x):
    if not x["us"]: return "—"
    codes = ", ".join(e["code"] for e in x["us"])
    return f"{x['phrases_us']} · {codes}"

def md_leaf_table(rows):
    out = ["| Код | Ист. | Страница | Адрес | Тип | США: фраз · коды | Элементы ответа |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['code']} | {ORIG[r['origin']]} | {esc(r['name'])} | `{r['url']}` | {r['type']} | {us_cell(r)} | {esc('; '.join(r['blocks']))} |")
    return out

def gen_md(branches, leaves):
    L = []
    nl = len(leaves); cnt = collections.Counter(x["origin"] for x in leaves.values())
    ng = sum(len(g["leaves"]) for b in branches for g in b["groups"]); ngr = sum(len(b["groups"]) for b in branches)
    idx = sum(1 for x in leaves.values() if TYPES[x["type"]][2]); withus = sum(1 for x in leaves.values() if x["us"])
    ph = sum(x["phrases_us"] for x in leaves.values())
    ct = collections.Counter(x["type"] for x in leaves.values())
    mp = json.load(open(os.path.join(D, "us-to-q.json"), encoding="utf8"))
    mc = collections.Counter((v["conf"] if v["q"] else "null") for v in mp.values())
    L += ["# Единая онтологическая карта сайта MainExperts", "",
          "Версия 2.0 от 1 декабря 2026 (заменяет версию 1.0, где глобальное дерево и профиль США шли отдельно). Проект структуры; страницы не опубликованы, адреса проектные. "
          "Основа: глобальная онтология v2.0 от 26.11.2026 (22 ветви, 327 листьев) и онтология США v2.0 от 30.11.2026 (28 ветвей, 203 листа, 501 242 формулировки), сведённые в одно дерево. "
          "Интерактивная версия — `docs/html/site-tree.html`, данные — `docs/site-tree/unified.json`, сборка — `scripts/site_tree_unify.py` и `scripts/build_site_tree.py`.", "",
          "Разметка: **известно** — из онтологий дословно (коды, формулировки, число фраз США); **вывод** — выбор сборки (разделы, адреса, типы страниц, элементы ответа, сопоставление листьев США с глобальными); **гипотеза** — предположение об использовании; **пробел** — чего нет в источниках.", "",
          "## 1. Принципы построения", "",
          "1. Одна задача — одна страница. Лист онтологии возвращает один тип проверяемого результата на одном носителе, поэтому ему соответствует одна страница или рабочий экран. Ниже листа лежат неделимые **элементы ответа** и **экземпляры** сущностей (раздел 6).",
          "2. Страна — свойство листа, а не отдельное дерево. Американские данные встроены в листья: число фраз, дословные запросы, уверенность сопоставления. Профиль страны добавляет локальные правила и источники к той же странице.",
          "3. Дерево глобальной онтологии принято каноническим. Лист США без пары в нём не создаёт дубля: он либо становится свидетельством глобального листа, либо добавляется как лист-дополнение (код `Qxx.xNN`, ист. «Д»), либо входит в новую ветвь (коды `N01`–`N05`, ист. «Н»).",
          "4. Ветви школьного, дошкольного уровня и педагогической профессии (US24–US28) в глобальной модели отсутствуют; они оформлены как предложение пяти новых ветвей v2.1.",
          "5. Задачи и сущности разделены. Задачи — `/{раздел}/{ветвь}/{лист}/`; сущности — плоские пространства `/institutions/…`, `/programmes/…`, `/intakes/…`, `/assessments/…`, не пересекающиеся с разделами.",
          "6. У каждого утверждения статус знания: есть в источнике, вывод, гипотеза, неизвестно. Рабочие экраны (проверки, расчёты, сравнения, процедуры, планы, кабинет) вне индекса; в индекс идут справки, карточки, каталоги и выходы к официальным операторам после проверки содержания и источника.", "",
          "### Итог в числах", "", "| Показатель | Значение |", "|---|---:|",
          f"| Разделов верхнего уровня | {len(SECTIONS)} |", f"| Ветвей | {len(branches)} (22 глобальные и 5 новых) |", f"| Групп | {ngr} |",
          f"| Страниц-листьев | {nl} |", f"| — из глобальной онтологии (Г) | {cnt['global']} |",
          f"| — дополнения из онтологии США в существующих ветвях (Д) | {cnt['us-added']} |", f"| — листья новых ветвей (Н) | {cnt['us-branch']} |",
          f"| Листьев с американскими данными | {withus} |", f"| Фраз США, привязанных к листьям | {ph} |",
          f"| Листьев по типу индексируемых | {idx} |", f"| Шаблонов сущностей | {len(ENTITIES)} |", f"| Разделов кабинета | {len(ACCOUNT)} |",
          f"| Профилей стран | {len(COUNTRY_HUBS)} |", "", "Типы страниц и правило индексации:", "",
          "| Тип | Название | Что возвращает | В индекс | Страниц |", "|---|---|---|---|---:|"]
    for t, (n, d, i) in TYPES.items():
        L.append(f"| {t} | {n} | {d} | {'да' if i else 'нет'} | {ct.get(t, 0)} |")
    L += ["", "## 2. Общая схема", "", "```", "/                                   выбор языка → /{язык}/", "/{язык}/                            главная: поиск и 10 разделов"]
    for s in SECTIONS:
        L.append(f"├─ /{s[0]}/ {' ' * max(1, 22 - len(s[0]))}{s[1]}: {', '.join(next(b['slug'] for b in branches if b['code'] == c) for c in s[3])}")
    L += ["├─ /countries/                       профили стран: /{cc}/", "├─ /institutions/ /programmes/ /intakes/ /assessments/ /qualifications/ /funding/ /professions/ /rules/   сущности",
          "├─ /tools/                           реестр проверок, расчётов и сравнений", "├─ /account/                         кабинет (вне индекса)", "└─ /sources/                         источники, версии, статус знания", "```", "",
          "Язык страницы и язык обучения хранятся отдельно. Целевые адреса локализации: `/en/…`, `/ru/…`; корень `/` ведёт к выбору языка. Адреса ниже даны без языкового префикса.", "",
          "### Разделы и ветви", "", "| Раздел | Адрес ветви | Ветвь | Код | Основной объект выдачи | Групп | Листьев | Фраз США |", "|---|---|---|---|---|---:|---:|---:|"]
    for s in SECTIONS:
        for c in s[3]:
            b = next(x for x in branches if x["code"] == c)
            lv = [leaves[k] for g in b["groups"] for k in g["leaves"]]
            L.append(f"| {s[1]} | `{burl(b)}` | {b['name']}{' (новая)' if b['new'] else ''} | {c} | {b['obj']} | {len(b['groups'])} | {len(lv)} | {sum(x['phrases_us'] for x in lv)} |")
    L += ["", "## 3. Единое дерево страниц", "",
          "Колонка «Ист.»: Г — лист глобальной онтологии, Д — дополнение из онтологии США, Н — лист новой ветви. Колонка «США»: число фраз выборки США и коды американских листьев, сведённых в эту страницу. Число фраз показывает видимость в поиске по сайтам выборки, а не спрос.", ""]
    for si, s in enumerate(SECTIONS, 1):
        L += [f"### 3.{si}. {s[1]} (`/{s[0]}/`)", "", s[2] + ".", ""]
        for c in s[3]:
            b = next(x for x in branches if x["code"] == c)
            L += [f"**▸ {c} · {b['name']}** (`{burl(b)}`)", "", f"Страница ветви — хаб: группы и листья, поиск по ветви. Основной объект выдачи: {b['obj'].lower()}.", ""]
            for g in b["groups"]:
                rows = [leaves[k] for k in g["leaves"]]
                L += [f"**{g['name']}** — {len(rows)}", ""] + md_leaf_table(rows) + [""]
    # 4 новые ветви и дополнения
    L += ["## 4. Что добавлено к глобальной онтологии (предложение для v2.1)", "",
          "### 4.1. Новые ветви", "", "Эти пять ветвей описаны в онтологии США (US24–US28), в глобальной модели их нет. Решение о включении в глобальную онтологию принимает владелец модели; до решения они помечены как новые.", "",
          "| Код | Ветвь | Раздел | Адрес | Исходная ветвь США | Листьев | Фраз США |", "|---|---|---|---|---|---:|---:|"]
    for b in [x for x in branches if x["new"]]:
        lv = [leaves[k] for g in b["groups"] for k in g["leaves"]]
        L.append(f"| {b['code']} | {b['name']} | {sec_name(b['section'])} | `{burl(b)}` | {b['from_us']} | {len(lv)} | {sum(x['phrases_us'] for x in lv)} |")
    L += ["", "### 4.2. Листья-дополнения в существующих ветвях", "",
          "Листья онтологии США, для которых в глобальных ветвях не нашлось листа с тем же результатом. Это кандидаты на включение в глобальную онтологию.", "",
          "| Код | Ветвь | Страница | Адрес | Тип | Исходный лист США | Фраз | Примечание сопоставления |", "|---|---|---|---|---|---|---:|---|"]
    for x in [x for x in leaves.values() if x["origin"] == "us-added"]:
        e = x["us"][0]
        L.append(f"| {x['code']} | {x['branch']} | {esc(x['name'])} | `{x['url']}` | {x['type']} | {e['code']} | {e['phrases'] or 0} | {esc(e['note'])} |")
    # 5 сопоставление
    L += ["", "## 5. Сопоставление листьев США с глобальными", "",
          f"Сопоставлены 169 листьев US01–US23. С парой: {sum(1 for v in mp.values() if v['q'])}, без пары: {sum(1 for v in mp.values() if not v['q'])}. "
          f"Уверенность (оценка модели по тексту листьев): высокая — {mc['high']}, средняя — {mc['medium']}, низкая — {mc['low']}. "
          "**Вывод, не факт:** сопоставление выполнено моделью без ручной проверки; для листьев с низкой и средней уверенностью нужна выборочная сверка владельцем онтологии. Ветви US24–US28 вошли как новые, их листья в таблице не участвуют.", "",
          "| Лист США | Лист Q | Уверенность | Фраз | Примечание |", "|---|---|---|---:|---|"]
    uph = {e["code"]: e["phrases"] for x in leaves.values() for e in x["us"]}
    for k, v in mp.items():
        qq = v["q"] or f"(новый: {v['branch']})"
        L.append(f"| {k} | {qq} | {CONF[v['conf']]} | {uph.get(k) or 0} | {esc(v.get('note',''))} |")
    # 6.. сущности, кабинет, переходы
    L += ["", "## 6. Шаблоны сущностей", "",
          "Экземпляры сущностей — страницы с устойчивым идентификатором. Задачи (раздел 3) ведут на карточки, карточки ведут на задачи. Имя и адрес без контекста не доказывают тождества двух объектов.", "",
          "| Шаблон | Адрес | Сущность | Из ветвей | Правило идентичности |", "|---|---|---|---|---|"]
    for e in ENTITIES: L.append(f"| {e[0]} | `{e[1]}` | {e[2]} | {e[3]} | {e[4]} |")
    L += ["", "Требования, цена, наличие места и срок подачи относятся к применимому набору, а не к организации. Расписание организации, дата испытания и срок подачи — разные события и источники.", "",
          "## 7. Кабинет (`/account/`, вне индекса)", "",
          "Состояния объектов взяты из главы 6 глобальной онтологии. Переход записывается событием: исполнитель, объект, исходное состояние, условие, момент, основание, новое состояние. Из оффера нельзя вывести дату зачисления, факт оплаты или начало обучения.", "",
          "| Адрес | Раздел | Динамика объекта | Ветви |", "|---|---|---|---|"]
    for a in ACCOUNT: L.append(f"| `{a[0]}` | {a[1]} | {a[2]} | {a[3]} |")
    L += ["", "## 8. Переходы между страницами", "", "Шесть сквозных сценариев; последующий шаг зависит от ответа и состояния человека.", ""]
    for i, (nm, note, codes) in enumerate(FLOWS, 1):
        L += [f"### 8.{i}. {nm}", "", note, "", "| Шаг | Код | Страница | Адрес | Тип |", "|---:|---|---|---|---|"]
        for k, c in enumerate(codes, 1):
            x = leaves[c]; L.append(f"| {k} | {c} | {x['name']} | `{x['url']}` | {x['type']} |")
        L.append("")
    L += ["## 9. Профили стран и согласование с картами UK и Франции", "", "| Адрес | Страна | Основа | Статус профиля |", "|---|---|---|---|"]
    for h in COUNTRY_HUBS: L.append(f"| `/{h[0]}/` | {h[1]} | {h[2]} | {h[3]} |")
    L += ["", "| Карта | Узел | Общий раздел | Комментарий |", "|---|---|---|---|",
          "| UK | Find & compare `/uk/study/` | study | совпадает |", "| UK | Choose a path `/uk/choose/` | choose | совпадает |",
          "| UK | Apprenticeships `/uk/apprenticeships/` | study, careers | **расхождение**: в общем дереве нет раздела работы-через-обучение; это тип маршрута (фильтр каталога) и тема ветви Q19 |",
          "| UK | Admissions `/uk/admissions/` | admission, exams | объединяет два раздела |", "| UK | Costs & student life `/uk/student-life/` | money, life | объединяет два раздела |",
          "| UK | Careers `/uk/careers/` | careers | совпадает |", "| UK | Help & account `/uk/help/` | help, account | совпадает |",
          "| FR | Школы и лицеи `/fr/ecoles` | study (ветви N01, N03) | школьный уровень раскрыт только по США (ветви N01–N03) |",
          "| FR | Короткие программы `/fr/formations-courtes` | study | в общем дереве — фильтр и листья ветви Q02/Q04/Q06 |",
          "| FR | Высшее образование `/fr/etudes-superieures` | study | совпадает |", "| FR | Учебные заведения `/fr/etablissements` | study | совпадает |",
          "| FR | Города и регионы `/fr/villes` | — | **расхождение**: общего дерева по месту нет; предложение — хаб `/countries/{cc}/places/` |",
          "| FR | Ориентация и профессии `/fr/orientation` | choose, careers | объединяет два раздела |", "| FR | Поступление `/fr/admission` | admission, exams | объединяет два раздела |",
          "| FR | Дипломы и признание `/fr/diplomes` | recognition | совпадает |", "| FR | Студенческая жизнь `/fr/vie-etudiante` | money, life | объединяет два раздела |", ""]
    L += ["## 10. Ограничения и пробелы", "",
          "- **Известно.** Коды, формулировки, группы и результаты листьев (327 и 203); число фраз у листьев США; цепочки состояний главы 6; задачи портала главы 10.",
          "- **Вывод сборки.** Разделы, адреса, типы страниц, элементы ответа, сопоставление листьев США с глобальными, шаблоны сущностей, кабинет, сценарии. Разметку выполнили параллельные проходы моделей по единым правилам; автоматически проверены полнота, формат и уникальность адресов. **Ручной проверки названий, типов и сопоставления нет.**",
          "- **Гипотеза.** Что один адрес на задачу выдерживает различия процедур между странами; что рабочие экраны можно держать вне индекса; что американские листья-дополнения нужны глобальной модели.",
          "- **Пробел.** Листья UK, Франции и остальных 12 профилей в дереве не раскрыты и не сведены; нет объёмов спроса (онтологии их не агрегируют); число фраз США показывает видимость сайтов выборки, не спрос; точность разметки фраз по отдельным листьям неизвестна.",
          "- **Риски.** 406 листьев плюс каталоги сущностей превышают возможность редакторского наполнения; нужна очередь запуска по подтверждённому спросу и наличию данных. Дерево не заменяет источников: правила, цены и сроки берутся только из подтверждённых утверждений с источником и датой.", ""]
    return "\n".join(L)

def gen_html(branches, leaves):
    def leaf_li(r):
        us = f'<span class="us">США {r["phrases_us"]}</span>' if r["us"] else ""
        orig = "" if r["origin"] == "global" else f'<span class="og og-{r["origin"]}">{"дополнение" if r["origin"] == "us-added" else "новая ветвь"}</span>'
        bl = "".join(f"<li>{html.escape(b)}</li>" for b in r["blocks"])
        ex = ""
        if r["us"]:
            ex = "<div class='ex'>" + "; ".join(html.escape(f"{e['code']}: {', '.join(e['examples'])}") for e in r["us"][:3]) + "</div>"
        return (f'<li class="leaf" data-t="{r["type"]}" data-u="{1 if r["us"] else 0}" data-s="{html.escape((r["code"] + " " + r["name"] + " " + r["url"]).lower())}">'
                f'<span class="code">{r["code"]}</span> <b>{html.escape(r["name"])}</b> <span class="tp tp-{r["type"]}">{r["type"]}</span> {us} {orig}<br><code>{r["url"]}</code>'
                f'<ul class="bl">{bl}</ul>{ex}</li>')
    parts = []
    for s in SECTIONS:
        inner = []
        for c in s[3]:
            b = next(x for x in branches if x["code"] == c)
            grp = "".join(f'<details><summary>{html.escape(g["name"])} <i>{len(g["leaves"])}</i></summary><ul>' + "".join(leaf_li(leaves[k]) for k in g["leaves"]) + "</ul></details>" for g in b["groups"])
            nw = ' <span class="og og-us-branch">новая ветвь</span>' if b["new"] else ""
            inner.append(f'<details class="br"><summary>{c} · {html.escape(b["name"])}{nw} <code>{burl(b)}</code></summary>{grp}</details>')
        n = sum(len(g["leaves"]) for c in s[3] for b in branches if b["code"] == c for g in b["groups"])
        parts.append(f'<details class="sec" open><summary><b>{html.escape(s[1])}</b> <code>/{s[0]}/</code> <i>{n}</i></summary><p class="muted">{html.escape(s[2])}</p>{"".join(inner)}</details>')
    ent = "".join(f"<tr><td>{e[0]}</td><td><code>{e[1]}</code></td><td>{e[2]}</td><td>{e[3]}</td></tr>" for e in ENTITIES)
    acc = "".join(f"<tr><td><code>{a[0]}</code></td><td>{a[1]}</td><td>{a[2]}</td></tr>" for a in ACCOUNT)
    legend = "".join(f'<span class="tp tp-{t}">{t}</span> {n} — {d}<br>' for t, (n, d, i) in TYPES.items())
    nl = len(leaves)
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MainExperts · Единая карта сайта</title><style>
:root{{--bg:#f8f8f8;--ink:#101010;--gold:#c0a870;--goldd:#8f7640;--card:#fff;--line:#e0e0e0;--mut:#5f5f5f}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 system-ui,"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}}
header{{background:#101010;color:#fff;padding:22px clamp(16px,4vw,48px)}}header h1{{margin:0 0 6px;font-size:26px;font-weight:600}}header p{{margin:0;color:#c8c8c8;max-width:900px}}
main{{max-width:1200px;margin:auto;padding:16px clamp(16px,4vw,48px) 60px}}.bar{{position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:5;display:flex;gap:10px;flex-wrap:wrap;border-bottom:1px solid var(--line)}}
input,select,button{{font:inherit;padding:8px 12px;border:1px solid #c8c8c8;border-radius:6px;background:#fff}}input{{flex:1;min-width:220px}}
details{{margin:6px 0}}summary{{cursor:pointer;padding:6px 8px;border-radius:6px}}summary:hover{{background:#efe8d8}}
.sec{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:8px;padding:6px 12px}}.sec>summary{{font-size:18px}}
.br{{margin-left:12px}}.br>summary{{font-weight:600}}ul{{list-style:none;padding-left:14px;margin:4px 0}}.leaf{{padding:7px 10px;margin:4px 0;background:#fcfbf8;border:1px solid #ece7da;border-radius:6px}}
.code{{font:12px ui-monospace,Menlo,monospace;color:var(--goldd)}}code{{font:12px ui-monospace,Menlo,monospace;color:#444}}
.tp{{font:11px ui-monospace,Menlo,monospace;padding:1px 6px;border-radius:4px;background:#101010;color:#fff}}.tp-CHECK,.tp-CALC,.tp-CMP,.tp-FLOW,.tp-PLAN,.tp-TRACK,.tp-REG{{background:#5f5f5f}}
.us{{font-size:11px;padding:1px 6px;border-radius:4px;background:#efe3c6;color:#7d6226}}.og{{font-size:11px;padding:1px 6px;border-radius:4px;border:1px solid var(--gold);color:var(--goldd)}}
.ex{{font-size:12px;color:var(--goldd);margin-top:3px}}.bl{{padding-left:18px;margin:4px 0 0;list-style:disc;color:var(--mut);font-size:13px}}i{{color:var(--mut);font-style:normal;font-size:12px}}
.muted{{color:var(--mut);margin:2px 8px}}table{{border-collapse:collapse;width:100%;background:#fff;font-size:13px}}td,th{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
h2{{margin:28px 0 8px}}.hidden{{display:none!important}}.legend{{font-size:13px;color:var(--mut)}}
</style></head><body><header><h1>MainExperts · Единая карта сайта</h1>
<p>Одно дерево по онтологии образовательного выбора: 10 разделов, 27 ветвей (22 глобальные и 5 новых), {nl} страниц-листьев. Американские данные встроены в листья. Проект структуры от 01.12.2026; адреса проектные, страницы не опубликованы.</p></header>
<main><div class="bar"><input id="q" placeholder="Поиск по коду, названию или адресу: Q09.02, допуск, /money/"><select id="t"><option value="">Все типы</option>{"".join(f'<option>{t}</option>' for t in TYPES)}</select>
<select id="u"><option value="">Все листья</option><option value="1">Есть данные США</option></select><button id="ex">Раскрыть всё</button><button id="co">Свернуть</button></div>
<p class="legend">{legend}</p>{"".join(parts)}
<h2>Шаблоны сущностей</h2><table><tr><th>Шаблон</th><th>Адрес</th><th>Сущность</th><th>Ветви</th></tr>{ent}</table>
<h2>Кабинет (вне индекса)</h2><table><tr><th>Адрес</th><th>Раздел</th><th>Динамика</th></tr>{acc}</table></main>
<script>
const q=document.getElementById('q'),t=document.getElementById('t'),u=document.getElementById('u');
function f(){{const s=q.value.trim().toLowerCase(),tp=t.value,us=u.value;const open=!!(s||tp||us);
document.querySelectorAll('.leaf').forEach(l=>{{const ok=(!s||l.dataset.s.includes(s))&&(!tp||l.dataset.t===tp)&&(!us||l.dataset.u===us);l.classList.toggle('hidden',!ok)}});
document.querySelectorAll('details').forEach(d=>{{if(open){{d.open=!!d.querySelector('.leaf:not(.hidden)')}}}})}}
q.oninput=f;t.onchange=f;u.onchange=f;
document.getElementById('ex').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=true);
document.getElementById('co').onclick=()=>document.querySelectorAll('details.br').forEach(d=>d.open=false);
</script></body></html>"""

def main():
    branches, leaves = load()
    open(os.path.join(ROOT, "docs", "33-derevo-sajta.md"), "w", encoding="utf8").write(gen_md(branches, leaves))
    os.makedirs(os.path.join(ROOT, "docs", "html"), exist_ok=True)
    open(os.path.join(ROOT, "docs", "html", "site-tree.html"), "w", encoding="utf8").write(gen_html(branches, leaves))
    print("ветвей", len(branches), "листьев", len(leaves))

if __name__ == "__main__":
    main()
