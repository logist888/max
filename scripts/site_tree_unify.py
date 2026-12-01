#!/usr/bin/env python3
"""Единая онтологическая карта: сведение глобального дерева (327 листьев) и онтологии США (203 листа) в одно дерево.

Вход (docs/site-tree/): global-tree.json, us-tree.json, pages-global.json, pages-us.json, us-to-q.json (сопоставление листьев США с листьями Q).
Выход: docs/site-tree/unified.json.
Правила сведения:
 1. Лист США с парой Q не создаёт новой страницы: он становится американским свидетельством листа Q (код, число фраз, запросы, уверенность).
 2. Лист США без пары (q = null) добавляется в ветвь Q как лист-дополнение с кодом Qxx.xNN в группу «Дополнения из онтологии США».
 3. Ветви US24–US28 глобальной моделью не покрыты: они становятся новыми ветвями N01–N05, листья US24.01 → N01.01 и т. д.
 Страна — свойство листа (блок us), а не отдельное дерево.
"""
import json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs", "site-tree")
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf8"))

SECTIONS = [
    ("choose", "Выбрать путь", "Цель, ограничения, устройство систем и ступеней", ["Q01", "Q02"]),
    ("careers", "Профессии и работа", "Профессия, допуск к ней, стажировка, труд, педагогическая профессия", ["Q19", "N05"]),
    ("study", "Найти и сравнить", "Организации, программы, наборы, поиск, показатели, статус; школы и дошкольный уход", ["Q03", "Q04", "Q05", "Q06", "Q07", "Q08", "N01", "N03", "N04"]),
    ("exams", "Экзамены и подготовка", "Испытания, результаты, материалы и план подготовки", ["Q10", "Q20"]),
    ("admission", "Поступить", "Допуск, подача заявки, решение и зачисление", ["Q09", "Q11", "Q12", "N02"]),
    ("recognition", "Квалификации и признание", "Что подтверждает документ и где он признаётся", ["Q13"]),
    ("money", "Деньги", "Цена, бюджет, финансирование", ["Q14", "Q15"]),
    ("life", "Виза и жизнь", "Въезд и пребывание, жильё, поддержка", ["Q16", "Q18"]),
    ("studying", "Учёба и переходы", "Ход обучения, перевод, пауза, завершение", ["Q17", "Q22"]),
    ("help", "Помощь и контакты", "Приёмные, события, пробные занятия, консультации", ["Q21"]),
]
QBR = {
    "Q01": ("goal-and-route", "Профиль человека и маршрут"), "Q02": ("systems-and-levels", "Система образования, ступень, переход"),
    "Q03": ("institutions", "Организация, подразделение, кампус"), "Q04": ("programmes", "Программа с реализациями"),
    "Q05": ("intakes", "Реализация, набор, расписание"), "Q06": ("search-and-compare", "Реализация, набор или занятие"),
    "Q07": ("outcomes-and-rankings", "Показатель, свидетельство, рейтинг"), "Q08": ("status-and-accreditation", "Регуляторный статус и запись реестра"),
    "Q09": ("eligibility", "Результаты критериев для набора"), "Q10": ("assessment-and-results", "Испытание, попытка, результат"),
    "Q11": ("application", "Индивидуальное дело и варианты"), "Q12": ("offers-and-enrolment", "Решение, оффер, зачисление"),
    "Q13": ("qualifications", "Квалификация, документ, признание"), "Q14": ("costs-and-budget", "Статьи маршрута, начисления, платежи"),
    "Q15": ("funding", "Инструмент финансирования и дело"), "Q16": ("visa-and-stay", "Разрешение и условия пребывания"),
    "Q17": ("progress", "Участие и прогресс в обучении"), "Q18": ("living-and-support", "Условия жизни и поддержка"),
    "Q19": ("professions-and-work", "Профессия, допуск, рабочая возможность"), "Q20": ("preparation", "Материал и план подготовки"),
    "Q21": ("contacts-and-events", "Контакт, событие, консультация"), "Q22": ("transfer-and-completion", "Перевод, смена, завершение"),
    "N01": ("k12-school-choice", "Школа: выбор и профиль"), "N02": ("k12-enrolment", "Зачисление в школу"),
    "N03": ("k12-programmes-and-support", "Школьная программа, формат, поддержка"), "N04": ("early-childhood-care", "Дошкольное образование и уход"),
    "N05": ("teaching-careers", "Педагогическая профессия и детский центр"),
}
NEW_BRANCH = {"US24": "N01", "US25": "N02", "US26": "N03", "US27": "N04", "US28": "N05"}
SEC_OF = {b: s[0] for s in SECTIONS for b in s[3]}

