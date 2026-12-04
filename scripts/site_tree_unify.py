#!/usr/bin/env python3
"""Единая онтологическая карта: сведение глобального дерева (327 листьев) и онтологии США (203 листа) в одно дерево.

Вход (docs/site-tree/): global-tree.json, us-tree.json, pages-global.json, pages-us.json, us-to-q.json (сопоставление листьев США с листьями Q).
Выход: docs/site-tree/unified.json.
Правила сведения:
 1. Лист США с парой Q не создаёт новой страницы: он становится американским свидетельством листа Q (код, число фраз, запросы, уверенность).
 2. Лист США без пары (q = null) добавляется в ветвь Q как лист-дополнение с кодом Qxx.xNN в группу «Дополнения из онтологии США».
 3. Ветви US24–US28 глобальной моделью не покрыты: они становятся новыми ветвями N01–N05, листья US24.01 → N01.01 и т. д.
 4. Национальные онтологии 13 стран (docs/site-tree/countries/*.json): узел со своей парой становится свидетельством листа (countries),
    узел без пары входит в кластер нового листа country-added (код Qxx.kNN) либо остаётся непристроенным (unplaced).
    Выборка сопоставлений проверена независимо (docs/site-tree/verification/*.json): неверные пары исправлены, спорные помечены.
 Страна — свойство листа (блок countries), а не отдельное дерево.
"""
import json, os, re, glob, collections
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

COUNTRY_RU = {"US": "США", "UK": "Великобритания", "FR": "Франция", "RU": "Россия", "CA": "Канада", "CH": "Швейцария", "IT": "Италия",
              "AE": "ОАЭ", "ES": "Испания", "SG": "Сингапур", "HK": "Гонконг", "CN": "Материковый Китай", "DE": "Германия", "AU": "Австралия"}
EXT_GROUP = "Дополнения из национальных онтологий"
SRC_FILE = {"RU": "MainExperts_ontology_RU_v1 (1).pdf", "UK": "uk_education_ontology (2) (1).pdf", "CA": "MainExperts_Canada_ontology_v1 (1).pdf",
            "CH": "MainExperts_ontology_CH (1).pdf", "FR": "mainexperts-france-ontology (1) (1).pdf", "IT": "mainexperts-italy-ontology (1).pdf",
            "ES": "mainexperts-spain-ontology (1) (1).pdf", "AE": "mainexperts-uae-ontology (1).pdf", "SG": "singapore-ontology.pdf",
            "HK": "mainexperts-hong-kong-ontology (1).pdf", "CN": "mainexperts-china-ontology (1).pdf", "DE": "germany-education-ontology (1).pdf",
            "AU": "mainexperts-australia-ontology.pdf"}
SRC_VER = {"RU": "1.0, 23.11.2026", "UK": "1.0, 23.11.2026", "CA": "1.0, 23.11.2026", "CH": "24.11.2026", "FR": "1.0, 25.11.2026", "IT": "1.0.0, 25.11.2026",
           "ES": "1.0, 25.11.2026", "AE": "1.0, 25.11.2026", "SG": "1.0, 26.11.2026", "HK": "1.0, 26.11.2026", "CN": "1.0, 26.11.2026",
           "DE": "1.0, 26.11.2026", "AU": "1.0, 26.11.2026"}

def load_countries():
    cn, ver = {}, {}
    for f in sorted(glob.glob(os.path.join(D, "countries", "*.json"))):
        d = json.load(open(f, encoding="utf8")); cn[d["cc"]] = d
    for f in sorted(glob.glob(os.path.join(D, "verification", "*.json"))):
        ver[os.path.basename(f)[:2]] = {x["code"]: x for x in json.load(open(f, encoding="utf8"))}
    cl = json.load(open(os.path.join(D, "country-clusters.json"), encoding="utf8")) if os.path.exists(os.path.join(D, "country-clusters.json")) else {"clusters": [], "unplaced": []}
    return cn, ver, cl

def effective(ver, cc, n):
    """Пара узла с учётом независимой проверки: (q, review, q_prev)."""
    v = ver.get(cc, {}).get(n["code"]); q = n["q"]; review = None
    if v:
        vd = v["verdict"]
        if vd in ("wrong_q", "has_q") and v.get("better_q"): q, review = v["better_q"], "corrected"
        elif vd == "should_be_null": q, review = None, "corrected"
        elif vd == "agree": review = "verified"
        elif vd == "unsure": review = "unsure"
    return q, review, n["q"]

