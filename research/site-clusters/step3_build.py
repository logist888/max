"""Шаг 3. Кластеры (страница × семейство), объёмы, частотные уровни, выгрузки CSV и данные для HTML.
Запуск: python3 step3_build.py <scratch> ; читает pm.parquet, families.json, docs/site-tree/unified.json."""
import pandas as pd,numpy as np,json,re,sys,os,gzip
SC=sys.argv[1];OUT='data/site-clusters'
os.makedirs(OUT+'/queries',exist_ok=True)
P=pd.read_parquet(SC+'/pm.parquet');FAM=json.load(open(SC+'/families.json'))
T=json.load(open('docs/site-tree/unified.json'))
LV={l['code']:l for l in T['leaves']};BR={b['code']:b for b in T['branches']};SE={s['slug']:s for s in T['sections']}
NONTREE={'OUT.GEN':'Вне образования: прочее','OUT.PLACE':'Вне образования: место, город, погода','OUT.SPORT':'Вне образования: спорт','OUT.BRAND':'Вне образования: символика и товары','OUT.ADMIN':'Вне образования: налоги, документы, медицина','OUT.TEACH':'Вне охвата: методика и материалы для педагога','NAV':'Вход в сервис: логин, кабинет, портал','UNK':'Не определено: связь с образованием возможна, лист выбрать нельзя'}
def kind(l):
    if l in LV:return 'page'
    if l.startswith('NEW:'):return 'new'
    if l=='UNK':return 'undef'
    if l=='NAV':return 'nav'
    return 'out'
P['kind']=P.leaf.map(kind)
# статус по уверенности
P['status']=np.where(P.kind=='page',np.where(P.conf=='low','page_weak','page'),P.kind)
# лексические семейства
STOP=set('the of and for in to a an is are on at by with from or how what who when where why does do near me my i it as be can vs'.split())
def stem(w):
    if w.endswith('ies') and len(w)>4:return w[:-3]+'y'
    if w.endswith('s') and not w.endswith('ss') and len(w)>3:return w[:-1]
    return w
def proc(s):return ' '+' '.join(stem(w) for w in re.findall(r"[a-z0-9']+",s) if len(w)>2 and w not in STOP and not w.isdigit())+' '
P['fam']=''
u=P.drop_duplicates('phrase_en')[['phrase_en','leaf']].copy()
fm={}
for leaf,sub in u.groupby('leaf'):
    if leaf in FAM:
        pr=sub.phrase_en.map(proc);res=pd.Series('(другое)',index=sub.index)
        for t in FAM[leaf][::-1]:
            res=res.mask(pr.str.contains(' '+t+' ',regex=False),t)
        fm.update(dict(zip(sub.phrase_en,res)))
    else:
        for p in sub.phrase_en:fm[p]='(все)'
P['fam']=P.phrase_en.map(fm)
P['cid']=P.leaf+'~'+P.fam
def band(v):return np.select([v>=1000,v>=100,v>=1],['HF','MF','LF'],'0')
P['band']=band(P.v.values)
MK=sorted(P.source_region.unique())
def name_of(leaf):
    if leaf in LV:return LV[leaf]['name']
    if leaf in NONTREE:return NONTREE[leaf]
    return leaf
def agg(df,vcol):
    g=df.groupby('cid')
    r=g.agg(leaf=('leaf','first'),fam=('fam','first'),status=('kind','first'),phrases=('phrase_en','nunique'),obs=('obs','sum'),
            vol=(vcol,'sum'),low=('conf',lambda s:(s=='low').mean()),
            n_hf=('band',lambda s:(s=='HF').sum()),n_mf=('band',lambda s:(s=='MF').sum()),n_lf=('band',lambda s:(s=='LF').sum()),n_0=('band',lambda s:(s=='0').sum()))
    return r.reset_index()
def tiers(r):
    """Парето среди кластеров-страниц: ВЧ — первые 50 % объёма, СЧ — до 80 %, НЧ — остаток; 0 — без частоты."""
    t=pd.Series('—',index=r.index)
    pg=r[r.status.isin(['page','page_weak'])].sort_values('score',ascending=False)
    pos=pg[pg.score>0];c=pos.score.cumsum()/pos.score.sum()
    t[pos.index]=np.select([c.shift(fill_value=0)<0.5,c.shift(fill_value=0)<0.8],['ВЧ','СЧ'],'НЧ')
    t[pg[pg.score<=0].index]='без частоты'
    return t
def topq(df,n):
    d=df.sort_values('v',ascending=False).groupby('cid').head(n)
    return d.groupby('cid').apply(lambda x:[[a,int(b),c] for a,b,c in zip(x.phrase_en,x.v,x.conf)],include_groups=False)
