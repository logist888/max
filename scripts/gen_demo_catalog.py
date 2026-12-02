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
DIRN = {"hosp": "Сервис и гостеприимство", "it": "IT и данные", "business": "Бизнес и финансы", "eng": "Инженерия", "med": "Медицина и науки о жизни", "design": "Дизайн и архитектура", "law": "Право и международные отношения", "sci": "Точные науки", "edu": "Педагогика и психология"}
unis, progs = [], []
cc_list = list(C)
for i in range(20):
    cc = cc_list[i % len(cc_list)]; name_c, cur, (lo, hi), exam, chan, cities, lang = C[cc]
    nm = (RU_N[(i // len(cc_list)) % len(RU_N)] if cc == "RU" else (f"{PRE[i]} University" if i % 3 else f"{PRE[i]} Institute of Technology")) if cc != "KZ" else f"Университет {PRE[i]} (Казахстан)"
    uid = f"u{i + 1:02d}"; city = rnd.choice(cities); rank = rnd.randint(40, 600)
    unis.append(dict(kind="vuz", id=uid, name=nm, cc=cc, country=name_c, city=city, rank=rank, students=rnd.randint(6, 48) * 1000, founded=rnd.randint(1840, 2004), blurb=f"Вымышленный вуз для демонстрации: {rnd.choice(['сильный технический профиль', 'широкий выбор программ', 'много проектной работы', 'упор на практику и стажировки', 'исследовательский университет'])}."))
    dirs = rnd.sample(list(DIRS), 3)
    for d in dirs:
        t = rnd.choice(DIRS[d]); level = rnd.choice(["Бакалавриат", "Бакалавриат", "Магистратура"])
        yrs = {"Бакалавриат": rnd.choice([3, 4]), "Магистратура": rnd.choice([1, 2])}[level]
        fee = 0 if (cc == "DE" and rnd.random() < .6) else int(round(rnd.uniform(lo, hi) / (1000 if hi > 20000 else 100))) * (1000 if hi > 20000 else 100)
        dl = TODAY + datetime.timedelta(days=rnd.choice([9, 12, 18, 25, 33, 47, 62, 80, 110, 150]))
        title_prefix = {"Бакалавриат": "BSc/BA", "Магистратура": "MSc"}[level]
        title = (f"{t}" if cc in ("RU", "KZ") else f"{title_prefix} {t}")
        reqs = ["Аттестат или оценки за последние два года", ("Подтверждение языка: " + exam) if lang else ("Результаты: " + exam), "Мотивационное письмо"]
        if level == "Магистратура": reqs.append("Диплом бакалавра с приложением оценок")
        if rnd.random() < .5: reqs.append("Рекомендация учителя или преподавателя")
        if d in ("design",): reqs.append("Портфолио (8–12 работ)")
        progs.append(dict(kind="vuz", id=f"p{len(progs) + 1:03d}", uni=uid, title=title, level=level, dir=d, dirn=DIRN[d], years=yrs, fee=fee, cur=cur, deadline=dl.isoformat(), exam=exam, lang_min=lang, age_min=(17 if level != "Магистратура" else 21), intake=2029 if level != "Магистратура" else 2028,
                          seats=rnd.randint(25, 220), channel=chan, appfee=(0 if cc in ("RU", "KZ") else rnd.choice([0, 60, 90, 120])), reqs=reqs, desc=f"Вымышленная программа «{title}» в вузе {nm}: {yrs} {'года' if yrs in (2, 3, 4) else 'год'}, обучение очно.", site=f"https://demo.{uid}.example/{len(progs) + 1}"))

# ---------------- колледжи (профессиональное образование после 9 класса), вымышленные
CPRE = ["Ridgeway", "Fenwick", "Oakhurst", "Sandgate", "Wellbrook", "Dunmore", "Ashgrove", "Pinecrest"]
CDIRS = {"it": ["Web-разработка", "Сетевое администрирование", "Тестирование ПО"], "business": ["Бухгалтерия и учёт", "Логистика", "Менеджмент малого бизнеса"], "eng": ["Мехатроника", "Электромонтаж и автоматика"], "med": ["Медицинский уход", "Лабораторная диагностика"], "design": ["Графический дизайн", "Дизайн интерьера"], "hosp": ["Гостиничное дело", "Кулинарное мастерство"]}
CC = ["GB", "NL", "DE", "AE", "RU", "KZ", "TR", "CA"]
for j in range(8):
    cc = CC[j]; name_c, cur, (lo, hi), exam, chan, cities, lang = C[cc]
    uid = f"c{j + 1:02d}"; city = rnd.choice(cities); nm = (f"{CPRE[j]} College" if cc not in ("RU", "KZ") else f"Политехнический колледж «{CPRE[j]}»")
    unis.append(dict(kind="college", id=uid, name=nm, cc=cc, country=name_c, city=city, rank=rnd.randint(1, 99), students=rnd.randint(8, 40) * 100, founded=rnd.randint(1950, 2012), blurb="Вымышленный колледж: практика на производстве и диплом после 9 класса."))
    for d in rnd.sample(list(CDIRS), 3):
        t = rnd.choice(CDIRS[d]); yrs = rnd.choice([2, 3]); lo2, hi2 = (lo * 0.25, hi * 0.4) if cc not in ("DE",) else (0, 800)
        fee = 0 if (cc in ("DE", "NL") and rnd.random() < .5) else int(round(rnd.uniform(lo2, max(hi2, lo2 + 1)) / 100)) * 100
        dl = TODAY + datetime.timedelta(days=rnd.choice([14, 30, 45, 75, 120, 180]))
        progs.append(dict(kind="college", id=f"p{len(progs) + 1:03d}", uni=uid, title=t, level="Колледж", dir=d, dirn=DIRN[d], years=yrs, fee=fee, cur=cur, deadline=dl.isoformat(), exam=("аттестат об основном образовании (9 классов)"), lang_min=(5.5 if cc in ("GB", "NL", "CA") else 0), age_min=15, intake=2027, seats=rnd.randint(20, 90), channel=chan, appfee=(0 if cc in ("RU", "KZ", "DE") else rnd.choice([0, 40, 60])),
                          reqs=["Аттестат или справка об основном образовании (9 классов)", "Результаты вступительного теста или собеседования", "Заявление и копия паспорта"] + (["Подтверждение языка (A2/B1 или IELTS 5.5)"] if cc in ("GB", "NL", "CA") else []), desc=f"Вымышленная программа «{t}» в колледже {nm}: {yrs} {'года' if yrs in (2, 3, 4) else 'год'}, практика на предприятиях.", site=f"https://demo.{uid}.example/{len(progs) + 1}"))
# ---------------- школы K-12, вымышленные
SPRE = ["Greenfield", "Lindenhall", "Brookside", "Alderwood", "Maple Court", "Oakridge", "Riverbend", "Starling", "Beacon", "Hawthorne", "Juniper", "Willowmere", "Cedar Hill", "Northfield"]
SCUR = {"GB": ("British Curriculum, GCSE и A Level", "Английский"), "AE": ("IB, PYP, MYP, DP", "Английский"), "US": ("American, AP", "Английский"), "RU": ("Национальная программа с углубленным изучением", "Русский"), "KZ": ("Национальная программа, NIS", "Русский, казахский, английский"), "DE": ("Международная программа и Abitur", "Немецкий, английский"), "NL": ("IB, международная секция", "Английский"), "SG": ("IB и национальная программа", "Английский"), "CA": ("Провинциальная программа, дополнительный курс французского", "Английский, французский"), "TR": ("Международная программа", "Английский, турецкий")}
STAGES = [("Начальная школа", "1–4 классы", 6, 10), ("Основная школа", "5–9 классы", 10, 15), ("Старшая школа", "10–11 классы", 15, 18), ("Полная школа", "1–11 классы", 6, 18)]
schools = []
for k in range(14):
    cc = cc_list[k % len(cc_list)]; name_c, cur, (lo, hi), exam, chan, cities, lang = C[cc]; st = STAGES[k % 4]; cur_, langs = SCUR[cc]
    typ = ["Частная", "Международная", "Частная", "Государственная с отбором"][k % 4]
    fee = 0 if typ.startswith("Государственная") else int(round(rnd.uniform(lo * 0.45, hi * 0.8) / 100)) * 100
    dl = TODAY + datetime.timedelta(days=rnd.choice([21, 35, 60, 90, 130, 170]))
    nm = f"{SPRE[k]} School" if cc not in ("RU", "KZ") else f"Лицей «{SPRE[k]}»"
    schools.append(dict(id=f"s{k + 1:02d}", name=nm, cc=cc, country=name_c, city=rnd.choice(cities), stage=st[0], grades=st[1], age_from=st[2], age_to=st[3], type=typ, curriculum=cur_, languages=langs, fee=fee, cur=cur, seats=rnd.randint(20, 120), deadline=dl.isoformat(), class_size=rnd.randint(14, 28),
                        steps=["Заявка", "Визит и знакомство", "Вступительная диагностика", "Собеседование", "Решение"], reqs=["Табель за последние два года", "Справка из текущей школы", "Копия документа ребёнка", "Рекомендация учителя"], blurb=f"Вымышленная школа: {rnd.choice(['малые классы', 'проектное обучение', 'сильная математика и естественные науки', 'двуязычная среда', 'много внеклассных кружков'])}.", site=f"https://demo.s{k + 1:02d}.example/"))
# все цены в фунтах (вымышленный курс для демонстрации)
RATE = {"£": 1.0, "€": 0.85, "AED": 0.21, "$": 0.79, "₽": 0.0085, "₸": 0.0017, "S$": 0.58, "C$": 0.58}
for it in progs + schools:
    r = RATE[it["cur"]]; it["fee"] = int(round(it["fee"] * r / 50)) * 50 if it["fee"] else 0
    if "appfee" in it: it["appfee"] = int(round(it.get("appfee", 0) * r / 5)) * 5
    it["cur"] = "£"
out = dict(disclaimer="ВСЕ ДАННЫЕ ВЫМЫШЛЕНЫ: вузы, программы, сроки, цены, рейтинги и требования сгенерированы для демонстрации прототипа; реальных вузов с такими данными нет. Не использовать как справочник.", today=TODAY.isoformat(), dirs=DIRN, countries={k: v[0] for k, v in C.items()}, unis=unis, programs=progs, schools=schools)
json.dump(out, open(os.path.join(ROOT, "docs/site-lk/demo-catalog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(sum(u["kind"] == "vuz" for u in unis), "вузов", sum(u["kind"] == "college" for u in unis), "колледжей", len(progs), "программ", len(schools), "школ")
