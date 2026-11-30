"""Восстановить корпус v4 из публичных папок Drive без OAuth-токена и собрать DuckDB.

Папки должны быть доступны по ссылке. Скрипт перечисляет файлы через embeddedfolderview,
скачивает их напрямую (Google Sheets — экспортом в XLSX), формирует inventory.json,
затем запускает ingest.py и warehouse.py stage. Разметка v4 (query_labels) не воспроизводится:
закрытые правила классификатора недоступны, создаётся пустая таблица с теми же колонками.

    python pipeline/rebuild_corpus.py --work /path/to/work --db /path/to/mainexperts-v4.duckdb
Ожидаемый контроль: 245 файлов, 6 803 164 строки, 3 213 902 ключа, 2 618 927 уникальных текстов.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDERS = {"RU": "1KqsgwvcNinE5noWUU1cPhmnqOGaA3sGA", "UK": "15puyG0vq7iZQ1KARYEMudPDNSTCKxfht",
           "US": "1WaAUuoOuYJbt_V5Ix5lIFwMBLZZ_0tf-", "CA": "1egDtQYuc1Pu-gPHqYovpy0hV_VCQi1Lg",
           "CH": "1HlDJFdrGlDHgMBrb4JjA7fSUOn3G0TQw", "FR": "1e4yQtpDTapfilXPrnWhGcMsRIkJnoSQ4",
           "IT": "1uAdO-KdI68oHS64OHs_vbh2K9z5O23M1", "ES": "1rUXnBJaQREd0G84fmLaeNXHGGllWWH-N",
           "AE": "1y_o2o9IUyvdx_-KyXGlxmY1zGoGhr9qO", "SG": "1cjL2yyjwUhySBPC-5NrSP0Pssx_V-6BK",
           "HK": "1JZqohCH7HqAp_LaKAb0lNZarSFNH7JUr", "CN": "1e7DeIZQkrog5NtC1vGb6vCNlyZFfVSAC",
           "DE": "1GRXr6Jsi9HZFxDg6FeW4JzPZGa-QE9Ay", "AU": "1wXK0wZ301XIn7TvN_OcyPrjPrX52Axx-"}
LABEL_FIELDS = ("language intent_id cluster_base_id cluster_id subcluster_id q_id task_id task_hint service_id relevance "
                "confidence secondary_clusters evidence_level learning_level program_type role destination_hint "
                "query_translation limitations action_payee language_source").split()

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--work", type=Path, required=True)
ap.add_argument("--db", type=Path, required=True)
ap.add_argument("--workers", type=int, default=4)
a = ap.parse_args()
raw = a.work / "inputs" / "raw"
raw.mkdir(parents=True, exist_ok=True)
(a.work / "inputs" / "manifests").mkdir(exist_ok=True)

def list_folder(region, folder):
    page = urllib.request.urlopen(f"https://drive.google.com/embeddedfolderview?id={folder}").read().decode()
    return [(region, i, html.unescape(t)) for i, t in re.findall(r'id="entry-([^"]+)".*?flip-entry-title">([^<]+)', page, re.S)]

def fetch(item):
    region, ident, title = item
    tmp = raw / f"{ident}.part"
    subprocess.run(["curl", "-sSL", "-m", "900", "-o", str(tmp), f"https://drive.usercontent.google.com/download?id={ident}&export=download&confirm=t"], check=False)
    head = tmp.read_bytes()[:200].lstrip() if tmp.exists() else b""
    native = head.startswith((b"<!DOCTYPE", b"<html"))
    if native:
        subprocess.run(["curl", "-sSL", "-m", "900", "-o", str(tmp), f"https://docs.google.com/spreadsheets/d/{ident}/export?format=xlsx"], check=False)
        head = tmp.read_bytes()[:4]
    ext = ".xlsx" if head[:4] == b"PK\x03\x04" else ".csv"
    final = raw / f"{ident}{ext}"
    tmp.replace(final)
    mime = ("application/vnd.google-apps.spreadsheet" if native else
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if ext == ".xlsx" else "text/csv")
    return {"id": ident, "region": region, "title": title, "mime_type": mime,
            "size": None if native else str(final.stat().st_size),
            "url": f"https://drive.google.com/file/d/{ident}/view", "modified_time": None}

items = [x for r, f in FOLDERS.items() for x in list_folder(r, f)]
print("files listed:", len(items), flush=True)
with ThreadPoolExecutor(a.workers) as ex:
    inventory = list(ex.map(fetch, items))
(a.work / "inputs" / "inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=1))
stage = a.work / "stage"
run = a.work / "run"
py = sys.executable
subprocess.run([py, str(HERE / "ingest.py"), "--input", str(a.work / "inputs"), "--stage", str(stage), "--workers", str(a.workers)], check=True)
sources = stage / "sources.json"
records = json.loads(sources.read_text())
for r in records:
    r.setdefault("modified_time", None)
sources.write_text(json.dumps(records, ensure_ascii=False))
subprocess.run([py, str(HERE / "warehouse.py"), "stage", "--stage", str(stage), "--work", str(run), "--db", str(a.db), "--workers", str(a.workers)], check=True)
import duckdb
c = duckdb.connect(str(a.db))
c.execute("create or replace table query_labels as select query_id, " + ", ".join(f"cast(null as varchar) {x}" for x in LABEL_FIELDS) + " from queries")
c.execute("checkpoint")
print(c.execute("select count(*) from queries").fetchone(), "keys; query_labels stubbed")
