#!/usr/bin/env python3
"""Применение расширения онтологии (02.12.2026): сервисы функций, разметка 63 локальных страниц, пересмотр старых страниц, новые части ЛК.
Идемпотентно: исходные файлы сохраняются как *.base.json при первом запуске, результат всегда собирается от них.
Вход: docs/site-lk/result-ext.json (результат разметки агентами), core.json (после site_lk_core.py).
Запуск: python3 scripts/site_lk_apply_ext.py
"""
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda p: os.path.join(ROOT, p)
L = lambda p: json.load(open(P(p), encoding="utf-8"))
def base(name):
    b = P(f"docs/site-lk/{name}.base.json")
    if not os.path.exists(b): shutil.copy(P(f"docs/site-lk/{name}.json"), b)
    return json.load(open(b, encoding="utf-8"))
R = L("docs/site-lk/result-ext.json"); core = L("docs/site-lk/core.json")
VAL = {v["id"] for v in core["values"]}; TX = {t["id"] for t in core["tx"]}; FUN = {f["id"] for f in core["functions"]} | {t["id"] for t in core["tasks_parent"]} | {t["id"] for t in core["tasks_expert"]}
# 1. сервисы функций (до пересборки ядра)
fs = {x["id"]: x["service"] for x in R["fs"]}; fs["F-44"] = "SV13"
SV = {s["id"] for s in core["services"]}
fs = {k: (v if v in SV else "R0") for k, v in fs.items()}
json.dump(fs, open(P("docs/site-lk/function-service.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# 2. разметка страниц
raw = base("leaf-mapping"); recs = {r["leaf"]: r for b in raw for r in b["records"]}
changed = 0
for c in R["old"]:
    r = recs.get(c["leaf"])
    if not r: continue
    if c.get("new_value") in VAL: r.setdefault("values2", []); (r["values2"].append(r["value"]) if r["value"] not in r["values2"] else None); r["value"] = c["new_value"]; r["values2"] = [v for v in r["values2"] if v != r["value"]]
    for v in c.get("add_values2") or []:
        if v in VAL and v != r["value"] and v not in r.setdefault("values2", []): r["values2"].append(v)
    for f in c.get("add_lk") or []:
        if f in FUN and f not in r["lk"]: r["lk"].append(f)
    for t in c.get("add_tx") or []:
        if t in TX and t not in r["tx"]: r["tx"].append(t)
    if c.get("gap") in ("none", "lk_partial", "lk_missing"): r["gap"] = c["gap"]
    r["note"] = (r.get("note", "") + " | пересмотр 02.12: " + c["why"]).strip(" |"); r["revised"] = True; changed += 1
loc = []
for ch in R["cand"]:
    for it in ch.get("items", []):
        if it["value"] not in VAL: continue
        loc.append(dict(leaf=it["leaf"], value=it["value"], values2=[v for v in it.get("values2", []) if v in VAL and v != it["value"]], role=it["role"], lk=[f for f in it.get("lk", []) if f in FUN], tx=[t for t in it.get("tx", []) if t in TX], gap=it["gap"], cta=it.get("cta", ""), note=it.get("note", ""), local=True, disputed=it.get("disputed", False)))
raw = raw + [dict(batch="local-candidates", records=loc)]
json.dump(raw, open(P("docs/site-lk/leaf-mapping.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# 3. новые части ЛК (предложенные)
A = base("atoms"); AM = base("atom-mapping-flat")
NEWA = {  # функция: (ценность, роль, транзакции, ветви сайта)
 "F-68": ("V35", "commit", ["B2", "B3", "B4"], []), "F-69": ("V34", "entry", ["B2"], []), "F-70": ("V34", "supply", ["B2"], []), "F-71": ("V34", "admin", [], []),
 "F-72": ("V36", "retention", ["B4"], []), "F-73": ("V28", "commit", ["B2", "B3", "B4"], []), "F-74": ("V36", "retention", ["E1"], []), "F-75": ("V36", "retention", ["E2", "E3"], []),
 "F-76": ("V36", "retention", ["E1"], []), "F-77": ("V31", "commit", ["B4"], []), "F-78": ("V17", "tool", ["A3", "B2"], ["Q14"]), "F-79": ("V07", "tool", ["A6"], ["Q03", "Q04"]),
 "F-80": ("V14", "commit", ["A6", "B2"], ["Q09", "Q11"]), "F-81": ("V15", "track", ["A3"], ["Q09", "Q11"]), "F-82": ("V28", "track", ["B1"], []), "F-83": ("V01", "entry", ["A2", "A3", "A4", "B2"], []),
 "F-84": ("V15", "track", ["A3"], []), "F-85": ("V15", "track", ["A3"], []), "F-86": ("V28", "retention", ["B3", "B4"], []), "F-87": ("V28", "entry", ["B2", "B4"], []),
 "F-88": ("V24", "answer", ["B2", "E1"], []), "F-89": ("V35", "supply", ["B2"], []), "F-90": ("V01", "entry", ["A1", "A5"], [])}
A["world_names"]["new"] = "Предложено по созвону 02.12 и прототипу v3.3"
for f in core["functions"]:
    if not f.get("proposed") or f["id"] not in NEWA: continue
    v, role, tx, site = NEWA[f["id"]]; aid = "new:" + f["id"]; name = f["name"].split(":")[0][:80]
    A["atoms"].append(dict(id=aid, kind="proposed", name=name, world="new", tab=None, nav=False, open_questions=0, text=f["name"], actions=[], proposed=True, proto_v33=f.get("proto_v33", False)))
    AM.append(dict(atom=aid, value=v, role=role, tx=tx, site=site, site_cab=[], note=f["name"], improve=("Есть в прототипе v3.3 (Саша)" if f.get("proto_v33") else "Наше предложение; в прототипе v3.3 не найдено")))
json.dump(A, open(P("docs/site-lk/atoms.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump(AM, open(P("docs/site-lk/atom-mapping-flat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("сервисы:", len(fs), "пересмотрено старых страниц:", changed, "новых записей:", len(loc), "новых частей ЛК:", sum(1 for a in A["atoms"] if a.get("proposed")))
