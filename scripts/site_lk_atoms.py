#!/usr/bin/env python3
"""Неделимые части ЛК: экраны, листы, действия, события, сущности и граф переходов — из кода прототипа Саши v2.

Вход: docs/site-lk/lk-proto.json (выгрузка из работающего прототипа), docs/site-lk/core.json.
Выход: docs/site-lk/atoms.json.
Запуск: python3 scripts/site_lk_atoms.py
"""
import json, os, re
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, "docs/site-lk/lk-proto.json"), encoding="utf-8"))
VIEWS = {v["id"]: v for v in P["views"]}
SHEETS = {s["id"]: s for s in P["sheets"]}
ACTDEF = P["actdefs"]

WORLD_NAME = {"root": "Корень клуба", "orient": "Профориентация", "edu": "Обучение", "experts": "Эксперты", "courses": "Курсы", "events": "Афиша и карта",
              "expert": "Аккаунт эксперта", "guest": "Гость и вход", "teen": "Приложение подростка"}
# мир экрана: по вкладкам мира, затем по префиксам; остальное — корень клуба
WORLD_OF = {}
for v in P["views"]:
    if v.get("world"): WORLD_OF[v["id"]] = v["world"]
PREFIX = [("e", "expert"), ("g", "guest"), ("t", "teen")]
EXTRA = {"screening": "orient", "screenResult": "orient", "orientReports": "orient", "report": "orient", "riasec": "orient", "orientTests": "orient", "orientPacks": "orient",
         "packs": "edu", "eduResults": "edu", "program": "edu", "eduSaved": "edu", "savedList": "edu", "eduCompare": "edu", "eduApps": "edu", "appDetail": "edu", "appForm": "edu",
         "expCat": "experts", "bk": "experts", "expert": "experts", "bkConfirm": "experts", "booking": "experts", "bookings": "experts", "pastBooking": "experts", "call": "experts", "chats": "experts", "chat": "experts",
         "course": "courses", "lesson": "courses", "classCall": "courses", "schedule": "courses", "myCourses": "courses",
         "event": "events", "partner": "events", "myBookings": "events", "pass": "events", "clubCard": "events",
         "eReqDetail": "expert", "eSession": "expert", "eRating": "expert", "eProfile": "expert", "eNotifs": "expert", "eNote": "expert", "eProfileEdit": "expert", "eClient": "expert",
         "gJoin": "guest", "tHome": "teen", "tTest": "teen", "tStudy": "teen", "tPoints": "teen", "kidsAcc": "root"}
for k in VIEWS:
    WORLD_OF.setdefault(k, EXTRA.get(k, "root"))

# --- действия: цели, записи в состояние, тип
def act_info(name):
    s = ACTDEF.get(name, "")
    sheets = sorted(set(re.findall(r'openSheet\("([a-zA-Z]+)"', s)))
    views = sorted(set(re.findall(r'(?:_push|push|go|enter|jump)\((?:"[a-z]+", ?)?"([a-zA-Z]+)"', s)))
    data_nav = bool(re.search(r"(?:go|enter|jump|push)\(d\.", s)) or "d.v" in s or "d.w" in s
    writes = sorted(set(re.findall(r"S\.([a-zA-Z_]+)", s)))
    return dict(sheets=sheets, views=views, data_nav=data_nav, writes=writes, src=s[:260])

COMMIT_STATE = {"bills": ("платёж", "B"), "bookings": ("запись к эксперту", "B"), "enr": ("запись на курс", "B"), "evBook": ("бронь события", "A"), "invited": ("приглашение", "A"),
                "points": ("баллы", "B"), "apps": ("заявка", "A"), "edu": ("состояние обучения", "A"), "interest": ("интерес к сервису", "A"), "variant": ("вариант записи", None),
                "payPts": ("оплата баллами", "B"), "freeUsed": ("бесплатное занятие", "B"), "setupDone": ("настройка", "A"), "reviews": ("оценка", "A"), "rated": ("оценка", "A"),
                "scrRes": ("результат скрининга", "A"), "scrAns": ("ответы скрининга", "A"), "invitesLeft": ("лимит приглашений", "A"), "pendingAdults": ("добавление взрослого", "A"),
                "kidNew": ("детский аккаунт", "A"), "orient": ("профориентация", "A"), "notifSet": ("настройки уведомлений", None), "expFav": ("избранный эксперт", "A"),
                "cards": ("платёжная карта", "B"), "payCard": ("платёжная карта", "B"), "plan": ("тариф", "B")}
