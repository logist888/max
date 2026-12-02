#!/usr/bin/env python3
"""Кликабельный прототип ЛК, собранный из онтологии (меню по образцу Careem: корень и сервисы с меняющимся нижним меню; страницы карты; транзакции; состояния клиента).
Вход: docs/site-lk/{menu,home,core,leaf-mapping-clean}.json, docs/site-tree/unified-ext.json. Выход: vault/40-reports/2026-12-02-prototip-lk-mainexperts.html (один файл).
Запуск: python3 scripts/build_site_lk_prototype.py
"""
import base64, json, os
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
M, H, C, LEAF, U = L("docs/site-lk/menu.json"), L("docs/site-lk/home.json"), L("docs/site-lk/core.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-tree/unified-ext.json")
LV = {l["code"]: l for l in U["leaves"]}
brs = {b for s in M["services"] for t in s["tabs"] for b in t["branches"]}
leaves = defaultdict(list)
for c, r in LEAF.items():
    l = LV[c]
    if l["branch"] in brs:
        leaves[l["branch"]].append(dict(id=c, name=l["name"], type=l["type"], v=r["value"], tx=r["tx"], gap=r["gap"], cta=r.get("cta", ""), note=r.get("note", ""), role=r["role"], lk=r["lk"], cc=sorted({x["cc"] for x in l["countries"]}), loc=l.get("origin") == "corpus-local", mkt=l.get("market", "")))
svf = defaultdict(list)
for f in C["functions"]: svf[f["service"]].append(dict(id=f["id"], name=f["name"], proposed=bool(f.get("proposed")), v33=bool(f.get("proto_v33"))))
def _fix(t):
    for k in ("l1", "offer"):
        t[k] = t[k].replace("(цена «?»)", "(от £50)").replace(", цена «?»", "").replace("цена «?»", "от £50").replace("«?»", "")
    return t
data = dict(services=M["services"], order=M["tile_order"], states=[_fix(dict(t)) for t in H["states"]], rules=H["rules"], tx={t["id"]: dict(name=t["name"], cls=t["cls"], payee=t["payee"]) for t in C["tx"]}, values={v["id"]: v["name"] for v in C["values"]},
            leaves=leaves, svFuncs=svf, tariffs=[dict(t, price=p_) for t, p_ in zip(C["tariffs"], ["Бесплатно", "£29 в месяц", "£69 в месяц", "£390 в месяц, по приглашению"])], stats=dict(leaves=len(LV)), catalog=L("docs/site-lk/demo-catalog.json"))
img = {}
for f in sorted(os.listdir(os.path.join(ROOT, "docs/site-lk/proto-img"))):
    if f.endswith(".jpg"): img[f[:-4]] = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(ROOT, "docs/site-lk/proto-img", f), "rb").read()).decode()
data["img"] = img
out = os.path.join(ROOT, "vault/40-reports/2026-12-02-prototip-lk-mainexperts.html")
tpl = open(os.path.join(ROOT, "scripts/site_lk_prototype_template.html"), encoding="utf-8").read()
open(out, "w", encoding="utf-8").write(tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
print(out, os.path.getsize(out) // 1024, "КБ")
