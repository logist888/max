"""Генератор демонстрационного сайта по SEO-шаблонам (docs/42). Запуск: python3 build_site.py <scratch> <выход>.
Все данные организаций, программ и людей вымышлены (research/ontology-v4/app/catalog.py). Реальны только названия стран и городов."""
import json,re,os,sys,html,posixpath,shutil,glob
from pathlib import Path
import pandas as pd
sys.path.insert(0,'research/ontology-v4/app');import catalog
SC=sys.argv[1];OUT=Path(sys.argv[2]);BASE='https://demo.mainexperts.invalid';BRAND='MainExperts';DATE='2026-12-08';DATE_H='8 December 2026'
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir(parents=True)
P=pd.read_pickle(SC+'/seo_pages_df.pkl').set_index('code',drop=False)
U=json.load(open('docs/site-tree/unified.json'));EN=json.load(open('docs/site-tree/names-en.json'))
LV={l['code']:l for l in U['leaves']};BRN={b['code']:b for b in U['branches']};SEC={s['slug']:s for s in U['sections']}
T={}
for f in glob.glob(SC+'/wr/out_*.json'):T.update(json.load(open(f)))
if not T:T=json.load(open('data/site-demo-texts.json'))
CAT=catalog.build();UN={u['id']:u for u in CAT['unis']};PR={p['id']:p for p in CAT['progs']}
CUR={'UK':'GBP','US':'USD','CA':'CAD','DE':'EUR','AE':'AED','SG':'SGD','AU':'AUD','FR':'EUR'}
esc=html.escape
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
PAGES=[]  # реестр: url,title,desc,robots,type,kind,section,words
def rel(src,dst):return posixpath.relpath(dst.rstrip('/')+'/index.html' if dst!='/' else '/index.html',start=src.rstrip('/') or '/')
def a(src,dst,text,cls=''):return f'<a href="{rel(src,dst)}"{(" class=%r"%cls).replace(chr(39),chr(34)) if cls else ""}>{esc(text)}</a>'
def short(s,n,ell=True):
    if len(s)<=n:return s
    return s[:n-1].rsplit(' ',1)[0]+('…' if ell else '')
SECTIONS=U['sections']
def nav(url):
    return ''.join(f'<a href="{rel(url,"/"+s["slug"]+"/")}">{esc(EN["br"]["SEC:"+s["slug"]]["n"])}</a>' for s in SECTIONS)
