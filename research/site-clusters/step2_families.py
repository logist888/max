"""Шаг 2. Лексические семейства внутри листа (страницы): жадное покрытие по доле фраз, усреднённой по рынкам (равный вес рынков)."""
import pandas as pd,numpy as np,re,sys,json
from sklearn.feature_extraction.text import CountVectorizer
import scipy.sparse as sp
SC=sys.argv[1]
P=pd.read_parquet(SC+'/pm.parquet')
MK=sorted(P.source_region.unique());mi={m:i for i,m in enumerate(MK)}
STOP=set('the of and for in to a an is are on at by with from or how what who when where why does do near me my i it as be can vs'.split())
def stem(w):
    if w.endswith('ies') and len(w)>4:return w[:-3]+'y'
    if w.endswith('s') and not w.endswith('ss') and len(w)>3:return w[:-1]
    return w
tok=lambda s:[stem(w) for w in re.findall(r"[a-z0-9']+",s) if len(w)>2 and w not in STOP and not w.isdigit()]
MINLEAF=300;K=8;MINSHARE=0.03;MINM=30;MAXSHARE=0.6
fam={}   # (leaf)-> list of tokens
assign=pd.Series('',index=P.index,dtype=object)
U=P.drop_duplicates('phrase_en')[['phrase_en','leaf']]
pm_idx=P.groupby('phrase_en').indices
out_rows=[]
for leaf,sub in U.groupby('leaf'):
    if sub.shape[0]<MINLEAF or not re.match(r'^[QN]\d',leaf):continue
    ph=sub.phrase_en.values
    cv=CountVectorizer(tokenizer=lambda s:s.split(),preprocessor=lambda s:' '.join(tok(s)),token_pattern=None,ngram_range=(1,2),binary=True,min_df=max(5,int(0.003*len(ph))))
    try:X=cv.fit_transform(ph).tocsr()
    except ValueError:continue
    if X.shape[1]==0:continue
    # принадлежность фразы рынкам
    rows=[];cols=[]
    sel=P[P.leaf==leaf][['phrase_en','source_region']]
    pos={p:i for i,p in enumerate(ph)}
    rows=sel.phrase_en.map(pos).values;cols=sel.source_region.map(mi).values
    PM=sp.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(ph),len(MK)));PM.data[:]=1
    nm=np.asarray(PM.sum(0)).ravel();ok=nm>=MINM
    if ok.sum()==0:ok=nm>0
    alive=np.ones(len(ph),bool);picked=[]
    vocab=np.array(cv.get_feature_names_out())
    for _ in range(K):
        Xa=sp.diags(alive.astype(float))@X
        S=(PM.T@Xa)                       # рынок × токен: число живых фраз с токеном
        S=np.asarray(S.todense()) if S.shape[1]<4000 else S.toarray()
        den=np.maximum(nm,1)[:,None]
        share=(S/den)[ok].mean(0)
        share=np.where(share>MAXSHARE,0,share)
        j=int(share.argmax())
        if share[j]<MINSHARE:break
        picked.append(vocab[j]);alive&=~(X[:,j].toarray().ravel()>0)
    if not picked:continue
    fam[leaf]=picked
json.dump(fam,open(SC+'/families.json','w'),ensure_ascii=False,indent=0)
print(len(fam),'листьев с семействами',sum(len(v) for v in fam.values()),'семейств')
