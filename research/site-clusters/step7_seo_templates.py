"""Шаг 7. SEO-шаблоны страниц и кластеров (английский, универсальное дерево v3.0). Запуск: python3 step7_seo_templates.py <scratch>"""
import pandas as pd,numpy as np,json,re,sys,os,math
from collections import Counter
SC=sys.argv[1];OUT='data/seo-templates';os.makedirs(OUT,exist_ok=True)
U=json.load(open('docs/site-tree/unified.json'));EN=json.load(open('docs/site-tree/names-en.json'))
G=pd.read_pickle(SC+'/seo_phr.pkl');CL=pd.read_pickle(SC+'/C.pkl')
BRAND='MainExperts'
RULES={ # индексируемость и длина — по docs/33; длины текста — ориентир автора
 'CAT':dict(idx=True,lo=350,hi=600,schema='CollectionPage+ItemList+BreadcrumbList'),
 'CARD':dict(idx=True,lo=300,hi=500,schema='by entity: EducationalOrganization | EducationalOccupationalProgram | Course | Occupation | Event; + BreadcrumbList'),
 'GUIDE':dict(idx=True,lo=900,hi=1500,schema='Article+BreadcrumbList (+FAQPage if 3+ questions)'),
 'HAND':dict(idx=True,lo=120,hi=250,schema='WebPage+potentialAction+BreadcrumbList'),
 'REG':dict(idx=False,lo=60,hi=150,schema='WebApplication'),'CHECK':dict(idx=False,lo=60,hi=150,schema='WebApplication'),
 'CALC':dict(idx=False,lo=60,hi=150,schema='WebApplication'),'CMP':dict(idx=False,lo=60,hi=150,schema='WebApplication'),
 'FLOW':dict(idx=False,lo=60,hi=150,schema='WebApplication'),'PLAN':dict(idx=False,lo=60,hi=150,schema='WebApplication'),'TRACK':dict(idx=False,lo=60,hi=150,schema='WebApplication')}
SCHEMA_CARD=[('institution|school|kindergarten|centre|campus','EducationalOrganization'),('programme|course|curriculum','EducationalOccupationalProgram'),('profession|occupation|job','Occupation'),('exam|test|olympiad|session|open day|event|deadline','Event')]
STOP=set('the of and for in to a an is are on at by with from or how what who when where why does do near me my i it as be can vs'.split())
def stem(w):
    if w.endswith('ies') and len(w)>4:return w[:-3]+'y'
    if w.endswith('s') and not w.endswith('ss') and len(w)>3:return w[:-1]
    return w
def toks(s):return [stem(w) for w in re.findall(r"[a-z0-9']+",s) if len(w)>2 and w not in STOP and not w.isdigit()]
def cap(s):return s[:1].upper()+s[1:]
def fit(s,n):return s if len(s)<=n else None
Q=re.compile(r'^(how|what|when|can|do|does|is|are|which|why|where|who|should|will)\b')
LV={l['code']:l for l in U['leaves']};BR={b['code']:b for b in U['branches']}
ok=G[G.conf!='low']
VOL=G.set_index(['cid','phrase_en'])[['a13','ru']].groupby(level=[0,1]).sum()
VP=G.set_index(['page','phrase_en'])[['a13','ru']].groupby(level=[0,1]).sum()
SURF={}
for ph in G.phrase_en.sample(min(len(G),400000),random_state=1):
    for w in re.findall(r"[a-z0-9']+",ph):
        k=stem(w);SURF.setdefault(k,Counter())[w]+=1
