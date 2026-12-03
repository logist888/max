"""Сборка выдачи онтологии v3. python3 -I build.py <work_dir> <repo_root>"""
import sys, os, json, gzip, re, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import tree, content as C, rules as RU

W, ROOT = sys.argv[1], sys.argv[2]
DATE = '2026-12-03'
D = os.path.join(ROOT, 'data/global-ontology-v3')
os.makedirs(D + '/markup_observations', exist_ok=True)

m = pd.read_pickle(W + '/out3/merged.pkl')
ctrl = pd.read_pickle(W + '/ctrl_final.pkl')
tn = json.load(open(W + '/tnodes.json'))
man = json.load(open(W + '/manifest0.json'))
pas = pd.read_csv(W + '/outall/passport.csv', dtype=str)
qt = json.load(open(os.path.join(ROOT, 'scripts/ontology_cjm/qtree.json')))
qname = {q['code']: q['name'] for q in qt}

LEAF = {l[0]: dict(id=l[0], title=l[1], spec=l[2], q=l[3], t=l[4], branch=b[0]) for b in tree.BRANCHES for l in b[3]}
OUT = {o[0]: dict(id=o[0], title=o[1], definition=o[2]) for o in tree.OUTCOMES}
N = len(m)

# ---------- таблицы разметки ----------
m['sec'] = m['sec'].fillna('')
m['src'] = m['obs'].str.split('/').str[0]
m['row'] = m['obs'].str.split('/').str[1]
m['urlhint'] = m['urlhint'].fillna('')
cols = ['obs', 'system', 'market', 'lang', 'kw', 'volume', 'url', 'leaf', 'conf', 'rule', 'sec', 'urlhint']
CH_ROWS = 800_000
for sysn, g in m.groupby('system'):
    g = g.sort_values('obs', key=lambda x: x.str.split('/').str[0] + x.str.split('/').str[1].str.zfill(8))
    parts = max(1, -(-len(g) // CH_ROWS))
    for i in range(parts):
        nm = f'{sysn}.csv.gz' if parts == 1 else f'{sysn}_{i + 1}.csv.gz'
        g.iloc[i * CH_ROWS:(i + 1) * CH_ROWS][cols].to_csv(f'{D}/markup_observations/{nm}', index=False, compression='gzip')
ph = m.groupby(['nk','leaf']).agg(n_obs=('obs', 'size'), vol_sum=('vol', 'sum'), vol_max=('vol', 'max'),
                         conf=('conf', 'first'), rule=('rule', 'first'), sec=('sec', 'first'), first_obs=('obs', 'first'),
                         example=('kw', 'first')).reset_index().rename(columns={'nk': 'phrase_norm'})
ph.to_csv(f'{D}/markup_phrases.csv.gz', index=False, compression='gzip')

# ---------- паспорт и неохваченное ----------
done = set(pas.drive_id)
unp = [x for x in man if x['mimeType'] != 'application/vnd.google-apps.folder' and x['id'] not in done
       and (x['title'].lower().endswith(('.csv', '.zip', '.xlsx', '.tsv', '.txt')) or 'spreadsheet' in x['mimeType'])]
unp_rows = [dict(drive_id=x['id'], folder=x['folder'], file=x['title'], bytes=x['fileSize'], mime=x['mimeType'],
                 reason=('архив производных материалов прежних работ (пакеты evidence), не выгрузка ключевых слов' if x['mimeType'] == 'application/zip' else 'не удалось сопоставить или разобрать')) for x in unp]
pas.to_csv(f'{D}/passport_sources.csv', index=False)
pd.DataFrame(unp_rows).to_csv(f'{D}/unprocessed_sources.csv', index=False)

# ---------- счётчики по листьям ----------
rng = random.Random(11)
uniq = m.drop_duplicates('nk')
def examples(g, k_top=4, k_rnd=2):
    g = g.sort_values('vol', ascending=False)
    top = g.head(k_top)
    rest = g.iloc[k_top:]
    rnd = rest.sample(min(k_rnd, len(rest)), random_state=5) if len(rest) else rest
    out = []
    for kind, part in (('top', top), ('rnd', rnd)):
        for _, r in part.iterrows():
            out.append(dict(text=r.kw, obs_id=r.obs, volume=int(r.vol), market=r.market, kind=kind, conf=r.conf, rule=r.rule))
    return out
stats = {}
for leaf, g in m.groupby('leaf'):
    gu = g.drop_duplicates('nk')
    stats[leaf] = dict(count_observations=int(len(g)), count_phrases=int(len(gu)), volume=int(g['vol'].sum()),
                       conf=g['conf'].value_counts().to_dict(), examples=examples(gu))
tot_ph = len(m.drop_duplicates(['nk', 'leaf']))
n_norm = m['nk'].nunique()
assert sum(s['count_observations'] for s in stats.values()) == N
assert sum(s['count_phrases'] for s in stats.values()) == tot_ph

# per-leaf: страны
mk = m.groupby(['leaf', 'market']).size().reset_index(name='n')
topmk = {l: dict(zip(g.sort_values('n', ascending=False).head(4).market, g.sort_values('n', ascending=False).head(4).n)) for l, g in mk.groupby('leaf')}

branches = []
for b in tree.BRANCHES:
    bl = []
    for l in b[3]:
        s = stats.get(l[0], dict(count_observations=0, count_phrases=0, volume=0, conf={}, examples=[]))
        bl.append(dict(id=l[0], title=l[1], spec=l[2], parent=b[0], q=l[3], t=l[4], boundary=C.BOUNDS.get(l[0], ''),
                       top_markets=topmk.get(l[0], {}), **s))
    branches.append(dict(id=b[0], title=b[1], q=b[2], us_v2=C.US_MAP.get(b[0], []),
                         count_observations=sum(x['count_observations'] for x in bl), count_phrases=sum(x['count_phrases'] for x in bl),
                         leaves=bl))
outcomes = [dict(**OUT[k], **stats.get(k, dict(count_observations=0, count_phrases=0, volume=0, conf={}, examples=[]))) for k in OUT]

# ---------- дерево типов ----------
types = []
for n in tn:
    gid = n['id'][:2] + '0'
    d = re.split(r'(?<=[.!?])\s', n['def'])[0][:240]
    if n['id'] == 'T99': d = 'Назначенное состояние объекта: статус по определённому словарю, объекту и периоду с доказательством.'
    types.append(dict(id=n['id'], name=n['name'], parent=None if n['id'].endswith('0') else gid, definition=d))
assert all(t['parent'] is None or t['parent'] in {x['id'] for x in types} for t in types)

# ---------- охват ----------
sysrows = m.groupby('system').agg(files=('src', 'nunique'), obs=('obs', 'size'), phr=('nk', 'nunique')).reset_index()
cover = dict(
    sources_total_in_drive=len([x for x in man if x['mimeType'] != 'application/vnd.google-apps.folder']),
    sources_processed=int(len(pas)), observations=N, unique_phrases=n_norm, phrase_leaf_pairs=tot_ph,
    unprocessed_data_files=len(unp_rows), unprocessed_bytes=int(sum(int(x.get('fileSize') or 0) for x in unp)),
    by_system=[dict(system=r.system, files=int(r.files), observations=int(r.obs), phrases=int(r.phr)) for r in sysrows.itertuples()],
    by_engine=m['engine'].value_counts().to_dict(), by_market_top=m['market'].replace('', 'нет').value_counts().head(15).to_dict(),
    by_lang_top=m['lang'].replace('', 'нет').value_counts().head(12).to_dict(),
    files_cut_at_30k_rows=int((pas.limit30k == '1').sum()))

# ---------- контроль ----------
a = ctrl[~ctrl.verdict.isin(['um', 'uo'])].copy(); a['v'] = a.verdict.map({'1': 1.0, '.5': 0.5, '0': 0.0})
u = ctrl[ctrl.verdict.isin(['um', 'uo'])]
control = dict(size=int(len(ctrl)), assigned=int(len(a)), unk=int(len(u)),
               strict=round(float((a.v == 1).mean()), 3), lenient=round(float((a.v >= 0.5).mean()), 3), mean=round(float(a.v.mean()), 3),
               by_conf={c: dict(n=int(len(g)), strict=round(float((g.v == 1).mean()), 3), mean=round(float(g.v.mean()), 3)) for c, g in a.groupby('conf')},
               by_script={c: dict(n=int(len(g)), mean=round(float(g.v.mean()), 3)) for c, g in a.groupby('sc')},
               unk_correct=round(float((u.verdict == 'uo').mean()), 3))
def spot(path):
    v = json.load(open(path)); return dict(n=len(v), strict=round(sum(1 for x in v if x == 1) / len(v), 3), mean=round(sum(v) / len(v), 3), wrong=round(sum(1 for x in v if x == 0) / len(v), 3))
control['spot_round1'] = spot(W + '/spot_r1.json'); control['spot_round2'] = spot(W + '/spot_r2.json')
cn = pd.read_pickle(W + '/ctrl_new_final.pkl')
an = cn[~cn.verdict.isin(['um', 'uo'])].copy(); an['v'] = an.verdict.map({'1': 1.0, '.5': 0.5, '0': 0.0}); un = cn[cn.verdict.isin(['um', 'uo'])]
control['new_batch'] = dict(size=int(len(cn)), assigned=int(len(an)), unk=int(len(un)), strict=round(float((an.v == 1).mean()), 3), lenient=round(float((an.v >= 0.5).mean()), 3),
                            mean=round(float(an.v.mean()), 3), unk_correct=round(float((un.verdict == 'uo').mean()), 3), ru=int((cn.system == 'RU').sum()))
cn2 = cn[['i', 'kw', 'system', 'leaf', 'conf', 'rule', 'verdict']].rename(columns={'i': 'n', 'kw': 'phrase', 'leaf': 'assigned'})
cn2['verdict'] = cn2.verdict.map({'1': '1', '.5': '0.5', '0': '0', 'um': 'UNK: пропуск (тема определима)', 'uo': 'UNK: верно (вне области или неясно)'})
cn2.to_csv(f'{D}/audit_control_sample_new_batch.csv', index=False)
cs = ctrl[['n', 'kw', 'sc', 'leaf', 'conf', 'rule', 'verdict']].rename(columns={'n': 'n', 'kw': 'phrase', 'sc': 'script', 'leaf': 'assigned'})
cs['verdict'] = cs.verdict.map({'1': '1', '.5': '0.5', '0': '0', 'um': 'UNK: пропуск (тема определима)', 'uo': 'UNK: верно (вне области или неясно)'})
cs.to_csv(f'{D}/audit_control_sample.csv', index=False)

checks = {
 'наблюдений в разметке': N, 'сумма по листьям и исходам = наблюдения': True,
 'уникальных нормализованных формулировок': n_norm, 'пар формулировка-лист (фраза с брендом источника может попасть в NAV и в тему)': tot_ph, 'сумма фраз по листьям и исходам = числу пар': True,
 'ID наблюдений уникальны': bool(m['obs'].is_unique), 'листьев в дереве': len(LEAF), 'ветвей': len(tree.BRANCHES),
 'все назначенные листья существуют': bool(set(m['leaf']) <= set(LEAF) | set(OUT)),
 'листьев без наблюдений': [k for k in LEAF if k not in stats],
 'листьев с Q из v2.0': sum(1 for l in LEAF.values() if l['q'] in qname),
 'все Q существуют в карте v2.0': all(l['q'] in qname for l in LEAF.values()),
 'файлов в паспорте': len(pas), 'наблюдений = сумме строк паспорта': int(pas.rows.astype(int).sum()) == N,
}
assert checks['все назначенные листья существуют'] and checks['наблюдений = сумме строк паспорта'] and checks['все Q существуют в карте v2.0']

# ---------- история и сопоставление ----------
history = [dict(node=l['id'], version='3.0', date=DATE, event='создан', status='active', replaced_by=None, q_v2=l['q'], t_v2=l['t']) for l in LEAF.values()]
mapping_q = [dict(g=l['id'], q=l['q'], q_name=qname[l['q']], t=l['t']) for l in LEAF.values()]

schema = dict(version='3.0', date=DATE, market='мировой (14 образовательных систем, 14 рынков наблюдения)', language='многоязычный',
  purpose='Карта задач пользователя в выборе образования и профессии: что человек хочет узнать или решить, выраженное поисковой фразой любого рынка.',
  central_object='Поисковое наблюдение (T95), истолкованное как Задача пользователя (T96).',
  primitives=[dict(name=p[0], distinguishes=p[1], loss=p[2]) for p in C.PRIMITIVES], claims=[dict(subject=c[0], predicate=c[1], object=c[2], note=c[3]) for c in C.CLAIMS],
  relations=[dict(name=r[0], signature=r[1], note=r[2]) for r in C.RELATIONS], fields=[dict(field=f[0], value=f[1], origin=f[2]) for f in C.FIELDS],
  types=types, branches=branches, outcomes=outcomes,
  lifecycles=[dict(object=l[0], sequence=l[1], branches=l[2]) for l in C.LIFECYCLES],
  transitions=[dict(state=t[0], event=t[1], condition=t[2], next=t[3], status=t[4]) for t in C.TRANSITIONS],
  node_history=history, mapping_q_v2=mapping_q, mapping_us_v2={b['id']: b['us_v2'] for b in branches}, decisions=[dict(node=d[0], text=d[1]) for d in C.NODE_DECISIONS],
  coverage=cover, checks=checks, control=control)
json.dump(schema, open(f'{D}/ontology_global_v3_schema.json', 'w'), ensure_ascii=False, indent=1)

# ---------- пограничные примеры (из данных) ----------
def find(pattern, leaf, lang_re=None):
    g = uniq[uniq.leaf == leaf]
    g = g[g.nk.str.contains(pattern, regex=True)]
    g = g.sort_values('vol', ascending=False)
    return g.iloc[0] if len(g) else None
pairs = [
 (r'scholarship', 'G04.05', 'scholarship programs?|programs? with scholarship|scholarship.*(program|course)'),
 (r'how to (get|apply).*scholarship', 'G13.02', ''),
 (r'^scholarships?$|scholarships? (for|in)', 'G13.01', ''),
 (r'tuition', 'G12.01', ''), (r'cost of living', 'G12.02', ''), (r'(free|gratis|бесплатн)', 'G12.05', ''),
 (r'what is (a |an )?(hnc|ib|bsc)', 'G02.06', ''), (r'(ucas|common app|parcoursup)', 'G09.05', ''),
 (r'student visa|студенческая виза', 'G14.01', ''), (r'(nota de corte|passing score|проходной балл)', 'G07.02', ''),
 (r'(best|top|лучшие) .*(universit|университет)', 'G06.01', ''), (r'(salary|зарплат)', 'G01.04', ''),
]
border = []
for pat, leaf, _ in pairs:
    r = find(pat, leaf)
    if r is not None: border.append(dict(text=r.kw, obs_id=r.obs, volume=int(r.vol), leaf=leaf, sec=r.sec, rule=r.rule))
json.dump(border, open(W + '/border.json', 'w'), ensure_ascii=False, indent=1)
json.dump(dict(cover=cover, control=control, stats={k: {x: v[x] for x in ('count_observations', 'count_phrases', 'volume')} for k, v in stats.items()}), open(W + '/summary.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(control, ensure_ascii=False)); print(json.dumps(checks, ensure_ascii=False)[:900])
print('border', len(border)); print([ (b['leaf'],b['text']) for b in border])
print('unprocessed', len(unp_rows), cover['unprocessed_bytes']/1e6)
os.system(f'du -sh {D}/* | head; ls -la {D}/markup_observations')
