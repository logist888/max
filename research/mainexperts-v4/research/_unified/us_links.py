"""Связи «запрос США × точка P» по онтологии США v2.0 и сопоставлению листьев с P.

    python us_links.py --db corpus.duckdb --markup markup_phrases.csv.gz --mapping leaf_to_p.json --out outdir
Запросы берутся из корпуса (рынок US), лист — из разметки онтологии по точному совпадению нормализованной фразы.
Выход: <P>_queries.csv в схеме queries.csv с дополнительными колонками LINK_SRC, ROLE, CONF, LEAF_RULE.
"""
import argparse, csv, gzip, json
from collections import defaultdict
from pathlib import Path
import duckdb
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("--db", type=Path, required=True)
ap.add_argument("--markup", type=Path, required=True)
ap.add_argument("--mapping", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
mp = json.loads(a.mapping.read_text(encoding="utf-8"))   # {leaf: [{"p":"P01","role":"main"}, ...]}
ph = {}
for r in csv.DictReader(gzip.open(a.markup, "rt", encoding="utf-8")): ph[r["kw"]] = r
con = duckdb.connect(str(a.db), read_only=True)
FIELDS = ["QUERY_ID","QUERY_RAW","QUERY_NORMALIZED","LANGUAGE","LANGUAGE_SOURCE","SEARCH_MARKET","SEARCH_ENGINE","SOURCE_REGION","DESTINATION","SOURCE_ID","SHEET","ROW_NO","VOLUME","CPC","KD","VOLUME_METRIC","OBSERVED_DATE","CLUSTER_BASE_ID","CLUSTER_ID","TASK_ID","INTENT_ID","EVIDENCE_LEVEL","REASON","LINK_SRC","ROLE","CONF","LEAF_RULE"]
per = defaultdict(list)
cur = con.execute("select query_id,query_raw,query_normalized,search_engine,volume,cpc,kd,volume_metric from queries where search_market='US'")
n = 0
for qid, raw, norm, eng, vol, cpc, kd, met in cur.fetchall():
    m = ph.get(norm)
    if not m: continue
    for link in mp.get(m["leaf"], []):
        per[link["p"]].append({"QUERY_ID": qid, "QUERY_RAW": raw, "QUERY_NORMALIZED": norm, "LANGUAGE": "und", "LANGUAGE_SOURCE": "", "SEARCH_MARKET": "US", "SEARCH_ENGINE": eng or "",
            "SOURCE_REGION": "US", "DESTINATION": "", "SOURCE_ID": "", "SHEET": "", "ROW_NO": "", "VOLUME": "" if vol is None else vol, "CPC": "" if cpc is None else cpc, "KD": "" if kd is None else kd,
            "VOLUME_METRIC": met or "", "OBSERVED_DATE": "", "CLUSTER_BASE_ID": m["leaf"], "CLUSTER_ID": m["leaf"], "TASK_ID": m["leaf"], "INTENT_ID": "", "EVIDENCE_LEVEL": "",
            "REASON": "Онтология США v2.0: лист " + m["leaf"], "LINK_SRC": "us_ontology", "ROLE": link["role"], "CONF": m["conf"], "LEAF_RULE": m["rule"]})
        n += 1
for p, rows in per.items():
    with (a.out / f"US_{p}_queries.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
print(n, {p: len(v) for p, v in sorted(per.items())})
