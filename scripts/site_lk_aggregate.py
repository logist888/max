#!/usr/bin/env python3
"""Агрегация разметки листьев карты сайта: проверка, связи ветвь→ценность→ЛК→транзакция, пробелы, таблицы (CSV).

Вход: docs/site-lk/leaf-mapping.json (результат разметки), docs/site-lk/core.json, docs/site-tree/unified-ext.json.
Выход: docs/site-lk/mapping.json (агрегаты), docs/site-lk/leaf-mapping.csv, value-matrix.csv, branch-value.csv.
Запуск: python3 scripts/site_lk_aggregate.py
"""
import csv, json, os, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
core, uni = L("docs/site-lk/core.json"), L("docs/site-tree/unified-ext.json")
raw = L("docs/site-lk/leaf-mapping.json")
VAL = {v["id"]: v for v in core["values"]}
TXD = {t["id"]: t for t in core["tx"]}
FUN = {f["id"]: f for f in core["functions"]}
TASK = {t["id"]: t for t in core["tasks_parent"]}; TASK.update({t["id"]: t for t in core["tasks_expert"]})
SVC = {s["id"]: s for s in core["services"]}
leaves = {l["code"]: l for l in uni["leaves"]}
branches = {b["code"]: b for b in uni["branches"]}
sections = {s["slug"]: s for s in uni["sections"]}

rec = {}
problems = []
for b in raw:
    for r in b["records"]:
        r = dict(r)
        if r["leaf"] not in leaves: problems.append(("неизвестный лист", r["leaf"])); continue
        if r["value"] not in VAL: problems.append(("неизвестная ценность", r["leaf"], r["value"])); continue
        r["values2"] = [v for v in r.get("values2", []) if v in VAL and v != r["value"]]
        r["tx"] = [t for t in r.get("tx", []) if t in TXD]
        r["lk"] = [x for x in r.get("lk", []) if x in FUN or x in TASK]
        if r.get("gap") not in ("none", "lk_missing", "lk_partial"): r["gap"] = "lk_missing" if not r["lk"] else "none"
        if not r["lk"] and r["gap"] == "none": r["gap"] = "lk_missing"
        rec[r["leaf"]] = r
missing = sorted(set(leaves) - set(rec))
print("листьев размечено", len(rec), "из", len(leaves), "; нет разметки:", len(missing), "; проблем:", len(problems))
for p in problems[:10]: print(" ", p)

def svc_of(x):
    if x in FUN: return FUN[x]["service"]
    if x in TASK: return core["task_service"].get(x, "S08")
    return None
for r in rec.values():
    r["services"] = sorted({svc_of(x) for x in r["lk"] if svc_of(x)})

# --- связи
branch_value = defaultdict(Counter); value_service = defaultdict(Counter); value_tx = defaultdict(Counter); service_tx = defaultdict(Counter)
value_leaves = defaultdict(list); value_func = defaultdict(Counter); func_values = defaultdict(Counter); branch_tx = defaultdict(Counter)
for code, r in rec.items():
    br = leaves[code]["branch"]
    branch_value[br][r["value"]] += 1
    value_leaves[r["value"]].append(code)
    for s in r["services"]: value_service[r["value"]][s] += 1
    for t in r["tx"]: value_tx[r["value"]][t] += 1; branch_tx[br][t] += 1
    for s in r["services"]:
        for t in r["tx"]: service_tx[s][t] += 1
    for x in r["lk"]:
        if x in FUN: value_func[r["value"]][x] += 1; func_values[x][r["value"]] += 1
