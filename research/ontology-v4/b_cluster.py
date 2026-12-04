import numpy as np, pandas as pd, faiss, time
t = pd.read_parquet("o3/exact_region.parquet"); E = np.load("work/emb.npy", mmap_mode="r")
R = [c[2:] for c in t.columns if c.startswith("o_")]
rng = np.random.default_rng(7); idx = []
for r in R:
    s = t[t["o_" + r] > 0]; p = (s["o_" + r] ** 0.5).values; p = p / p.sum()
    n = min(len(s), 28000); idx += list(rng.choice(s.index.values, n, replace=False, p=p))
idx = np.unique(idx); print("train", len(idx), flush=True)
X = np.asarray(E[t.ei.values[idx]], dtype=np.float32); faiss.normalize_L2(X)
K = 1500; km = faiss.Kmeans(384, K, niter=15, seed=1, verbose=False, max_points_per_centroid=400); t0 = time.time(); km.train(X); print("train s", time.time() - t0, flush=True)
C = km.centroids; ix = faiss.IndexFlatIP(384); ix.add(C)
lab = np.empty(len(t), np.int32); sim = np.empty(len(t), np.float32)
for b in range(0, len(t), 100000):
    Xb = np.asarray(E[t.ei.values[b:b + 100000]], dtype=np.float32); faiss.normalize_L2(Xb)
    s, i = ix.search(Xb, 1); lab[b:b + 100000] = i[:, 0]; sim[b:b + 100000] = s[:, 0]
t["cl"] = lab; t["sim"] = sim; t[["ei", "cl", "sim"]].to_parquet("o3/cluster_assign.parquet"); np.save("o3/centroids.npy", C); print("done")
