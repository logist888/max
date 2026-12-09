"""Аудит сгенерированного сайта на соответствие правилам docs/42. Запуск: audit_site.py <scratch> <каталог сайта> <отчёт.csv>"""
import sys,re,json,html,posixpath
from pathlib import Path
import pandas as pd
from html.parser import HTMLParser
SC,SITE,OUTCSV=sys.argv[1],Path(sys.argv[2]),sys.argv[3]
P=pd.read_pickle(SC+'/seo_pages_df.pkl').set_index('url',drop=False)
class H(HTMLParser):
    def __init__(s):
        super().__init__();s.h1=[];s.h2=[];s.h3=[];s.links=[];s.ld=[];s.cur=None;s.buf='';s.title='';s.meta={};s.canon='';s.robots='';s.ldbuf=None;s.text=[];s.inart=False;s.arthtml='';s.skip=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in('h1','h2','h3','title'):s.cur=t;s.buf=''
        if t=='meta' and a.get('name'):s.meta[a['name']]=a.get('content','')
        if t=='link' and a.get('rel')=='canonical':s.canon=a['href']
        if t=='a' and a.get('href'):s.links.append((a['href'],s.inart))
        if t=='script' and a.get('type')=='application/ld+json':s.ldbuf=''
        if t=='article':s.inart=True
        if t=='table':s.skip+=1
    def handle_endtag(s,t):
        if t=='table':s.skip-=1
        if t==s.cur:
            {'h1':s.h1,'h2':s.h2,'h3':s.h3}.get(t,[]).append(s.buf.strip()) if t!='title' else setattr(s,'title',s.buf.strip());s.cur=None
        if t=='script' and s.ldbuf is not None:s.ld.append(s.ldbuf);s.ldbuf=None
        if t=='article':s.inart=False
    def handle_data(s,d):
        if s.cur:s.buf+=d
        if s.ldbuf is not None:s.ldbuf+=d
        elif s.inart and not s.skip:s.text.append(d)
def words(t):return len(re.findall(r"[A-Za-z0-9’'£$€-]+",t))
TABLE=re.compile(r'<table.*?</table>',re.S)
files=sorted(SITE.rglob('index.html'));rows=[];allurls=set()
for f in files:allurls.add('/'+str(f.parent.relative_to(SITE)).replace('.','')+('/' if str(f.parent.relative_to(SITE))!='.' else ''))
allurls={u.replace('//','/') for u in allurls};allurls.add('/')
sm=set()
for x in SITE.glob('sitemap-*.xml'):sm|=set(re.findall(r'<loc>https://[^/]+(/[^<]*)</loc>',x.read_text()))
inbound={}
parsed={}
for f in files:
    url='/'+str(f.parent.relative_to(SITE))+'/';url=url.replace('/./','/')
    raw=f.read_text(encoding='utf-8');h=H();h.feed(TABLE.sub('',raw)) if False else h.feed(raw);parsed[url]=h
    for href,_ in h.links:
        if href.startswith(('http','#','mailto')):continue
        tgt=posixpath.normpath(posixpath.join(posixpath.dirname(url.rstrip('/')+'/index.html'),href));tgt=tgt.replace('/index.html','/') if tgt.endswith('/index.html') else tgt
        if not tgt.endswith('/') and '.' not in tgt.split('/')[-1]:tgt+='/'
        inbound.setdefault(tgt,set()).add(url)
