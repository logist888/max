"""Distinguish decisions, acceptance, enrollment, external deposits and R07."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def rx(s):
    return re.compile(s,re.I)

ED=rx(r'colleges?|univer[sc]|school|admiss|admit|enrol[l]?ment|undergrad|ucas|parcoursup|mon.master|immatricolaz|zulassungsbescheid|studienplatz|studienbeginn|immatrikulat|hochschul|jupas|matriculation|вуз|универ|поступ|зачислен|школ|колледж|录取|錄取|入学|入學|留位|留座|التسجيل|الجامع|matr[ií]cula')
ADJ=rx(r'visa|study permit|student pass|виз[аыуы]|council housing|health insurance|hospital|surgery|quir[uú]rgica|medicaid|driver licen|myanmar matriculation exam|immatrikulationsbescheinigung|student id cards?|(?:tuition|matr[ií]cula).{0,18}(?:loan|interest)|cu[aá]nto cuesta la matr[ií]cula|материальн.{0,18}помощ|(?:matricula|matrícula) selectividad|\b(?:егэ|огэ)\b.{0,17}(?:действ|результ)|учебн.{0,12}отпуск|deferring university halfway|after beginning|плат[аы].{0,14}за обучение|deadline.{0,16}apply|application fee|apply to|application deadlines|preinscri|prestito|credit card|job offer|sole offer|rental deposit|discount offer|sales offer|conditional offer (?:mortgage|employment)|приказ.{0,15}(?:министерства|об отчислении|о переводе|увольн)|правила приема|проходн.{0,9}балл')
PAID=rx(r'\b(?:buy|pay|payment|pricing|price|cost|hire|order|fee|fees|refund|deposit)\b|плат[аыуёж]|оплат|депозит|возврат|купить|стоимост|цен[аыу]|заказать|prix|tarif|preis|kosten|留位[费費]|留座費|inscription.*acompte')
SIGNAL_ACTION=rx(r'^(?:accept|decline|enroll|enrol|view|check|appeal|pay|confirm|принять|отклонить|оплатить|подать|проверить)\b|portal|login|кабинет|онлайн|статус|check.*(?:decision|result)|(?:how to|как).{0,19}(?:accept|decline|reply|confirm|check|принять|проверить|подтвердить)|接受录取|確認錄取|查[询詢]')
DEC_GUIDE=rx(r'what|meaning|значит|что (?:такое|это)|definition|когда|when|date|срок|дата|calend|procedure|порядок|требован')
PERSONAL=rx(r'compare|comparing|review|audit|consult|decision support|analyse|analy[sz]e|сравн|разбор|помощь|avis personnalis|vergleich|comparar')
DEFER_STATE=rx(r'deferred (?:by|from|meaning)|got deferred|deferr(?:al|ed).{0,18}early action|early decision deferr')
RULES={'K057':'I04','K058':'I14','K059':'I15','K060':'I04','K061':'I14','P12-K62':'I15','P12-K63':'I10','P12-K64':'I08','P12-K65':'I03'}
def campaign(row):
    q=row['query_normalized']
    f=row['lexical_cluster'] or row['cluster']
    url=row['target_url'] or ''
    edu=bool(ED.search(q) or re.search(r'ucas|parcoursup|admissions?|college|univers|vuzopedia|postupi|ucheba|jupas|ntu\.edu|sutd\.edu|onisep|schoolfinder|hochschulstart',url,re.I))
    if ADJ.search(q) or row['resolution']=='excluded':
        return 'adjacent',f,'','','Смежная задача или иной предмет: подача заявки, цена обучения, иммиграция либо учебный статус'
    if re.search(r'конкурсн.{0,15}спис|рейтинг поступ|спис[окки].{0,10}поступающ|graduatoria|вступительн.{0,12}экзамен',q,re.I) and not re.search(r'зачисл|ammess[io]|scorriment|immatricol|assegnat',q,re.I):
        return 'adjacent',f,'','','Ранжирование до подтверждённого исхода относится к P09'
    if re.search(r'^(?:conditional|unconditional|provisional) offer(?: meaning)?$',q,re.I) and not re.search(r'ucas|admissions?|college|univers|study|parcoursup',url,re.I):
        return 'ambient',f,'','','Тип предложения не восстановлен'
    if not f:
        localized = [
            ('K059', r'firm.{0,24}insurance.{0,15}ucas|ucas.{0,20}(?:firm|insurance)|decline admission to (?:a |the )?college|national college decision day'),
            ('K058', r'parcoursup.{0,20}(?:attente|rang)|mon master.{0,18}liste d.attente|liste d.attente.{0,14}master'),
            ('K061', r'early (?:decision|action).{0,20}(?:dates?|release)|deferred college|what does it mean to get deferred from a college|deferred from university|adjudicaciones?.{0,20}(?:universidad|master)|спис[окки].{0,16}зачисл|стало известно о зачислении'),
            ('K060', r'defer.{0,20}(?:university|college) place'),
            ('K057', r'was ist ein zulassungsbescheid|uni zulassungsbescheid|admission letter|letter of acceptance'),
            ('P12-K62', r'cuando se hace la matr[ií]cula de la universidad|inscription administrative|immatrikulation'),
            ('P12-K63', r'tuition deposit'),
        ]
        f=next((family for family,pattern in localized if re.search(pattern,q,re.I)),f)
    if f not in RULES:
        if re.search(r'matriculation|matriculation meaning',q) and re.search(r'matriculation\.smu\.edu\.sg|ntu\.edu\.sg/.{0,50}matriculation',url):
            f,edu='P12-K62',True
        elif re.search(r'liste d.attente',q) and re.search(r'parcoursup|monmaster|mon-master',url):
            f,edu='K058',True
        elif re.search(r'insurance choice|college acceptance deadline|ucas reply deadline|how to accept college admission',q) and edu:
            f='K059'
        elif re.search(r'adjudicacion(?:es)? andaluc[ií]a|adjudicacion.{0,12}master andaluc',q) and re.search(r'juntadeandalucia|universidad',url):
            f,edu='K061',True
        elif re.search(r'matr[ií]cula.{0,20}(?:grado medio|grado superior|fp)',q) and re.search(r'juntadeandalucia.*(?:matricul|admision)|educaweb.*matricul',url):
            f,edu='P12-K62',True
        elif re.search(r'когда будет известно о зачислении|приказ.{0,26}зачисл',q):
            f,edu='K061',True
    if re.search(r'согласие на зачисление',q):
        f='K059'
    if f=='P12-K63' and re.search(r'tuition deposit',q) and '/international-student-tuition-deposit' in url:
        edu=True
    if f=='K061' and re.search(r'приоритет.{0,16}зачислен|льгот.{0,16}зачислен',q):
        return 'adjacent',f,'','','Правила приоритета до решения относятся к P09'
    if not edu or f not in RULES:
        return 'ambient',f,'','','Образовательный предмет не подтверждён'
    if DEFER_STATE.search(q) or re.search(r'can (?:i|you) defer a clearing offer|defer a clearing offer',q):
        f='K060' if 'clearing offer' in q else 'K061'
    if f=='K058' and re.search(r'(?:daycare|kindergarten|childcare|elementary school).{0,20}waiting list',q,re.I):
        return 'ambient',f,'','','Наличие оффера или официального образовательного решения не установлено'
    if f=='K057' and re.search(r'(?:accept|decline|reply|принять|отклонить|ответить).{0,35}(?:offer|оффер)',q,re.I):
        f='K059'
    if f=='K057' and re.search(r'(?:acceptance letter templates?|sample admission letter|образец\s+письма)',q,re.I):
        return 'accept',f,'D2','I08','Запрошен образец письма, применимый как ориентир, без подтверждения личного решения'
    if f=='P12-K63':
        direct=bool(PAID.search(q) and re.search(r'pay|price|cost|fee|refund|how much|сколько|оплат|возврат|стоимост|留位[费費]|留座費',q,re.I))
        return 'accept',f,'D3' if direct else 'D1','I10' if direct else 'I01','Внешний депозит учреждения за место или его возврат; отдельная операция'
    if f in ('P12-K65','P12-K64') and PAID.search(q):
        return 'accept',f,'D3','I10','Явная цена или заказ разбора либо апелляции; исполнитель и выполненная покупка из запроса неизвестны'
    if (f=='K059' and re.search(r'^(?:подать|оформить|отозвать) согласие на зачисление',q,re.I) and not DEC_GUIDE.search(q)) or (f=='P12-K62' and re.search(r'^(?:ntu|smu|nus) matriculation$',q,re.I)):
        return 'accept',f,'D2','I15','Явный запрос действия или поиск официального рабочего интерфейса зачисления'
    if f=='P12-K65' and PERSONAL.search(q):
        return 'accept',f,'D2','I03','Запрошен разбор или сравнение предложений'
    if f in ('K058','K059','K061','P12-K62','P12-K64') and SIGNAL_ACTION.search(q) and not DEC_GUIDE.search(q) and not re.search(r"^(?:how|как|comment|qui|qué)\s",q,re.I):
        return 'accept',f,'D2',RULES[f],'Запрошен рабочий канал или действие; исполнение интерфейса проверяется отдельно'
    return 'accept',f,'D1','I01' if DEC_GUIDE.search(q) else RULES[f],'Информация о состоянии решения, условиях оффера или оформлении места'

with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    writer=csv.writer(dst)
    writer.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for row in csv.DictReader(src):
        result=campaign(row)
        counts[result[:3]]+=1
        writer.writerow((row['query_id'],*result))
    for key,total in sorted(counts.items()):
        print(*key,total,sep='\t')
