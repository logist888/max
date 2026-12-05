"""Скачать все выгрузки из рыночных папок Drive (публичные по ссылке). Результат: raw/<region>/<id>.csv|xlsx и manifest.json."""
import html, json, re, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FOLDERS = {"RU": "1KqsgwvcNinE5noWUU1cPhmnqOGaA3sGA", "UK": "15puyG0vq7iZQ1KARYEMudPDNSTCKxfht",
           "US": "1WaAUuoOuYJbt_V5Ix5lIFwMBLZZ_0tf-", "CA": "1egDtQYuc1Pu-gPHqYovpy0hV_VCQi1Lg",
           "CH": "1HlDJFdrGlDHgMBrb4JjA7fSUOn3G0TQw", "FR": "1e4yQtpDTapfilXPrnWhGcMsRIkJnoSQ4",
           "IT": "1uAdO-KdI68oHS64OHs_vbh2K9z5O23M1", "ES": "1rUXnBJaQREd0G84fmLaeNXHGGllWWH-N",
           "AE": "1y_o2o9IUyvdx_-KyXGlxmY1zGoGhr9qO", "SG": "1cjL2yyjwUhySBPC-5NrSP0Pssx_V-6BK",
           "HK": "1JZqohCH7HqAp_LaKAb0lNZarSFNH7JUr", "CN": "1e7DeIZQkrog5NtC1vGb6vCNlyZFfVSAC",
           "DE": "1GRXr6Jsi9HZFxDg6FeW4JzPZGa-QE9Ay", "AU": "1wXK0wZ301XIn7TvN_OcyPrjPrX52Axx-"}

def list_folder(region, folder, depth=0):
    page = urllib.request.urlopen(f"https://drive.google.com/embeddedfolderview?id={folder}", timeout=60).read().decode()
    out = []
    for m in re.finditer(r'<div class="flip-entry" id="entry-([^"]+)".*?flip-entry-title">([^<]+)', page, re.S):
        ident, title = m.group(1), html.unescape(m.group(2))
        seg = page[m.start():m.start() + 600]
        if "folder" in seg.lower() and "/folders/" in seg:
            out += list_folder(region, ident, depth + 1)
        else:
            out.append((region, ident, title))
    return out

def fetch(item):
    region, ident, title = item
    d = OUT / region; d.mkdir(exist_ok=True)
    for ext in (".csv", ".xlsx"):
        if (d / f"{ident}{ext}").exists() and (d / f"{ident}{ext}").stat().st_size > 0:
            return dict(id=ident, region=region, title=title, file=f"{region}/{ident}{ext}", ok=True)
    tmp = d / f"{ident}.part"
    for attempt in range(3):
        subprocess.run(["curl", "-sSL", "-m", "900", "-o", str(tmp), f"https://drive.usercontent.google.com/download?id={ident}&export=download&confirm=t"])
        head = tmp.read_bytes()[:300].lstrip() if tmp.exists() else b""
        if head.startswith((b"<!DOCTYPE", b"<html", b"<HTML")):
            subprocess.run(["curl", "-sSL", "-m", "900", "-o", str(tmp), f"https://docs.google.com/spreadsheets/d/{ident}/export?format=xlsx"])
            head = tmp.read_bytes()[:300].lstrip() if tmp.exists() else b""
        if head and not head.startswith((b"<!DOCTYPE", b"<html", b"<HTML")):
            break
    else:
        return dict(id=ident, region=region, title=title, file=None, ok=False)
    ext = ".xlsx" if head[:4] == b"PK\x03\x04" else ".csv"
    tmp.replace(d / f"{ident}{ext}")
    return dict(id=ident, region=region, title=title, file=f"{region}/{ident}{ext}", ok=True)

items = []
for r, f in FOLDERS.items():
    got = list_folder(r, f)
    print(r, len(got), flush=True); items += got
(OUT / "listing.json").write_text(json.dumps(items, ensure_ascii=False))
print("listed", len(items), flush=True)
with ThreadPoolExecutor(6) as ex:
    res = []
    for i, x in enumerate(ex.map(fetch, items)):
        res.append(x)
        if i % 10 == 0: print("done", i, flush=True)
(OUT / "manifest.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("ok", sum(x["ok"] for x in res), "fail", sum(not x["ok"] for x in res))
