"""Сборка универсальной онтологии v4.0 на английской семантике.
python3 -I build4.py <phrase_markup.parquet> <g_en.parquet> <phrase_region.parquet> <out_dir>
"""
import sys, os, re, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import tree4 as T
import map37

pm_path, g_path, pr_path, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)

pm = pd.read_parquet(pm_path)                       # doc 37
g = pd.read_parquet(g_path)                         # правила v3
pr = pd.read_parquet(pr_path)                       # фраза x рынок
df = pm.merge(g, on='phrase_en', how='left')
df['g_leaf'] = df['g_leaf'].fillna('UNK')
print('фраз', len(df))

# ---- итоговая метка ----
def v_of_g(l):
    return T.LEAF_BY_G.get(l) if l not in ('UNK', 'NAV') and not str(l).startswith('OUT') else None

gv = df['g_leaf'].map(v_of_g).astype(object)
dv = df['leaf'].map(map37.to_v)
final, src = [], []
for a, b, gl, dl in zip(gv.tolist(), dv.tolist(), df['g_leaf'].tolist(), df['leaf'].tolist()):
    if isinstance(a, str):
        final.append(a); src.append('G')
    elif b and not b.startswith('X.'):
        final.append(b); src.append('D37')
    elif gl == 'NAV' or b == 'X.NAME':
        final.append('X.NAME'); src.append('G' if gl == 'NAV' else 'D37')
    elif b == 'X.OUT' or str(gl).startswith('OUT'):
        final.append('X.OUT'); src.append('D37' if b == 'X.OUT' else 'G')
    else:
        final.append('X.UNK'); src.append('-')
df['v_leaf'] = final; df['v_src'] = src
# поправки по итогам первой контрольной выборки (раздел отчёта «Точность»)
_ph = df['phrase_en']
_m1 = (df['v_leaf'] == 'V14.01') & _ph.str.contains(r'\b(salary|salaries|paid|earn|earns|wage|wages|pay)\b', regex=True)
df.loc[_m1, 'v_leaf'] = 'V02.02'
_m2 = (df['v_leaf'] == 'V03.03') & _ph.str.contains(r'\bonline\b', regex=True) & ~_ph.str.contains(r'\b(vs|versus|difference|distance|format|learning)\b', regex=True) & (_ph.str.split().str.len() >= 3)
df.loc[_m2, 'v_leaf'] = 'V06.01'
_m3 = (df['v_leaf'] == 'V03.05') & ~_ph.str.contains(r'\b(school|college|degree|diploma|bachelor|master|ects|credit|credits|gpa|grade|grades|semester|faculty|institute|accreditation)\b', regex=True)
df.loc[_m3, 'v_leaf'] = 'V19.01'
df['v_corr'] = np.select([_m1, _m2, _m3], ['salary', 'online', 'term'], default='')
print('поправки', int(_m1.sum()), int(_m2.sum()), int(_m3.sum()))
df['v_branch'] = df['v_leaf'].map(lambda x: x[:3] if x.startswith('V') else x)
df['domain'] = df['v_branch'].map(lambda x: T.DOMAIN_OF.get(x, x))
df['d37_v'] = dv
df['g_v'] = gv
# согласие двух независимо построенных разметок на уровне ветви
both = df[df['g_v'].notna() & df['d37_v'].str.startswith('V', na=False)]
agree_leaf = float((both['g_v'] == both['d37_v']).mean())
agree_br = float((both['g_v'].str[:3] == both['d37_v'].str[:3]).mean())
agree_dom = float((both['g_v'].str[:3].map(T.DOMAIN_OF) == both['d37_v'].str[:3].map(T.DOMAIN_OF)).mean())
print('оба размечены', len(both), 'согласие лист/ветвь/домен', agree_leaf, agree_br, agree_dom)

