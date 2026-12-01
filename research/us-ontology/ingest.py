"""Приём выгрузок Semrush (Organic keywords) в единый корпус наблюдений США.

Правила (преемственны с v1.1):
- единица учёта: строка выгрузки; ID наблюдения = S<код источника>/<номер строки в исходной таблице с учётом заголовка>;
- 22-столбцовые выгрузки: допускаются строки с Country = US;
- 11-столбцовые агрегированные выгрузки: допускаются строки с Top location code = US,
  объём берётся из «Top location's volume»;
- коды S01–S20 сохранены из v1.1, новые источники получают S21+ по времени выгрузки;
- сырой текст сохраняется, нормализация (NFKC, регистр, пробелы) записывается отдельным полем.
"""
import csv, glob, io, os, re, sys, unicodedata
import pandas as pd

csv.field_size_limit(10**9)
RAW = sys.argv[1]
OUT = sys.argv[2]

# источники v1.1: (подстрока имени файла, время в имени) -> код
V1 = {
    "distancelearningportal.com": {"13-22-40": 1},
    "shortcoursesportal.com": {"13-21-56": 2},
    "phdportal.com": {"13-21-10": 3},
    "mastersportal.com": {"13-19-56": 4},
    "bachelorsportal.com": {"13-19-29": 5},
    "tomorrow.university": {"13-17-35": 6},
    "studyusa.com": {"13-14-57": 7},
    "petersons.com": {"12-52-01": 8, "12-51-45": 9},
    "bigfuture.collegeboard.org": {"12-37-11": 10, "12-36-30": 11, "12-35-47": 12, "12-35-28": 13},
    "www.princetonreview.com": {"12-29-04": 14, "12-28-39": 15, "12-28-00": 16, "12-27-31": 17, "12-27-19": 18},
    "sheet_S19": {"": 19},
    "sheet_S20": {"": 20},
}

def v1_code(fn):
    for dom, d in V1.items():
        if fn.startswith(dom) or fn == dom + ".csv":
            for t, c in d.items():
                if t and t in fn:
                    return c
                if not t:
                    return c
    return None

def read_table(path):
    b = open(path, "rb").read()
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        t, d = b.decode("utf-16"), "\t"
    else:
        t, d = b.decode("utf-8-sig"), ","
    return list(csv.reader(io.StringIO(t), delimiter=d))

def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"\s+", " ", s).strip()

files = sorted(glob.glob(os.path.join(RAW, "*.csv")))
meta, new = [], []
for f in files:
    fn = os.path.basename(f)
    c = v1_code(fn)
    stamp = re.search(r"_(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})", fn)
    (meta if c else new).append((c, fn, stamp.group(1) if stamp else "~"))
new.sort(key=lambda x: x[2])
nxt = 21
for i, (c, fn, st) in enumerate(new):
    meta.append((nxt, fn, st)); nxt += 1
meta.sort(key=lambda x: x[0])

rows, passport = [], []
for code, fn, st in meta:
    t = read_table(os.path.join(RAW, fn))
    h = t[0]
    idx = {k: i for i, k in enumerate(h)}
    agg = "Top location code" in idx
    total = len(t) - 1
    kept = 0
    for n, r in enumerate(t[1:], start=2):  # 2 = первая строка данных, строка 1 — заголовок
        if agg:
            ok = r[idx["Top location code"]] == "US"
            vol = r[idx["Top location's volume"]]
            url, upd, geo = "", "", "Top location"
        else:
            ok = r[idx["Country"]] == "US"
            vol = r[idx["Volume"]]
            url, upd, geo = r[idx["Current URL"]], r[idx["Updated"]], "Country"
        if ok:
            kept += 1
            rows.append((f"S{code:02d}/{n}", f"S{code:02d}", n, r[idx["Keyword"]], vol, url, upd))
    domain = fn.split("-organic")[0].split("_2026")[0]
    passport.append((f"S{code:02d}", fn, geo if total else "", total, kept, total - kept))

df = pd.DataFrame(rows, columns=["obs_id", "src", "row", "keyword_raw", "volume", "url", "updated"])
df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
df["kw"] = df["keyword_raw"].map(norm)
df.to_pickle(os.path.join(OUT, "corpus.pkl"))
pd.DataFrame(passport, columns=["src", "file", "geo", "total", "us", "excluded"]).to_csv(
    os.path.join(OUT, "passport.csv"), index=False)
print("files", len(meta), "obs", len(df), "unique", df["kw"].nunique(),
      "total_rows", sum(p[3] for p in passport))
