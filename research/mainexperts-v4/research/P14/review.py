"""Adjudicate education costs, calculation, billing and paid budget assistance."""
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

FAMILY={'K066':'I01','K067':'I01','K068':'I01','K069':'I06','K070':'I04','K071':'I04',
        'P14-K72':'I03','P14-K73':'I15','P14-K74':'I09'}
EXTERNAL=rx(r'application fee|mcat fees?|\b(?:ielts|toefl|sat|gre|gmat|егэ)\b.{0,18}(?:fee|цен|стоим)|(?:visa|виз[аыыу]).{0,16}(?:fee|пошлин|стоим)|passport fee|tuition tax|tax (?:refund|deduction|credit)|налог.{0,18}(?:вычет|возврат|обучен)|вычет.{0,18}(?:обучен|налог)|tuition fees? loans?|академическ.{0,15}(?:задолжен|долг)|автошкол|к[эе]шб[эе]к|tuition reimbursement|tuition assistance|student loan|финансировани.{0,22}(?:обучен|студент)|scholarship (?:application|finder|deadline)|(?:loans?|кредит).{0,18}(?:college|обучен)|(?:материнск|маткапитал|грант).{0,22}(?:оплат|обучен)|student visa proof of funds|financial proof for visa|право на образование|tuition centre|private tuition fees? near me|сколько стоит репетитор')
ED=rx(r'college|univer|undergrad|education|school|learner|stud(?:ent|y|ies|ying|ium|ien)|enrol|admission|tuition|training fees?|matr[ií]cula|[ée]tudiant|[ée]tudes|m[aá]ster|doctorado|frais de scolarit|cvec|scolar|universitar|studien|вуз|универ|поступ|обуч|уч[её][бт]|колледж|школ|магист|бакалавр|аттест|学[费費]|學[费費]|留[学學]|大[学學]|学生|學生|الرسوم الدراسية|جامع|مدرس|دراسة|留位|留座|net price|留学|留學|학비|유학|kuliah|học phí|öğrenim ücreti')
MONEY=rx(r'cost|fees?|price|pay|budget|expens|net|refund|compar|сравн|стоимост|цен[аыауе]|заплат|плат|возврат|сколько|бюджет|расход|тариф|frais|co[uû]t|rembours|kosten|geb[uü]hr|preis|precio|coste|cuesta|gratuit|tasse|tarif|matr[ií]cula|[学學][费費]|[费費]|费用|費用|预算|預算|الرسوم|تكلفة|رسوم|biaya|費用|学費|학비|học phí|ücreti')
TOOLS=rx(r'calculat|calculat(?:eur|rice)|rechner|калькулятор|рассчитать.{0,22}бюджет|simulator|simulador|simulat|estimato?r|budget planner|预[算估]工具|預[算估]工具')
PRICE=rx(r'how much|\bpricing\b|price of|what is the cost|total price|сколько стоит|цена (?:за|обучения)|стоимость.{0,16}\d{4}|(?:prix|tarif|tasa|preis|cu[aá]nto cuesta).{0,13}(?:de|tuition|frais|univers|matr[ií]cula|cvec)|cvec.{0,12}(?:tarif|prix)|多少.{0,12}[学學][费費]|[学學][费費].{0,15}多少|كم.{0,15}رسوم')
ACTION=rx(r'^(?:pay|оплатить|payer|pagar|bezahlen|缴纳|繳納|دفع)\b|payment portal|online payment|личн.{0,14}кабинет|оплатить онлайн|оплата онлайн|payment link|оплата через|оплатить.{0,16}за обучен')
GUIDE=rx(r'how(?:\s+to)?|where|what|when|policy|meaning|правила|как|почему|куда|когда|можно ли|comment|qu[eé]|prix|how much|退款政策')
ACADEMIC_URL=rx(r'collegeboard|study|studien|admission|univer|college|.edu[./]|tuition|cost|cvec|fees|tsena|stoimost|cours|vuzopedia|postupi|ucheba|onisep|diplomeo|parcoursup|msk\.|campusfrance|idp\.com|applyboard|internationalschool')

