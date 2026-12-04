"""Данные вкладок «Обзор, Проекты, Маршруты, Скриншоты, Источники» и наблюдения для единого обозревателя.

Вход: JSON {код: каталог выпуска точки (с data/ и screenshots/)}. Выход: extras.json и thumbs.json.
Миниатюры скриншотов пересжимаются (ширина до 640 px, JPEG q58), оригиналы остаются в архивах точек.
"""
import argparse, base64, csv, io, json
from pathlib import Path
from PIL import Image, ImageStat
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser()
ap.add_argument("dirs", type=Path)
ap.add_argument("--uni", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--thumb", type=int, default=640)
ap.add_argument("--delta-out", type=Path, default=None)
ap.add_argument("--inventory", type=Path, default=None)
ap.add_argument("--us-obs", type=Path, default=None)
a = ap.parse_args()
dirs = {k: Path(v) for k, v in json.loads(a.dirs.read_text()).items()}
points = sorted(dirs)
qid = {}
for i, r in enumerate(csv.DictReader((a.uni / "queries.csv").open(encoding="utf-8"))): qid[r["QUERY_ID"]] = i
def rows(d, name):
    f = d / "data" / f"{name}.csv"
    if not f.exists(): return []
    return list(csv.DictReader(f.open(encoding="utf-8-sig", newline="")))
def i0(x):
    try: return int(float(x))
    except (TypeError, ValueError): return 0
X = {"points": points, "stats": {}, "projects": [], "routes": [], "steps": [], "shots": [], "sources": [], "obs": [], "srcs": [], "urls": []}
src_idx, url_idx = {}, {}
def sidx(r):
    k = r.get("source_id")
    if k not in src_idx:
        src_idx[k] = len(X["srcs"]); X["srcs"].append([k, r.get("title") or r.get("source_title", ""), r.get("region") or r.get("source_region", ""), r.get("nominal_domain", ""), r.get("source_url", "")])
    return src_idx[k]
thumbs = []
for pi, p in enumerate(points):
    d = dirs[p]
    cov = json.loads((d / "data" / "coverage.json").read_text(encoding="utf-8"))
    X["stats"][p] = {k: cov.get(k) for k in ("scanned_files", "candidates", "included_observations", "raw_unique", "project_rows_total", "project_rows_included", "project_rows_with_evidence", "paths", "steps", "screenshots", "accepted_landings", "reader_attempts", "reader_readable", "trial_date", "by_d", "route_scopes")}
    X["stats"][p]["cluster_names"] = cov.get("cluster_names", {})
    for r in rows(d, "projects"):
        X["projects"].append([pi, r["PROJECT_ID"], r["NAME"], r["DOMAIN"], r["STATUS"], i0(r["SOURCE_FILES"]), r.get("SOURCE_FOLDERS", ""), i0(r["OBSERVATIONS"]), i0(r["QUERY_KEYS"]), i0(r["ROUTES"]), i0(r["SCREENSHOTS"])])
    for r in rows(d, "pathways"):
        X["routes"].append([pi, r["PATH_ID"], r["PROJECT_NAME"], r["DOMAIN"], r["REGION"], r["SCOPE"], r["ENTRY_URL"], r["FINAL_URL"], r["CTA_NATIVE"], r["CTA_RU"], r["FREE_OUTCOME"], r["PAID_PRODUCT"], r["PRICE"], r["MONETIZATION"], r["VERIFICATION"], r["LIMITS"], r["EVIDENCE_URLS"], i0(r.get("EXACT_LINKED_KEYS", 0)), r["SCREENSHOT_IDS"], r.get("CLUSTERS_HINT", "")])
    for r in rows(d, "steps"):
        X["steps"].append([pi, r["PATH_ID"], i0(r["STEP_NO"]), r["URL"], r["ELEMENT"], r["CTA_NATIVE"], r["NEXT_ACTION"], r["OUTCOME"], r["PRICE"], r["VERIFICATION"]])
    for r in rows(d, "screenshots"):
        rel = r.get("HTML_JPEG") or r.get("FILE") or r.get("ORIGINAL")
        f = d / rel
        t = -1; blank = 0
        if f.is_file():
            with Image.open(f) as im:
                im = im.convert("RGB")
                blank = 1 if max(ImageStat.Stat(im.resize((64, 64))).stddev) < 3 else 0
                if im.width > a.thumb: im = im.resize((a.thumb, round(im.height * a.thumb / im.width)))
                b = io.BytesIO(); im.save(b, "JPEG", quality=58, optimize=True)
            thumbs.append(base64.b64encode(b.getvalue()).decode()); t = len(thumbs) - 1
        X["shots"].append([pi, r["SCREENSHOT_ID"], r["PATH_ID"], r["STEP_ID"], r["URL"], r["CAPTURED_AT"], r.get("DEVICE", ""), r.get("PIXELS", ""), r["PROVES"], t, blank])
    for r in rows(d, "source_coverage"):
        si = sidx(r)
        X["sources"].append([pi, si, i0(r["query_rows"]), r["status"], i0(r.get("included_keys", 0)), i0(r.get("included_observations", 0))])
    land = {}
    for r in rows(d, "landings"):
        land[(r.get("nominal_domain"), r.get("landing_host"), r.get("target_url"))] = r["PROJECT_ID"]
    pid = {}
    for o in rows(d, "observations"):
        q = qid.get(o.get("query_id"))
        if q is None: continue
        u = o.get("target_url") or ""
        if u not in url_idx: url_idx[u] = len(X["urls"]); X["urls"].append(u)
        proj = o.get("PROJECT_ID") or land.get((o.get("nominal_domain"), o.get("landing_host"), o.get("target_url")), "")
        if proj not in pid: pid[proj] = len(pid)
        X["obs"].append([q, pi, src_idx.get(o.get("source_id"), -1), o.get("sheet", ""), i0(o.get("row_no")), url_idx[u], proj])
    print(p, len(X["projects"]), len(X["routes"]), len(X["shots"]), len(X["obs"]), flush=True)
if a.delta_out and a.inventory:
    inv = {r["id"]: r for r in json.loads(a.inventory.read_text(encoding="utf-8"))}
    for pi, p in enumerate(points):
        f = a.delta_out / f"{p}_obs.csv"
        if not f.exists(): continue
        per_src = {}
        for o in csv.DictReader(f.open(encoding="utf-8", newline="")):
            q = qid.get(o["query_id"])
            if q is None: continue
            sid = o["source_id"]
            if sid not in src_idx:
                v = inv.get(sid, {}); src_idx[sid] = len(X["srcs"]); X["srcs"].append([sid, v.get("title", ""), v.get("region", "US"), o.get("nominal_domain", ""), v.get("url", "")])
            u = o["target_url"] or ""
            if u not in url_idx: url_idx[u] = len(X["urls"]); X["urls"].append(u)
            X["obs"].append([q, pi, src_idx[sid], o["sheet"], i0(o["row_no"]), url_idx[u], ""])
            e = per_src.setdefault(sid, [set(), 0]); e[0].add(o["query_id"]); e[1] += 1
        for sid, (ks, n) in per_src.items():
            X["sources"].append([pi, src_idx[sid], 0, "processed (новая выгрузка США)", len(ks), n])
        print("delta obs", p, len(per_src), "files", flush=True)
if a.us_obs and a.inventory:
    inv = {r["id"]: r for r in json.loads(a.inventory.read_text(encoding="utf-8"))}
    n = 0
    for o in csv.DictReader(a.us_obs.open(encoding="utf-8", newline="")):
        q = qid.get(o["query_id"])
        if q is None: continue
        sid = o["source_id"]
        if sid not in src_idx:
            v = inv.get(sid, {}); src_idx[sid] = len(X["srcs"]); X["srcs"].append([sid, v.get("title", ""), v.get("region", "US"), o.get("nominal_domain", ""), v.get("url", "")])
        u = o["target_url"] or ""
        if u not in url_idx: url_idx[u] = len(X["urls"]); X["urls"].append(u)
        X["obs"].append([q, -1, src_idx[sid], o["sheet"], i0(o["row_no"]), url_idx[u], ""]); n += 1
    print("US ontology obs", n, flush=True)
a.out.mkdir(parents=True, exist_ok=True)
(a.out / "extras.json").write_text(json.dumps(X, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(a.out / "thumbs.json").write_text(json.dumps(thumbs), encoding="utf-8")
print("thumbs", len(thumbs), round(sum(map(len, thumbs)) / 1e6, 1), "MB base64")
