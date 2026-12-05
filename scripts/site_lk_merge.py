#!/usr/bin/env python3
"""Сводная онтология соответствия: карта сайта ↔ ценности ↔ ЛК ↔ транзакции. Собирает docs/site-lk/ontology.json.

Вход: core.json, leaf-mapping-clean.json (436 листьев сайта), atom-mapping-flat.json (296 частей ЛК), atoms.json, mapping.json, proposals.json (если есть),
docs/site-tree/unified-ext.json.
Запуск: python3 scripts/site_lk_merge.py
"""
import json, os
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
core, leaf, atomrec, atoms, agg, uni = L("docs/site-lk/core.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-lk/atom-mapping-flat.json"), L("docs/site-lk/atoms.json"), L("docs/site-lk/mapping.json"), L("docs/site-tree/unified-ext.json")
prop = L("docs/site-lk/proposals.json") if os.path.exists(os.path.join(ROOT, "docs/site-lk/proposals.json")) else []
VAL = {v["id"]: v for v in core["values"]}
TX = {t["id"]: t for t in core["tx"]}
AT = {a["id"]: a for a in atoms["atoms"]}
LV = {l["code"]: l for l in uni["leaves"]}
BR = {b["code"]: b for b in uni["branches"]}
SEC = {s["slug"]: s for s in uni["sections"]}
FUN = {f["id"]: f for f in core["functions"]}
ar = {r["atom"]: r for r in atomrec}

# --- ценности: сайт + ЛК + транзакции
values = []
for vid, v in VAL.items():
    ls = [c for c, r in leaf.items() if r["value"] == vid]
    ls2 = [c for c, r in leaf.items() if vid in r.get("values2", [])]
    at = [a for a, r in ar.items() if r["value"] == vid]
    by_kind = Counter(AT[a]["kind"] for a in at if a in AT)
    funcs = Counter(f for c in ls for f in leaf[c]["lk"] if f in FUN)
    tx_site = Counter(t for c in ls for t in leaf[c]["tx"])
    tx_lk = Counter(t for a in at for t in ar[a]["tx"])
    gap = Counter(leaf[c]["gap"] for c in ls)
    brs = Counter(LV[c]["branch"] for c in ls)
    svc = Counter(s for c in ls for s in leaf[c]["services"])
    for a in at:
        w = atoms["world_of"].get(a.split(":", 1)[1]) if a.startswith("view:") else None
    values.append(dict(id=vid, name=v["name"], domain=v["domain"], domain_name=v["domain_name"], result=v["result"], tx_registry=v["tx"],
                       site_leaves=len(ls), site_leaves_secondary=len(ls2), site_branches=dict(brs.most_common()), site_gap=dict(gap),
                       lk_atoms=len(at), lk_screens=by_kind.get("screen", 0), lk_sheets=by_kind.get("sheet", 0), lk_actions=by_kind.get("action", 0),
                       lk_functions=dict(funcs.most_common(12)), lk_services=dict(svc.most_common()), tx_site=dict(tx_site), tx_lk=dict(tx_lk),
                       improvements=[dict(atom=a, text=ar[a]["improve"]) for a in at if ar[a].get("improve")][:12]))
# --- разделы кабинета сайта ↔ ЛК
cab = defaultdict(list)
for a, r in ar.items():
    for c in r.get("site_cab", []): cab[c].append(a)
CAB = [("profile", "Профиль человека", "Цель, ограничения, предпочтения, документы-подтверждения"), ("shortlist", "Короткий список", "Сохранённые варианты и подписки на изменения"),
       ("dossier", "Досье документов", "Пакет подтверждений, статусы получения"), ("exam-attempts", "Попытки оценки", "Запланирована → сдана → результат"),
       ("applications", "Заявки", "Черновик → передана → рассмотрена"), ("offers", "Варианты и офферы", "Предложено → принято или отклонено"),
       ("enrolments", "Зачисление и участие", "Оформлено → участие → завершено"), ("recognition-cases", "Дела о признании", "Открыто → решение"),
       ("funding-cases", "Дела о финансировании", "Найдено → передано → утверждено"), ("permits", "Разрешения на пребывание", "Передано → одобрено → действует"),
       ("payments", "Начисления и платежи", "Начисление, платёж, возврат, остаток"), ("family", "Роли и представительство", "Полномочия на операции"), ("settings", "Настройки", "Язык, рынок, уведомления, согласия")]
cabinet = [dict(id=i, name=n, dyn=d, lk_atoms=len(cab.get(i, [])), sample=cab.get(i, [])[:6]) for i, n, d in CAB]
# --- ветви сайта
branches = []
for code, b in BR.items():
    ls = [c for c, l in LV.items() if l["branch"] == code]
    gaps = Counter(leaf[c]["gap"] for c in ls if c in leaf)
    vals = Counter(leaf[c]["value"] for c in ls if c in leaf)
    txs = Counter(t for c in ls if c in leaf for t in leaf[c]["tx"])
    types = Counter(LV[c]["type"] for c in ls)
    branches.append(dict(code=code, name=b["name"], section=b["section"], slug=b["slug"], new=b.get("new", False), leaves=len(ls), gap=dict(gaps), values=dict(vals.most_common()), tx=dict(txs), types=dict(types), phrases_us=sum(LV[c]["phrases_us"] for c in ls)))
# --- части ЛК по мирам
worlds = []
for w, name in atoms["world_names"].items():
    ids = [a for a in ar if (AT[a]["kind"] == "screen" and AT[a]["world"] == w)]
    worlds.append(dict(id=w, name=name, screens=len(ids)))
tx_summary = []
for tid, t in TX.items():
    tx_summary.append(dict(id=tid, name=t["name"], cls=t["cls"], cls_name=t["cls_name"], payee=t["payee"], rev=t["rev"], recur=t["recur"],
                           site_leaves=agg["tx_counts"].get(tid, 0), lk_atoms=sum(1 for r in atomrec if tid in r["tx"])))
out = dict(version="1.0", date="2 декабря 2026", sections=uni["sections"], branches=branches, values=values, services=core["services"], functions=core["functions"], tasks_parent=core["tasks_parent"],
           tasks_expert=core["tasks_expert"], tariffs=core["tariffs"], tx=tx_summary, cabinet_site=cabinet, worlds=worlds, decisions=core["decisions"], open_questions=core["open_questions"],
           proposals=prop, stats=dict(leaves=len(leaf), lk_atoms=len(atomrec), screens=87, sheets=53, actions=156, entities=17, **{k: agg[k] for k in ("roles", "tx_counts", "tx_class_counts", "paid_leaves", "convert_leaves", "lk_functions_without_site", "lk_tasks_without_site")},
                                     gap_missing=len(agg["gap_leaves"]), gap_partial=len(agg["partial_leaves"]), gap_none=len(leaf) - len(agg["gap_leaves"]) - len(agg["partial_leaves"])))
json.dump(out, open(os.path.join(ROOT, "docs/site-lk/ontology.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ценностей", len(values), "ветвей", len(branches), "разделов кабинета", len(cabinet), "предложений", len(prop), "; пробелов (нет/частично/есть):", out["stats"]["gap_missing"], out["stats"]["gap_partial"], out["stats"]["gap_none"])
