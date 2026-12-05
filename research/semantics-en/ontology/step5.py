import pandas as pd, numpy as np, glob, json, duckdb, re
pm=json.load(open('us2leaf.json')) if False else json.load(open('onto/us2leaf.json'))
d=pd.read_parquet('onto/step3b.parquet')
lab={}
for f in sorted(glob.glob('onto/lab/out_[0-9]*.tsv')+glob.glob('onto/lab/out_b*.tsv')):
    for l in open(f,encoding='utf-8'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=2: lab[p[0]]=(p[1],p[2] if len(p)>2 else '')
TH=0.5
d['ml_leaf']=[pm.get(x,x) if isinstance(x,str) and x.startswith('US') else x for x in d.ml_leaf]
d['final']=[pm.get(x,x) if x.startswith('US') else x for x in d.leaf]; d['source']='rule'; d['fconf']=d.conf
isl=d.kw.isin(lab)
d.loc[isl,'final']=d.kw[isl].map(lambda k:lab[k][0]); d.loc[isl,'source']='agent'; d.loc[isl,'fconf']=d.kw[isl].map(lambda k:lab[k][1])
m=(~isl)&d.gap&(d.ml_p>=TH)&(d.ml_leaf!='UNK')&d.ml_leaf.notna()
d.loc[m,'final']=d.ml_leaf[m]; d.loc[m,'source']='ml'; d.loc[m,'fconf']=np.where(d.ml_p[m]>=0.9,'medium','low')
d['grp']=d.final.str.replace(r'\..*','',regex=True); d.loc[d.final.str.startswith('NEW:'),'grp']='NEW'
d['ml_p']=d.ml_p.round(3)
out=d[['kw','final','source','fconf','ml_p','vol','nobs','nreg','nlang','rule']].rename(columns={'kw':'phrase_en','final':'leaf','fconf':'conf','vol':'vol_max','nobs':'obs','nreg':'regions','nlang':'langs','rule':'rule_id'})
import os; os.makedirs('ontology_out',exist_ok=True)
out.to_parquet('ontology_out/phrase_markup.parquet',compression='zstd')
c=duckdb.connect()
c.register('m',out[['phrase_en','leaf','source','conf']])
c.execute("""create table mk as select f.phrase_en, f.source_region, f.lang, f.engine, f.volume_metric, f.volume, m.leaf, m.source from read_parquet('out/semantics_en_full.parquet') f join m using(phrase_en)""")
tree=json.load(open('/home/user/max/docs/site-tree/unified.json'))
L={l['code']:l for l in tree['leaves']}; B={b['code']:b for b in tree['branches']}
c.execute("""create table dem as select leaf, count(distinct phrase_en) phrases, count(*) obs, count(distinct source_region) regions, count(distinct lang) langs,
 sum(volume) filter(volume_metric='ahrefs_volume') vol_google_ahrefs, sum(volume) filter(volume_metric='keys_exact' and engine='Google') vol_google_keys, sum(volume) filter(volume_metric='keys_exact' and engine='Yandex') vol_yandex_keys,
 count(distinct phrase_en) filter(source='agent') n_agent, count(distinct phrase_en) filter(source='ml') n_ml, count(distinct phrase_en) filter(source='rule') n_rule from mk group by 1""")
dem=c.execute("select * from dem").df()
ex=c.execute("""select leaf, list(phrase_en order by v desc)[:8] ex from (select leaf, phrase_en, max(volume) v from mk group by 1,2 qualify row_number() over(partition by leaf order by max(volume) desc nulls last)<=8) group by leaf""").df()
dem=dem.merge(ex,on='leaf',how='left')
dem['name']=dem.leaf.map(lambda x:L.get(x,{}).get('name','')); dem['branch']=dem.leaf.map(lambda x:L.get(x,{}).get('branch','')); dem['origin']=dem.leaf.map(lambda x:L.get(x,{}).get('origin',''))
dem['examples']=dem.ex.map(lambda v:' | '.join(v) if v is not None else '')
dem.drop(columns='ex').sort_values('phrases',ascending=False).to_csv('ontology_out/leaf_demand.csv',index=False)
cm=c.execute("select leaf, source_region, count(distinct phrase_en) phrases, sum(volume) filter(volume_metric='ahrefs_volume') vol_google_ahrefs from mk group by 1,2").df()
cm.to_csv('ontology_out/leaf_by_country.csv',index=False)
# нулевой спрос
tl=set(L); have=set(dem.leaf); print('leaves with demand', len(tl&have),'of',len(tl)); print('zero', sorted(tl-have)[:50], len(tl-have))
# новые
new=out[out.leaf.str.startswith('NEW:')].copy(); new['title']=new.leaf.str[4:].str.lower().str.strip()
nn=new.groupby('title').agg(phrases=('phrase_en','size'),vol=('vol_max','sum'),ex=('phrase_en',lambda s:' | '.join(s.head(5)))).sort_values('phrases',ascending=False)
nn.head(300).to_csv('ontology_out/new_leaf_candidates.csv'); print(nn.head(25))
print(out.groupby('source').size().to_dict(), out.leaf.nunique())
print(dem.sort_values('vol_google_ahrefs',ascending=False).head(15)[['leaf','name','phrases','vol_google_ahrefs']])
