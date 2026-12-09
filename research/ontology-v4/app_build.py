# Сборка прототипа мобильного приложения (HTML, автономный) из спецификации docs/40. Аргумент 1 — выход.
import sys, json
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from nav_calc import *
EN = json.load(open("/home/user/max/data/site-nav/src_en.json"))
SP = json.load(open("/home/user/max/data/site-nav/spec.json"))
ST = EN["stages"]; M = SP["META"]; RS = SP["RS"]
LN = lambda l: EN["v4_leaves"][l]["name"]
stages = []
for i, s in enumerate(STAGES):
    r = stage_tab.loc[s]; nm = ST[s].split(". ", 1)[1]
    stages.append(dict(id=s, n=i + 1, name=nm, short=nm.split(",")[0].replace("Search and choosing an option", "Search and choose").replace("Relocation and living conditions", "Relocation").replace("Assessment and preparation", "Exams and prep").replace("Transfer", "Transfer"), share=round(float(r["macro"]), 4), min=round(float(r["min"]), 4), max=round(float(r["max"]), 4),
        top=[f"{l} {LN(l)} ({MACRO[l]*100:.1f}%)" for l in RS[s]["top"][:2]], **{k: M[s][k] for k in ["goal", "entry", "card", "compare", "gate", "trust", "expert", "nxt"]}))
mk = pd.read_csv("/home/user/max/data/site-nav/market_variants.csv", keep_default_na=False)
markets = [dict(market=r.market, obs=int(r.observations), sections=[s for s in str(r.sections).split() if s in EN["services"]]) for r in mk.sort_values("observations", ascending=False).itertuples()]
panels = {s: EN["services"][s]["nav_items"] for s in EN["services"]}
svname = {s: EN["services"][s]["name"] for s in EN["services"]}
svdesc = {"SV01": "Screening, route, professions", "SV02": "Universities, schools, compare", "SV03": "Deadlines and applications", "SV05": "Trial classes and practice", "SV06": "Match with an expert", "SV07": "Open days and tours", "SV04": "Exams and preparation"}
footer = [[r[0], r[1].replace("**", ""), r[3].replace("**", "")] for r in SP["FT_ROWS"]]
import sys as _s; _s.path.insert(0, "/home/user/max/research/ontology-v4/app"); import catalog
data = dict(cat=catalog.build(), stages=stages, markets=markets, panels=panels, svname=svname, svdesc=svdesc, topsvc=SP["TOPSVC"], footer=footer)
tpl = open("/home/user/max/research/ontology-v4/app/tpl.html").read()
open(sys.argv[1], "w").write(tpl.replace("/*DATA*/", json.dumps(data, ensure_ascii=False)))
print("ok", len(tpl))