def build():
    gt, ut, pg, pu, mp = J("global-tree.json"), J("us-tree.json"), J("pages-global.json"), J("pages-us.json"), J("us-to-q.json")
    leaves, branches = {}, []
    for b in gt:
        grs = []
        for g in b["groups"]:
            codes = []
            for l in g["leaves"]:
                p = pg[l["code"]]; sec = SEC_OF[b["code"]]
                leaves[l["code"]] = dict(code=l["code"], origin="global", section=sec, branch=b["code"], group=g["name"],
                                         url=f"/{sec}/{QBR[b['code']][0]}/{p['slug']}/", name=p["name"], type=p["type"], blocks=p["blocks"],
                                         action=l["action"], result=l["result"], us=[])
                codes.append(l["code"])
            grs.append(dict(name=g["name"], leaves=codes))
        branches.append(dict(code=b["code"], name=b["name"], section=SEC_OF[b["code"]], slug=QBR[b["code"]][0], obj=QBR[b["code"]][1], new=False, groups=grs))
    bidx = {b["code"]: b for b in branches}
    # листья США
    ulist = {l["code"]: (b, g, l) for b in ut for g in b["groups"] for l in g["leaves"]}
    ext_n = collections.Counter()
    ext_group = {}
    for b in ut:
        if b["code"] in NEW_BRANCH:
            continue
        for g in b["groups"]:
            for l in g["leaves"]:
                m = mp[l["code"]]
                ev = dict(code=l["code"], phrases=l["phrases"], examples=l["examples"][:3], conf=m["conf"], note=m.get("note", ""), text=l["text"])
                if m["q"]:
                    leaves[m["q"]]["us"].append(ev)
                else:
                    qb = m["branch"]; ext_n[qb] += 1; code = f"{qb}.x{ext_n[qb]:02d}"
                    p = pu[l["code"]]; sec = SEC_OF[qb]; used = {x["url"] for x in leaves.values()}
                    slug = p["slug"]; url = f"/{sec}/{QBR[qb][0]}/{slug}/"
                    if url in used: slug += "-us"; url = f"/{sec}/{QBR[qb][0]}/{slug}/"
                    leaves[code] = dict(code=code, origin="us-added", section=sec, branch=qb, group="Дополнения из онтологии США", url=url,
                                        name=p["name"], type=p["type"], blocks=p["blocks"], action=None, result=None, us=[ev])
                    if qb not in ext_group:
                        gg = dict(name="Дополнения из онтологии США", leaves=[]); bidx[qb]["groups"].append(gg); ext_group[qb] = gg
                    ext_group[qb]["leaves"].append(code)
    for b in ut:
        if b["code"] not in NEW_BRANCH: continue
        nb = NEW_BRANCH[b["code"]]; sec = SEC_OF[nb]; grs = []
        for g in b["groups"]:
            codes = []
            for l in g["leaves"]:
                code = nb + "." + l["code"].split(".")[1]; p = pu[l["code"]]
                ev = dict(code=l["code"], phrases=l["phrases"], examples=l["examples"][:3], conf="source", note="Лист новой ветви", text=l["text"])
                leaves[code] = dict(code=code, origin="us-branch", section=sec, branch=nb, group=g["name"], url=f"/{sec}/{QBR[nb][0]}/{p['slug']}/",
                                    name=p["name"], type=p["type"], blocks=p["blocks"], action=None, result=None, us=[ev])
                codes.append(code)
            grs.append(dict(name=g["name"], leaves=codes))
        branches.append(dict(code=nb, name=b["name"], section=sec, slug=QBR[nb][0], obj=QBR[nb][1], new=True, groups=grs, from_us=b["code"]))
    for x in leaves.values():
        x["phrases_us"] = sum((e["phrases"] or 0) for e in x["us"])
    # порядок ветвей — по разделам
    order = {c: i for i, c in enumerate(c for s in SECTIONS for c in s[3])}
    branches.sort(key=lambda b: order[b["code"]])
    urls = [x["url"] for x in leaves.values()]
    assert len(urls) == len(set(urls)), [u for u, c in collections.Counter(urls).items() if c > 1]
    return branches, leaves

def main():
    branches, leaves = build()
    json.dump(dict(version="2.0", date="2026-12-01", sections=[dict(slug=s[0], name=s[1], desc=s[2], branches=s[3]) for s in SECTIONS],
                   branches=branches, leaves=list(leaves.values())), open(os.path.join(D, "unified.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    c = collections.Counter(x["origin"] for x in leaves.values())
    print("ветвей", len(branches), "листьев", len(leaves), dict(c), "листьев с данными США", sum(1 for x in leaves.values() if x["us"]))

if __name__ == "__main__":
    main()
