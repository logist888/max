"""Добавка к P01–P14 по новым выгрузкам: приводит результаты study/review к схеме queries.csv и observations.

    python delta_extract.py --delta delta_dir --kits kit_root --spec-root research --out out_dir
Для P02–P14 семейства берутся из assemble.py соответствующей точки, для P01 — из spec.json.
"""
import argparse, csv, json, re
from pathlib import Path
import duckdb
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("--delta", type=Path, required=True)   # delta/P02/{data,review_labels.csv}, delta_pw/P01/...
ap.add_argument("--delta-p01", type=Path, required=True)
ap.add_argument("--kits", type=Path, required=True)    # a3/pNN/method/assemble.py
ap.add_argument("--spec-root", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
FIELDS = ["QUERY_ID","QUERY_RAW","QUERY_NORMALIZED","LANGUAGE","LANGUAGE_SOURCE","SEARCH_MARKET","SEARCH_ENGINE","SOURCE_REGION","DESTINATION","SOURCE_ID","SHEET","ROW_NO","VOLUME","CPC","KD","VOLUME_METRIC","OBSERVED_DATE","CLUSTER_BASE_ID","CLUSTER_ID","TASK_ID","INTENT_ID","EVIDENCE_LEVEL","REASON"]
def families_of(code):
    if code == "P01":
        return {k: v[0] for k, v in json.loads((a.spec_root / "P01/spec.json").read_text(encoding="utf-8"))["families"].items()}
    src = (a.kits / f"p{code[1:]}/method/assemble.py").read_text(encoding="utf-8")
    m = re.search(r"FAMILIES\s*=\s*\{", src)
    i = m.end() - 1; depth = 0
    for j in range(i, len(src)):
        depth += src[j] == "{"; depth -= src[j] == "}"
        if depth == 0: break
    fam = eval(src[i:j + 1])
    return {k: v[0] for k, v in fam.items()}
tot = {}
for code in ["P01"] + [f"P{n:02d}" for n in range(2, 15)]:
    base = (a.delta_p01 / code) if code == "P01" else (a.delta / code)
    labels = {r["query_id"]: r for r in csv.DictReader((base / "review_labels.csv").open(encoding="utf-8")) if r["decision"] == "accept"} if (base / "review_labels.csv").exists() else {}
    if not labels: tot[code] = 0; continue
    fam = families_of(code)
    qrows = {r["query_id"]: r for r in csv.DictReader((base / "data/queries_pending.csv").open(encoding="utf-8-sig"))}
    out = []
    for qid, lab in labels.items():
        q = qrows.get(qid)
        cl = lab.get("cluster") or (q or {}).get("cluster")
        if not q or cl not in fam: continue
        out.append({"QUERY_ID": qid, "QUERY_RAW": q["query_raw"], "QUERY_NORMALIZED": q["query_normalized"], "LANGUAGE": "und", "LANGUAGE_SOURCE": "", "SEARCH_MARKET": q["search_market"],
                    "SEARCH_ENGINE": q["search_engine"], "SOURCE_REGION": "US", "DESTINATION": "", "SOURCE_ID": "", "SHEET": "", "ROW_NO": "", "VOLUME": q["volume"], "CPC": q["cpc"], "KD": q["kd"],
                    "VOLUME_METRIC": q["volume_metric"], "OBSERVED_DATE": "", "CLUSTER_BASE_ID": cl, "CLUSTER_ID": cl + "-" + (lab.get("intent") or "I01"), "TASK_ID": fam[cl], "INTENT_ID": (lab.get("intent") or "I01"),
                    "EVIDENCE_LEVEL": lab["evidence"] or "D1", "REASON": lab.get("note", "")})
    with (a.out / f"{code}_queries.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(out)
    ids = {r["QUERY_ID"] for r in out}
    con = duckdb.connect()
    obs = con.execute(f"select query_id, source_id, sheet, row_no, target_url, nominal_domain from read_parquet('{base / 'data/observations_pending.parquet'}')").fetchall()
    with (a.out / f"{code}_obs.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["query_id", "source_id", "sheet", "row_no", "target_url", "nominal_domain"])
        for r in obs:
            if r[0] in ids: w.writerow(r)
    tot[code] = len(out)
print(tot)
