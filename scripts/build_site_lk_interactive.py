#!/usr/bin/env python3
"""Интерактивная карта «сайт ↔ ценности ↔ ЛК ↔ транзакции» (один HTML, без внешних зависимостей).

Вход: docs/site-lk/{ontology,core,atoms,atom-mapping-flat,leaf-mapping-clean,mapping,home,proposals}.json, docs/site-tree/unified-ext.json.
Выход: vault/40-reports/2026-12-02-karta-sajt-lk-interaktiv.html
Запуск: python3 scripts/build_site_lk_interactive.py
"""
import json, os
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
O, CORE, AT_, AREC, LEAF, AGG, UNI, HOME = L("docs/site-lk/ontology.json"), L("docs/site-lk/core.json"), L("docs/site-lk/atoms.json"), L("docs/site-lk/atom-mapping-flat.json"), L("docs/site-lk/leaf-mapping-clean.json"), L("docs/site-lk/mapping.json"), L("docs/site-tree/unified-ext.json"), L("docs/site-lk/home.json")
LV = {l["code"]: l for l in UNI["leaves"]}; AT = {a["id"]: a for a in AT_["atoms"]}; AR = {r["atom"]: r for r in AREC}
OUT = os.path.join(ROOT, "vault/40-reports/2026-12-02-karta-sajt-lk-interaktiv.html")
cut = lambda s, n: s if len(s) <= n else s[: n - 1].rstrip() + "…"
funcs = [dict(id=f["id"], name=f["name"], svc=f["service"], lever=f.get("lever", ""), access=f.get("access", ""), status=f.get("status", ""), why=f.get("why", ""), kind="func") for f in O["functions"]]
for t in O["tasks_parent"] + O["tasks_expert"]:
    funcs.append(dict(id=t["id"], name=f'{t["cycle"]}: {t["task"]}', svc=CORE["task_service"].get(t["id"], "S08"), lever=t["cycle"], access="", status="", why="Начало: " + str(t.get("start", "—")) + ". Конец: " + str(t.get("end", "—")), kind="task"))
fid = {f["id"] for f in funcs}
leaves = []
for c, r in LEAF.items():
    l = LV[c]
    leaves.append(dict(id=c, name=l["name"], type=l["type"], br=l["branch"], v=r["value"], v2=r.get("values2", []), role=r["role"], f=[x for x in r["lk"] if x in fid], tx=r["tx"], gap=r["gap"], cta=r.get("cta", ""), note=r.get("note", ""), ph=l["phrases_us"], cc=sorted({x["cc"] for x in l["countries"]}), loc=(l.get("origin") == "corpus-local"), mkt=l.get("market", ""), vol=l.get("volume", 0), ev=l.get("evidence", []), nl=l.get("nearest_leaf", ""), res=cut(l.get("result", "") or "", 300)))
vf = defaultdict(Counter)
for l in leaves:
    for f in l["f"]: vf[l["v"]][f] += 1
def aname(a):
    x = AT[a]; n = x["labels"][0] if x["kind"] == "action" and x.get("labels") else x["name"]
    import re
    n = re.sub(r'\s+', ' ', n); return cut(n, 44)
WN = AT_["world_names"]
atoms = []
for a, r in AR.items():
    x = AT[a]
    if x["kind"] == "entity": continue
    w = x.get("world") or "root"
    atoms.append(dict(id=a, name=aname(a), kind=x["kind"], world=w, worldName=WN.get(w, w), v=r["value"], role=r["role"], tx=r["tx"], site=r.get("site", []), note=r.get("note", ""), improve=r.get("improve", "")))
doms = []
for v in O["values"]:
    if v["domain"] not in [d["id"] for d in doms]: doms.append(dict(id=v["domain"], name=v["domain_name"]))
values = [dict(id=v["id"], name=v["name"], domain=v["domain"], dname=v["domain_name"], result=v["result"], site=v["site_leaves"], lk=v["lk_atoms"], tx=sorted(set(v["tx_site"]) | set(v["tx_lk"]) | set(v["tx_registry"])), impr=[i["text"] for i in v["improvements"][:4]]) for v in O["values"]]
bcc = defaultdict(set)
for l in leaves:
    bcc[l["br"]].update(l["cc"])
branches = [dict(id=b["code"], name=b["name"], sec=b["section"], new=b["new"], leaves=b["leaves"], gap=b["gap"], values=b["values"], tx=b["tx"], ph=b["phrases_us"], cc=sorted(bcc[b["code"]])) for b in O["branches"]]
props = []
pm = HOME.get("proposal_map", [])
for i, p in enumerate(O["proposals"]):
    m = pm[i] if i < len(pm) and pm[i]["name"] == p["name"] else {}
    props.append(dict(name=p["name"], kind=p["kind"], value=p["value"], priority=p["priority"], tx=p["tx"], summary=p["summary"], free_first=p.get("free_first", ""), trigger=p.get("trigger", ""), payee=p.get("payee", ""), risks=p.get("risks", ""), bet=bool(p.get("depends_on_bet")), site_pair=p.get("site_pair", []), surface=m.get("surface", ""), states=m.get("states", [])))
home = dict(layers=HOME["layers"], states=[dict(s) for s in HOME["states"]], rules=HOME["rules"], nav_layers=HOME["nav_layers"], cart_rules=HOME["cart_rules"])
data = dict(sections=[dict(slug=s["slug"], name=s["name"], desc=s.get("desc", ""), branches=s["branches"]) for s in O["sections"]], branches=branches, leaves=leaves, valueName={v["id"]: v["name"] for v in O["values"]},
            domains=doms, values=values, services=[dict(id=s["id"], name=s["name"], desc=s.get("desc", "")) for s in O["services"]], funcs=funcs, valueFunc={v: dict(c) for v, c in vf.items()},
            svcTx=AGG["service_tx"], worlds=[dict(id=k, name=v) for k, v in WN.items() if any(a["world"] == k for a in atoms)], atoms=atoms,
            tx=[dict(id=t["id"], cls=t["cls"], cls_name=t["cls_name"], name=t["name"], payee=t["payee"], rev=t["rev"], recur=t["recur"]) for t in O["tx"]], props=props, home=home, need_groups=HOME["need_groups"], menu=L("docs/site-lk/menu.json"), local=[], brd=L("docs/site-lk/demand-by-branch.json"))
data["v11"] = dict(decisions=O["proto_decisions"], roles=O["roles"], access=O["access"], access_heads=O["access_heads"], gates=O["gates"], nav=O["nav"], critique=O["proto_critique"], openq=[q["q"] for q in O["open_questions"] if q.get("v2")], tariffs=[dict(name=t["name"], card=t["card"], price=t["price"], color=t["color"], includes=t["includes"]) for t in O["tariffs"] if t.get("card")])
tpl = open(os.path.join(ROOT, "scripts/site_lk_interactive_template.html"), encoding="utf-8").read()
html = tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, "w", encoding="utf-8").write(html)
print(OUT, len(html) // 1024, "КБ")
