"""Сквозная таблица запросов P01–P26: уникальные запросы и связь запрос × точка."""
import argparse, csv, json, re, sys
from pathlib import Path
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("--kits", type=Path, required=True, help="каталог со списком queries.csv по точкам (JSON {code: path})")
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
files = json.loads(a.kits.read_text())
a.out.mkdir(parents=True, exist_ok=True)
q = {}          # query_id -> запись
links = []      # запрос × точка
KEEP = ["QUERY_ID","QUERY_RAW","QUERY_NORMALIZED","LANGUAGE","SEARCH_MARKET","SEARCH_ENGINE","VOLUME","CPC","KD","VOLUME_METRIC","SOURCE_REGION"]
seen_links = set()
def _rows():
    for code, paths in files.items():
        for path in (paths if isinstance(paths, list) else [paths]):
            for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
                yield code, r
for code, r in _rows():
    if True:
        qid = r["QUERY_ID"]
        if qid not in q:
            q[qid] = {k: r.get(k, "") for k in KEEP}
        key = (qid, code, r.get("CLUSTER_BASE_ID",""), r.get("INTENT_ID",""))
        if key in seen_links: continue
        seen_links.add(key)
        links.append({"QUERY_ID": qid, "POINT": code, "CLUSTER": r.get("CLUSTER_BASE_ID",""), "CLUSTER_ID": r.get("CLUSTER_ID",""),
                      "INTENT_ID": r.get("INTENT_ID",""), "EVIDENCE_LEVEL": r.get("EVIDENCE_LEVEL",""), "TASK_ID": r.get("TASK_ID",""), "LINK_SRC": r.get("LINK_SRC") or "lexical", "ROLE": r.get("ROLE",""), "CONF": r.get("CONF","")})
# язык по письменности, если не задан
def script_lang(t):
    if re.search(r"[؀-ۿ]", t): return "ar"
    if re.search(r"[一-鿿]", t): return "zh"
    if re.search(r"[぀-ヿ]", t): return "ja"
    if re.search(r"[가-힯]", t): return "ko"
    if re.search(r"[Ѐ-ӿ]", t): return "ru"
    return ""
for r in q.values():
    r["LANGUAGE_FINAL"] = r["LANGUAGE"] if r["LANGUAGE"] not in ("", "und") else script_lang(r["QUERY_NORMALIZED"]) or "und"
    r["LANGUAGE_BASIS"] = "source" if r["LANGUAGE"] not in ("", "und") else ("script" if r["LANGUAGE_FINAL"] != "und" else "undetermined")
def w(name, rows):
    with (a.out / name).open("w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
w("queries.csv", list(q.values())); w("query_points.csv", links)
from collections import Counter
print(len(q), len(links), Counter(r["LANGUAGE_FINAL"] for r in q.values()).most_common(12))
