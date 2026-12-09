"""Повторный перевод фраз, затронутых глоссарием (после смены способа защиты). Выход: work/tr_fix/fix_<part>.tsv"""
import sys, glob, re, os, time
sys.path.insert(0, ".")
from protect import GLOSS
import translate as T
from pathlib import Path
PART = int(os.environ.get("PART", 0)); NPART = int(os.environ.get("NPART", 1))
pat = {l: re.compile(r"(?<![\w])(" + "|".join(re.escape(k) for k in sorted(g, key=len, reverse=True)) + r")(?![\w])") for l, g in GLOSS.items()}
todo = {}
for f in sorted(glob.glob("work/tr/shard_*.tsv")):
    for line in open(f, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 3: continue
        l, t = p[0], p[1]
        if l in pat and pat[l].search(t.lower()): todo.setdefault(l, []).append(t)
print({l: len(v) for l, v in todo.items()}, flush=True)
if os.environ.get("COUNT"): sys.exit()
out = Path("work/tr_fix"); out.mkdir(exist_ok=True)
t0 = time.time(); n = 0
with open(out / f"fix_{PART}.tsv", "w", encoding="utf-8") as w:
    for l, ts in todo.items():
        ts = ts[PART::NPART]
        for i in range(0, len(ts), 20000):
            chunk = ts[i:i + 20000]
            for t, e in zip(chunk, T.run(l, chunk, 1)):
                w.write(f"{l}\t{t}\t{(e or '').replace(chr(9),' ').replace(chr(10),' ')}\tglossary\n")
            n += len(chunk); print(n, f"{n/(time.time()-t0):.0f}/s", flush=True)
print("DONE")
