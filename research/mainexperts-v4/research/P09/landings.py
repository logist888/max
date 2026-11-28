"""Collect all-observation eligibility signals and queue public target URLs."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote,urlsplit

import duckdb

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('workspace',type=Path)
p.add_argument('--queue',action='store_true')
p.add_argument('--per-domain',type=int,default=4)
a=p.parse_args()
w=a.workspace.resolve();d=w/'data'
con=duckdb.connect()
con.read_parquet(str(d/'observations_pending.parquet')).create_view('observations')
if not a.queue:
    markers={
       'edu_url':r'(?i)ucas\.com|parcoursup|bigfuture|postupi\.online|vuzopedia|profguide|universitaly|universitats\.gencat|educaweb|daad\.de|uni-assist|admission|college|univer|kalkulator-ege|ucheba\.ru|schoolfinder|gaokao\.cn|\.edu\b',
       'history_url':r'(?i)notas?-corte|notes?-tall|historical-entry|prohodn|prokhodn|cut.?off|numerus-clausus|rang.dernier.admis|indicative-grade|selection-rank|/provinceline',
       'formal_url':r'(?i)entry-requirements|admission-requirements|admis.*minimum|minobrnauki\.gov\.ru|obrnadzor\.gov\.ru/.{0,24}(?:ege|gve)|publication\.pravo\.gov\.ru|qtac\.edu\.au/.{0,30}prerequisit',
       'competition_url':r'(?i)spiski-postupayush|rating-abiturientov|konkursn.{0,20}spis|parcoursup.{0,90}(?:rang|attente)|liste.attente|graduatori',
       'conversion_url':r'(?i)shkal.{0,16}perevod|perevod.ball|sat-score-range|/what-is-good-score|ucas-tariff-calculator|convert.{0,16}score',
    }
    expressions=', '.join("bool_or(regexp_matches(coalesce(target_url,''),?)) "+key for key in markers)
    con.execute("select query_id,"+expressions+" from observations group by query_id",list(markers.values())).fetchdf().to_csv(d/'signals.csv',index=False)
else:
    con.read_csv(str(w/'review_labels.csv'),header=True,all_varchar=True).create_view('review')
    found=con.sql("""select target_url, count(distinct query_id) keys,
        count(distinct query_id) filter (where evidence in ('D2','D3')) specialist_keys
        from observations join review using(query_id)
        where decision='accept' and target_url is not null and target_url<>''
        group by 1 order by keys desc,specialist_keys desc,target_url""").fetchall()
    domains=defaultdict(list);skipped=[]
    for url,n,specialist in found:
        reason=''
        try:
            link=urlsplit(url);host=(link.hostname or '').lower().removeprefix('www.')
        except ValueError:
            reason='Адрес носит технический либо неполный формат'
        if not reason:
            if link.scheme not in ('https','http') or not re.fullmatch(r'[a-z0-9][a-z0-9.\-]*\.[a-z]{2,24}',host) or link.username or link.password:
                reason='Адрес не прошёл проверку публичного HTTP(S) имени'
            elif re.search(r'(?:token|session|credential|auth|email|phone|password|user_id|key)=',unquote(link.query),re.I):
                reason='Параметры адреса могут содержать данные пользователя'
        if reason:skipped.append({'url':url,'current_url':'','title':'','lines':0,'status':'reader_not_attempted','error':reason})
        else:domains[host].append((url,n,specialist))
    planned=set()
    for ordered in domains.values():
        planned.update(row[0] for row in ordered[:a.per_domain])
        specialist=sorted((x for x in ordered if x[2]),key=lambda row:(-row[2],-row[1],row[0]))[:2]
        planned.update(row[0] for row in specialist)
    valid=[x[0] for x in found if x[0] in planned]
    (d/'reader-queue.json').write_text(json.dumps(valid,ensure_ascii=False))
    (d/'reader-skipped.json').write_text(json.dumps(skipped,ensure_ascii=False))
    print('Distinct addresses for reading',len(valid),'of',len(found),'on',len(domains),'hosts;',len(skipped),'invalid or private parameters')