def surf(t):return ' '.join(SURF[x].most_common(1)[0][0] if x in SURF else x for x in t.split())
pages=[];clus=[]
for l in U['leaves']:
    c=l['code'];t=l['type'];e=EN['leaves'][c];R=RULES[t];n=e['n'];nl=n[0].lower()+n[1:]
    sch=R['schema']
    if t=='CARD':
        for pat,s in SCHEMA_CARD:
            if re.search(pat,n.lower()):sch=s+'+BreadcrumbList';break
    g=ok[ok.page==c]
    gp=G[G.page==c]
    flags=[]
    if not len(gp):flags.append('no_queries')
    elif not len(g):flags.append('only_low_confidence')
    # ключи
    g=g[g.phrase_en.str.split().str.len().between(1,7)].sort_values('w',ascending=False)
    ent=(t=='CARD')
    pk=None;sec=[]
    if len(g):
        if ent:
            fam=[x for x in CL[(CL.scope=='ALL')&(CL.leaf==c)].sort_values('score',ascending=False).fam if x not in('(другое)','(все)')]
            pk=('{entity} '+fam[0]) if fam else '{entity}'
            sec=[('{entity} '+f) for f in fam[1:8]]
        else:
            top=g.head(60);pk=top.iloc[0].phrase_en
            seen={pk};sec=[]
            for r in top.iloc[1:].itertuples():
                if len(sec)>=10:break
                if r.phrase_en in seen:continue
                sec.append(r.phrase_en);seen.add(r.phrase_en)
    kwv={}
    for k in ([pk] if pk else [])+sec:
        if k and '{entity}' not in k:
            kwv[k]=(int(VP.a13.get((c,k),0)),int(VP.ru.get((c,k),0)))
    # FAQ
    fq=g[g.phrase_en.str.match(Q)&(g.phrase_en.str.split().str.len()>=3)].head(5).phrase_en.tolist() if len(g) else []
    # профиль терминов
    prof=[]
    if len(g) and not ent:
        pool=g.head(400);W=pool.w.values;tk=[set(toks(p)) for p in pool.phrase_en];bg=[set(zip(*(lambda x:(x,x[1:]))(toks(p)))) for p in pool.phrase_en]
        cnt=Counter()
        for w,s,b in zip(W,tk,bg):
            for x in s:cnt[x]+=w
            for x in b:cnt[' '.join(x)]+=w
        tot=W.sum()
        for term,v in cnt.most_common(12):prof.append((surf(term),round(float(v/tot),3)))
    mid=(R['lo']+R['hi'])//2
    pt=[];
    for term,cov in prof:
        dens=min(0.015,0.003+0.012*cov) if R['idx'] else 0
        pt.append({'term':term,'coverage':cov,'density_pct':round(dens*100,2),'mentions_at_mid':int(round(mid*dens))})
    # title / description
    named=(not ent) and R['idx'] and len(g)>=20 and prof and prof[0][1]<0.12
    examples=[]
    if named:
        examples=[pk]+sec[:9] if pk else sec[:10];pk='{item}';sec=[];flags.append('named_items')
    kw=pk if pk and '{entity}' not in (pk or '') and pk!='{item}' else None
    H1=('{entity}: '+nl) if ent else (('{item}: '+nl) if named else n)
    base={'CAT':f"{{kw}} — compare and filter | {BRAND}",'CARD':f"{{entity}} — {n} | {BRAND}",'GUIDE':f"{{kw}}: rules and what to check | {BRAND}",'HAND':f"{n}: official route | {BRAND}"}.get(t,f"{n} | {BRAND}")
    title=base.replace('{kw}',cap(kw) if kw else n)
    if named:title=f"{{item}} — {nl} | {BRAND}"
    if t in('CAT','GUIDE') and kw and len(title.replace('{entity}',''))>60:title=f"{n} | {BRAND}"
    blocks=EN['leaves'][c]['b']
    desc={'CAT':f"Browse and filter {nl}. {cap(e['r'])}. Every item shows its source and date.",
          'CARD':f"{n} for {{entity}}: {', '.join(b.lower() for b in blocks[:3])}. Each fact shows its source and date.",
          'GUIDE':(f"{{item}}: {e['a'].lower()}. You get {e['r']}. Each fact shows its source and date." if named else f"{e['a']}. You get {e['r']}. Each rule shows its source and date."),
          'HAND':f"{e['a']} through the official route: what to prepare and where to go. Source and date shown."}.get(t,f"{e['a']}: {e['r']}.")
    desc=re.sub(r'\s+',' ',desc.replace('..','.'))
    if len(desc)>155:desc=desc[:152].rsplit(' ',1)[0]+'…'
    if len(title.replace('{entity}','Entity').replace('{item}','Item'))>60:
        t2=title.replace(' | '+BRAND,'')
        title=t2 if len(t2.replace('{entity}','Entity').replace('{item}','Item'))<=60 else (t2[:57].rsplit(' ',1)[0]+'…')
        flags.append('title_shortened')
    sibs=[x['code'] for x in U['leaves'] if x['branch']==l['branch'] and x['code']!=c][:4]
    parent='/'.join(l['url'].strip('/').split('/')[:2]);parent='/'+parent+'/'
    pages.append(dict(code=c,type=t,indexable='index,follow' if R['idx'] else 'noindex,follow',section=l['section'],branch=l['branch'],branch_en=EN['br'][l['branch']]['n'],url=l['url'],
        name_en=n,h1=H1,title=title,title_len=len(title.replace('{entity}','Entity').replace('{item}','Item')),meta_description=desc,meta_len=len(desc.replace('{entity}','Entity').replace('{item}','Item')),
        schema=sch,text_words_min=R['lo'],text_words_max=R['hi'],h2=blocks+(['Questions people ask'] if len(fq)>=3 and R['idx'] else [])+(['Sources and last update'] if R['idx'] else []),
        primary_keyword=pk or '',primary_vol_13=kwv.get(pk,(0,0))[0] if pk else 0,primary_vol_ru=kwv.get(pk,(0,0))[1] if pk else 0,
        secondary_keywords=sec,secondary_vols=[kwv.get(k,(0,0)) for k in sec],faq=fq,term_profile=pt,
        parent_hub=parent,links_to=[LV[s]['url'] for s in sibs],entity_examples=examples,flags=flags,phrases_total=int(len(gp)),phrases_usable=int(len(g))))