# ---- форма запроса ----
FORMS = [
    ('цена', r'\b(cost|price|prices|fee|fees|tuition|how much|cheap|free|afford)\b'),
    ('срок или дата', r'\b(when|date|dates|deadline|deadlines|schedule|calendar|how long|duration|years|semester)\b'),
    ('сравнение', r'\b(vs|versus|compare|comparison|difference|differences|or)\b'),
    ('перечень или лучшие', r'\b(best|top|list of|ranking|ranked|rankings|rank|good)\b'),
    ('как сделать', r'\b(how to|how do|how can|how does|steps|apply for|guide|process|procedure)\b'),
    ('определение', r'\b(what is|what are|meaning|definition|define|types of|what does)\b'),
    ('рядом', r'\b(near me|nearby|near|in my area|close to)\b'),
    ('отзыв', r'\b(review|reviews|reddit|worth it|pros and cons|opinions)\b'),
    ('калькулятор', r'\b(calculator|calculate|estimator|converter|score to)\b'),
]
FR = [(n, re.compile(p)) for n, p in FORMS]
def form_of(s):
    for n, r in FR:
        if r.search(s):
            return n
    return 'название или тема'
df['form'] = df['phrase_en'].map(form_of)

# ---- рынки ----
pr = pr.merge(df[['phrase_en', 'v_leaf', 'v_branch', 'domain', 'form']], on='phrase_en', how='inner')
markets = sorted(pr['source_region'].unique())
print('рынки', markets, len(pr))

# листья: рынки, фразы
lm = pr.groupby(['v_leaf', 'source_region']).agg(phrases=('phrase_en', 'nunique'), obs=('obs', 'sum'), vol_ahrefs=('vol_ahrefs', 'sum')).reset_index()
lm.to_csv(os.path.join(out, 'leaf_market_matrix.csv'), index=False)

def classify_univ(n10, n3):
    return n10

uni_rows = []
for leaf, d in lm.groupby('v_leaf'):
    n_any = int((d['phrases'] >= 1).sum())
    n3 = int((d['phrases'] >= 3).sum())
    n30 = int((d['phrases'] >= 30).sum())
    uni_rows.append({'v_leaf': leaf, 'markets_any': n_any, 'markets_ge3': n3, 'markets_ge30': n30,
                     'phrases': int(d['phrases'].sum()), 'obs': int(d['obs'].sum()), 'vol_ahrefs': float(d['vol_ahrefs'].sum())})
uni = pd.DataFrame(uni_rows)
def klass(n):
    return 'универсальный' if n >= 10 else ('региональный' if n >= 4 else 'локальный')
uni['class'] = uni['markets_ge3'].map(klass)
names = {l[0]: l[2] for l in T.LEAVES}; names.update({o[0]: o[1] for o in T.OUTCOMES})
uni['name'] = uni['v_leaf'].map(names)
uni = uni.sort_values('phrases', ascending=False)
uni.to_csv(os.path.join(out, 'universality_by_leaf.csv'), index=False)
all_leaves = {l[0] for l in T.LEAVES}
empty = sorted(all_leaves - set(uni['v_leaf']))
print('пустых листьев', empty)