def add(url,chk,sev,msg):rows.append(dict(url=url,check=chk,severity=sev,detail=msg))
for url,h in parsed.items():
    body=' '.join(h.text);w=words(body);robots=h.meta.get('robots','');desc=h.meta.get('description','')
    kind=re.search(r'data-kind="(\w[\w-]*)"',(SITE/url.strip('/')/'index.html').read_text() if url!='/' else (SITE/'index.html').read_text()).group(1)
    typ=re.search(r'data-type="(\w*)"',(SITE/url.strip('/')/'index.html').read_text() if url!='/' else (SITE/'index.html').read_text()).group(1)
    idx=robots.startswith('index')
    if len(h.title)>60:add(url,'title<=60','high',f'{len(h.title)}')
    if len(h.title)<10:add(url,'title>=10','medium',f'{len(h.title)}')
    if len(desc)>155:add(url,'meta<=155','high',f'{len(desc)}')
    if len(desc)<50:add(url,'meta>=50','medium',f'{len(desc)}')
    if len(h.h1)!=1:add(url,'one_h1','high',str(len(h.h1)))
    if not h.canon.endswith(url):add(url,'canonical','high',h.canon)
    if len(set(x.lower() for x in h.h2))!=len(h.h2):add(url,'dup_h2','medium','duplicate H2')
    lds=[]
    for l in h.ld:
        try:lds.append(json.loads(l))
        except Exception as e:add(url,'jsonld_valid','high',str(e))
    if not any(x.get('@type')=='BreadcrumbList' for x in lds) and url!='/':add(url,'breadcrumb_ld','medium','нет BreadcrumbList')
    if not lds:add(url,'jsonld_present','high','нет JSON-LD')
    exp=None
    if kind=='leaf':
        r=P.loc[url] if url in P.index else None
        if r is None:add(url,'template_found','high','нет шаблона');continue
        want=r.indexable.startswith('index')
        if want!=idx:add(url,'robots_matches_template','high',f'шаблон={r.indexable}, страница={robots}')
        if want:
            if w<r.text_words_min:add(url,'words_min','high',f'{w}<{r.text_words_min}')
            if w>r.text_words_max:add(url,'words_max','medium',f'{w}>{r.text_words_max}')
            tmpl=[x for x in list(r.h2)];miss=[x for x in tmpl if x not in h.h2 and not x.startswith('{')]
            if miss:add(url,'h2_from_template','medium','нет: '+'; '.join(miss[:4]))
            pk=(r.primary_keyword or '').lower()
            if pk and '{' not in pk:
                first=' '.join(body.split()[:100]).lower();toks=[t for t in re.findall(r'[a-z]+',pk) if len(t)>3]
                hit=sum(t[:5] in first for t in toks)
                if toks and hit<max(1,len(toks)//2):add(url,'keyword_in_first_100','medium',f'«{pk}»')
                if toks and not any(t[:5] in (h.h1[0].lower() if h.h1 else '') for t in toks):add(url,'keyword_in_h1','low',f'«{pk}»')
                if body.lower().count(pk)/max(w,1)>0.015:add(url,'density_max','medium','>1.5 %')
            ni=sum(1 for hr,ia in h.links if ia);
            if ni<3:add(url,'links_in_body>=3','low',str(ni))
            if len(h.links)<8:add(url,'links_total>=8','low',str(len(h.links)))
            if 'Questions people ask' in list(r.h2) and 'Questions people ask' not in h.h2:add(url,'faq_present','medium','нет FAQ')
            if typ=='GUIDE' and not any(x.get('@type')=='Article' for x in lds):add(url,'schema_type','high','нет Article')
            if typ=='CAT' and not any(x.get('@type')=='CollectionPage' for x in lds):add(url,'schema_type','high','нет CollectionPage')
            if 'Sources and last update' not in h.h2:add(url,'source_date_block','high','нет блока источника и даты')
            nums=re.findall(r'\b\d[\d,.%]*\b',body.split('Sources and last update')[0])
            if nums and typ in('GUIDE','CAT','CARD'):add(url,'numeric_claims_review','low','числа в тексте: '+', '.join(nums[:6]))
            if url not in sm:add(url,'in_sitemap','high','нет в sitemap')
        else:
            if url in sm:add(url,'noindex_not_in_sitemap','high','noindex в sitemap')
    elif kind=='entity':
        if w<180:add(url,'words_min_entity','medium',str(w))
        if 'Sources and last update' not in h.h2:add(url,'source_date_block','high','нет блока')
        if url not in sm:add(url,'in_sitemap','high','нет в sitemap')
        if not any(x.get('@type')=='FAQPage' for x in lds):add(url,'faq_ld','medium','нет FAQPage')
    if idx and kind in('leaf','entity','hub') and not inbound.get(url):add(url,'orphan','high','нет входящих ссылок')
    for hr,_ in h.links:
        if hr.startswith(('http','#')):continue
        tgt=posixpath.normpath(posixpath.join(posixpath.dirname(url.rstrip('/')+'/index.html'),hr))
        tgt=tgt[:-10] if tgt.endswith('/index.html') else tgt
        tgt=(tgt+'/') if not tgt.endswith('/') else tgt
        if tgt not in allurls:add(url,'broken_link','high',hr)
    if re.search(r'\b(lorem|TODO|TBD|\{entity\}|\{item\})',body,re.I):add(url,'placeholder_left','high','остался шаблонный маркер')
    if re.search(r'\b(guaranteed (admission|visa|job|offer)|best in the world|#1|100 ?% (success|chance))\b',body,re.I):add(url,'claims','medium','абсолютное обещание')
# дубли title/meta
tt={}
for url,h in parsed.items():tt.setdefault(h.title,[]).append(url)
for t,us in tt.items():
    if len(us)>1:
        for u in us:add(u,'dup_title','high',f'{len(us)} страниц с одним title')
dd={}
for url,h in parsed.items():dd.setdefault(h.meta.get('description',''),[]).append(url)
for t,us in dd.items():
    if len(us)>1:
        for u in us:add(u,'dup_meta','medium',f'{len(us)} страниц')
df=pd.DataFrame(rows,columns=['url','check','severity','detail']);df.to_csv(OUTCSV,index=False)
n=len(parsed);bad=df.url.nunique() if len(df) else 0
print(f'страниц {n}; страниц с нарушениями {bad}; нарушений {len(df)}');
if len(df):print(df.groupby(['severity','check']).size().to_string())