P=pd.DataFrame(pages)
# кластеры
cl=CL[(CL.scope=='ALL')&CL.status.isin(['page','page_weak'])].copy()
for r in cl.itertuples():
    c=r.leaf;t=LV[c]['type'];R=RULES[t];e=EN['leaves'][c];n=e['n'];mid=(R['lo']+R['hi'])//2
    g=ok[(ok.cid==r.cid)].sort_values('w',ascending=False)
    kws=[p for p in g.phrase_en.head(60) if 1<=len(p.split())<=7][:10]
    fam=r.fam;famlab={'(другое)':'general','(все)':'general'}.get(fam,fam)
    use='facet or tab of the entity page' if t=='CARD' else ('H2 section' if fam not in('(другое)','(все)') else 'page-level keywords')
    h2='' if famlab=='general' else (cap(famlab)+' — '+e['n'].lower() if t!='CARD' else cap(famlab))
    share=r.phrases/max(cl[cl.leaf==c].phrases.sum(),1)
    dens=0 if not R['idx'] else min(0.015,0.003+0.012*share)
    clus.append(dict(cluster=r.cid,page=c,page_name=n,type=t,family=fam,use_as=use,h2_suggested=h2,keywords=kws,
        vol_13=[int(VOL.a13.get((r.cid,k),0)) for k in kws],vol_ru=[int(VOL.ru.get((r.cid,k),0)) for k in kws],
        family_term_density_pct=round(dens*100,2),family_mentions_at_mid=int(round(mid*dens)) if famlab!='general' else 0,
        phrases=int(r.phrases),tier=r.tier,low_share=round(float(r.low),2),status=r.status,
        quality='weak: verify keywords by hand' if (r.status=='page_weak' or not kws) else 'ok'))
C=pd.DataFrame(clus)
P.to_pickle(SC+'/seo_pages_df.pkl');C.to_pickle(SC+'/seo_clusters_df.pkl')
P.to_json(OUT+'/page_templates.json',orient='records',force_ascii=False,indent=1)
C.to_json(OUT+'/cluster_templates.json',orient='records',force_ascii=False,indent=1)
j=lambda x:' | '.join(map(str,x))
Pc=P.copy()
for k in ['h2','secondary_keywords','faq','links_to','flags','entity_examples']:Pc[k]=Pc[k].map(j)
Pc['secondary_vols']=Pc.secondary_vols.map(lambda v:' | '.join(f'{a}/{b}' for a,b in v))
Pc['term_profile']=Pc.term_profile.map(lambda v:' | '.join(f"{x['term']} {x['coverage']} {x['density_pct']}% x{x['mentions_at_mid']}" for x in v))
Pc.to_csv(OUT+'/page_templates.csv',index=False,encoding='utf-8-sig')
Cc=C.copy();Cc['keywords']=Cc.keywords.map(j);Cc['vol_13']=Cc.vol_13.map(j);Cc['vol_ru']=Cc.vol_ru.map(j)
Cc.to_csv(OUT+'/cluster_templates.csv',index=False,encoding='utf-8-sig')
print(len(P),len(C),P['flags'].map(len).gt(0).sum(),(P.title_len>60).sum(),(P.meta_len>155).sum())
