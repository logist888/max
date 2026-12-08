import pandas as pd,json,sys
SC,OUT=sys.argv[1:3]
P=pd.read_pickle(SC+'/seo_pages_df.pkl');C=pd.read_pickle(SC+'/seo_clusters_df.pkl')
EN=json.load(open('docs/site-tree/names-en.json'))
P=P.copy()
keep=['code','name_en','type','indexable','branch_en','url','parent_hub','h1','title','title_len','meta_description','meta_len','schema','text_words_min','text_words_max','h2','primary_keyword','primary_vol_13','primary_vol_ru','secondary_keywords','secondary_vols','faq','term_profile','links_to','flags','entity_examples','phrases_total','phrases_usable']
Cc=C[['cluster','page','family','use_as','h2_suggested','keywords','vol_13','family_mentions_at_mid','phrases','tier','quality']].copy()
Cc['phrases']=Cc.phrases.astype(int)
tpl=open('research/site-clusters/tpl_seo.html').read()
d={'pages':json.loads(P[keep].to_json(orient='records')),'clusters':json.loads(Cc.to_json(orient='records'))}
open(OUT,'w').write(tpl.replace('/*DATA*/null',json.dumps(d,ensure_ascii=False,separators=(',',':'))))
import os;print(os.path.getsize(OUT))
