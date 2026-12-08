"""Самопроверка скилла bigmap: данные, сборка ALL и всех рынков, состав узлов, сумма долей."""
import json, os, subprocess, sys, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "data"); sys.path.insert(0, H)
ok = True
def chk(name, cond, info=""):
    global ok; ok &= bool(cond); print(("OK   " if cond else "FAIL ") + name + (" — " + str(info) if info else ""))
for f in ["ontology.json", "leaf_value_links.json", "ontology_v4_schema.json", "leaf_by_country_obs.csv", "leaf_by_country_share.csv"]:
    chk("файл данных " + f, os.path.exists(os.path.join(D, f)))
d = json.load(open(os.path.join(D, "ontology.json"))); sch = json.load(open(os.path.join(D, "ontology_v4_schema.json"))); LK = json.load(open(os.path.join(D, "leaf_value_links.json")))
chk("70 листьев и 14 ветвей", len(sch["leaves"]) == 70 and len(sch["branches"]) == 14, f'{len(sch["leaves"])}/{len(sch["branches"])}')
chk("36 ценностей, 18 сервисов, 90 функций, 20 транзакций", (len(d["values"]), len(d["services"]), len(d["functions"]), len(d["tx"])) == (36, 18, 90, 20), (len(d["values"]), len(d["services"]), len(d["functions"]), len(d["tx"])))
chk("каждый лист связан с ценностью", all(LK["leaf_values"].get(l["id"]) for l in sch["leaves"]))
vid = {v["id"] for v in d["values"]}
chk("ценности связей существуют", all(v in vid for vs in LK["leaf_values"].values() for v in vs))
from bigmap_weights import compute, R
for c in ["ALL"] + R:
    x = compute(c)
    s_l, s_v = sum(x["wl"].values()), sum(x["wv"].values())
    chk(f"{c}: суммы листьев и ценностей = 1", abs(s_l - 1) < 1e-6 and abs(s_v - 1) < 1e-6, f"{s_l:.4f}/{s_v:.4f}")
with tempfile.TemporaryDirectory() as t:
    out = os.path.join(t, "m")
    r = subprocess.run([sys.executable, os.path.join(H, "bigmap.py"), "RU", out], capture_output=True, text=True)
    chk("сборка RU", r.returncode == 0, r.stderr[-200:])
    svg = open(out + ".svg", encoding="utf-8").read()
    import xml.dom.minidom as md; md.parseString(svg); chk("SVG — корректный XML", True)
    chk("узлов 70+14+36+18+90+20 и более 400 связей", len(re.findall(r'class="n"', svg)) >= 70 + 36 + 90 + 20 and len(re.findall(r'class="e"', svg)) > 400, f'{len(re.findall(r"class=.n.", svg))} узлов, {len(re.findall(r"class=.e.", svg))} связей')
    chk("HTML собран", os.path.exists(out + ".html"))
print("ВСЁ В ПОРЯДКЕ" if ok else "ЕСТЬ ОШИБКИ"); sys.exit(0 if ok else 1)
