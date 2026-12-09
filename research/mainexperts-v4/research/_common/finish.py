"""Собрать XLSX и PDF из результатов deliver.py и упаковать архив доказательств.

Использование: finish.py CODE release output
  release  — каталог сборки assemble.py (data/, screenshots/)
  output   — каталог с mainexperts-<code>-report.md, <code>-print-source.md, workbook-input.json
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("code")
p.add_argument("release", type=Path)
p.add_argument("output", type=Path)
p.add_argument("--method", type=Path, help="каталог с кодом для архива", default=None)
a = p.parse_args()
low = a.code.lower()
HERE = Path(__file__).resolve().parent
tabs = json.loads((a.output / "workbook-input.json").read_text(encoding="utf-8"))

wb = Workbook()
wb.remove(wb.active)
head_fill = PatternFill("solid", fgColor="101010")
for tab in tabs:
    ws = wb.create_sheet(tab["name"][:31])
    ws.append([tab["title"]])
    ws.append([tab["description"]])
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"].font = Font(italic=True, color="666666")
    ws.append([])
    ws.append(tab["headers"])
    for c in ws[4]:
        c.font = Font(bold=True, color="C0A870")
        c.fill = head_fill
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in tab["rows"]:
        ws.append(["" if v is None else v for v in row])
    widths = tab.get("widths") or []
    for i, h in enumerate(tab["headers"], 1):
        w = widths[i - 1] if i <= len(widths) else 160
        ws.column_dimensions[get_column_letter(i)].width = max(8, min(60, w / 7))
    ws.freeze_panes = "A5"
    if tab["rows"]:
        ws.auto_filter.ref = f"A4:{get_column_letter(len(tab['headers']))}{4 + len(tab['rows'])}"
xlsx = a.output / f"mainexperts-{low}-research.xlsx"
wb.save(xlsx)

md = a.output / f"{low}-print-source.md"
html = a.output / f"{low}-print.html"
subprocess.run(["pandoc", str(md), "-f", "gfm", "-t", "html5", "-s", "--metadata", f"title=MainExperts {a.code}",
                "-c", str(HERE / "report-style.css"), "--embed-resources", "-o", str(html), "--resource-path", str(a.release)], check=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    pg = b.new_page()
    pg.goto(html.resolve().as_uri(), wait_until="load", timeout=120000)
    pg.pdf(path=str(a.output / f"mainexperts-{low}-report.pdf"), format="A4", landscape=True, print_background=True,
           margin={"top": "14mm", "bottom": "14mm", "left": "12mm", "right": "12mm"})
    b.close()
html.unlink()

zpath = a.output / f"mainexperts-{low}-evidence.zip"
with ZipFile(zpath, "w", ZIP_DEFLATED, compresslevel=5) as z:
    for f in sorted(a.release.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(a.release))
    z.write(a.output / f"mainexperts-{low}-report.md", f"mainexperts-{low}-report.md")
    if a.method:
        for f in sorted(a.method.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path("method") / f.relative_to(a.method))
with ZipFile(zpath) as z:
    assert z.testzip() is None
    print(zpath, len(z.namelist()), zpath.stat().st_size)
print(xlsx, xlsx.stat().st_size)
