"""Повторный перевод русских фраз с именами и топонимами (заглавные буквы до перевода). Выход: work/tr_fix/fix2_<part>.tsv"""
import sys, glob, re, os, time
sys.path.insert(0, ".")
from protect import prepare
import translate as T
from pathlib import Path
PART = int(os.environ.get("PART", 0)); NPART = int(os.environ.get("NPART", 1))
todo = []
for f in sorted(glob.glob("work/tr/shard_*.tsv")):
    for line in open(f, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3 and p[0] == "ru":
            if re.search("[А-ЯЁ]", prepare("ru", p[1][:200])[0]): todo.append(p[1])
todo = sorted(set(todo))[PART::NPART]
print("affected", len(todo), flush=True)
out = Path("work/tr_fix"); out.mkdir(exist_ok=True); t0 = time.time(); n = 0
with open(out / f"fix2_{PART}.tsv", "w", encoding="utf-8") as w:
    for i in range(0, len(todo), 20000):
        ch = todo[i:i + 20000]
        for t, e in zip(ch, T.run("ru", ch, 1)): w.write(f"ru\t{t}\t{(e or '').replace(chr(9),' ').replace(chr(10),' ')}\tnames\n")
        n += len(ch); print(n, f"{n/(time.time()-t0):.0f}/s", flush=True)
print("DONE")
