"""Шаг 1. Объёмы по паре (рынок, фраза) и разметка листа (дерево сайта docs/33, разметка docs/37).
Правило объёма: внутри (рынок, фраза, поисковый рынок, поисковик) берётся максимум по строкам (без двойного счёта по файлам),
затем суммируется по поисковым рынкам. Не-RU: Google Ahrefs. RU: keys.so, Яндекс — основной, Google — отдельно.
UK «unspecified vendor» (12 787 строк) в объёмы не входит: поставщик неизвестен, метрику смешивать нельзя."""
import pandas as pd,glob,sys
SC=sys.argv[1]
R=pd.read_parquet(SC+'/all_rows.parquet')
R['search_market']=R.search_market.fillna('')
R=R[R.volume_metric!='vendor_unspecified']
g=R.groupby(['source_region','phrase_en','search_market','engine'],sort=False).agg(v=('volume','max'),obs=('obs','sum')).reset_index()
g['y']=((g.source_region=='RU')&(g.engine=='Yandex'))
g['gg']=((g.source_region=='RU')&(g.engine=='Google'))
g['va']=g.v.where(g.source_region!='RU',0)
g['vy']=g.v.where(g.y,0); g['vgr']=g.v.where(g.gg,0)
P=g.groupby(['source_region','phrase_en'],sort=False).agg(va=('va','sum'),vy=('vy','sum'),vg=('vgr','sum'),obs=('obs','sum')).reset_index()
P['v']=P.va.where(P.source_region!='RU',P.vy)   # основной показатель рынка
# фразы, которые есть только в UK-«unspecified»: сохраняем присутствие с нулевым объёмом
R0=pd.read_parquet(SC+'/all_rows.parquet',columns=['source_region','phrase_en','volume_metric'])
u=R0[R0.volume_metric=='vendor_unspecified'][['source_region','phrase_en']].drop_duplicates()
u=u.merge(P[['source_region','phrase_en']],how='left',indicator=True);u=u[u._merge=='left_only'].drop(columns='_merge')
for c in ['va','vy','vg','obs','v']:u[c]=0.0
P=pd.concat([P,u],ignore_index=True)
M=pd.read_parquet('data/ontology-semantics/phrase_markup.parquet',columns=['phrase_en','leaf','source','conf','rule_id'])
P=P.merge(M,on='phrase_en',how='left')
print(P.shape,P.leaf.isna().mean())
P.to_parquet(SC+'/pm.parquet');print(P.groupby('source_region').agg(n=('v','size'),v=('v','sum')).to_string())
