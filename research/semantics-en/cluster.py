"""Шаг 3б. Склейка интентов по смыслу: лидерская кластеризация эмбеддингов английских заголовков (all-MiniLM-L6-v2, fastembed)
внутри тематики, порог 0,92 + защитные признаки (числа, противопоставления бакалавр/магистр и т. п.). Выход: work/cluster_map.parquet."""
import re, sys
import numpy as np, duckdb
from fastembed import TextEmbedding
TOPN = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
THR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.92
c = duckdb.connect()
rows = c.execute(f"select exact_key, title, topic from read_parquet('work/exact_intents.parquet') order by score desc limit {TOPN}").fetchall()
print("intents to cluster", len(rows), flush=True)
model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
CONTRAST = [{"basic", "unified"}, {"bachelor", "master", "phd", "mba", "doctoral", "undergraduate", "postgraduate", "graduate"}, {"online", "part", "full", "distance", "evening", "correspondence"},
            {"ege", "oge"}, {"sat", "act"}, {"ielts", "toefl"}, {"public", "private"}, {"high", "middle", "elementary", "primary"}]
STOP = {"the", "a", "an", "of", "in", "for", "to", "and", "at", "on", "is", "what", "how", "do", "does", "with", "by", "from"}
def toks(s): return {w for w in re.sub(r"[^\w\s']", " ", s.lower()).split() if w not in STOP}
def nums(s): return {w for w in re.sub(r"[^\w\s]", " ", s.lower()).split() if w.isdigit() and not re.fullmatch(r"(?:19|20)\d\d", w)}
def ok(sa, ta, sb, tb):
    if nums(sa) != nums(sb): return False
    for fam in CONTRAST:
        ca, cb = ta & fam, tb & fam
        if ca != cb and (ca or cb): return False
    return True
mapping = []
by = {}
for k, t, tp in rows: by.setdefault(tp, []).append((k, t))
for tp, items in by.items():
    keys = [k for k, _ in items]; titles = [t for _, t in items]
    emb = np.array(list(model.embed(titles, batch_size=256)), dtype=np.float32)
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9
    H = np.zeros_like(emb); nh = 0; hk = []; ht = []; htok = []
    BATCH = 512
    for b in range(0, len(items), BATCH):
        Eb = emb[b:b + BATCH]
        S = Eb @ H[:nh].T if nh else np.zeros((len(Eb), 0), np.float32)
        nh0 = nh
        for r in range(len(Eb)):
            i = b + r; ti = toks(titles[i]); placed = None
            sims = S[r]
            if nh0:
                cand = np.argpartition(-sims, min(5, nh0 - 1))[:6]
                for j in cand[np.argsort(-sims[cand])]:
                    if sims[j] < THR: break
                    if ok(titles[i], ti, ht[j], htok[j]): placed = j; break
            if placed is None and nh > nh0:
                s2 = H[nh0:nh] @ emb[i]
                for jj in np.argsort(-s2)[:6]:
                    if s2[jj] < THR: break
                    j = nh0 + jj
                    if ok(titles[i], ti, ht[j], htok[j]): placed = j; break
            if placed is None:
                H[nh] = emb[i]; hk.append(keys[i]); ht.append(titles[i]); htok.append(ti); mapping.append((keys[i], keys[i])); nh += 1
            else:
                mapping.append((keys[i], hk[placed]))
    print(tp, len(items), "->", nh, flush=True)
import pandas as pd
pd.DataFrame(mapping, columns=["exact_key", "group_key"]).to_parquet("work/cluster_map.parquet")
print("done", len(mapping), len({g for _, g in mapping}))