# ---- профили ветвей по рынкам (равный вес рынков, чтобы Россия не доминировала) ----
tv = pr[pr['v_branch'].str.startswith('V')]
pb = tv.groupby(['source_region', 'v_branch'])['phrase_en'].nunique().unstack(fill_value=0)
share = pb.div(pb.sum(axis=1), axis=0)
glob = share.mean(axis=0)
def jsd(p, q):
    p = np.asarray(p, float); q = np.asarray(q, float)
    m = (p + q) / 2
    def kl(a, b):
        z = (a > 0)
        return float((a[z] * np.log2(a[z] / b[z])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)
div = pd.DataFrame({'market': share.index, 'jsd_to_mean': [jsd(share.loc[m].values, glob.values) for m in share.index],
                    'phrases_in_tree': pb.sum(axis=1).values})
div.to_csv(os.path.join(out, 'market_divergence.csv'), index=False)
share.round(5).to_csv(os.path.join(out, 'branch_share_by_market.csv'))
# то же в объёме Ahrefs
va = tv[tv['vol_ahrefs'].notna()].groupby(['source_region', 'v_branch'])['vol_ahrefs'].sum().unstack(fill_value=0)
va.to_csv(os.path.join(out, 'branch_ahrefs_volume_by_market.csv'))
# доли областей: образовательное vs вне
cls = pr.assign(c=pr['v_branch'].map(lambda x: 'в дереве' if x.startswith('V') else x)).groupby(['source_region', 'c'])['phrase_en'].nunique().unstack(fill_value=0)
cls.to_csv(os.path.join(out, 'scope_by_market.csv'))

# форма запроса по ветвям
fm = df[df['v_branch'].str.startswith('V')].groupby(['v_branch', 'form']).size().unstack(fill_value=0)
fm.to_csv(os.path.join(out, 'branch_by_form.csv'))

# ---- остаток и кандидаты новых ветвей ----
res = df[df['v_leaf'].isin(['X.UNK'])]
from collections import Counter
STOP = set('the of and in to for a is on at how what do does with by from or an my near me best top 2024 2025 2026 2023 2022 2021 2020 school university college'.split())
cnt = Counter(); cnt_reg = {}
rg = pr.merge(res[['phrase_en']], on='phrase_en')[['phrase_en', 'source_region']].drop_duplicates()
reg_of = rg.groupby('phrase_en')['source_region'].apply(set).to_dict()
for ph in res['phrase_en'].tolist():
    w = [x for x in re.findall(r"[a-z]+", ph.lower())]
    for n in (2, 3):
        for i in range(len(w) - n + 1):
            gram = tuple(w[i:i + n])
            if all(x in STOP or len(x) < 3 for x in gram):
                continue
            cnt[gram] += 1
            cnt_reg.setdefault(gram, set()).update(reg_of.get(ph, ()))
top = [(' '.join(k), v, len(cnt_reg[k])) for k, v in cnt.most_common(400)]
pd.DataFrame(top, columns=['ngram', 'phrases', 'markets']).to_csv(os.path.join(out, 'residual_ngrams.csv'), index=False)

# ---- общая сводка ----
summary = {
    'phrases_unique': int(len(df)),
    'markets': markets,
    'agree_leaf': agree_leaf, 'agree_branch': agree_br, 'agree_domain': agree_dom, 'both_labeled': int(len(both)),
    'by_src': df['v_src'].value_counts().to_dict(),
    'by_branch': df['v_branch'].value_counts().to_dict(),
    'by_domain': df['domain'].value_counts().to_dict(),
    'by_form': df['form'].value_counts().to_dict(),
    'leaf_classes': uni['class'].value_counts().to_dict(),
    'empty_leaves': empty,
    'obs_total': int(df['obs'].sum()),
}
json.dump(summary, open(os.path.join(out, 'summary.json'), 'w'), ensure_ascii=False, indent=1)
# построчная разметка
cols = ['phrase_en', 'v_leaf', 'v_branch', 'domain', 'form', 'v_src', 'g_leaf', 'leaf', 'conf', 'obs', 'regions', 'langs', 'vol_max']
df[cols].rename(columns={'leaf': 'd37_leaf', 'conf': 'd37_conf'}).to_csv(os.path.join(out, 'markup_phrases.csv.gz'), index=False, compression='gzip')
pr[['phrase_en', 'source_region', 'obs', 'vol_ahrefs']].to_csv(os.path.join(out, 'markup_phrase_market.csv.gz'), index=False, compression='gzip')
df.to_pickle(os.path.join(os.path.dirname(out.rstrip('/')) or '.', 'v4_df.pkl'))
print(json.dumps(summary, ensure_ascii=False, indent=1)[:3000])
