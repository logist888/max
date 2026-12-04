# Многие-ко-многим: лист онтологии V4 -> ценности V (до трёх) ; ценность -> функции кабинета (счёт из образца); сервис -> транзакции (через ценность)
# Привязка лист -> V: разметка автора (вывод). Остальное — счёт по docs/site-lk/ontology.json.
import json, collections
d = json.load(open("/home/user/max/docs/site-lk/ontology.json"))
M = """W01.01 V01 V02 V03|W01.02 V05 V01|W01.03 V05 V06|W01.04 V06 V05 V03|W01.05 V06 V31 V05|W02.01 V04 V07|W02.02 V04 V15 V11|W02.03 V04 V20 V21|W02.04 V04 V06 V07
W03.01 V10 V07|W03.02 V10 V09 V08|W03.03 V10 V14 V15|W03.04 V10 V31 V24|W03.05 V31 V24 V12
W04.01 V07 V08|W04.02 V07 V08|W04.03 V09 V07 V24|W04.04 V24 V09|W04.05 V09 V08|W04.06 V24 V15 V14|W04.07 V09 V08|W04.08 V08 V07|W04.09 V09 V13|W04.10 V09 V07|W04.11 V24 V10 V07
W05.01 V07 V01|W05.02 V07 V08|W05.03 V07 V08 V34|W05.04 V07 V31 V12|W05.05 V07 V31|W05.06 V07 V08 V06|W05.07 V07 V09 V14
W06.01 V13 V14 V19|W06.02 V13 V08|W06.03 V13 V03 V08|W06.04 V14 V15|W06.05 V14 V19 V13|W06.06 V14 V15|W06.07 V13 V09|W06.08 V16 V15 V18
W07.01 V11 V12|W07.02 V11 V15|W07.03 V11 V13|W07.04 V12 V03
W08.01 V19 V13|W08.02 V19 V13 V04|W08.03 V19 V06 V20
W09.01 V17 V08 V18|W09.02 V17 V21|W09.03 V18 V17|W09.04 V18 V17|W09.05 V18 V17 V07
W10.01 V20 V19|W10.02 V20 V06 V23|W10.03 V20 V21 V04
W11.01 V21 V17|W11.02 V21 V22|W11.03 V21 V19
W12.01 V22 V12|W12.02 V22 V12|W12.03 V23 V22|W12.04 V22 V12 V34
W13.01 V12 V31|W13.02 V12|W13.03 V12 V31|W13.04 V12 V22|W13.05 V31 V12|W13.06 V12 V34 V31
W14.01 V34 V03 V35|W14.02 V19 V34 V21"""
LV = {}
for item in M.replace("\n", "|").split("|"):
    p = item.split(); LV[p[0]] = p[1:]
assert len(LV) == 70
V = {v["id"]: v for v in d["values"]}; assert all(x in V for vs in LV.values() for x in vs)
F = {f["id"]: f for f in d["functions"]}
# ценность -> функция (счёт атомов образца)
VF = [(v["id"], f, n) for v in d["values"] for f, n in v["lk_functions"].items() if f in F]
# сервис <- ценность (счёт), транзакция <- ценность (tx_lk, при пустоте — реестр с весом 1)
def txw(v):
    return dict(v["tx_lk"]) if v["tx_lk"] else {t: 1 for t in v["tx_registry"]}
ST = collections.Counter()
for v in d["values"]:
    ts = txw(v); tt = sum(ts.values()) or 1
    for s, n in v["lk_services"].items():
        for t, w in ts.items(): ST[(s, t)] += n * w / tt
out = dict(leaf_values=LV, value_function=VF, service_tx=[(s, t, round(w, 2)) for (s, t), w in ST.items()])
json.dump(out, open("/home/user/max/data/ontology-v4/leaf_value_links.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
used = {x for vs in LV.values() for x in vs}
print("лист->ценность связей", sum(map(len, LV.values())), "ценностей задействовано", len(used), "из", len(V), "| value->function", len(VF), "| service->tx", len(ST))
print("не связаны с листьями:", sorted(set(V) - used))
