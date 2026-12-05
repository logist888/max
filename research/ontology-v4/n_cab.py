# Сопоставление 70 листьев онтологии V4 с ценностями (V), частями кабинета (SV/F) и транзакциями (A–E)
# Источник слоёв: docs/site-lk/ontology.json (карта сайта и ЛК от 02.12.2026). Привязка лист -> V — разметка автора (вывод), не измерена.
import json, csv, collections
d = json.load(open("/home/user/max/docs/site-lk/ontology.json"))
V = {v["id"]: v for v in d["values"]}; SV = {s["id"]: s for s in d["services"]}; F = {f["id"]: f for f in d["functions"]}; TX = {t["id"]: t for t in d["tx"]}
sch = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json")); L = {l["id"]: l["name"] for l in sch["leaves"]}
M = {"W01.01": "V01 V02", "W01.02": "V05", "W01.03": "V05", "W01.04": "V06", "W01.05": "V06 V31",
 "W02.01": "V04", "W02.02": "V04", "W02.03": "V04", "W02.04": "V04 V06",
 "W03.01": "V10", "W03.02": "V10", "W03.03": "V10 V14", "W03.04": "V10 V31", "W03.05": "V31",
 "W04.01": "V07", "W04.02": "V07", "W04.03": "V09", "W04.04": "V24", "W04.05": "V09", "W04.06": "V24", "W04.07": "V09", "W04.08": "V08", "W04.09": "V09", "W04.10": "V09", "W04.11": "V24",
 "W05.01": "V07", "W05.02": "V07", "W05.03": "V07 V08", "W05.04": "V07 V31", "W05.05": "V07", "W05.06": "V07", "W05.07": "V07",
 "W06.01": "V13", "W06.02": "V13", "W06.03": "V13", "W06.04": "V14 V15", "W06.05": "V14", "W06.06": "V14", "W06.07": "V13", "W06.08": "V16 V15",
 "W07.01": "V11", "W07.02": "V11", "W07.03": "V11 V13", "W07.04": "V12",
 "W08.01": "V19", "W08.02": "V19", "W08.03": "V19",
 "W09.01": "V17", "W09.02": "V17", "W09.03": "V18", "W09.04": "V18", "W09.05": "V18 V17",
 "W10.01": "V20", "W10.02": "V20", "W10.03": "V20",
 "W11.01": "V21", "W11.02": "V21", "W11.03": "V21",
 "W12.01": "V22", "W12.02": "V22", "W12.03": "V23", "W12.04": "V22",
 "W13.01": "V12", "W13.02": "V12", "W13.03": "V12", "W13.04": "V12", "W13.05": "V31", "W13.06": "V12 V34",
 "W14.01": "V34", "W14.02": "V19"}
TXO = {"W04.06": ["A6", "A4"]}  # правки: прямой смысл листа важнее профиля ценности
assert set(M) == set(L), set(L) ^ set(M)
import re
def short(n):
    t = re.split(r"[:(]|, ", n)[0].strip()
    if t.count("«") > t.count("»"): t += "»"
    if len(t) > 46: t = t[:46].rsplit(' ', 1)[0] + '…'
    return t
rows = []
for l, vs in M.items():
    vs = vs.split(); p = V[vs[0]]
    sv = [s for s, _ in sorted(p["lk_services"].items(), key=lambda x: -x[1]) if s != "R0"][:2] or (["R0"] if p["lk_services"] else [])
    fn = [f for f, _ in sorted(p["lk_functions"].items(), key=lambda x: -x[1]) if F[f]["service"] in sv][:2]
    tx = TXO.get(l) or (p["tx_registry"][:2] + [t for t in V[vs[1]]["tx_registry"][:1] if t not in p["tx_registry"][:2]] if len(vs) > 1 else p["tx_registry"][:3])
    rows.append(dict(leaf=l, leaf_name=L[l], values=" ".join(vs), value_names=" | ".join(V[v]["name"] for v in vs), value_result=p["result"],
        services=" ".join(sv), service_names=" | ".join(SV[s]["name"] for s in sv), functions=" ".join(fn),
        function_names=" | ".join(short(F[f]["name"]) for f in fn), function_status=" | ".join(F[f]["status"] for f in fn),
        tx=" ".join(tx), tx_names=" | ".join(TX[t]["name"] for t in tx), tx_class=" ".join(sorted({TX[t]["cls"] for t in tx})),
        cabinet_gap=("да" if not sv else "нет"), tx_gap=("да" if not tx else "нет"), tx_override=("да" if l in TXO else "нет")))
out = "/home/user/max/data/ontology-v4/leaf_value_cabinet_tx.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(rows, open("/home/user/max/data/ontology-v4/leaf_value_cabinet_tx.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), "gap cabinet", sum(r["cabinet_gap"] == "да" for r in rows), "gap tx", sum(r["tx_gap"] == "да" for r in rows))
print(collections.Counter(r["values"].split()[0] for r in rows).most_common(8)); print(collections.Counter(t for r in rows for t in r["tx"].split()).most_common(12))
for r in rows[:6]+rows[44:48]: print(r["leaf"], r["values"], "|", r["services"], r["functions"], "|", r["tx"], "|", r["function_names"])
