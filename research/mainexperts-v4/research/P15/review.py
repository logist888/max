"""Adjudicate funding searches, official application paths and paid independent help."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import re

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def rx(s):return re.compile(s,re.I)

FAMILY={'K072':'I02','K073':'I04','K074':'I01','K076':'I04','P15-K77':'I15',
        'P15-K78':'I14','P15-K79':'I03','P15-K80':'I09'}
EXTERNAL=rx(r'(?:pr[êe]t [éèe]tudiant).{0,30}voiture|autokredit|car loan|grant (?:writing|writers|proposal).{0,18}(?:nonprofit|business)|small business grants?|home improvement grants?|federal grants? for business|research grants?.{0,13}(?:professor|venture)|tuition tax|tax refund|налог.{0,17}(?:вычет|возврат)|вычет.{0,18}(?:обучен|налог)|application fee|passport fee|student visa proof of funds|visa proof of funds|ирландск.{0,20}виза|loan.{0,15}(?:car insurance|automo|mortgage)|кредит на (?:машин|автомоб)|scholarship edition|bully scholarship|scholarship (?:definition|meaning).{0,30}(?:dictionary|etymology)|scholarship (?:program )?honor society')
ED=rx(r'college loans?|loans?.{0,26}(?:college|university|tuition)|student.{0,18}loans?|pr[êe]t [éèe]tudiant|studienkredit|fulbright|chevening|bolsas? de estudos?|hoc bong|css profile|osap|austudy|abstudy|erasmus mundus|student finance|tuition fee loan|study loan|masters funding|dossier social [ée]tudiant|dse.{0,12}crous|simulation.{0,12}crous|кредит.{0,16}на (?:образован|учёб|учеб)|перевод.{0,16}бюджет|перевестись.{0,16}бюджет|scholarships?|bursar(?:y|ies)|student grant|student loan|education loan|financial aid|fafsa|pell grant|fully funded|fellowship|stipend|стипенд|грант|образовательн.{0,13}кредит|кредит.{0,12}на обучен|baf[oö]g|bourses?|stipendien|becas?|bors[ae] di studio|diritto allo studio|助学|助學|[奖獎][学學]金|留[学學]|منح|منحة|قرض|قروض')
ACADEMIC_URL=rx(r'collegeboard|scholarship|student.?aid|grant|bursary|univer|.edu[./]|studyaustralia|educanada|daad|studien|campusfrance|campusbourses|parcoursup|postupi|ucheba|edunetwork|vuzopedia|fellowship|whatuni|erasmus')
GUIDE=rx(r'^(?:how|what|when|why|which|как|когда|что|почему|comment|qu[eé]|c[oó]mo|wie|was|che cosa|如何|怎么|كيفية)\b|meaning|application process|how to|правила|инструкция')
PAID=rx(r'(?:pay|buy|hire|premium|paid|price|cost|fees?).{0,28}(?:review|consult|editor|coaching|feedback)|(?:review|consult|editor|coach|feedback).{0,26}(?:price|cost|fees?|pay|paid|buy)|заказать|платн|стоимост.{0,20}провер|тариф|\bcheckout\b')
TOOLS=rx(r'finder|search tool|calculator|eligibility checker|quiz|калькулятор|поиск стипендий онлайн|comparison tool|comparateur|simulador|simulator|simulation')
ACTION=rx(r'^\s*(?:apply|submit|open|fill|check|renew|track|подать|оформить|продлить|отправить|проверить|申請|申请)\b|online portal|official form|application portal|form online|кабинет|заявка онлайн|подать онлайн')
BILL=rx(r'loan interest|compare loans|loan repayment|loan rates?|loan calculator|займ.{0,15}(?:процент|услови)|услови.{0,16}образовательн|процент.{0,15}кредит|loan.{0,12}terms?|pr[eê]t.{0,14}taux|pr[eé]stamo.{0,15}tasa')

def decide(row):
    q=row['query_normalized']
    url=row['target_url'] or ''
    f=row['lexical_cluster'] or row['cluster']
    edu=bool(ED.search(q) or ACADEMIC_URL.search(url))
    if EXTERNAL.search(q) or row['resolution']=='excluded':
        return 'adjacent',f,'','','Налоговый возврат, визовый взнос, сбор за поступление или другой предмет'
    if re.search(r'american express|medical insurance|car insurance|subsidio familiar|universal credit|debt collector',q) and not ED.search(q):
        return 'adjacent',f,'','','Нефинансовое или неучебное намерение'
    if re.search(r'versement.{0,20}bourse|bourse.{0,12}versement|выплат.{0,20}стипенд|стипенд.{0,20}выплат',q):
        f='P15-K78'
    if re.search(r'beca.{0,16}(?:plazo|fecha)|frist.{0,16}stipendium',q):
        f='K074'
    if re.search(r'(?:شروط|المعايير).{0,24}(?:منحة|المنح)|(?:资助|資助).{0,11}(?:资格|資格)',q):
        f='K073'
    if re.search(r'学生资助|學生資助|[学學]費減免|学费减免|学费减免|学費免除|Tuition Fee Waiver',q,re.I):
        f='K072'
        edu=True
    if re.search(r'student finance.{0,18}(?:deadline|due|closing)|beca.{0,14}(?:plazo|fecha)',q):
        f='K074'
    if re.search(r'reapply.{0,18}student finance|(?:перевод|перевестись).{0,16}бюджет',q):
        f='P15-K78'
    elif re.search(r'apply.{0,18}student finance|dossier social [ée]tudiant|dse.{0,12}crous',q):
        f='P15-K77'
    if re.search(r'(?:cu[aá]nta|devolver).{0,17}beca|beca.{0,14}(?:devoluci[oó]n|devolver)',q):
        f='P15-K79'
    if re.search(r'beca.{0,16}compatible.{0,14}beca|scholarships?.{0,18}(?:stack|combine)',q):
        f='K076'
    if re.search(r'scholarships?.{0,15}qualify|qualify.{0,17}scholarship|(?:шанс|положен).{0,17}стипенди',q):
        f='K073'
    if f=='K075':
        f='P15-K77'
    if f=='K119':
        f='P15-K80'
    if not f:
        controls=[
          ('P15-K79',r'(?:student.{0,20}loan|loans?.{0,20}(?:college|university)).{0,20}(?:calculator|terms|interest|repayment)|education(?:al)? credit|student loan|study loan|pr[eê]t [ée]tudiant|(?:prestito|pr[eé]stamo).{0,16}(?:estudio|studio)|助学贷款|助學貸款|kredit pendidikan'),
          ('P15-K77',r'css profile(?: form| financial aid)?|apply.{0,18}fafsa|fafsa.{0,15}(?:form|login|application)|b[eé]c[ae].{0,16}solicitu|bors[ae].{0,18}domanda|заявк.{0,12}стипенди'),
          ('K072',r'college loans?|loans?.{0,26}(?:college|university|tuition)|student.{0,18}loans?|pr[êe]t [éèe]tudiant|studienkredit|fulbright|chevening|bolsas? de estudos?|hoc bong|student finance|masters funding|simulation.{0,12}crous|кредит.{0,16}на (?:образован|учёб|учеб)|bourses?|becas?|scholarship|grants?|stipendium|baf[oö]g|austudy|abstudy|osap|aide financi[eè]re|p[eé]ll|стипенди|субсидия.{0,16}студент|грант|studielink funding|beasiswa|장학금|奨学金|ทุนการศึกษา|học bổng|助[学學]|[奖獎][学學]金|منح|منحة'),
        ]
        f=next((family for family,pattern in controls if re.search(pattern,q,re.I)),f)
    if re.search(r'\b(?:beasiswa)\b|장학금|奨学金|ทุนการศึกษา|học bổng',q):
        edu=True
    if f not in FAMILY or not edu:
        return 'ambient',f,'','','Предмет финансирования обучения не установлен'
    if re.search(r'\bgrants?\b|грант|\bfellowship\b',q) and not re.search(r'student|study|school|univers|college|education|fafsa|fulbright|masters|phd|studyportals|sscholar|scholarship|обуч|вуз|студент|аспиран|наук|учеб|учёб|поступ|стипенди|грант.{0,10}президент',q) and not ACADEMIC_URL.search(url):
        return 'ambient',f,'','','Без образовательного контекста гранта'
    if re.search(r'how (?:much|to)|как(?:ую|ой|ая)?|сколько',q) and f=='P15-K77' and re.search(r'award|pay out|выплат',q):
        f='P15-K78'
    if f=='K072' and re.search(r'financial aid (?:definition|meaning)|what is financial aid|what is a scholarship|что такое стипендия|значение слова стипендия',q):
        return 'accept',f,'D1','I01','Справочное объяснение формы поддержки'
    if f in ('K072','P15-K79') and BILL.search(q):
        if TOOLS.search(q):
            return 'accept','P15-K79','D2','I06','Запрошен калькулятор условий займа; заём учитывается отдельно от гранта'
        return 'accept','P15-K79','D1','I03','Справка или сравнение ставки, условий и возврата займа'
    if f=='K072' and re.search(r'^(?:coaching|football|sport|athletic|athletics) scholarship$',q):
        return 'accept',f,'D1','I02','Поиск программы по учебному или спортивному направлению'
    if f=='P15-K80':
        explicit=bool(PAID.search(q) or re.search(r'financial aid consult(?:ant|ing services)|scholarship application review service',q,re.I) and re.search(r'princetonreview|consult|scholarship',url,re.I))
        editing=bool(re.search(r'scholarship essay|стипенди.{0,20}эссе|эссе.{0,20}стипенди',q))
        return 'accept',f,'D3' if explicit else 'D2','I09','Запрошена работа с текстом для финансирования' if editing else 'Запрошена проверка или помощь с заявкой; R11 принадлежит P24'
    if f in ('K072','K073','P15-K79') and TOOLS.search(q):
        return 'accept',f,'D2','I07','Запрошен поисковый инструмент, симулятор или персональная проверка'
    if f in ('P15-K77','P15-K78') and ACTION.search(q) and not GUIDE.search(q):
        return 'accept',f,'D2',FAMILY[f],'Запрошен переход к действию или проверке статуса; успешность не наблюдалась из поисковой строки'
    return 'accept',f,'D1',FAMILY[f],'Справочный спрос о поддержке, праве, сроке, подаче или результате'
with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    writer=csv.writer(dst)
    writer.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for r in csv.DictReader(src):
        result=decide(r)
        writer.writerow((r['query_id'],*result))
        counts[result[:3]]+=1
    for key,value in sorted(counts.items()):print(*key,value,sep='\t')
