#!/usr/bin/env python3
"""Демонстрационный каталог вузов и программ для прототипа ЛК. ВСЕ ДАННЫЕ ВЫМЫШЛЕНЫ: названия вузов, сроки, цены, рейтинги, требования.
Нужен только чтобы проверить сценарии прототипа (поиск, сравнение, проверка допуска, заявка, корзина). Не использовать как справочник.
Выход: docs/site-lk/demo-catalog.json. Запуск: python3 scripts/gen_demo_catalog.py
"""
import json, os, random, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rnd = random.Random(20261202)
TODAY = datetime.date(2026, 12, 2)
# страна: (название, валюта, диапазон платы в год, экзамен, канал подачи, города, языковое требование)
C = {
 "GB": ("Великобритания", "£", (18000, 38000), "IELTS 6.5", "через единый портал подачи", ["Манчестер", "Лидс", "Бристоль", "Эдинбург"], 6.5),
 "NL": ("Нидерланды", "€", (11000, 21000), "IELTS 6.5", "через национальный портал", ["Делфт", "Утрехт", "Гронинген"], 6.5),
 "DE": ("Германия", "€", (0, 3500), "TestDaF или IELTS 6.5", "через вуз или центр оценки документов", ["Мюнхен", "Ахен", "Дрезден"], 6.5),
 "AE": ("ОАЭ", "AED", (60000, 120000), "IELTS 6.0", "напрямую в вуз", ["Дубай", "Абу-Даби"], 6.0),
 "US": ("США", "$", (28000, 58000), "TOEFL 90 или IELTS 6.5", "через единую заявку или напрямую", ["Бостон", "Остин", "Сиэтл"], 6.5),
 "RU": ("Россия", "₽", (250000, 600000), "ЕГЭ по профильным предметам", "через портал приёма или напрямую", ["Москва", "Санкт-Петербург", "Казань", "Новосибирск"], 0),
 "KZ": ("Казахстан", "₸", (1500000, 3500000), "ЕНТ или внутренний экзамен", "напрямую в вуз", ["Астана", "Алматы"], 0),
 "TR": ("Турция", "$", (6000, 14000), "внутренний экзамен", "напрямую в вуз", ["Стамбул", "Анкара"], 0),
 "SG": ("Сингапур", "S$", (28000, 45000), "IELTS 6.5", "напрямую в вуз", ["Сингапур"], 6.5),
 "CA": ("Канада", "C$", (22000, 40000), "IELTS 6.5", "через провинциальный портал", ["Торонто", "Ванкувер"], 6.5),
}
PRE = ["Northbridge", "Eastgate", "Lakemont", "Silverfield", "Aurelia", "Kestrel", "Meridian", "Valdorf", "Crescent", "Bayline", "Harlow", "Stonehaven", "Orion", "Westmoor", "Avalon", "Brightwater", "Kingsford", "Redcliff", "Marlow", "Sunridge"]
RU_N = ["Приволжский технологический университет", "Северо-Западный институт управления", "Уральский инженерный университет", "Сибирский университет наук о данных", "Балтийский гуманитарный университет"]
DIRS = {"it": ["Computer Science", "Software Engineering", "Data Science", "Cybersecurity"], "business": ["Business Management", "Finance and Accounting", "Marketing"], "eng": ["Mechanical Engineering", "Electrical Engineering", "Civil Engineering"],
        "med": ["Biomedical Science", "Pharmacy", "Nursing"], "design": ["Graphic Design", "Architecture", "Interaction Design"], "law": ["Law", "International Relations"], "sci": ["Physics", "Mathematics", "Chemistry"], "edu": ["Education and Pedagogy", "Psychology"]}