def first_sentence(t, n=110):
    t = re.split(r"(?<=[.!?])\s", t.strip())[0]
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"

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
                    leaves[code] = dict(code=code, origin="us-added", section=sec, branch=qb, group=EXT_GROUP, url=url,
                                        name=p["name"], type=p["type"], blocks=p["blocks"], action=None, result=None, us=[ev])
                    if qb not in ext_group:
                        gg = dict(name=EXT_GROUP, leaves=[]); bidx[qb]["groups"].append(gg); ext_group[qb] = gg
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
        x["countries"] = [dict(cc="US", code=e["code"], text=first_sentence(e["text"]), conf=e["conf"], rows=e["phrases"], review=None) for e in x["us"]]
    bidx = {b["code"]: b for b in branches}
    # национальные онтологии 13 стран
    cn, ver, cl = load_countries()
    members = {m: c for c in cl["clusters"] for m in c["members"]}
    unplaced = {u["key"]: u["reason"] for u in cl["unplaced"]}
    k_n = collections.Counter(); kleaf = {}
    meta = {}
    for cc, d in cn.items():
        cnt = collections.Counter(); rev = collections.Counter(); rows = 0; added = 0; unp = []
        for n in d["nodes"]:
            q, review, q0 = effective(ver, cc, n)
            key = f"{cc}:{n['code']}"
            ev = dict(cc=cc, code=n["code"], text=n["text"], conf=n["conf"], rows=n["rows"], review=review, q_prev=(q0 if review == "corrected" else None))
            rev[review or "unreviewed"] += 1
            if n["rows"]: rows += n["rows"]
            if q:
                leaves[q]["countries"].append(ev); cnt["mapped"] += 1
            elif key in members:
                c = members[key]
                if c.get("existing_q"):
                    leaves[c["existing_q"]]["countries"].append(ev); cnt["mapped"] += 1
                else:
                    if c["id"] not in kleaf:
                        qb = c["branch"]; k_n[qb] += 1; code = f"{qb}.k{k_n[qb]:02d}"; sec = SEC_OF[qb]
                        url = f"/{sec}/{QBR[qb][0]}/{c['slug']}/"
                        assert url not in {x["url"] for x in leaves.values()}, url
                        leaves[code] = dict(code=code, origin="country-added", section=sec, branch=qb, group=EXT_GROUP, url=url, name=c["name"], type=c["type"],
                                            blocks=c["blocks"], action=None, result=None, us=[], phrases_us=0, countries=[])
                        if EXT_GROUP not in {g["name"] for g in bidx[qb]["groups"]}:
                            bidx[qb]["groups"].append(dict(name=EXT_GROUP, leaves=[]))
                        next(g for g in bidx[qb]["groups"] if g["name"] == EXT_GROUP)["leaves"].append(code)
                        kleaf[c["id"]] = code
                    leaves[kleaf[c["id"]]]["countries"].append(ev); added += 1
            elif key in unplaced:
                unp.append(dict(code=n["code"], text=n["text"], reason=unplaced[key]))
            else:
                raise AssertionError("узел без пары не распределён: " + key)
        meta[cc] = dict(cc=cc, name=COUNTRY_RU[cc], source_file=SRC_FILE[cc], source_version=SRC_VER[cc], granularity=d["granularity"],
                        synthetic_codes=d["synthetic_codes"], nodes=len(d["nodes"]), mapped=cnt["mapped"], added=added, unplaced=unp, review=dict(rev),
                        rows=rows, branches=d["branches"], specifics=d["specifics"], stats_note=d.get("stats_note", ""),
                        conf=dict(collections.Counter(n["conf"] for n in d["nodes"] if n["q"])))
    nl = sum(len(g["leaves"]) for b in ut for g in b["groups"])
    meta["US"] = dict(cc="US", name=COUNTRY_RU["US"], source_file="Онтология образовательного выбора США v2.0", source_version="2.0, 30.11.2026", granularity="leaf",
                      synthetic_codes=False, nodes=nl, mapped=sum(1 for v in mp.values() if v["q"]) + 34, added=sum(1 for v in mp.values() if not v["q"]), unplaced=[],
                      review={}, rows=sum(x["phrases_us"] for x in leaves.values()), branches=[], specifics=[], stats_note="Лист США сведён в единое дерево раньше остальных; число фраз — rows.",
                      conf=dict(collections.Counter(v["conf"] for v in mp.values() if v["q"])))
    for x in leaves.values():
        x["ncountries"] = len({e["cc"] for e in x["countries"]})
    build.meta = meta
    # порядок ветвей — по разделам
    order = {c: i for i, c in enumerate(c for s in SECTIONS for c in s[3])}
    branches.sort(key=lambda b: order[b["code"]])
    urls = [x["url"] for x in leaves.values()]
    assert len(urls) == len(set(urls)), [u for u, c in collections.Counter(urls).items() if c > 1]
    return branches, leaves

def main():
    branches, leaves = build()
    json.dump(dict(version="3.0", date="2026-12-01", sections=[dict(slug=s[0], name=s[1], desc=s[2], branches=s[3]) for s in SECTIONS],
                   branches=branches, leaves=list(leaves.values()), countries=build.meta), open(os.path.join(D, "unified.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    c = collections.Counter(x["origin"] for x in leaves.values())
    print("ветвей", len(branches), "листьев", len(leaves), dict(c), "с данными стран", sum(1 for x in leaves.values() if x["countries"]))

if __name__ == "__main__":
    main()
