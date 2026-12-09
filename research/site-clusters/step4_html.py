"""Шаг 4. Автономная HTML-страница: python3 step4_html.py <scratch> <выход.html>"""
import pandas as pd,numpy as np,json,sys
SC,OUT=sys.argv[1:3]
C=pd.read_pickle(SC+'/C.pkl')
T=json.load(open('docs/site-tree/unified.json'))
MK=['ALL']+sorted(set(C.scope)-{'ALL'})
meta=C.drop_duplicates('cid')[['cid','leaf','fam','page_name']]
cidx={c:i for i,c in enumerate(meta.cid)}
TI={'ВЧ':0,'СЧ':1,'НЧ':2,'без частоты':3,'—':4}
ST={'page':0,'page_weak':1,'out':2,'nav':3,'undef':4,'new':5}
rows={}
for sc in MK:
    c=C[C.scope==sc];r=[]
    for x in c.itertuples():
        tq=[[a,b,{'high':2,'medium':1,'low':0}.get(k,0)] for a,b,k in (x.top if isinstance(x.top,list) else [])[:10]]
        r.append([cidx[x.cid],int(x.phrases),round(float(x.vol)),round(float(x.share),4),TI[x.tier],round(float(x.low),2),int(x.n_hf),int(x.n_mf),int(x.n_lf),int(x.n_0),ST[x.status],tq]+([round(float(x.ru_y))] if sc=='ALL' else []))
    rows[sc]=r
tree=[{'s':s['slug'],'n':s['name'],'b':[{'c':b['code'],'n':b['name'],'l':[{'c':l['code'],'n':l['name'],'u':l['url'],'t':l['type']} for l in T['leaves'] if l['branch']==b['code']]} for b in T['branches'] if b['section']==s['slug']]} for s in T['sections']]
NT={'OUT.GEN':'Вне образования: прочее','OUT.PLACE':'Вне образования: место, город, погода','OUT.SPORT':'Вне образования: спорт','OUT.BRAND':'Вне образования: символика и товары','OUT.ADMIN':'Вне образования: налоги, документы, медицина','OUT.TEACH':'Вне охвата: методика и материалы для педагога','NAV':'Вход в сервис: логин, кабинет, портал','UNK':'Не определено: связь с образованием возможна, лист выбрать нельзя'}
D={'meta':[[r.cid,r.leaf,r.fam,r.page_name] for r in meta.itertuples()],'rows':rows,'tree':tree,'nt':NT,'mk':MK}
tpl=open('research/site-clusters/tpl.html').read()
open(OUT,'w').write(tpl.replace('/*DATA*/null',json.dumps(D,ensure_ascii=False,separators=(',',':'))))
import os;print(os.path.getsize(OUT))
