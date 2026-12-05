"""Пакеты для непереведённых фраз (второй проход): in_zNNN.tsv рядом с уже переведёнными out_*.tsv."""
import csv, hashlib, sys
from pathlib import Path
csv.field_size_limit(10**9)
U = Path(sys.argv[1]); B = U / "batches"; PFX = sys.argv[2] if len(sys.argv) > 2 else "z"
done = set()
for p in B.glob("out_*.tsv"):
    for line in p.read_text(encoding="utf-8").splitlines():
        x = line.split("\t")
        if len(x) >= 2 and x[1].strip(): done.add(x[0])
need = {}
for r in csv.DictReader((U / "queries.csv").open(encoding="utf-8")):
    t = r["QUERY_NORMALIZED"]; h = hashlib.md5(t.encode()).hexdigest()[:12]
    if r["LANGUAGE_FINAL"] != "en" and h not in done: need.setdefault(h, (r["LANGUAGE_FINAL"], t))
items = list(need.items())
for old in B.glob(f"in_{PFX}*.tsv"): old.unlink()
n = 0
for i in range(0, len(items), 400):
    with (B / f"in_{PFX}{n:03d}.tsv").open("w", encoding="utf-8") as f:
        for h, (l, t) in items[i:i + 400]: f.write(f"{h}\t{l}\t{t.replace(chr(9),' ').replace(chr(10),' ')}\n")
    n += 1
print(len(items), "phrases", n, "batches")
