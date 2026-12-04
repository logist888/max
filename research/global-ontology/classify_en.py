"""Разметка уникальных английских формулировок словарём и правилами v3 (листья G). python3 -I classify_en.py <phrase_markup.parquet> <out.parquet>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import pandas as pd, pyarrow.parquet as pq
import lexicon as L
import classify as C

def work(chunk):
    out = []
    for ph in chunk:
        f = L.fold(ph); cs = L.concepts(f)
        leaf, conf, rid, sec = C.decide(cs)
        out.append((ph, '|'.join(sorted(cs)), leaf, conf, rid, '|'.join(sec)))
    return out

if __name__ == '__main__':
    t = pq.read_table(sys.argv[1], columns=['phrase_en']).to_pandas()
    ph = t['phrase_en'].tolist()
    chunks = [ph[i:i + 5000] for i in range(0, len(ph), 5000)]
    with Pool(4) as p:
        parts = p.map(work, chunks)
    df = pd.DataFrame([r for part in parts for r in part], columns=['phrase_en', 'concepts', 'g_leaf', 'g_conf', 'g_rule', 'g_sec'])
    df.to_parquet(sys.argv[2], index=False)
    print(len(df)); print(df.g_leaf.value_counts().head(30).to_string())
