import sys, os, json, time
sys.path.insert(0, "/home/user/max/research/us-ontology")
import duckdb, pandas as pd
from multiprocessing import Pool
import classify as C
c = duckdb.connect()
u = c.execute("""select phrase_en kw, max(volume) vol, count(*) nobs, count(distinct source_region) nreg, count(distinct lang) nlang
  from read_parquet('out/semantics_en_full.parquet') where phrase_en is not null and phrase_en<>'' group by 1""").df()
print("unique", len(u), flush=True)
t=time.time()
with Pool(4) as p: res = p.map(C.classify, [(k, "", "") for k in u.kw], chunksize=5000)
u["us_leaf"], u["rule"], u["conf"] = zip(*res)
u.to_parquet("onto/step1.parquet"); print("done", time.time()-t)
print(u.us_leaf.str.slice(0,4).value_counts().head(15)); print("UNK", (u.us_leaf=="UNK").mean())