# --- пробелы
gap_leaves = [c for c, r in rec.items() if r["gap"] == "lk_missing"]
partial_leaves = [c for c, r in rec.items() if r["gap"] == "lk_partial"]
gap_by_value = Counter(rec[c]["value"] for c in gap_leaves)
gap_by_branch = Counter(leaves[c]["branch"] for c in gap_leaves)
lk_unlinked = [f["id"] for f in core["functions"] if f["id"] not in func_values]
tasks_unlinked = [t for t in TASK if not any(t in r["lk"] for r in rec.values())]
values_no_leaf = [v for v in VAL if v not in value_leaves]
# --- пути конверсии: страницы convert/tool с платной транзакцией (B/C) после бесплатного результата
conv = [c for c, r in rec.items() if r["role"] in ("convert",)]
paid_leaves = [c for c, r in rec.items() if any(TXD[t]["cls"] in ("B", "C") for t in r["tx"])]
agg = dict(
    n_leaves=len(rec), missing=missing, problems=problems,
    branch_value={b: dict(c) for b, c in branch_value.items()}, value_service={v: dict(c) for v, c in value_service.items()},
    value_tx={v: dict(c) for v, c in value_tx.items()}, service_tx={s: dict(c) for s, c in service_tx.items()},
    branch_tx={b: dict(c) for b, c in branch_tx.items()}, value_func={v: dict(c) for v, c in value_func.items()},
    func_values={f: dict(c) for f, c in func_values.items()},
    gap_leaves=gap_leaves, partial_leaves=partial_leaves, gap_by_value=dict(gap_by_value), gap_by_branch=dict(gap_by_branch),
    lk_functions_without_site=lk_unlinked, lk_tasks_without_site=tasks_unlinked, values_without_leaves=values_no_leaf,
    roles=dict(Counter(r["role"] for r in rec.values())), tx_counts=dict(Counter(t for r in rec.values() for t in r["tx"])),
    tx_class_counts=dict(Counter(TXD[t]["cls"] for r in rec.values() for t in set(r["tx"]))),
    paid_leaves=len(paid_leaves), convert_leaves=len(conv))
json.dump(agg, open(os.path.join(ROOT, "docs/site-lk/mapping.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(rec, open(os.path.join(ROOT, "docs/site-lk/leaf-mapping-clean.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# --- CSV
def w(name, head, rows):
    with open(os.path.join(ROOT, "docs/site-lk", name), "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f); cw.writerow(head); cw.writerows(rows)
rows = []
for code, l in leaves.items():
    r = rec.get(code)
    if not r: continue
    rows.append([code, l["name"], l["type"], l["branch"], branches[l["branch"]]["name"], l["section"], l["url"], l["phrases_us"], r["value"], VAL[r["value"]]["name"], ",".join(r["values2"]), r["role"], ",".join(r["lk"]), ",".join(r["services"]), ",".join(r["tx"]), r["gap"], r.get("cta", ""), r.get("note", "")])
w("leaf-mapping.csv", ["Лист", "Страница", "Тип", "Ветвь", "Название ветви", "Раздел", "Адрес", "Фраз США", "Ценность", "Название ценности", "Смежные ценности", "Роль страницы", "Функции и задачи ЛК", "Сервисы ЛК", "Транзакции", "Пробел", "CTA", "Основание"], rows)
w("branch-value.csv", ["Ветвь", "Ценность", "Листьев"], [[b, v, n] for b, c in branch_value.items() for v, n in c.most_common()])
w("value-matrix.csv", ["Ценность", "Название", "Листьев сайта", "Сервисы ЛК", "Транзакции"], [[v, VAL[v]["name"], len(value_leaves.get(v, [])), "; ".join(f"{s}:{n}" for s, n in value_service.get(v, Counter()).most_common()), "; ".join(f"{t}:{n}" for t, n in value_tx.get(v, Counter()).most_common())] for v in VAL])
print("пробелов lk_missing:", len(gap_leaves), "lk_partial:", len(partial_leaves), "; функций ЛК без пары в сайте:", len(lk_unlinked), "; задач без пары:", len(tasks_unlinked))
print("роли:", agg["roles"]); print("транзакции:", agg["tx_counts"]); print("классы:", agg["tx_class_counts"])