DIRN = {"it": "IT и данные", "business": "Бизнес и финансы", "eng": "Инженерия", "med": "Медицина и науки о жизни", "design": "Дизайн и архитектура", "law": "Право и международные отношения", "sci": "Точные науки", "edu": "Педагогика и психология"}
unis, progs = [], []
cc_list = list(C)
for i in range(20):
    cc = cc_list[i % len(cc_list)]; name_c, cur, (lo, hi), exam, chan, cities, lang = C[cc]
    nm = (RU_N[(i // len(cc_list)) % len(RU_N)] if cc == "RU" else (f"{PRE[i]} University" if i % 3 else f"{PRE[i]} Institute of Technology")) if cc != "KZ" else f"Университет {PRE[i]} (Казахстан)"
    uid = f"u{i + 1:02d}"; city = rnd.choice(cities); rank = rnd.randint(40, 600)
    unis.append(dict(id=uid, name=nm, cc=cc, country=name_c, city=city, rank=rank, students=rnd.randint(6, 48) * 1000, founded=rnd.randint(1840, 2004), blurb=f"Вымышленный вуз для демонстрации: {rnd.choice(['сильный технический профиль', 'широкий выбор программ', 'много проектной работы', 'упор на практику и стажировки', 'исследовательский университет'])}."))
    dirs = rnd.sample(list(DIRS), 3)
    for d in dirs:
        t = rnd.choice(DIRS[d]); level = rnd.choice(["Бакалавриат", "Бакалавриат", "Магистратура", "Колледж, базовый уровень"])
        yrs = {"Бакалавриат": rnd.choice([3, 4]), "Магистратура": rnd.choice([1, 2]), "Колледж, базовый уровень": rnd.choice([2, 3])}[level]
        fee = 0 if (cc == "DE" and rnd.random() < .6) else int(round(rnd.uniform(lo, hi) / (1000 if hi > 20000 else 100))) * (1000 if hi > 20000 else 100)
        dl = TODAY + datetime.timedelta(days=rnd.choice([9, 12, 18, 25, 33, 47, 62, 80, 110, 150]))
        title_prefix = {"Бакалавриат": "BSc/BA", "Магистратура": "MSc", "Колледж, базовый уровень": "Diploma"}[level]
        title = (f"{t}" if cc in ("RU", "KZ") else f"{title_prefix} {t}")
        reqs = ["Аттестат или оценки за последние два года", ("Подтверждение языка: " + exam) if lang else ("Результаты: " + exam), "Мотивационное письмо"]
        if level == "Магистратура": reqs.append("Диплом бакалавра с приложением оценок")
        if rnd.random() < .5: reqs.append("Рекомендация учителя или преподавателя")
        if d in ("design",): reqs.append("Портфолио (8–12 работ)")
        progs.append(dict(id=f"p{len(progs) + 1:03d}", uni=uid, title=title, level=level, dir=d, dirn=DIRN[d], years=yrs, fee=fee, cur=cur, deadline=dl.isoformat(), exam=exam, lang_min=lang, age_min=(17 if level != "Магистратура" else 21), intake=2029 if level != "Магистратура" else 2028,
                          seats=rnd.randint(25, 220), channel=chan, appfee=(0 if cc in ("RU", "KZ") else rnd.choice([0, 60, 90, 120])), reqs=reqs, desc=f"Вымышленная программа «{title}» в вузе {nm}: {yrs} {'года' if yrs in (2, 3, 4) else 'год'}, обучение очно.", site=f"https://demo.{uid}.example/{len(progs) + 1}"))
out = dict(disclaimer="ВСЕ ДАННЫЕ ВЫМЫШЛЕНЫ: вузы, программы, сроки, цены, рейтинги и требования сгенерированы для демонстрации прототипа; реальных вузов с такими данными нет. Не использовать как справочник.", today=TODAY.isoformat(), dirs=DIRN, countries={k: v[0] for k, v in C.items()}, unis=unis, programs=progs)
json.dump(out, open(os.path.join(ROOT, "docs/site-lk/demo-catalog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(unis), "вузов", len(progs), "программ")
