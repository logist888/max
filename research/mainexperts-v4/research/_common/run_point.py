"""Полный прогон точки: отбор, адъюдикация, чтение страниц, сборка, отчёт, обозреватель, архив.

    python run_point.py P16 --db mainexperts-v4.duckdb --work /path/work [--from-step N]
Спецификация — research/<CODE>/spec.json. Шаги: 1 study, 2 review, 3 landings, 4 capture,
5 assemble, 6 deliver, 7 interactive, 8 finish.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("code")
p.add_argument("--db", type=Path, required=True)
p.add_argument("--work", type=Path, required=True)
p.add_argument("--from-step", type=int, default=1)
p.add_argument("--to-step", type=int, default=8)
p.add_argument("--concurrency", type=int, default=6)
a = p.parse_args()
code = a.code
low = code.lower()
spec_path = ROOT / code / "spec.json"
spec = json.loads(spec_path.read_text(encoding="utf-8"))
W = a.work / code
D = W / "data"
REL = W / "rel"
OUT = W / "out"
for d in (D, REL, OUT):
    d.mkdir(parents=True, exist_ok=True)
py = sys.executable

def run(*args):
    print("+", *[str(x) for x in args], flush=True)
    subprocess.run([py, *map(str, args)], check=True)

def step(n):
    return a.from_step <= n <= a.to_step

if step(1):
    run(HERE / "study.py", a.db, D, "--spec", spec_path)
if step(2):
    run(HERE / "review.py", D / "queries_pending.csv", W / "review_labels.csv", "--spec", spec_path)
if step(3):
    run(HERE / "landings.py", W)
    run(HERE / "landings.py", W, "--queue", "--per-domain", 3)
if step(4):
    run(HERE / "capture.py", W, "--prefix", code, "--concurrency", a.concurrency)
if step(5):
    shutil.rmtree(REL, ignore_errors=True)
    REL.mkdir()
    run(HERE / "assemble.py", W, REL, "--spec", spec_path)
if step(6):
    cfg = dict(spec)
    cfg["boundaries"] = cfg.get("boundaries") or [[f"{k} · {v[0]}", v[1]] for k, v in spec["families"].items()]
    (W / "point.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    run(HERE / "deliver.py", REL, OUT, "--point", W / "point.json")
if step(7):
    idir = W / "interactive"
    shutil.rmtree(idir, ignore_errors=True)
    shutil.copytree(ROOT / "P15" / "interactive", idir)
    for f in idir.iterdir():
        t = f.read_text(encoding="utf-8").replace("P15", code).replace("29 ноября 2026", spec["date"].replace(" года", ""))
        if f.name == "app.js":
            t = re.sub(r"<h1>Подбор финансирования</h1>", f"<h1>{spec['title']}</h1>", t)
            t = re.sub(r"<p>Поиск грантов и стипендий[^<]*</p>", f"<p>{spec['hero_sub']}</p>", t)
            t = re.sub(r'(<aside class="hero-note"><h2>Что проверить в MainExperts</h2><p>)[^<]*(</p>)', lambda m: m.group(1) + spec["recommendation"] + m.group(2), t)
        f.write_text(t, encoding="utf-8")
    run(idir / "build.py", REL, OUT / f"mainexperts-{low}-interactive.html")
if step(8):
    method = W / "method"
    shutil.rmtree(method, ignore_errors=True)
    method.mkdir()
    for f in list(HERE.glob("*.py")) + [HERE / "report-style.css", spec_path]:
        shutil.copy2(f, method)
    shutil.copytree(W / "interactive", method / "interactive")
    run(HERE / "finish.py", code, REL, OUT, "--method", method)
print("DONE", code)