scopes={};allrows=[]
for m in MK:
    d=P[P.source_region==m];r=agg(d,'v')
    r['score']=r.vol;r['share']=r.vol/max(r.vol.sum(),1)*100
    r['tier']=tiers(r);r['scope']=m
    tq=topq(d,12);r['top']=r.cid.map(tq)
    scopes[m]=r;allrows.append(r)
# глобальная область: макро-доля объёма (равный вес 14 рынков) + абсолют
mac=[]
for m in MK:
    r=scopes[m][['cid','vol']].copy();r['mshare']=r.vol/max(r.vol.sum(),1)*100/len(MK);mac.append(r[['cid','mshare']])
mac=pd.concat(mac).groupby('cid').mshare.sum()
dg=P.drop_duplicates('phrase_en')
g=agg(dg,'v')   # объём в области «мир» перезаполняем ниже
va=P.groupby('cid').agg(va13=('va','sum'),ru_y=('vy','sum'),ru_g=('vg','sum'),obs_all=('obs','sum'),nmk=('source_region','nunique'))
g=g.set_index('cid').join(va).join(mac).reset_index()
g['obs']=g.obs_all;g['vol']=g.va13;g['score']=g.mshare.fillna(0);g['share']=g.score
g['tier']=tiers(g);g['scope']='ALL'
# глобальные лучшие запросы: максимум по рынкам
mx=P.sort_values('v',ascending=False).drop_duplicates(['phrase_en']).copy()
tqg=topq(mx,12);g['top']=g.cid.map(tqg)
# лучшая полоса фразы в мире — по лучшему рынку
bm=P.groupby('phrase_en').v.max();dg2=dg.copy();dg2['band']=band(dg2.phrase_en.map(bm).values)
gb=dg2.groupby('cid').band.value_counts().unstack(fill_value=0)
for b,c in [('HF','n_hf'),('MF','n_mf'),('LF','n_lf'),('0','n_0')]:g[c]=g.cid.map(gb[b]) if b in gb else 0
scopes['ALL']=g;allrows.append(g)
C=pd.concat(allrows,ignore_index=True)
C['status']=np.where((C.status=='page')&(C['low']>=0.5),'page_weak',C.status)
C['page_name']=C.leaf.map(name_of)
C['url']=C.leaf.map(lambda l:LV[l]['url'] if l in LV else '')
C['type']=C.leaf.map(lambda l:LV[l]['type'] if l in LV else '')
C['branch']=C.leaf.map(lambda l:LV[l]['branch'] if l in LV else '')
C['section']=C.leaf.map(lambda l:LV[l]['section'] if l in LV else '')
C.to_pickle(SC+'/C.pkl')
cols=['scope','cid','leaf','page_name','url','type','branch','section','fam','status','tier','phrases','obs','vol','share','low','n_hf','n_mf','n_lf','n_0']
Cc=C[cols+['top']].copy()
Cc['top_queries']=Cc.top.map(lambda t:' | '.join(f'{a} ({b})' for a,b,_ in (t if isinstance(t,list) else [])[:5]))
Cc['share']=Cc.share.round(4);Cc['low']=Cc.low.round(3)
Cc.drop(columns='top').rename(columns={'scope':'рынок','cid':'кластер','leaf':'страница_код','page_name':'страница','url':'адрес','type':'тип','branch':'ветвь','section':'раздел','fam':'семейство','status':'статус','tier':'уровень','phrases':'фраз','obs':'наблюдений','vol':'объём','share':'доля_объёма_%','low':'доля_низкой_уверенности','n_hf':'запросов_ВЧ','n_mf':'запросов_СЧ','n_lf':'запросов_НЧ','n_0':'запросов_без_частоты','top_queries':'лучшие_запросы'}).to_csv(OUT+'/clusters_by_scope.csv',index=False,encoding='utf-8-sig')
# запросы -> страницы: по рынкам
Q=P.copy();Q['page']=Q.leaf;Q['page_name']=Q.leaf.map(name_of);Q['url']=Q.leaf.map(lambda l:LV[l]['url'] if l in LV else '')
qcols=['phrase_en','page','cid','status','conf','v','band']
ren={'phrase_en':'запрос','page':'страница_код','cid':'кластер','status':'статус','conf':'уверенность','v':'объём','band':'полоса'}
for m in MK:
    q=Q[Q.source_region==m].sort_values('v',ascending=False)[qcols].rename(columns=ren)
    q.head(50000).to_csv(OUT+f'/queries/{m}.csv',index=False,encoding='utf-8-sig')
Q[['source_region']+qcols+['source']].to_parquet(OUT+'/queries_full.parquet',compression='zstd',index=False)
print(C.groupby('scope').size().to_string())
