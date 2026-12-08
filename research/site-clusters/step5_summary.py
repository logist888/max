"""Шаг 5. Сводные CSV по страницам и рынкам и таблицы для docs/41."""
import pandas as pd,numpy as np,json,sys
SC=sys.argv[1];OUT='data/site-clusters'
C=pd.read_pickle(SC+'/C.pkl')
pg=C[C.status.isin(['page','page_weak'])]
G=pg.groupby(['scope','leaf']).agg(page_name=('page_name','first'),url=('url','first'),type=('type','first'),branch=('branch','first'),section=('section','first'),
   clusters=('cid','size'),phrases=('phrases','sum'),vol=('vol','sum'),share=('share','sum'),low=('low',lambda s:np.nan)).reset_index()
lw=pg.assign(w=pg.low*pg.phrases).groupby(['scope','leaf']).w.sum()/pg.groupby(['scope','leaf']).phrases.sum()
G['low']=[lw[(a,b)] for a,b in zip(G.scope,G.leaf)]
def tier(df):
    df=df.sort_values('share',ascending=False);c=df.share.cumsum()/df.share.sum();p=c.shift(fill_value=0)
    return pd.Series(np.select([df.share<=0,p<0.5,p<0.8],['без частоты','ВЧ','СЧ'],'НЧ'),index=df.index)
G['tier']=G.groupby('scope',group_keys=False).apply(tier,include_groups=False)
G['share']=G.share.round(4);G['low']=G.low.round(3)
G.rename(columns={'scope':'рынок','leaf':'страница_код','page_name':'страница','url':'адрес','type':'тип','branch':'ветвь','section':'раздел','clusters':'кластеров','phrases':'запросов','vol':'объём','share':'доля_объёма_%','low':'доля_низкой_уверенности','tier':'уровень'}).to_csv(OUT+'/pages_by_scope.csv',index=False,encoding='utf-8-sig')
M=G.pivot(index='leaf',columns='scope',values='share').fillna(0).round(4)
M.insert(0,'страница',M.index.map(dict(zip(G.leaf,G.page_name))));M.sort_values('ALL',ascending=False).to_csv(OUT+'/pages_market_matrix.csv',encoding='utf-8-sig')
# сводка
rows=[]
MKN={'ALL':'Мир','AE':'ОАЭ','AU':'Австралия','CA':'Канада','CH':'Швейцария','CN':'Китай','DE':'Германия','ES':'Испания','FR':'Франция','HK':'Гонконг','IT':'Италия','RU':'Россия','SG':'Сингапур','UK':'Великобритания','US':'США'}
for sc in MKN:
    c=C[C.scope==sc];p=c[c.status.isin(['page','page_weak'])];sh=c.groupby('status').share.sum();T=sh.sum()
    t=p.tier.value_counts()
    rows.append([MKN[sc],len(c),len(p),p.leaf.nunique(),int(t.get('ВЧ',0)),int(t.get('СЧ',0)),int(t.get('НЧ',0)),int(p.n_hf.sum()),int(p.n_mf.sum()),int(p.n_lf.sum()),
      round(sh.get('page',0)/T*100,1),round(sh.get('page_weak',0)/T*100,1),round((T-sh.get('page',0)-sh.get('page_weak',0))/T*100,1),int(c.phrases.sum())])
S=pd.DataFrame(rows,columns=['рынок','кластеров всего','кластеров на страницах','страниц с запросами','кластеров ВЧ','кластеров СЧ','кластеров НЧ','запросов ВЧ','запросов СЧ','запросов НЧ','доля: страница','доля: слабая разметка','доля: вне дерева','запросов'])
S.to_csv(OUT+'/summary_by_scope.csv',index=False,encoding='utf-8-sig')
def md(df):return '\n'.join(['| '+' | '.join(df.columns)+' |','|'+'---|'*len(df.columns)]+['| '+' | '.join(f'{x:,}'.replace(',',' ') if isinstance(x,(int,np.integer)) else str(x).replace('.',',') for x in r)+' |' for r in df.itertuples(index=False)])
open(SC+'/summary.md','w').write(md(S))
top=[]
for sc in MKN:
    g=G[(G.scope==sc)].sort_values('share',ascending=False).head(3)
    top.append('| '+MKN[sc]+' | '+'; '.join(f"{r.page_name} ({str(round(r.share,1)).replace('.',',')} %)" for r in g.itertuples())+' |')
open(SC+'/top.md','w').write('| Рынок | Три страницы с наибольшей долей объёма |\n|---|---|\n'+'\n'.join(top))
print(S.to_string())
