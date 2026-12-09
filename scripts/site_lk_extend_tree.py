#!/usr/bin/env python3
"""Расширение карты сайта локальными страницами из корпуса (версия 3.1-ext).

Вход: docs/site-tree/unified.json (v3.0, 436 страниц), docs/site-lk/local-leaves.json (63 кандидата по фразам корпуса: РФ, СНГ, MENA).
Выход: docs/site-tree/unified-ext.json (499 страниц; новые помечены origin = corpus-local, status = candidate и тегом рынка).
Коды: <ветвь>.<рынок><номер>, например Q10.RU01; новые ветви Z01, Z02 (локальные).
Запуск: python3 scripts/site_lk_extend_tree.py
"""
import copy, json, os, re
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = json.load(open(os.path.join(ROOT, "docs/site-tree/unified.json"), encoding="utf-8")); LOC = json.load(open(os.path.join(ROOT, "docs/site-lk/local-leaves.json"), encoding="utf-8"))
X = copy.deepcopy(U); LV = {l["code"]: l for l in U["leaves"]}; BR = {b["code"]: b for b in U["branches"]}
newb = {}; cnt = defaultdict(int); added = []
for c in LOC:
    br = c["branch"]
    if str(br).startswith("NEW:"):
        nm = br[4:].strip()
        if nm not in newb:
            m = re.match(r"^([QN]\d+\.[0-9a-zA-Z.]+)", c.get("nearest_leaf") or ""); sec = LV[m.group(1)]["section"] if m and m.group(1) in LV else "studying"
            code = f"Z{len(newb) + 1:02d}"; newb[nm] = dict(code=code, name=nm, section=sec, slug=f"local-{code.lower()}", obj="Локальная тема по фразам корпуса", new=True, local=True, groups=[dict(name="Локальные темы (кандидаты)", leaves=[])])
        br = newb[nm]["code"]
    cnt[(br, c["market"])] += 1
    code = f"{br}.{c['market']}{cnt[(br, c['market'])]:02d}"
    sec = BR[br]["section"] if br in BR else newb[[k for k, v in newb.items() if v["code"] == br][0]]["section"]
    ccs = sorted(set(c.get("countries") or []) | {c["market"]})
    leaf = dict(code=code, origin="corpus-local", status="candidate", section=sec, branch=br, group="Локальные темы (кандидаты)", url=f"/{sec}/local/{code.lower()}/", name=c["name"], type="LOC", blocks=[], action=c.get("note", ""), result="",
                us=[], phrases_us=0, market=c["market"], volume=c.get("total_volume", 0), evidence=c.get("evidence", []), kind=c.get("kind"), nearest_leaf=c.get("nearest_leaf", ""), cand_id=c["id"],
                countries=[dict(cc=x, code=code, text=c["name"], conf="low", rows=c.get("total_volume", 0), review=None, q_prev=None) for x in ccs], ncountries=len(ccs))
    X["leaves"].append(leaf); added.append(code)
    if br in newb.values().__iter__().__next__().values() if False else False: pass
for nm, b in newb.items():
    b["groups"][0]["leaves"] = [l["code"] for l in X["leaves"] if l["branch"] == b["code"]]; X["branches"].append(b)
    sec = next(s for s in X["sections"] if s["slug"] == b["section"]); sec["branches"].append(b["code"])
# локальные листья в группах существующих ветвей
for b in X["branches"]:
    if b.get("local"): continue
    ls = [l["code"] for l in X["leaves"] if l["branch"] == b["code"] and l.get("origin") == "corpus-local"]
    if ls: b["groups"].append(dict(name="Локальные темы (кандидаты)", leaves=ls))
X["version"] = "3.1-ext"; X["date"] = "2 декабря 2026"; X["note"] = "v3.0 плюс страницы-кандидаты из корпуса (РФ, СНГ, MENA); коды <ветвь>.<рынок><номер>; не проверены вручную"
json.dump(X, open(os.path.join(ROOT, "docs/site-tree/unified-ext.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("страниц", len(X["leaves"]), "ветвей", len(X["branches"]), "добавлено", len(added), "новых ветвей", [(v["code"], k) for k, v in newb.items()])
