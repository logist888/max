#!/usr/bin/env python3
"""Разбор документа «ЛК MainExperts как клуб» (Саша, 1 декабря 2026) в данные: решения, функции, задачи, тарифы.

Запуск: python3 scripts/parse_lk.py vault/10-sources/2026-12-01-lk-klub-prototip-chto-i-zachem.md docs/site-lk/lk.json
"""
import json, re, sys
src, out = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
lines = text.splitlines()

def rows(start_pat, stop_pat=None):
    """Строки таблиц между заголовком, подходящим start_pat, и следующим заголовком."""
    res, on = [], False
    for ln in lines:
        if re.match(start_pat, ln): on = True; continue
        if on and re.match(r"#{2,3} ", ln) and not re.match(start_pat, ln): break
        if on and ln.startswith("|") and not re.match(r"\|[-| ]+\|$", ln):
            res.append([c.strip() for c in ln.strip().strip("|").split("|")])
    return res

decisions = [dict(id=r[0], decision=r[1], why=r[2], source=r[3], where=r[4]) for r in rows(r"## 2\. Решения") if re.match(r"D-\d+", r[0])]
funcs = []
group = ""
for ln in lines:
    m = re.match(r"### (3\.\d) (.+)", ln)
    if m: group = m.group(2); continue
    if ln.startswith("|") and re.match(r"\| F-\d+", ln):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        funcs.append(dict(id=c[0], name=c[1], why=c[2], lever=c[3], access=c[4], status=c[5], group=group))
tasks = []
cycle = ""
for ln in lines:
    if re.match(r"### 4\.1", ln): sect = "parent"
    if ln.startswith("|") and sect_ok if False else False: pass
tasks_rows = rows(r"### 4\.1 Родитель")
for r in tasks_rows:
    if r[0] in ("Цикл", ""):
        if r[0] == "" and len(r) >= 5 and r[1]:
            tasks.append(dict(cycle=cycle, task=r[1], start=r[2], middle=r[3], end=r[4]))
        continue
    if len(r) >= 5 and r[1] != "Задача":
        cycle = r[0]
        tasks.append(dict(cycle=cycle, task=r[1], start=r[2], middle=r[3], end=r[4]))
for i, t in enumerate(tasks, 1): t["id"] = f"T{i:02d}"
tariffs = [dict(name=r[0], price=r[1], includes=r[2]) for r in rows(r"### 5\.1 Тарифы") if r[0] not in ("Тариф",)]
expert = []
cyc = ""
in4 = False
for ln in lines:
    if re.match(r"### 4\.2", ln): in4 = True; continue
    if in4 and re.match(r"### 4\.3", ln): break
    m = re.match(r"- \*\*(.+?):\*\* (.+)", ln)
    if in4 and m:
        for j, t in enumerate(m.group(2).rstrip(".").split(";")):
            expert.append(dict(cycle=m.group(1), task=t.strip()))
for i, t in enumerate(expert, 1): t["id"] = f"E{i:02d}"
money = [l[2:].strip() for l in lines if l.startswith("- ") and False]
openq = []
inq = False
for ln in lines:
    if re.match(r"## 10\.", ln): inq = True; continue
    if inq and re.match(r"## 11\.", ln): break
    m = re.match(r"(\d+)\. (.+)", ln)
    if inq and m: openq.append(dict(n=int(m.group(1)), q=m.group(2)))
data = dict(source="Саша · «ЛК MainExperts как клуб» · 1 декабря 2026 (прототип v2 от 27 ноября 2026)", decisions=decisions, functions=funcs, tasks_parent=tasks, tasks_expert=expert, tariffs=tariffs, open_questions=openq)
json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in data.items() if isinstance(v, list)})