def act_kind(name, info):
    if info["writes"] and any(w in COMMIT_STATE for w in info["writes"]):
        kinds = [COMMIT_STATE[w] for w in info["writes"] if w in COMMIT_STATE]
        cls = [c for _, c in kinds if c]
        if "B" in cls: return "commit_paid"
        if cls: return "commit_free"
    if info["sheets"]: return "open_sheet"
    if info["views"] or info["data_nav"]: return "navigate"
    if info["writes"]: return "state"
    return "system"

acts = {}
for name in ACTDEF:
    i = act_info(name); i["kind"] = act_kind(name, i); acts[name] = i

# --- граф: экран → (действие) → экран или лист
edges = []
usage = defaultdict(list)
for vid, v in VIEWS.items():
    for a in v["acts"]:
        info = acts.get(a["a"])
        if not info: continue
        usage[a["a"]].append(("view", vid))
        tg = []
        for s in info["sheets"]: tg.append(("sheet", s))
        for t in info["views"]: tg.append(("view", t))
        d = a.get("d", {})
        if info["data_nav"]:
            if d.get("v"): tg.append(("view", d["v"]))
            if d.get("s"): tg.append(("sheet", d["s"]))
        if d.get("id") and a["a"] in ("sheet", "open", "sh"): tg.append(("sheet", d["id"]))
        for t in tg: edges.append(dict(src=("view", vid), act=a["a"], label=a["label"], dst=t))
for sid, s in SHEETS.items():
    for a in s.get("acts", []):
        info = acts.get(a["a"])
        if not info: continue
        usage[a["a"]].append(("sheet", sid))
        tg = [("sheet", x) for x in info["sheets"]] + [("view", x) for x in info["views"]]
        for t in tg: edges.append(dict(src=("sheet", sid), act=a["a"], label=a["label"], dst=t))
for e in edges: e["src"], e["dst"] = "{}:{}".format(*e["src"]), "{}:{}".format(*e["dst"])

atoms = []
for vid, v in VIEWS.items():
    atoms.append(dict(id="view:" + vid, kind="screen", name=v["title"], world=WORLD_OF[vid], tab=v.get("tab"), nav=v.get("nav"), open_questions=v.get("q", 0), text=v["text"][:420],
                      actions=sorted({a["a"] for a in v["acts"] if a["a"] in acts and acts[a["a"]]["kind"] != "system"})))
for sid, s in SHEETS.items():
    atoms.append(dict(id="sheet:" + sid, kind="sheet", name=s.get("title") or sid, world=None, open_questions=s.get("q", 0), text=s.get("text", "")[:420],
                      actions=sorted({a["a"] for a in s.get("acts", []) if a["a"] in acts and acts[a["a"]]["kind"] != "system"})))
for name, i in acts.items():
    labels = Counter(a["label"] for v in VIEWS.values() for a in v["acts"] if a["a"] == name and a["label"])
    labels.update(a["label"] for s in SHEETS.values() for a in s.get("acts", []) if a["a"] == name and a["label"])
    atoms.append(dict(id="act:" + name, kind="action", name=name, action_kind=i["kind"], opens_sheets=i["sheets"], goes_to=i["views"], data_nav=i["data_nav"], writes=i["writes"],
                      labels=[l for l, _ in labels.most_common(3)], used_in=[f"{k}:{x}" for k, x in dict.fromkeys(usage.get(name, []))][:8], src=i["src"]))
# сущности: из раздела 7 документа Саши (модель данных прототипа)
ENT = ["Участник семьи", "Подписка", "Программа", "Подборка", "Заявка", "Эксперт", "Запись", "Прошедшая сессия", "Курс и запись на курс", "Событие, бронь и пропуск", "Партнёр", "Активность", "Уведомление",
       "Баллы и приглашения", "Скрининг", "Платёж, чек, карта, устройство", "Сторона эксперта: заявки, слоты, клиенты, выплаты"]
for i, e in enumerate(ENT, 1): atoms.append(dict(id=f"ent:E{i:02d}", kind="entity", name=e))
out = dict(world_names=WORLD_NAME, counts=Counter(a["kind"] for a in atoms), action_kinds=Counter(i["kind"] for i in acts.values()), atoms=atoms, edges=edges, world_of=WORLD_OF)
out["counts"] = dict(out["counts"]); out["action_kinds"] = dict(out["action_kinds"])
json.dump(out, open(os.path.join(ROOT, "docs/site-lk/atoms.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["counts"], out["action_kinds"], len(edges), "переходов")
