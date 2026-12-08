"""Шаг 6. Ключевые данные для SEO-шаблонов: страница и кластер -> запросы (conf>=medium), объём мира, профиль терминов.
Выход: <scratch>/seo_pages.pkl, <scratch>/seo_clusters.pkl"""
import pandas as pd,numpy as np,re,sys,json
SC=sys.argv[1]
Q=pd.read_parquet('data/site-clusters/queries_full.parquet',columns=['source_region','phrase_en','page','cid','status','conf','v'])
Q=Q[Q.status.isin(['page','page_weak'])]
Q['ru']=np.where(Q.source_region=='RU',Q.v,0.0);Q['a13']=np.where(Q.source_region!='RU',Q.v,0.0)
G=Q.groupby(['page','cid','phrase_en'],sort=False).agg(a13=('a13','sum'),ru=('ru','sum'),conf=('conf','first'),nm=('source_region','nunique')).reset_index()
G['w']=1+np.log10(1+G.a13+G.ru)
M=pd.read_parquet('data/ontology-semantics/phrase_markup.parquet',columns=['phrase_en','rule_id'])
G=G.merge(M.drop_duplicates('phrase_en'),on='phrase_en',how='left')
ENT={'INSTITUTION','SCHOOL_NAME','CHILD_ENTITY'}
G['ent']=G.rule_id.isin(ENT)
G.to_pickle(SC+'/seo_phr.pkl')
ent=G.groupby('page').ent.mean();print((ent>=0.4).sum(),'страниц-сущностей (>=40 % названий)')
print(G.shape, (G.conf!='low').mean())