def layout(url,title,desc,robots,h1,article,crumbs,jsonld,kind,typ='',related=''):
    assert len(title)<=60 or kind=='entity-long',(url,title)
    css=rel(url,'/assets/style.css').replace('/index.html','')
    css=posixpath.relpath('/assets/style.css',start=url.rstrip('/') or '/')
    js=posixpath.relpath('/assets/search.js',start=url.rstrip('/') or '/')
    home=rel(url,'/')
    bc=''.join((f'<a href="{rel(url,u)}">{esc(t)}</a> › ' if u else f'<span>{esc(t)}</span>') for t,u in crumbs)
    ld=''.join(f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script>' for j in jsonld)
    srch=posixpath.relpath('/search/index.html',start=url.rstrip('/') or '/')
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="{robots}">
<link rel="canonical" href="{BASE}{url}"><link rel="stylesheet" href="{css}">{ld}</head>
<body data-kind="{kind}" data-type="{typ}"><div class="demo">Demonstration site. All organisations, programmes, people, figures and dates are fictional (demo). Not indexed.</div>
<header><a class="brand" href="{home}">{BRAND}</a><nav>{nav(url)}</nav><form action="{srch}" method="get"><input name="q" type="search" placeholder="Search" aria-label="Search"></form></header>
<div class="crumbs">{bc}</div>
<main><h1>{esc(h1)}</h1><article id="content">{article}{('<section class="rel">'+related+'</section>') if related else ''}</article></main>
<footer><div>{BRAND} · demonstration build {DATE_H}</div><div class="fl">{''.join(a(url,"/"+s["slug"]+"/",EN["br"]["SEC:"+s["slug"]]["n"]) for s in SECTIONS)}{a(url,"/about/","About this demo")}{''.join(a(url,"/"+g+"/",n) for g,n,_ in REG_HUBS)}</div></footer>
<script src="{js}"></script></body></html>'''
    p=OUT/url.strip('/');p.mkdir(parents=True,exist_ok=True);(p/'index.html').write_text(doc,encoding='utf-8')
def words(t):return len(re.findall(r"[A-Za-z0-9’'£$€-]+",re.sub(r'<[^>]+>',' ',re.sub(r'<table.*?</table>','',t,flags=re.S))))
def reg(url,title,desc,robots,typ,kind,section,h1,article):
    PAGES.append(dict(url=url,title=title,desc=desc,robots=robots,type=typ,kind=kind,section=section,h1=h1,words=words(article)))
def bcl(section=None,branch=None,leaf=None):
    c=[('Home','/')]
    if section:c.append((EN['br']['SEC:'+section]['n'],'/'+section+'/'))
    if branch:
        b=BRN[branch];c.append((EN['br'][branch]['n'],'/'+b['section']+'/'+b['slug']+'/'))
    if leaf:c.append((leaf,None))
    return c
def crumbs_leaf(l,name):
    b=BRN[l['branch']];return [('Home','/'),(EN['br']['SEC:'+l['section']]['n'],'/'+l['section']+'/'),(EN['br'][b['code']]['n'],'/'+b['section']+'/'+b['slug']+'/'),(name,None)]
def bread_ld(url,crumbs):
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':t,**({'item':BASE+u} if u else {})} for i,(t,u) in enumerate(crumbs)]}
SRC=f'<h2>Sources and last update</h2><p>Source: {BRAND} demonstration registry. Last updated {DATE_H}. All names, figures and dates on this site are fictional.</p>'
# ---------------- сущности ----------------
ENT={}   # url -> info
def money(c,v):return f'{CUR.get(c,"")} {v:,}'
def entities():
    for u in CAT['unis']:
        nm=u['name'].replace(' (demo)','');url=f'/institutions/{slug(nm)}/'
        ps=[PR[i] for i in u['progs']];lo=min(p['fee'] for p in ps);hi=max(p['fee'] for p in ps);nxt=min(p['dl'] for p in ps)
        ENT[u['id']]=dict(kind='institution',name=nm,url=url,u=u,ps=ps,lo=lo,hi=hi,nxt=nxt)
    for p in CAT['progs']:
        u=UN[p['uni']];nm=f"{p['name']} at {u['short']}";ENT[p['id']]=dict(kind='programme',name=nm,url=f"/programmes/{slug(nm)}/",p=p,u=u)
    for i,p in enumerate(CAT['profs']):ENT['R%d'%i]=dict(kind='profession',name=p['name'],url=f"/professions/{slug(p['name'])}/",p=p)
    for x in CAT['exams']:ENT[x['id']]=dict(kind='assessment',name=x['name'],url=f"/assessments/{slug(x['name'])}/",x=x)
    for v in CAT['events']:
        u=UN.get(v['uni']);nm=f"{v['title']} at {u['short']}" if u else v['title'];ENT[v['id']]=dict(kind='event',name=nm,url=f"/events/{slug(nm)}-{v['id'].lower()}/",v=v,u=u)
    for s in CAT['schools']:ENT[s['id']]=dict(kind='school',name=s['name'],url=f"/schools/{slug(s['name'])}/",s=s)
entities()
def table(rows,head=None):
    h=f'<thead><tr>{"".join(f"<th>{esc(x)}</th>" for x in head)}</tr></thead>' if head else ''
    return f'<table>{h}<tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' if isinstance(c,str) and c.startswith('<a') else f'<td>{esc(str(c))}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
def facts(rows):return '<table class="facts"><tbody>'+''.join(f'<tr><th scope="row">{esc(k)}</th><td>{v if str(v).startswith("<a") else esc(str(v))}</td></tr>' for k,v in rows)+'</tbody></table>'
def fmt_date(d):
    y,m,dd=d.split('-');mo=['January','February','March','April','May','June','July','August','September','October','November','December'][int(m)-1];return f'{int(dd)} {mo} {y}'
def entity_page(eid,e):
    url=e['url'];k=e['kind'];nm=e['name']
    if k=='institution':
        u=e['u'];title_t=f'{nm} — Institution profile';h1=f'{nm}: institution profile'
        rows=[('Name',nm),('Type',u['kind']),('Location',f"{u['city']}, {u['country']}"),('Size',u['size']),('Programmes listed',len(e['ps'])),('Fee range per year',f"{money(u['country'],e['lo'])} to {money(u['country'],e['hi'])}"),('Nearest deadline',fmt_date(e['nxt']))]
        pl=table([[f'<a href="{rel(url,PE[p["id"]]["url"])}">{esc(p["name"])}</a>',p['level'],p['fmt'],money(p['country'],p['fee']),fmt_date(p['dl'])] for p in e['ps']],['Programme','Level','Format','Fee per year','Deadline'])
        body=f'<p class="lead">{esc(nm)} is a {u["kind"].lower()} in {esc(u["city"])}, {esc(u["country"])}. This profile lists the verified identity of the institution and the programmes it offers in the demonstration registry.</p><h2>Identity and location</h2>{facts(rows)}<p>The registry holds {len(e["ps"])} programmes for {esc(nm)}, with yearly fees from {money(u["country"],e["lo"])} to {money(u["country"],e["hi"])} and the nearest application deadline on {fmt_date(e["nxt"])}. The size class is {u["size"].lower()}. Each figure carries a source and a check date at the end of this page, and it should be confirmed with the institution before an application is sent.</p><h2>Programmes offered</h2>{pl}<p>Open a programme to see its level, duration, format, entry requirement and deadline. Fees are shown per year in the currency of the country; the comparison tool on the programmes catalogue converts nothing, so compare fees only within one currency.</p>'
        faq=[(f'Where is {nm}?',f'{nm} is in {u["city"]}, {u["country"]}.'),(f'How many programmes does {nm} list here?',f'The demonstration registry lists {len(e["ps"])} programmes for {nm}.'),('How current is this profile?',f'It was last updated on {DATE_H}. The source is the {BRAND} demonstration registry, and every value is fictional.')]
        ld={'@context':'https://schema.org','@type':'EducationalOrganization','name':nm,'description':f'{nm}, {u["kind"].lower()} in {u["city"]}, {u["country"]} (demonstration data)','url':BASE+url,'address':{'@type':'PostalAddress','addressLocality':u['city'],'addressCountry':u['country']}}
        sec=['study']
    elif k=='school':
        s=e['s'];title_t=f'{nm} — School profile';h1=f'{nm}: school profile'
        rows=[('Name',nm),('Type',s['kind']),('Ages',s['ages']),('Location',f"{s['city']}, {s['country']}")]
        body=f'<p class="lead">{esc(nm)} is a {s["kind"].lower()} in {esc(s["city"])}, {esc(s["country"])}, for pupils aged {esc(s["ages"])}. This profile shows the identity and the basic facts held in the demonstration registry.</p><h2>Identity and location</h2>{facts(rows)}<p>Check the admission year, the catchment rules and the fees directly with the school before you plan a move. The school calendar, the cost and the statistics of this school are on separate pages linked from the school section of the site, each with its own source and date.</p><h2>How to use this profile</h2><p>Use the profile to confirm that the school you have found is the school you mean, then move to the cost, rating and calendar pages. If you compare several schools, keep the age range and the type in view, because a day school and a boarding school answer different needs. The registry does not rank schools on this page.</p>'
        faq=[(f'Where is {nm}?',f'{nm} is in {s["city"]}, {s["country"]}.'),(f'Which ages does {nm} serve?',f'The registry lists ages {s["ages"]}.'),('How current is this profile?',f'It was last updated on {DATE_H}; all values are fictional.')]
        ld={'@context':'https://schema.org','@type':'EducationalOrganization','name':nm,'description':f'{s["kind"]} in {s["city"]}, {s["country"]} (demonstration data)','url':BASE+url,'address':{'@type':'PostalAddress','addressLocality':s['city'],'addressCountry':s['country']}}
        sec=['study']
    elif k=='programme':
        p=e['p'];u=e['u'];title_t=f'{nm} — Programme profile';h1=f'{nm}: programme profile'
        rows=[('Programme',p['name']),('Provider',f'<a href="{rel(url,ENT[p["uni"]]["url"])}">{esc(u["name"].replace(" (demo)",""))}</a>'),('Level',p['level']),('Field',p['field']),('Duration',p['dur']),('Format',p['fmt']),('Fee per year',money(p['country'],p['fee'])),('Application deadline',fmt_date(p['dl'])),('Entry requirement',p['req'].replace(' (demo)','')),('Location',f"{p['city']}, {p['country']}")]
        same=[q for q in PR.values() if q['field']==p['field'] and q['id']!=p['id']][:4]
        body=f'<p class="lead">{esc(p["name"])} is a {p["level"].lower()} programme in {esc(p["field"].lower())} at {esc(u["short"])}, {esc(p["city"])}. This profile gives the duration, format, fee, deadline and entry requirement held in the demonstration registry.</p><h2>Programme facts</h2>{facts(rows)}<p>The programme runs for {esc(p["dur"])} and is delivered {esc(p["fmt"].lower())}. The yearly fee is {money(p["country"],p["fee"])}, and applications close on {fmt_date(p["dl"])}. The entry requirement reads: {esc(p["req"].replace(" (demo)",""))}. Confirm every value with the provider; the application fee and the visa costs are separate and are not part of this table.</p><h2>Similar programmes</h2>{table([[f"<a href=\"{rel(url,PE[q["id"]]["url"])}\">{esc(q["name"])} at {esc(UN[q["uni"]]["short"])}</a>",q["level"],money(q["country"],q["fee"]),fmt_date(q["dl"])] for q in same],["Programme","Level","Fee per year","Deadline"])}<p>Programmes in the same field are listed so that you can compare level, fee and deadline side by side. Fees are comparable only within one currency.</p>'
        faq=[(f'How long is {nm}?',f'The programme lasts {p["dur"]}.'),(f'What does {nm} cost?',f'The yearly fee in the registry is {money(p["country"],p["fee"])}; it is demonstration data.'),(f'When is the deadline for {nm}?',f'The application deadline is {fmt_date(p["dl"])}.')]
        ld={'@context':'https://schema.org','@type':'EducationalOccupationalProgram','name':p['name'],'description':f'{p["level"]} programme in {p["field"].lower()} (demonstration data)','url':BASE+url,'timeToComplete':p['dur'],'provider':{'@type':'EducationalOrganization','name':u['name'].replace(' (demo)','')},'offers':{'@type':'Offer','price':str(p['fee']),'priceCurrency':CUR.get(p['country'],'USD')}}
        sec='study'
        sec=['study']
    elif k=='profession':
        p=e['p'];title_t=f'{nm} — Profession content';h1=f'{nm}: profession content'
        pr=[q for q in PR.values() if q['field']==p['field']][:5]
        rows=[('Profession',nm),('Field',p['field']),('In short',p['about']),('Typical tasks','; '.join(p['tasks'])),('Usual route in',p['path']),('Demand signal',p['demand']+' (demo)')]
        body=f'<p class="lead">{esc(nm)}: {esc(p["about"].lower())}. This page describes the work, the usual route into it and the programmes in the registry that lead towards it.</p><h2>Type of work and required competencies</h2>{facts(rows)}<p>The work of a {esc(nm.lower())} typically includes the following tasks: {esc("; ".join(t.lower() for t in p["tasks"]))}. The usual route in is described as: {esc(p["path"].lower())}. The demand signal is a demonstration value and must not be read as a forecast. Licensing rules differ by country, so check the regulator in the country where you plan to work.</p><h2>Programmes towards this profession</h2>{table([[f"<a href=\"{rel(url,PE[q["id"]]["url"])}\">{esc(q["name"])} at {esc(UN[q["uni"]]["short"])}</a>",q["level"],q["country"],fmt_date(q["dl"])] for q in pr],["Programme","Level","Country","Deadline"])}<p>The programmes listed share the field of the profession. They are a starting point for comparison, not a guarantee of entry to the profession.</p>'
        faq=[(f'What does a {nm.lower()} do?',p['about']+'.'),(f'How do you become a {nm.lower()}?',p['path']+'.'),('How current is this page?',f'It was last updated on {DATE_H}; all values are fictional.')]
        ld={'@context':'https://schema.org','@type':'Occupation','name':nm,'description':p['about']+' (demonstration data)','occupationalCategory':p['field'],'url':BASE+url}
        sec=['careers']
    elif k=='assessment':
        x=e['x'];title_t=f'{nm} — Exam card';h1=f'{nm}: exam card'
        rows=[('Name',nm),('Structure',x['struct']),('Score scale',x['scale']),('Dates','; '.join(fmt_date(d) for d in x['dates']))]
        body=f'<p class="lead">{esc(nm)}: {esc(x["struct"])}, scored on a scale of {esc(x["scale"])}. This card gives the structure, the scale and the dates held in the demonstration registry.</p><h2>Exam facts</h2>{facts(rows)}<p>The test is built as follows: {esc(x["struct"].lower())}. Scores are reported on the scale {esc(x["scale"])}, so a score has meaning only against that scale and against the minimum that a programme sets. The session dates in the registry are {esc("; ".join(fmt_date(d) for d in x["dates"]))}. Registration goes through the exam body or an approved partner, and the fee and the language of the session are shown on their own pages.</p><h2>What to do next</h2><p>Compare the score scale with the entry requirements of the programmes you consider, then book a session at least a few weeks before the application deadline. Preparation material and sample tasks are available in the exams section of the site.</p>'
        faq=[(f'When can I take {nm}?',f'The registry lists these dates: {"; ".join(fmt_date(d) for d in x["dates"])}.'),(f'How is {nm} scored?',f'It is scored on the scale {x["scale"]}.'),('How current is this card?',f'It was last updated on {DATE_H}; all values are fictional.')]
        ld={'@context':'https://schema.org','@type':'Event','name':nm,'startDate':x['dates'][0],'description':f'{x["struct"]} (demonstration data)','eventAttendanceMode':'https://schema.org/MixedEventAttendanceMode','location':{'@type':'VirtualLocation','url':BASE+url}}
        sec=['exams']
    else:
        v=e['v'];u=e['u'];title_t=f'{nm} — Event';h1=f'{nm}: event'
        rows=[('Event',v['title']),('Host',u['name'].replace(' (demo)','') if u else 'Independent'),('Date',fmt_date(v['date'])),('Mode',v['mode'])]
        body=f'<p class="lead">{esc(nm)} takes place on {fmt_date(v["date"])} ({esc(v["mode"].lower())}). This page gives the host, the date and the mode held in the demonstration registry.</p><h2>Event facts</h2>{facts(rows)}<p>Registration is free in the registry. Confirm the time and the platform with the host before the date, because a change by the host is not copied here at once. If you plan to visit several events, group them by country to limit travel.</p><h2>How to prepare</h2><p>Prepare two or three questions on entry requirements, fees and deadlines, and keep your list of programmes at hand so that the answers can be compared on the same points.</p>'
        faq=[(f'When is {nm}?',f'It takes place on {fmt_date(v["date"])}.'),(f'Is {nm} online?',f'The mode listed is: {v["mode"]}.'),('How current is this page?',f'It was last updated on {DATE_H}; all values are fictional.')]
        ld={'@context':'https://schema.org','@type':'Event','name':nm,'startDate':v['date'],'eventAttendanceMode':'https://schema.org/OnlineEventAttendanceMode' if v['mode']=='Online' else 'https://schema.org/OfflineEventAttendanceMode','description':f'{v["title"]} (demonstration data)','location':{'@type':'Place','name':(u['name'].replace(' (demo)','') if u else 'Online'),'address':(u['city'] if u else 'Online')}}
        sec=['help']
    title=short(f'{title_t} | {BRAND}',60,False) if len(f'{title_t} | {BRAND}')<=60 else short(title_t,60)
    fq=''.join(f'<h3>{esc(q)}</h3><p>{esc(an)}</p>' for q,an in faq)
    ver='<h2>How to verify this card</h2><p>Open the official page of the provider and compare each value in the table with it. If a value differs, trust the official page and note the date you checked it. Fees, deadlines and requirements change between intakes, so a value is reliable only together with its source and date, which are shown at the end of this page.</p>'
    art=body+ver+f'<h2>Questions people ask</h2>{fq}'+SRC
    desc=short(f'{h1.split(": ")[-1].capitalize()} of {nm}: key facts held in the registry. Each fact shows its source and date.' if k not in('programme','institution') else f'{nm}: {", ".join(r[0].lower() for r in rows[:4])} and more. Each fact shows its source and date.',155)
    sec_name=sec[0]
    crumbs=[('Home','/'),(EN['br']['SEC:'+sec_name]['n'],'/'+sec_name+'/'),(nm,None)]
    jl=[ld,bread_ld(url,crumbs),{'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':an}} for q,an in faq]}]
    layout(url,title,desc,'index,follow',h1,art,crumbs,jl,'entity','CARD')
    reg(url,title,desc,'index,follow','CARD','entity',sec_name,h1,art)
PE=ENT
# ---------------- страницы дерева ----------------
KIND_BY={'institution':'institution','school':'school','programme':'programme','profession':'profession','exam':'assessment'}
def example_entity(code,name,schema,section='',url=''):
    n=name.lower()
    if code.startswith(('N01','N02','N04')) or 'school' in n or '/k12' in url:return ENT['K0']
    if section=='exams':return ENT['X0']
    if section=='careers':return ENT['R0']
    if section in('admission','money','recognition','choose') or re.search(r'programme|curriculum|credit|workload|qualification|duration|intake|quota|eligib',n):return ENT['P0']
    return ENT['U0']
def listing(url,code,name):
    n=name.lower()
    if re.search(r'school|k-12|preschool|childcare',n) or code.startswith('N0'):
        return 'Schools in the registry',table([[f'<a href="{rel(url,ENT[s["id"]]["url"])}">{esc(s["name"])}</a>',s['kind'],s['ages'],f'{s["city"]}, {s["country"]}'] for s in CAT['schools']],['School','Type','Ages','Location'])
    if re.search(r'programme|curriculum|offering|course|credential|intake',n):
        ps=CAT['progs'][:15];return 'Programmes in the registry (first 15 of 50)',table([[f'<a href="{rel(url,ENT[p["id"]]["url"])}">{esc(p["name"])} at {esc(UN[p["uni"]]["short"])}</a>',p['level'],p['fmt'],money(p['country'],p['fee']),fmt_date(p['dl'])] for p in ps],['Programme','Level','Format','Fee per year','Deadline'])
    if re.search(r'profession|occupation|career|job|work',n):
        return 'Professions in the registry',table([[f'<a href="{rel(url,ENT["R%d"%i]["url"])}">{esc(p["name"])}</a>',p['field'],p['about']] for i,p in enumerate(CAT['profs'])],['Profession','Field','In short'])
    if re.search(r'exam|test|assessment|olympiad|result',n):
        return 'Exams in the registry',table([[f'<a href="{rel(url,ENT[x["id"]]["url"])}">{esc(x["name"])}</a>',x['struct'],x['scale'],fmt_date(x['dates'][0])] for x in CAT['exams']],['Exam','Structure','Scale','Next date'])
    if re.search(r'event|open day|tour|contact',n):
        return 'Events in the registry',table([[f'<a href="{rel(url,ENT[v["id"]]["url"])}">{esc(ENT[v["id"]]["name"])}</a>',fmt_date(v['date']),v['mode']] for v in CAT['events']],['Event','Date','Mode'])
    return 'Institutions in the registry',table([[f'<a href="{rel(url,ENT[u["id"]]["url"])}">{esc(u["name"].replace(" (demo)",""))}</a>',u['kind'],f'{u["city"]}, {u["country"]}',u['size']] for u in CAT['unis']],['Institution','Type','Location','Size'])
UI={'REG':'This tool looks up a record in a register and returns the status or the entry. The answer is produced on request and is not a page that search engines should list.',
 'CHECK':'This check compares the data you enter with the published conditions and returns one of four results: met, not met, unknown, or conflicting sources. It uses your own data, so the page is not indexed.',
 'CALC':'This calculator applies a published formula to the values you enter and shows the inputs next to the result. It runs on your own numbers, so the page is not indexed.',
 'CMP':'This comparison puts the options you select side by side on the criteria you choose. The table depends on your selection, so the page is not indexed.',
 'FLOW':'This procedure guides you through the steps and records a confirmation at the end. It acts on your own case, so the page is not indexed.',
 'PLAN':'This planner builds a personal route or a next step from the details you give. The plan belongs to you, so the page is not indexed.',
 'TRACK':'This view shows the status of an item in your own account, such as an application. It needs sign-in, and the page is not indexed.'}
def tool_page(l,e,t):
    url=l['url'];code=l['code'];n=e['n'];blocks=e['b']
    fields=''.join(f'<label>{esc(b)}<input type="text" placeholder="{esc(b)}" disabled></label>' for b in blocks)
    art=f'<p class="lead">{esc(e["a"])}: you get {esc(e["r"])}.</p><p>{UI[t]}</p><form class="tool" onsubmit="return false">{fields}<button disabled>{esc(e["a"])}</button></form><p class="note">Demonstration screen: the form is not connected to data.</p>'
    return art
def leaf_pages():
    for code,l in LV.items():
        t=P.loc[code];e=EN['leaves'][code];url=l['url'];typ=l['type'];idx=t.indexable.startswith('index')
        ex=example_entity(code,e['n'],t.schema,l['section'],url) if typ=='CARD' else None
        LAB={'institution':'Institution','school':'School','programme':'Programme','profession':'Profession','assessment':'Exam'}
        sub=lambda s:(s.replace('{entity}',LAB[ex['kind']]) if ex else s).replace('{item}',ENT['R0']['name'])
        title=sub(t.title);desc=sub(t.meta_description);h1=sub(t.h1)
        if len(title)>60:
            t2=title.replace(' | '+BRAND,'');title=t2 if len(t2)<=60 else short(t2,60)
        if len(desc)>155:desc=short(desc,155)
        if len(desc)<90 and len(desc)+37<=155:desc=desc.rstrip('.')+'. Each fact shows its source and date.'
        crumbs=crumbs_leaf(l,e['n'])
        related=''
        sib=[s for s in t.links_to];
        rel_html='<h2>Related pages</h2><ul>'+''.join(f'<li>{a(url,s,LV[[c for c,v in LV.items() if v["url"]==s][0]]["name"] and EN["leaves"][[c for c,v in LV.items() if v["url"]==s][0]]["n"])}</li>' for s in sib)+f'</ul><p>{a(url,t.parent_hub,"Back to "+EN["br"][l["branch"]]["n"])}</p>'
        b=BRN[l['branch']];hub='/'+b['section']+'/'+b['slug']+'/'
        rel_html='<h2>Related pages</h2><ul>'+''.join(f'<li>{a(url,s,EN["leaves"][[c for c,v in LV.items() if v["url"]==s][0]]["n"])}</li>' for s in sib)+f'</ul><p>{a(url,hub,"Back to "+EN["br"][l["branch"]]["n"])}</p>'
        if idx:
            d=T.get(code)
            if not d:
                art=f'<p class="lead">{esc(e["a"])}: {esc(e["r"])}.</p>'+SRC;miss=True
            else:
                sub2=lambda s:sub(s)
                parts=[f'<p class="lead">{esc(sub2(d["intro"]))}</p>']
                if typ=='CAT':
                    cap,tb=listing(url,code,e['n']);parts.append(f'<h2 class="cap">{esc(cap)}</h2>'.replace('<h2 class="cap">','<p class="cap"><strong>').replace('</h2>','</strong></p>')+tb)
                if typ=='CARD':
                    rows=[]
                    if ex['kind']=='institution':u=ex['u'];rows=[('Example',ex['name']),('Type',u['kind']),('Location',f"{u['city']}, {u['country']}"),('Fee range',f"{money(u['country'],ex['lo'])} to {money(u['country'],ex['hi'])}")]
                    elif ex['kind']=='programme':p=ex['p'];rows=[('Example',ex['name']),('Level',p['level']),('Duration',p['dur']),('Fee per year',money(p['country'],p['fee'])),('Deadline',fmt_date(p['dl']))]
                    elif ex['kind']=='school':s=ex['s'];rows=[('Example',ex['name']),('Type',s['kind']),('Ages',s['ages']),('Location',f"{s['city']}, {s['country']}")]
                    elif ex['kind']=='profession':p=ex['p'];rows=[('Example',ex['name']),('Field',p['field']),('In short',p['about']),('Usual route in',p['path'])]
                    else:x=ex['x'];rows=[('Example',ex['name']),('Structure',x['struct']),('Scale',x['scale']),('Next date',fmt_date(x['dates'][0]))]
                    parts.append('<p class="cap"><strong>Worked example (demonstration data)</strong></p>'+facts(rows)+f'<p>Full card: {a(url,ex["url"],ex["name"])}.</p>')
                for s in d['sections']:parts.append(f'<h2>{esc(s["h2"])}</h2>'+''.join(f'<p>{esc(sub2(p))}</p>' for p in s['p']))
                if t.h2 and 'Questions people ask' in list(t.h2):parts.append('<h2>Questions people ask</h2>'+''.join(f'<h3>{esc(sub2(q["q"]))}</h3><p>{esc(sub2(q["a"]))}</p>' for q in d['faq']))
                parts.append(SRC);art=''.join(parts)
            jl=[bread_ld(url,crumbs)]
            if typ=='GUIDE':
                jl.append({'@context':'https://schema.org','@type':'Article','headline':short(h1,110),'description':desc,'datePublished':DATE,'dateModified':DATE,'author':{'@type':'Organization','name':BRAND},'mainEntityOfPage':BASE+url})
            elif typ=='CAT':
                items=re.findall(r'<a href="[^"]+">([^<]+)</a>',art)[:15]
                jl.append({'@context':'https://schema.org','@type':'CollectionPage','name':h1,'description':desc,'url':BASE+url,'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'name':x} for i,x in enumerate(items)]}})
            elif typ=='CARD':
                sty=ex['kind'];ty={'institution':'EducationalOrganization','school':'EducationalOrganization','programme':'EducationalOccupationalProgram','profession':'Occupation','assessment':'Event'}[sty]
                o={'@context':'https://schema.org','@type':ty,'name':ex['name'],'description':desc+' (demonstration data)','url':BASE+url}
                if ty=='Event':o['startDate']=ex['x']['dates'][0]
                jl.append(o)
            else:
                jl.append({'@context':'https://schema.org','@type':'WebPage','name':h1,'description':desc,'url':BASE+url,'potentialAction':{'@type':'Action','name':e['a']}})
            if typ in('GUIDE','CARD') and d and d['faq']:
                jl.append({'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':sub(q['q']),'acceptedAnswer':{'@type':'Answer','text':sub(q['a'])}} for q in d['faq']]})
            robots='index,follow'
        else:
            art=tool_page(l,e,typ);jl=[bread_ld(url,crumbs),{'@context':'https://schema.org','@type':'WebApplication','name':h1,'applicationCategory':'EducationalApplication','operatingSystem':'Any','description':desc}];robots='noindex,follow'
        layout(url,title,desc,robots,h1,art,crumbs,jl,'leaf',typ,rel_html)
        reg(url,title,desc,robots,typ,'leaf',l['section'],h1,art)
# ---------------- хабы ----------------
def hubs():
    for s in SECTIONS:
        sl=s['slug'];url=f'/{sl}/';nm=EN['br']['SEC:'+sl]['n'];desc=short(EN['br']['SEC:'+sl]['g'][0]+'. Pages, tools and guides for this stage of your study plan, each with a source and date.',155)
        items=''
        for bc in s['branches']:
            b=BRN[bc];pg=[LV[c] for c in LV if LV[c]['branch']==bc]
            items+=f'<h2>{a(url,"/"+sl+"/"+b["slug"]+"/",EN["br"][bc]["n"])}</h2><p>{len(pg)} pages. '+', '.join(esc(EN["leaves"][p["code"]]["n"]) for p in pg[:4])+(' and more.' if len(pg)>4 else '.')+'</p>'
        art=f'<p class="lead">{esc(EN["br"]["SEC:"+sl]["g"][0])}. Choose a group below to see its pages and tools.</p>'+items
        crumbs=[('Home','/'),(nm,None)];title=short(f'{nm} | {BRAND}',60)
        layout(url,title,desc,'index,follow',nm,art,crumbs,[bread_ld(url,crumbs)],'hub','HUB');reg(url,title,desc,'index,follow','HUB','hub',sl,nm,art)
        for bc in s['branches']:
            b=BRN[bc];url=f'/{sl}/{b["slug"]}/';bn=EN['br'][bc]['n'];pg=[LV[c] for c in LV if LV[c]['branch']==bc]
            groups={}
            for p in pg:groups.setdefault(p['group'],[]).append(p)
            art=f'<p class="lead">{len(pg)} pages and tools in this group. Pages marked as tools work on your own data and are not indexed.</p><ul class="pl">'+''.join(f'<li>{a(url,p["url"],EN["leaves"][p["code"]]["n"])} <span class="ty">{p["type"]}</span><br><span class="mut">{esc(EN["leaves"][p["code"]]["a"])}</span></li>' for p in pg)+'</ul>'
            desc=short(f'{bn}: {len(pg)} pages and tools for {", ".join(EN["leaves"][p["code"]]["n"].lower() for p in pg[:3])}.',155)
            crumbs=[('Home','/'),(nm,'/'+sl+'/'),(bn,None)];title=short(f'{bn} | {BRAND}',60)
            layout(url,title,desc,'index,follow',bn,art,crumbs,[bread_ld(url,crumbs)],'hub','HUB');reg(url,title,desc,'index,follow','HUB','hub',sl,bn,art)
REG_HUBS=[('institutions','Institutions','institution'),('programmes','Programmes','programme'),('professions','Professions','profession'),('assessments','Exams','assessment'),('events','Events','event'),('schools','Schools','school')]
def registry():
    for slg,nm,k in REG_HUBS:
        url=f'/{slg}/';es=[e for e in ENT.values() if e['kind']==k]
        art=f'<p class="lead">{len(es)} entries in the demonstration registry. Each entry has its own card with a source and a date.</p><ul class="pl">'+''.join(f'<li>{a(url,e["url"],e["name"])}</li>' for e in es)+'</ul>'
        title=f'{nm} registry | {BRAND}';desc=f'All {len(es)} {nm.lower()} in the demonstration registry, each with its own card, source and check date.'
        crumbs=[('Home','/'),(nm,None)];layout(url,title,desc,'index,follow',f'{nm} in the registry',art,crumbs,[bread_ld(url,crumbs)],'hub','HUB');reg(url,title,desc,'index,follow','HUB','hub','site',f'{nm} in the registry',art)
def home():
    url='/';title=f'Find where and what to study | {BRAND}';desc='Compare institutions, programmes, exams and costs, then plan your application. Demonstration build with fictional data.'
    art='<p class="lead">Plan a study path from the first idea to the first day: choose a direction, compare institutions and programmes, prepare exams, apply, and arrange funding and life abroad. Every page shows its source and date.</p>'+'<div class="tiles">'+''.join(f'<a class="tile" href="{rel(url,"/"+s["slug"]+"/")}"><strong>{esc(EN["br"]["SEC:"+s["slug"]]["n"])}</strong><span>{esc(EN["br"]["SEC:"+s["slug"]]["g"][0])}</span></a>' for s in SECTIONS)+'</div><h2>Registry</h2><p>'+' · '.join(a(url,f'/{g}/',n) for g,n,_ in REG_HUBS)+'</p><h2>In the demonstration registry</h2>'+table([[f'<a href="{rel(url,ENT[u["id"]]["url"])}">{esc(u["name"].replace(" (demo)",""))}</a>',u['kind'],f'{u["city"]}, {u["country"]}'] for u in CAT['unis']],['Institution','Type','Location'])
    crumbs=[('Home',None)];layout(url,title,desc,'index,follow',"Find where and what to study",art,crumbs,[{'@context':'https://schema.org','@type':'WebSite','name':BRAND,'url':BASE+'/'}],'home','HOME');reg(url,title,desc,'index,follow','HOME','home','',"Find where and what to study",art)
    url='/about/';title=f'About this demonstration | {BRAND}';desc='What this demonstration build is, which data are fictional and how pages are generated from templates.'
    art='<p class="lead">This build shows how the page templates work on a complete site. All institutions, programmes, people, figures and dates are fictional and marked as demonstration data.</p><h2>How pages are made</h2><p>Each page follows a template by type: title and description with length limits, one H1, a fixed list of H2 headings, keywords from the search data, questions in the FAQ block, structured data in JSON-LD, internal links to the parent group and to related pages. Tool pages are not indexed.</p><h2>What is not real</h2><p>No real institution is described. Fees, deadlines, requirements, exam dates and event dates are generated. The text of guides is general explanation without country-specific claims and must be reviewed by an editor before any publication.</p>'
    crumbs=[('Home','/'),('About',None)];layout(url,title,desc,'noindex,follow','About this demonstration',art,crumbs,[bread_ld(url,crumbs)],'about','ABOUT');reg(url,title,desc,'noindex,follow','ABOUT','about','','About this demonstration',art)
    url='/search/';art='<p class="lead">Search page titles in this demonstration.</p><input id="q" type="search" placeholder="Type to search" aria-label="Search"><ul id="res" class="pl"></ul>'
    crumbs=[('Home','/'),('Search',None)];layout(url,'Search | '+BRAND,'Search the demonstration site.','noindex,follow','Search',art,crumbs,[bread_ld(url,crumbs)],'search','SEARCH');reg(url,'Search | '+BRAND,'Search the demonstration site.','noindex,follow','SEARCH','search','','Search',art)
CSS='''*{box-sizing:border-box}body{margin:0;font:16px/1.6 -apple-system,"Segoe UI",Roboto,"DejaVu Sans",sans-serif;color:#101010;background:#f8f8f8}
.demo{background:#c0a870;color:#101010;font-size:13px;text-align:center;padding:5px 10px}
header{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding:12px 20px;background:#101010;color:#fff}header a{color:#fff;text-decoration:none}.brand{font-weight:700;font-size:18px;color:#c0a870}
nav{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:14px;flex:1}header form{margin-left:auto}header input{padding:6px 10px;border-radius:6px;border:0;min-width:140px}
.crumbs{padding:10px 20px;font-size:13px;color:#6b6b6b}.crumbs a{color:#8a7640}
main{max-width:860px;margin:0 auto;padding:6px 20px 40px}h1{font-size:30px;line-height:1.2;margin:10px 0 14px}h2{font-size:22px;margin:28px 0 8px}h3{font-size:17px;margin:18px 0 4px}
.lead{font-size:18px;color:#222}a{color:#6b5a2a}p{margin:0 0 12px}
table{width:100%;border-collapse:collapse;background:#fff;margin:10px 0 16px;font-size:15px}th,td{padding:7px 10px;border-bottom:1px solid #e4e1d8;text-align:left;vertical-align:top}thead th{background:#efece2}.facts th{width:32%;background:#faf9f4}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:18px 0}.tile{display:block;background:#fff;border:1px solid #e4e1d8;border-radius:10px;padding:14px;text-decoration:none;color:#101010}.tile strong{display:block;margin-bottom:4px}.tile span{font-size:14px;color:#555}
.rel{margin-top:30px;padding-top:12px;border-top:1px solid #e4e1d8;font-size:15px}.pl{padding-left:20px}.pl li{margin:8px 0}.ty{font-size:11px;border:1px solid #ddd;border-radius:4px;padding:0 5px;color:#777}.mut{color:#777;font-size:14px}
.tool{background:#fff;border:1px solid #e4e1d8;border-radius:10px;padding:14px;display:grid;gap:10px}.tool label{display:grid;gap:4px;font-size:14px}.tool input{padding:8px;border:1px solid #ccc;border-radius:6px}.tool button{padding:9px;border:0;border-radius:6px;background:#101010;color:#fff}.note{font-size:13px;color:#777}.cap{margin:16px 0 0}
footer{background:#101010;color:#bdb8a8;padding:20px;font-size:14px}footer a{color:#c0a870;margin-right:12px}.fl{margin-top:8px}@media(max-width:600px){h1{font-size:25px}header form{margin-left:0}}'''
JS='''(function(){var q=document.getElementById('q');if(!q)return;var u=new URLSearchParams(location.search).get('q')||'';q.value=u;var r=document.getElementById('res');var idx=null;
function run(){var v=q.value.toLowerCase();if(!idx||!v){r.innerHTML='';return}r.innerHTML=idx.filter(function(x){return x.t.toLowerCase().indexOf(v)>=0}).slice(0,30).map(function(x){return '<li><a href="'+x.u+'">'+x.t+'</a></li>'}).join('')}
fetch('../assets/search.json').then(function(a){return a.json()}).then(function(j){idx=j;run()}).catch(function(){});q.addEventListener('input',run)})();'''
def sitemaps():
    idxp=[p for p in PAGES if p['robots'].startswith('index')]
    groups={}
    for p in idxp:groups.setdefault(p['section'] or 'site',[]).append(p)
    for g,ps in groups.items():
        (OUT/f'sitemap-{g}.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p["url"]}</loc><lastmod>{DATE}</lastmod></url>\n' for p in ps)+'</urlset>\n')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<sitemap><loc>{BASE}/sitemap-{g}.xml</loc><lastmod>{DATE}</lastmod></sitemap>\n' for g in groups)+'</sitemapindex>\n')
    (OUT/'robots.txt').write_text(f'# Demonstration build: fictional data. Do not publish.\nUser-agent: *\nDisallow: /\n\nSitemap: {BASE}/sitemap.xml\n')
    return {g:len(ps) for g,ps in groups.items()}
def main():
    (OUT/'assets').mkdir();(OUT/'assets/style.css').write_text(CSS);(OUT/'assets/search.js').write_text(JS)
    home();registry();hubs();leaf_pages()
    for eid,e in ENT.items():entity_page(eid,e)
    (OUT/'assets/search.json').write_text(json.dumps([{'t':p['h1'],'u':posixpath.relpath(p['url'].rstrip('/')+'/index.html',start='/search')} for p in PAGES if p['kind'] in('leaf','entity','hub')],ensure_ascii=False))
    g=sitemaps();pd.DataFrame(PAGES).to_pickle(SC+'/site_pages.pkl')
    print(len(PAGES),'страниц',g)
main()
