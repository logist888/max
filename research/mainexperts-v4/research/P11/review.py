"""Separate document completeness, supporting materials and the official submission."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
def rx(s):return re.compile(s,re.I)
ADJ=rx(r'scholarships?|financial aid|бюджет.{0,10}стипенд|виза|визу|visa|study permit|immigra|green card|apostille|апостил|nostrif|ностриф|credential evaluation|verification of (?:my |a )?degree|job application|cv for jobs|bewerbung.{0,11}(?:praktikum|arbeit|job)|университет.{0,21}(?:аккредитац|лицензи)')
POST=rx(r'application status|status of (?:my |the )?application|track (?:my |the )?application|accept (?:my |the )?offer|провер.{0,12}статус заяв|статус поступл|приказ.{0,14}зачисл|после подачи заявления')
ELIG=rx(r'minimum (?:gpa|grade|score)|eligibility (?:criteria|requirements)|проходн.{0,14}балл|eligibility checker|требован.{0,15}для виз')
PAID=rx(r'\b(?:buy|pay|pricing|price|cost|hire|order|fee|fees)\b|(?<!бес)платн|купить|стоимост|цен[аыу]|заказать|prix|tarif|preis|kosten')
ACTION=rx(r'^(?:submit|apply|подать|заполнить)|portal|онлайн|через госуслуг|confirmer|d[ée]poser|网上|網上')
GUIDE=rx(r'^how|^как|^когда|^куда|^comment|^quand|^what|^какие|^какой')
PRODUCE=rx(r'пример|образец|template|sample|review|checklist|аудит|проверк|checker|generator|schreiben lassen')
ED=rx(r'college|univer[sc]|school|admission|education|ucas|parcoursup|studium|hochschul|mon master|вуз|университет|поступ|колледж|школ|магистр|бакалавр|abitur|入[学學]|大学|大學|الجامع')
groups={'K048':'I01','K050':'I08','K054':'I04','K055':'I01','K056':'I15','K117':'I09','P11-K50':'I10','P11-K51':'I01'}

def decide(row):
    q=row['query_normalized']; f=row['lexical_cluster'] or row['cluster']; url=row['target_url'] or ''
    if row['resolution']=='excluded':return 'exclude',f,'','','Вне образовательной заявки'
    if ADJ.search(q) or POST.search(q) or ELIG.search(q):return 'adjacent',f,'','','Смежный предмет: финансирование, допуск, диплом, виза или состояние после подачи'
    edu=bool(ED.search(q) or re.search(r'ucas|parcoursup|commonapp|college|admissions?|uni-assist|postupi|vuzopedia|ucheba|onisep',url))
    if f not in groups or not edu and f not in ('K050','K048','P11-K50') and not row['lexical_cluster']:
        return 'ambient',f,'','','Предмет или этап образовательной заявки не установлен'
    if f in ('K054','K117') and not ED.search(q) and not re.search(r'admissions?|university|college|uni-assist|parcoursup',url):
        return 'adjacent',f,'','','Не подтверждён вузовский контекст проверки или помощи'
    if re.search(r'holistic application review|help with university fees|financial help.{0,12}fees',q):
        return 'adjacent',f,'','','P09: модель оценки заявки или P15: финансирование'
    if f=='K054' and re.search(r'checklist|чек.?лист',q):
        return 'accept','K048','D2','I08','Запрошен список или шаблон, без индивидуальной проверки'
    if f=='K054' and GUIDE.search(q):
        return 'accept',f,'D1','I01','Правила проверки комплекта'
    if f=='K050' and (row['prior_service']=='P23' or re.search(r'write.{0,18}(?:my|for me)|essay writing service|написать за меня|ghostwrit',q)):
        return 'adjacent',f,'','','P23: подготовка или написание отдельного текста; не аудит пакета'
    if f=='K055' and re.search(r'(?:deadline|срок|дата|когда|quand|frist|plazo|截止)',q) and not re.search(r'(?:how and when|как и когда|порядок|process|portal|через)',q):
        return 'adjacent',f,'','','P05: сроки как отдельная задача; календарь сохранён среди смежных'
    if f=='K056' and re.search(r'егэ|огэ|sat exam|ielts exam',q):
        return 'adjacent',f,'','','P10: экзаменационное заявление'
    if f=='K056' and GUIDE.search(q):f='K055'
    if f=='P11-K50':
        return 'accept',f,'D3' if PAID.search(q) and not re.search(r'waiver|без сбора|освобожд',q) else 'D1',groups[f],'Официальный сбор или его освобождение, отдельно от услуги R01'
    if f in ('K054','K117','K050') and PAID.search(q):
        return 'accept',f,'D3','I10','Платный запрос на проверку, помощь или отдельный материал согласно кластеру; покупка не подтверждается запросом'
    if f=='K056' and ACTION.search(q):
        return 'accept',f,'D2','I15','Запрос официального интерфейса подачи'
    if f=='K054' or f=='K050' and PRODUCE.search(q):
        return 'accept',f,'D2',groups[f],'Явный запрос проверки или готового элемента. Глубина результата проверяется по маршруту'
    return 'accept',f,'D1',groups[f],'Публичная инструкция или информация о подготовке учебной заявки'
with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    w=csv.writer(dst);w.writerow(('query_id','decision','cluster','evidence','intent','note'));counts=Counter()
    for r in csv.DictReader(src):
        x=decide(r);counts[x[:3]]+=1;w.writerow((r['query_id'],*x))
    for k,v in sorted(counts.items()):print(*k,v,sep='\t')
