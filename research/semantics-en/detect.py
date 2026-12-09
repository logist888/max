"""Шаг 1. Сводка по (регион, фраза): объёмы, метрики, определение языка. Выход: work/phrases.parquet."""
import json, re, sys
from multiprocessing import Pool
import duckdb
W = "work"
src = {x["id"]: x for x in json.load(open(f"{W}/stage/sources.json"))}
c = duckdb.connect()
c.execute("create table s(source_id varchar, region varchar, title varchar)")
c.executemany("insert into s values (?,?,?)", [(k, v["region"], v["title"]) for k, v in src.items()])
c.execute(f"""create table u as
 select s.region, q.query_normalized t,
   coalesce(q.search_engine,'unspecified') engine, q.volume_metric metric,
   max(q.volume) vol, count(*) obs, count(distinct q.source_id) files,
   max(q.search_market) market, max(q.language_raw) lang_raw, max(q.kd) kd, max(q.cpc) cpc
 from read_parquet('{W}/stage/*.parquet') q join s using(source_id)
 where q.query_normalized is not null and q.query_normalized<>''
 group by 1,2,3,4""")
n = c.execute("select count(*), count(distinct t) from u").fetchone(); print("groups", n, flush=True)

CYR = re.compile(r"[Ѐ-ӿ]"); HAN = re.compile(r"[㐀-鿿豈-﫿]"); KANA = re.compile(r"[぀-ヿ]")
HANG = re.compile(r"[가-힯]"); ARAB = re.compile(r"[؀-ۿ]"); DEVA = re.compile(r"[ऀ-ॿ]")
THAI = re.compile(r"[฀-๿]"); LAT = re.compile(r"[A-Za-zÀ-ÿĀ-ſ]")
PRIOR = {"RU": "ru", "FR": "fr", "IT": "it", "DE": "de", "ES": "es"}
det = None
def init():
    global det
    from lingua import Language as L, LanguageDetectorBuilder
    langs = [L.ENGLISH, L.FRENCH, L.GERMAN, L.ITALIAN, L.SPANISH, L.PORTUGUESE, L.DUTCH, L.TURKISH, L.INDONESIAN, L.VIETNAMESE, L.POLISH, L.TAGALOG, L.MALAY, L.SWAHILI]
    det = LanguageDetectorBuilder.from_languages(*langs).build()
def one(a):
    region, t = a
    if CYR.search(t): return "ru", "script"
    if KANA.search(t): return "ja", "script"
    if HANG.search(t): return "ko", "script"
    if HAN.search(t): return "zh", "script"
    if ARAB.search(t): return "ar", "script"
    if DEVA.search(t): return "hi", "script"
    if THAI.search(t): return "th", "script"
    if not LAT.search(t): return "und", "none"
    res = det.compute_language_confidence_values(t)
    top = res[0]; l = top.language.iso_code_639_1.name.lower()
    if top.value >= 0.80: return l, "lingua"
    return PRIOR.get(region, "en"), "region_prior"

if __name__ == "__main__":
    rows = c.execute("select distinct region, t from u").fetchall()
    print("distinct", len(rows), flush=True)
    with Pool(4, initializer=init) as p:
        out = p.map(one, rows, chunksize=5000)
    c.execute("create table lg(region varchar, t varchar, lang varchar, lang_basis varchar)")
    c.executemany("insert into lg values (?,?,?,?)", [(r, t, l, b) for (r, t), (l, b) in zip(rows, out)])
    c.execute("copy (select u.*, lg.lang, lg.lang_basis from u join lg using(region,t)) to 'work/phrases.parquet' (format parquet, compression zstd)")
    print(c.execute("select region, lang, count(*), round(sum(vol)) from read_parquet('work/phrases.parquet') group by 1,2 order by 3 desc limit 60").fetchall())
