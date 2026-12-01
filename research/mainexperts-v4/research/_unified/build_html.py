"""Собрать единый офлайн-обозреватель по всем точкам P01–P26 со сквозной семантикой.

    python build_html.py --uni uni_dir --repo research_dir --out mainexperts-unified.html [--nonzero-only]
Данные встраиваются колонками, сжатыми gzip и закодированными base64. Нужны uni/queries.csv,
uni/query_points.csv, uni/groups.csv, uni/group_titles.csv (после group_intents.py).
"""
import argparse, base64, csv, gzip, json
from pathlib import Path
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("--uni", type=Path, required=True)
ap.add_argument("--repo", type=Path, required=True, help="research/ с P16..P26/spec.json и pipeline/config")
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--nonzero-only", action="store_true")
ap.add_argument("--label", default="")
ap.add_argument("--us-schema", type=Path, default=None)
ap.add_argument("--extras", type=Path, default=None, help="каталог с extras.json и thumbs.json")
a = ap.parse_args()
U = a.uni
rd = lambda n: list(csv.DictReader((U / n).open(encoding="utf-8")))
queries = rd("queries.csv"); links = rd("query_points.csv")
groups = {r["QUERY_ID"]: r for r in rd("groups.csv")}
titles = {r["GROUP_ID"]: r for r in rd("group_titles.csv")}
def vol(r):
    try: return float(r["VOLUME"]) if r["VOLUME"] not in ("", None) else None
    except ValueError: return None
if a.nonzero_only:
    keep = {r["QUERY_ID"] for r in queries if (vol(r) or 0) > 0}
    queries = [r for r in queries if r["QUERY_ID"] in keep]
    links = [l for l in links if l["QUERY_ID"] in keep]
qidx = {r["QUERY_ID"]: i for i, r in enumerate(queries)}
_all = [r["QUERY_ID"] for r in csv.DictReader((U / "queries.csv").open(encoding="utf-8"))]
qmap_old2new = {i: qidx[q] for i, q in enumerate(_all) if q in qidx}
def dic(values):
    d = {}; return d
def enc(col):
    vals = sorted(set(col)); m = {v: i for i, v in enumerate(vals)}; return vals, [m[v] for v in col]
# справочники
serv = {r["SERVICE_ID"]: r["SERVICE_NAME"] for r in csv.DictReader((a.repo.parent / "pipeline/config/services.tsv").open(encoding="utf-8"), delimiter="\t")}
cname = {r["CLUSTER_BASE_ID"]: r["CLUSTER_NAME"] for r in csv.DictReader((a.repo.parent / "pipeline/config/cluster_catalog.tsv").open(encoding="utf-8"), delimiter="\t")}
for p in sorted(a.repo.glob("P*/spec.json")):
    for k, v in json.loads(p.read_text(encoding="utf-8"))["families"].items(): cname.setdefault(k, v[1])
for p in sorted(a.repo.glob("P*/")):
    pass
INTENTS = {"": "не задано (онтология США)", "I01": "Узнать и разобраться", "I02": "Найти варианты", "I03": "Сопоставить варианты", "I04": "Проверить соответствие", "I05": "Получить персональную оценку",
           "I06": "Выполнить расчёт", "I07": "Получить инструмент", "I08": "Получить документ или готовый результат", "I09": "Найти специалиста", "I10": "Узнать цену услуги",
           "I11": "Заказать или оплатить", "I12": "Найти конкретную организацию", "I13": "Отслеживать изменения", "I14": "Продолжить начатое действие", "I15": "Подать заявку или совершить действие"}
if a.us_schema:
    _sch = json.loads(a.us_schema.read_text(encoding="utf-8"))
    for _b in _sch["branches"]:
        for _l in _b["leaves"]: cname[_l["id"]] = _l["title"]
