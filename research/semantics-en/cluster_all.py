"""Склейка интентов по смыслу для ВСЕХ точных интентов: HNSW (faiss) по эмбеддингам, k=10, порог THR, защитные признаки;
лидерское закрепление по убыванию объёма (индекс = ранг). Выход: work/cluster_map.parquet (exact_key, group_key)."""
import re, sys, time, numpy as np, pandas as pd, faiss
THR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.92
faiss.omp_set_num_threads(4)
df = pd.read_parquet("work/exact_order.parquet"); n = len(df)
E = np.load("work/emb.npy").astype(np.float32); print("loaded", E.shape, flush=True)
t0 = time.time()
idx = faiss.IndexHNSWFlat(384, 16, faiss.METRIC_INNER_PRODUCT); idx.hnsw.efConstruction = 64
for s in range(0, n, 100000):
    idx.add(E[s:s+100000]); print("added", s+100000, f"{time.time()-t0:.0f}s", flush=True)
idx.hnsw.efSearch = 48
K = 10; D = np.zeros((n, K), np.float32); I = np.zeros((n, K), np.int64)
for s in range(0, n, 50000):
    D[s:s+50000], I[s:s+50000] = idx.search(E[s:s+50000], K); print("searched", s+50000, f"{time.time()-t0:.0f}s", flush=True)
CONTRAST = [{"basic","unified"},{"bachelor","master","phd","mba","doctoral","undergraduate","postgraduate","graduate"},{"online","part","full","distance","evening","correspondence"},
            {"ege","oge"},{"sat","act"},{"ielts","toefl"},{"public","private"},{"high","middle","elementary","primary"}]
STOP = {"the","a","an","of","in","for","to","and","at","on","is","what","how","do","does","with","by","from"}
titles = df.title.tolist()
def toks(s): return {w for w in re.sub(r"[^\w\s']", " ", s.lower()).split() if w not in STOP}
def nums(s): return {w for w in re.sub(r"[^\w\s]", " ", s.lower()).split() if w.isdigit() and not re.fullmatch(r"(?:19|20)\d\d", w)}
def ok(a, b):
    ta, tb = titles[a], titles[b]
    if nums(ta) != nums(tb): return False
    sa, sb = toks(ta), toks(tb)
    for fam in CONTRAST:
        ca, cb = sa & fam, sb & fam
        if ca != cb and (ca or cb): return False
    return True
leader = np.arange(n)
for i in range(n):
    best = -1
    for d, j in zip(D[i], I[i]):
        if j < 0 or j >= i or d < THR: continue
        l = leader[j]
        s = d if l == j else float(E[i] @ E[l])
        if s < THR or not ok(i, l): continue
        best = l; break
    if best >= 0: leader[i] = best
    if i % 500000 == 0: print("assign", i, flush=True)
keys = df.exact_key.values
pd.DataFrame({"exact_key": keys, "group_key": keys[leader]}).to_parquet("work/cluster_map.parquet")
print("done", n, "->", len(set(leader)), f"{time.time()-t0:.0f}s", flush=True)
