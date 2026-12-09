#!/usr/bin/env python3
"""Редакция 1.1 онтологии: слой решений по собственному прототипу ЛК (02.12.2026).

Вход: docs/site-lk/additions.json (решения, роли, доступ, меню, тарифы), docs/site-lk/ontology.json.
Идемпотентно: первая версия хранится в ontology.v1.json, результат всегда собирается от неё.
Выход: docs/site-lk/ontology.json (version 1.1, ключи proto_decisions, roles, access, gates, nav, proto_critique, tariffs, tx).
Запуск: python3 scripts/site_lk_apply_proto.py (после site_lk_merge.py и site_lk_apply_ext.py)
"""
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda p: os.path.join(ROOT, p)
cur, v1 = P("docs/site-lk/ontology.json"), P("docs/site-lk/ontology.v1.json")
if not os.path.exists(v1):
    shutil.copy(cur, v1)
O = json.load(open(v1, encoding="utf-8")); A = json.load(open(P("docs/site-lk/additions.json"), encoding="utf-8"))
O["version"], O["date"] = A["version"], A["date"]
# транзакции: новый класс A7, пометки плательщика
have = {t["id"] for t in O["tx"]}
for t in A["tx_add"]:
    if t["id"] not in have:
        i = max(k for k, x in enumerate(O["tx"]) if x["cls"] == "A")
        O["tx"].insert(i + 1, {k: v for k, v in t.items() if k != "note"})
notes = {n["id"]: n["note"] for n in A["tx_notes"]}; notes.update({t["id"]: t["note"] for t in A["tx_add"]})
for t in O["tx"]:
    if t["id"] in notes: t["v2_note"] = notes[t["id"]]
# решения: старые помечены заменёнными
sup = {d["supersedes"].split(" ")[0] for d in A["decisions"] if d["supersedes"].startswith("D-")}
for d in O["decisions"]:
    if d["id"] in sup:
        d["superseded_by"] = [x["id"] for x in A["decisions"] if x["supersedes"].startswith(d["id"])]
O["proto_decisions"] = A["decisions"]
O["roles"], O["access"], O["access_heads"], O["gates"], O["nav"] = A["roles"], A["access"], A["access_heads"], A["gates"], A["nav"]
O["proto_critique"], O["proto_demo"] = A["critique"], A["demo"]
# тарифы: состав сохраняем, цена и карта из решения
byn = {t["name"]: t for t in A["tariffs"]}
for t in O["tariffs"]:
    if t["name"] in byn:
        t["price_v1"] = t["price"]; t["price"] = byn[t["name"]]["price"]; t["card"] = byn[t["name"]]["card"]; t["color"] = byn[t["name"]]["color"]
O["open_questions"] = O["open_questions"] + [{"n": len(O["open_questions"]) + i + 1, "q": q["q"], "v2": True} for i, q in enumerate(A["open_questions"])]
# сервисы: статичная панель
for s in O["services"]:
    if s["id"] in A["nav"]["services"]: s["nav_items"] = A["nav"]["services"][s["id"]]["items"]
O["worlds_note"] = "Редакция 1.1: панель сервиса статична (P-02)"
json.dump(O, open(cur, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ontology.json v", O["version"], "tx", len(O["tx"]), "решений прототипа", len(O["proto_decisions"]), "вопросов", len(O["open_questions"]))