points = sorted({l["POINT"] for l in links})
pidx = {p: i for i, p in enumerate(points)}
D = {}
D["pointNames"] = [f"{p} · {serv.get(p, '')}" for p in points]
orig = [r["QUERY_NORMALIZED"] for r in queries]
en = [r["TEXT_EN"] if False else "" for r in queries]
en = [groups[r["QUERY_ID"]]["TEXT_EN"] for r in queries]
D["orig"] = orig; D["en"] = en
D["langV"], D["lang"] = enc([r["LANGUAGE_FINAL"] for r in queries])
D["marketV"], D["market"] = enc([r["SEARCH_MARKET"] for r in queries])
D["engineV"], D["engine"] = enc([r["SEARCH_ENGINE"] for r in queries])
D["metricV"], D["metric"] = enc([r["VOLUME_METRIC"] for r in queries])
D["trV"], D["tr"] = enc([groups[r["QUERY_ID"]]["TR_STATUS"] for r in queries])
D["vol"] = [vol(r) for r in queries]
gids = sorted({groups[r["QUERY_ID"]]["GROUP_ID"] for r in queries} - {""})
gi = {g: i for i, g in enumerate(gids)}
D["g"] = [gi.get(groups[r["QUERY_ID"]]["GROUP_ID"], -1) for r in queries]
D["gTitle"] = [titles[g]["TITLE_EN"] for g in gids]
D["gBucket"] = [titles[g]["BUCKET"] for g in gids]
clusters = sorted({l["CLUSTER"] for l in links}); ci = {c: i for i, c in enumerate(clusters)}
intents = sorted({l["INTENT_ID"] for l in links}); ii = {c: i for i, c in enumerate(intents)}
levels = ["D1", "D2", "D3"]
D["clusters"] = [[c, cname.get(c, "")] for c in clusters]
D["intents"] = [[c, INTENTS.get(c, c)] for c in intents]
D["lq"] = [qidx[l["QUERY_ID"]] for l in links]
D["lp"] = [pidx[l["POINT"]] for l in links]
D["lc"] = [ci[l["CLUSTER"]] for l in links]
D["li"] = [ii[l["INTENT_ID"]] for l in links]
D["ld"] = [levels.index(l["EVIDENCE_LEVEL"]) if l["EVIDENCE_LEVEL"] in levels else -1 for l in links]
D["ls"] = [0 if l.get("LINK_SRC", "lexical") == "lexical" else 1 for l in links]
D["lr"] = [{"": 0, "main": 1, "secondary": 2}.get(l.get("ROLE", ""), 0) for l in links]
D["usBranches"] = [[_b["id"], _b["title"], sum(x["count_phrases"] for x in _b["leaves"])] for _b in _sch["branches"]] if a.us_schema else []
D["label"] = a.label
D["qid"] = [r["QUERY_ID"][:8] for r in queries]
blob = base64.b64encode(gzip.compress(json.dumps(D, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), 9)).decode()
blob2 = thumbs = ""
if a.extras:
    ex = json.loads((a.extras / "extras.json").read_text(encoding="utf-8"))
    pts = D["pointNames"]
    order = [p.split(" · ")[0] for p in pts]
    assert ex["points"] == order, (ex["points"][:3], order[:3])
    if a.nonzero_only:
        ex["obs"] = [o for o in ex["obs"] if o[0] in qmap_old2new]
        ex["obs"] = [[qmap_old2new[o[0]], *o[1:]] for o in ex["obs"]]
    blob2 = base64.b64encode(gzip.compress(json.dumps(ex, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), 9)).decode()
    thumbs = (a.extras / "thumbs.json").read_text(encoding="utf-8")
html = (Path(__file__).with_name("unified_template.html")).read_text(encoding="utf-8").replace("__BLOB2__", blob2).replace("__THUMBS__", thumbs).replace("__BLOB__", blob)
a.out.write_text(html, encoding="utf-8")
print(a.out, round(a.out.stat().st_size / 1e6, 1), "MB", len(queries), "queries", len(links), "links", len(gids), "groups")
