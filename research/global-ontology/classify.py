"""Классификация наблюдений. Запуск: python3 -I classify.py <obs.csv.gz> <out_dir>
Выход: markup.csv.gz (obs, leaf, conf, rule, sec, concepts, review), phrases.csv.gz (уникальные формулировки)."""
import sys, os, re, gzip, csv, json
from urllib.parse import urlparse
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import lexicon as L, rules as RU

NAV_OK = {'UNIV','SCHOOL','VOC','GEO','PROGRAM','COURSE'}

def decide(cs):
    """cs — множество понятий. Возврат: (лист, уверенность, правило, вторичные)"""
    hits = []
    for rid, leaf, al, an, no, conf in RU.RULES:
        if al <= cs and (not an or an & cs) and not (no & cs):
            hits.append((leaf, conf, rid))
    if hits:
        leaf, conf, rid = hits[0]
        sec = []
        for l, _, _ in hits[1:]:
            if l != leaf and l not in sec: sec.append(l)
        n = len(cs - {'GEO', 'NEAR'})
        if conf == 'high' and n >= 5 and sec: conf = 'medium'
        return leaf, conf, rid, sec[:3]
    if 'NOISE' in cs and not (cs & RU.EDU_ANY): return 'OUT.GEN', 'medium', 'out.noise', []
    if cs and cs <= {'GEO', 'NEAR'}: return 'OUT.PLACE', 'low', 'out.place', []
    return 'UNK', 'low', 'unk', []

def work(chunk):
    out = []
    for ph in chunk:
        f = L.fold(ph); cs = L.concepts(f)
        leaf, conf, rid, sec = decide(cs)
        out.append((ph, f, '|'.join(sorted(cs)), leaf, conf, rid, '|'.join(sec)))
    return out

def brand(url):
    try: h = urlparse(url if '//' in url else '//' + url).netloc.lower()
    except Exception: return ''
    h = h.split(':')[0]
    if h.startswith('www.'): h = h[4:]
    parts = h.split('.')
    if len(parts) >= 3 and len(parts[-2]) <= 3 and parts[-1] != 'com': lab = parts[-3]
    elif len(parts) >= 2: lab = parts[-2]
    else: lab = parts[0]
    return re.sub(r'[^a-z0-9]', '', lab)

def main(obs_path, out_dir):
    df = pd.read_csv(obs_path, dtype=str, keep_default_na=False)
    for c in ('market', 'lang'):
        df[c] = df[c].str.replace('"', '', regex=False).str.strip()
    df['vol'] = pd.to_numeric(df['volume'], errors='coerce').fillna(0)
    df['nk'] = df['kw'].map(L.fold)
    uniq = df['nk'].unique().tolist()
    # классифицируем по свёрнутой форме (одинаковая форма — одно решение)
    chunks = [uniq[i:i + 5000] for i in range(0, len(uniq), 5000)]
    with Pool(max(2, os.cpu_count() or 2)) as p:
        parts = p.map(work, chunks)
    ph = pd.DataFrame([r for part in parts for r in part], columns=['kw0', 'nk', 'concepts', 'leaf', 'conf', 'rule', 'sec'])
    ph = ph.drop(columns=['kw0'])
    ph['nk'] = ph['nk'].astype(str)
    m = df.merge(ph, on='nk', how='left')
    # NAV по совпадению с доменом источника
    br = m['url'].map(brand)
    comp = m['nk'].str.replace(' ', '', regex=False)
    isnav = [(len(b) >= 4 and b in c and set(cs.split('|')) - {''} <= NAV_OK)
             for b, c, cs in zip(br, comp, m['concepts'].fillna(''))]
    isnav = pd.Series(isnav, index=m.index)
    m.loc[isnav, ['leaf', 'conf', 'rule', 'sec']] = ['NAV', 'medium', 'nav.brand', '']
    # контекст URL для не назначенных
    unk = m['leaf'].eq('UNK')
    paths = m.loc[unk, 'url'].map(lambda u: L.fold(re.sub(r'https?://[^/]+', '', str(u))))
    cache = {}
    def ctx(p):
        if p not in cache:
            leaf, conf, rid, sec = decide(L.concepts(p))
            cache[p] = (leaf, rid) if leaf not in ('UNK', 'OUT.PLACE', 'OUT.GEN') else None
        return cache[p]
    res = paths.map(ctx)
    ok = res.notna()
    idx = res[ok].index
    m['urlhint'] = ''
    m.loc[idx, 'urlhint'] = [r[0] for r in res[ok]]  # подсказка из URL, лист не назначается
    m['review'] = (m['conf'].eq('low') | m['leaf'].isin(['UNK'])).astype(int)
    os.makedirs(out_dir, exist_ok=True)
    cols = ['obs', 'leaf', 'conf', 'rule', 'sec', 'concepts', 'review', 'urlhint']
    m[cols].to_csv(os.path.join(out_dir, 'markup.csv.gz'), index=False, compression='gzip')
    ph2 = m.groupby('nk').agg(n=('obs', 'size'), vol=('vol', 'sum'), leaf=('leaf', 'first'), conf=('conf', 'first'),
                              rule=('rule', 'first'), sec=('sec', 'first'), concepts=('concepts', 'first'),
                              example=('kw', 'first')).reset_index()
    ph2.to_csv(os.path.join(out_dir, 'phrases.csv.gz'), index=False, compression='gzip')
    m.to_pickle(os.path.join(out_dir, 'merged.pkl'))
    print('obs', len(m), 'unique', len(ph2))
    print(m['leaf'].value_counts().head(40).to_string())
    print('UNK share', m['leaf'].eq('UNK').mean(), 'low share', m['conf'].eq('low').mean())

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
