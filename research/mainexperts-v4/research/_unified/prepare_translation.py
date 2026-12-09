"""Определить язык латиницей (lingua), собрать уникальные тексты для перевода и разбить на пакеты."""
import argparse, csv, hashlib, json
from pathlib import Path
csv.field_size_limit(10**9)
from lingua import Language as L, LanguageDetectorBuilder
ap = argparse.ArgumentParser()
ap.add_argument("uni", type=Path)
ap.add_argument("--batch", type=int, default=400)
ap.add_argument("--nonzero-only", action="store_true")
ap.add_argument("--no-batches", action="store_true", help="только определить язык, не создавать пакеты")
a = ap.parse_args()
rows = list(csv.DictReader((a.uni / "queries.csv").open(encoding="utf-8")))
det = LanguageDetectorBuilder.from_languages(L.ENGLISH, L.SPANISH, L.FRENCH, L.GERMAN, L.ITALIAN, L.PORTUGUESE, L.DUTCH, L.TURKISH, L.INDONESIAN, L.VIETNAMESE, L.POLISH).build()
for r in rows:
    if r["LANGUAGE_FINAL"] == "und":
        l = det.detect_language_of(r["QUERY_NORMALIZED"])
        if l:
            r["LANGUAGE_FINAL"] = l.iso_code_639_1.name.lower(); r["LANGUAGE_BASIS"] = "lingua"
with (a.uni / "queries.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
texts = {}
for r in rows:
    t = r["QUERY_NORMALIZED"]; v = float(r["VOLUME"] or 0)
    e = texts.setdefault(t, {"lang": r["LANGUAGE_FINAL"], "vol": 0.0})
    e["vol"] = max(e["vol"], v)
if a.no_batches:
    print("language detection done", len(texts)); raise SystemExit
need = [(t, e) for t, e in texts.items() if e["lang"] != "en" and (e["vol"] > 0 or not a.nonzero_only)]
need.sort(key=lambda x: -x[1]["vol"])
bdir = a.uni / "batches"; bdir.mkdir(exist_ok=True)
for old in bdir.glob("in_*.tsv"): old.unlink()
n = 0
for i in range(0, len(need), a.batch):
    with (bdir / f"in_{n:04d}.tsv").open("w", encoding="utf-8") as f:
        for t, e in need[i:i + a.batch]:
            f.write(f"{hashlib.md5(t.encode()).hexdigest()[:12]}\t{e['lang']}\t{t.replace(chr(9), ' ').replace(chr(10), ' ')}\n")
    n += 1
from collections import Counter
print("unique texts", len(texts), "to translate", len(need), "batches", n, Counter(e["lang"] for _, e in need).most_common(8))
