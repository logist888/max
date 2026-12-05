"""Шаг 4. Обозреватель общей английской семантики (автономный HTML) из out/semantics_en_full.parquet."""
import base64, gzip, json, sys
import duckdb
N_GLOBAL = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
N_PER = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
c = duckdb.connect()
c.execute("create view fl as select * from 'out/semantics_en_full.parquet' where intent_id is not null")
c.execute("""create table iv as select intent_id, source_region r,
  case when volume_metric='ahrefs_volume' then 'A' when volume_metric='keys_exact' and engine='Google' then 'G' when volume_metric='keys_exact' and engine='Yandex' then 'Y' else 'U' end m,
  sum(volume) v, count(*) n from fl group by 1,2,3""")
c.execute("create table top1 as select intent_id from (select intent_id, sum(v) s from iv group by 1 order by s desc limit %d)" % N_GLOBAL)
c.execute("""create table top2 as select intent_id from (select intent_id, r, m, v, row_number() over (partition by r,m order by v desc) rk from iv) where rk<=%d""" % N_PER)
c.execute("create table sel as select distinct intent_id from (select * from top1 union all select * from top2)")
rows = c.execute("""select i.intent_id, i.title, i.topic, i.phrases, i.languages, i.regions from 'out/intents.parquet' i join sel using(intent_id)""").fetchall()
topics = sorted({r[2] for r in rows}); tix = {t: i for i, t in enumerate(topics)}
regions = [x[0] for x in c.execute("select distinct r from iv order by 1").fetchall()]; rix = {r: i for i, r in enumerate(regions)}
metrics = ["A", "G", "Y", "U"]; mix = {m: i for i, m in enumerate(metrics)}
langs = sorted({l for r in rows for l in r[4]}); lix = {l: i for i, l in enumerate(langs)}
vols = {}
for iid, r, m, v, n in c.execute("select iv.intent_id, r, m, v, n from iv join sel using(intent_id)").fetchall():
    vols.setdefault(iid, []).append([rix[r], mix[m], int(v or 0)])
ex = {}
for iid, o, l, r, v, m in c.execute("""select intent_id, phrase_original, lang, source_region, volume, volume_metric from
  (select fl.*, row_number() over (partition by intent_id order by volume desc nulls last) rk from fl join sel using(intent_id)) where rk<=4""").fetchall():
    ex.setdefault(iid, []).append([o[:90], lix.get(l, -1), rix[r], int(v or 0)])
data = {"regions": regions, "metrics": metrics, "topics": topics, "langs": langs,
        "rows": [[r[0], r[1], tix[r[2]], r[3], [lix[l] for l in r[4]], vols.get(r[0], []), ex.get(r[0], [])] for r in rows]}
blob = base64.b64encode(gzip.compress(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(), 9)).decode()
stats = c.execute("""select count(*), count(distinct intent_id), count(distinct phrase_original), sum((translation_status='pending')::int),
  sum((translation_status='machine')::int), sum((translation_status='manual')::int) from fl""").fetchone()
meta = {"rows_total": stats[0], "intents_total": stats[1], "phrases_total": stats[2], "pending": stats[3], "machine": stats[4], "manual": stats[5], "shown": len(rows)}
tpl = open("explorer_template.html", encoding="utf-8").read()
html = tpl.replace("__DATA__", blob).replace("__META__", json.dumps(meta))
open("out/semantics-explorer.html", "w", encoding="utf-8").write(html)
print(meta, len(html) / 1e6, "MB")
