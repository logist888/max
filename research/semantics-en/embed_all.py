"""Эмбеддинги английских заголовков всех интентов -> work/emb.npy (float16), порядок = work/exact_order.parquet"""
import numpy as np, duckdb, time
from fastembed import TextEmbedding
c = duckdb.connect()
rows = c.execute("select exact_key,title,topic from read_parquet('work/exact_intents.parquet') order by score desc").fetchall()
import pandas as pd
pd.DataFrame(rows, columns=["exact_key","title","topic"]).to_parquet("work/exact_order.parquet")
titles=[r[1] for r in rows]; n=len(titles); print("n",n,flush=True)
m=TextEmbedding("sentence-transformers/all-MiniLM-L6-v2", threads=4)
out=np.lib.format.open_memmap("work/emb.npy",mode="w+",dtype=np.float16,shape=(n,384))
t0=time.time(); CH=20000
for s in range(0,n,CH):
    e=np.array(list(m.embed(titles[s:s+CH],batch_size=256)),dtype=np.float32)
    e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-9
    out[s:s+CH]=e.astype(np.float16)
    print(s+CH, f"{(s+CH)/(time.time()-t0):.0f}/s",flush=True)
out.flush(); print("DONE",flush=True)