def decide(r):
    q=r['query_normalized']
    url=r['target_url'] or ''
    f=r['lexical_cluster'] or r['cluster']
    if EXTERNAL.search(q) or r['resolution']=='excluded':
        return 'adjacent',f,'','','Смежный расход или операция: подача, экзамен, налог, виза либо финансирование'
    if not f:
        controls=[
          ('K068',r'стоимость проживан.{0,22}общежити|frais de subsistance'),
          ('K066',r'biaya kuliah|学費|留学.{0,18}費用|유학.{0,18}학비|h[oọ]c ph[ií]|[öo][ğg]renim [üu]creti|رسوم (?:المدرسة|مدرسة|جامعة)'),
          ('K069',r'co[uû]t des [ée]tudes|budget [ée]tudiant|quanto costa studiare'),
          ('K068',r'frais de subsistance|co[uû]t de la vie.{0,23}(?:[ée]tude|[ée]tudiant)'),
          ('P14-K73',r'(?:itemized|individual|check).{0,20}tuition (?:bill|statement)|tuition (?:invoice|receipt|bill|schedule)'),
          ('K066',r'(?:universid|grado|m[aá]ster|doctorado|matr[ií]cula).{0,35}(?:precios?|cost[eo]|tasas?)|(?:precios?|cost[eo]|tasas?).{0,35}(?:universid|m[aá]ster|doctorado|matr[ií]cula)|retta.{0,13}universit'),
          ('K070',r'cvec.{0,30}rembours|rembours.{0,18}cvec|退(?:学费|學費)'),
          ('K066',r'quanto costa.{0,18}universit|costo universit|cu[aá]nto cuesta.{0,25}universidad|universit[aà].{0,18}tasse|费用.{0,15}本科'),
          ('K069',r'budget [ée]tudiant|kosten (?:des |eines )?studiums|student budget planner'),
          ('K070',r'cvec.{0,30}rembours|rembours.{0,18}cvec|tuition withdrawal|плат[ау].{0,16}возврат'),
          ('P14-K73',r'cvec.{0,14}paie|paie.{0,16}cvec|оплат.{0,17}обучен|pay cvec|pay.{0,16}tuition'),
          ('K069',r'net price|student budget|cost of attendance|full cost of.{0,18}(?:univers|college)|gesamtkosten studier|学生预算|學生預算'),
          ('K068',r'cost of living|living expenses?|budget etudiant|lebenshaltungskosten|student accommodation cost'),
          ('K066',r'tuition|tuitioning|cost of.{0,21}(?:college|univers)|(?:цена|стоимость) .{0,21}(?:образован|учеб|обучен)|frais|tasse universit|studiengeb|学费|學費|الرسوم'),
        ]
        f=next((family for family,pattern in controls if re.search(pattern,q,re.I)),f)
    if re.search(r'计算机|計算機',q) and not re.search(r'学费|學費|费用|費用|预[算估]|預[算估]|价格|價格|多少钱|多少錢',q):
        return 'adjacent',f,'','','Китайская формулировка относится к информатике, бюджетного признака нет'
    if f not in FAMILY or not (ED.search(q) or ACADEMIC_URL.search(url)):
        return 'ambient',f,'','','Связь с образовательным бюджетом из запроса и выбранного контекста не установлена'
    if f=='K066' and not MONEY.search(q) and not re.search(r'^tuition$|платное обучен|платная учеб',q):
        return 'ambient',f,'','','Нативная метка без ценового предмета в формулировке'
    if re.search(r'tax|вычет|irs|federal student loan|repayment',q) and f in ('K070','P14-K73'):
        return 'adjacent',f,'','','Налог, кредит или финансирование рассматриваются отдельно'
    if f in ('K066','K067','K068','K069') and TOOLS.search(q):
        corrected=f if f=='K068' else 'K069'
        return 'accept',corrected,'D2','I06','Запрос инструмента с вводом данных. Видимость результата подтверждается отдельно'
    if f in ('K066','K067') and re.search(r'rembours|refund|возврат|вернуть',q):
        f='K070'
    if f=='K067' and re.search(r'pay|payer|paiement|оплат|pagar',q):
        f='P14-K73'
    if f=='P14-K74':
        direct=bool(re.search(r'paid|buy|hire|consult\w*|fees?|price|заказать|платн|цен[аыу]',q,re.I))
        return 'accept',f,'D3' if direct else 'D2','I09','Запрошен расчёт с личными параметрами или специалистом; платёж за услугу проверяется отдельно'
    if f=='P14-K73' and ACTION.search(q) and not GUIDE.search(q):
        return 'accept',f,'D3','I15','Операция по оплате учреждения или официального сбора. Получатель уточняется отдельно'
    if f in ('K066','K067','K069','K071','P14-K73') and (PRICE.search(q) or re.search(r'quanto costa',q)):
        note='Явный ценовой запрос о плате за обучение, официальный сбор или бюджет. Отдельная продажа расчёта не следует из фразы'
        return 'accept',f,'D3','I10',note
    if f=='K067' and re.search(r'attestation cvec|cvec (?:attestation|certificate)',q):
        return 'accept',f,'D2','I08','После сбора или освобождения пользователю нужен документ'
    if f=='P14-K72' and re.search(r'compare|сравн|comparaison|comparar',q):
        return 'accept',f,'D2','I03','Запрос сопоставления затрат между вариантами'
    return 'accept',f,'D1',FAMILY[f],'Справка о тарифе, составляющих бюджета, платеже или правилах'

with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    wr=csv.writer(dst)
    wr.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for r in csv.DictReader(src):
        result=decide(r)
        wr.writerow((r['query_id'],*result))
        counts[result[:3]]+=1
    for key,value in sorted(counts.items()):print(*key,value,sep='\t')
