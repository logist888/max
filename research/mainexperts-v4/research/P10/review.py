"""Classify exam lifecycle intent and distinguish official fees from preparation."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def rx(s):return re.compile(s,re.I)
EXAM=rx(r'\b(?:ielts|toefl|sat|psat|lsat|act|gre|pte|gmat|testdaf|delf|dele|tcf|hsk|hkdse|dse|psle|gaokao|ap|bac|dnb|егэ|огэ|гвэ|впр)\b|duolingo english test|brevet|雅思|托福|高考|中考|文憑試|文凭试|آيلتس|ايلتس|التوفل')
PREP=rx(r'\b(?:prep|preparation|tutors?|tutoring|prep book|practice tests?|certified training|mock test|sample questions)\b|подготовк|репетитор|пробн.{0,11}(?:егэ|огэ)|демоверси|тренаж|schulung|vorbereitung|pr[ée]paration|模拟题|模擬題|备考|備考')
TRANSCRIPT=rx(r'\bgpa\b|ucas (?:tariff|points|calculator)|средн.{0,16}балл.{0,18}(?:аттестат|диплом)|grading system in|school grading scale')
ADMISSION=rx(r'проходн.{0,16}балл.{0,30}(?:поступ|университет|вуз|специальност|колледж|бюджет)|(?:вуз|университет|колледж).{0,30}проходн.{0,16}балл|калькулятор.{0,18}(?:шанс|вуз|поступ)|notas? de corte|(?:minimum|required) (?:ielts|toefl|sat|act).{0,26}(?:for admission|university|college)|admission requirements')
FALSE=rx(r'\b(?:sat down|sat on|act of|act law|gre gmat comparison|act of parliament)\b|результаты конкурс|sat prep book|результаты кардио')
BOOK=rx(r'\bbook\b|\bregister\b|\bsign up\b|записат[ься]*|报名|報名|예약')
MANUAL=rx(r'\b(?:when|how|where|can i|can you|guide)\b|как |когда |можно ли|где |comment |wann |wie |cómo |como |什么时候|何時')
CALC=rx(r'калькулятор|калькул|calculator|converter|convert my|сколько будет|рассчита[йть]|перевести мой|算分')
SEND=rx(r'send.{0,23}(?:scores?|results?)|(?:test report form|send scores|score report)|отправ.{0,26}(?:результат|балл)|submit.{0,24}(?:results?|scores?)')
ADMIN=rx(r'срок.{0,12}действ|сколько.{0,14}действу|validity|valid for|accommodat|адаптац|appeal|апелляц|remark|rescor|re.?score|enquiry on result|score review|cancel|refund|отмена|отменить|отменят|аннулиров')
PRICE=rx(r'\b(?:cost|price|pricing|fee|fees|how much|purchase|buy|pay for)\b|платн|стоимост|цен[аыу]|сколько стоит|prix|tarif|preis|kosten|precio|prezzo|رسوم|费用|費用|多少钱')
PICK=rx(r'\b(?:near me|finder|center search|centre search|availability)\b|ближайш|по городу|центр рядом')
FAMILY={'K040':'I02','K041':'I15','K042':'I14','K043':'I01','K044':'I01','K045':'I10','K046':'I01','K127':'I01','P10-K50':'I01','P10-K51':'I01','P10-K52':'I02'}

def decide(row):
    q=row['query_normalized']; fam=row['lexical_cluster'] or row['cluster']
    url=row['target_url'] or ''
    if row['resolution']=='excluded' or FALSE.search(q):
        return 'exclude',fam,'','','Не образовательная оценка или ложное совпадение'
    if PREP.search(q):
        return 'adjacent',fam,'','','P20/R08: подготовка или тренировочный материал, независимо от официального оператора'
    if TRANSCRIPT.search(q) or ADMISSION.search(q):
        return 'adjacent',fam,'','','P09/P13: конкурс, квалификация или общий расчёт за пределами отдельной экзаменационной попытки'
    if not EXAM.search(q):
        return 'ambient',fam,'','','Не установлен экзамен или явно относящийся образовательный контекст'
    if ADMIN.search(q) and fam not in ('K044','K046') and not re.search(r'отмена егэ(?: в россии| 20\d{2})?$|отменят.{0,22}егэ',q):
        fam='P10-K50'
    if SEND.search(q) and fam in ('P10-K51','K042','K045'):
        fam='P10-K51'
    if fam=='P10-K51' and not re.search(r'send|submit|deliver|otprav|отправ|share|to universit|to colleges|additional|order',q):
        fam='K042'
    if fam not in FAMILY:
        return 'ambient',fam,'','','Не установлен отдельный шаг P10'
    if fam=='K045':
        if not PRICE.search(q):
            return 'ambient',fam,'','','Стоимость экзамена не выражена однозначно'
        return 'accept',fam,'D3','I10','Запрос цены официальной операции; выручка подготовки и партнёра не следует'
    if fam=='K041' and BOOK.search(q) and not MANUAL.search(q):
        return 'accept',fam,'D3','I15','Пользователь ищет действие записи; оплата и завершение отдельно не наблюдались'
    if fam=='K042':
        action=bool(re.search(r'провери|узна|посмотр|получи|паспор|личн|check|view|retrieve|\bmy\b|login|查看|查[询詢]|查分',q)) and not re.search(r'когда|when|где|where',q)
        return 'accept',fam,'D2' if action else 'D1','I14' if action else 'I01','Срок, правила получения или запрос доступа к результату попытки'
    if fam=='K041' and not MANUAL.search(q):
        return 'accept',fam,'D2','I15','Поиск формы или канала регистрации; намерение купить отдельно не установлено'
    if fam=='K043' and CALC.search(q) and not re.search(r'шкала|таблиц|сколько.*(?:вуз|поступ)',q):
        return 'accept',fam,'D2','I06','Пересчёт с вводом; наличие вычислителя устанавливается отдельно'
    if fam in ('P10-K50','P10-K51') and PRICE.search(q):
        return 'accept',fam,'D3','I10','Поиск цены дополнительной операции официального оператора'
    if fam=='P10-K52' and PICK.search(q):
        return 'accept',fam,'D2','I02','Инструмент поиска центра или места поблизости'
    if fam=='K046' and re.search(r'балл|разбаловк|grade boundaries',q) and not re.search(r'формат|структур|длительност',q):
        fam='K043' if re.search(r'shkal.{0,12}perevod|perevod.{0,10}ball|score-conversion',url) else 'K127'
    return 'accept',fam,'D1',FAMILY[fam],'Публичная справка о конкретной операции или экзамене'

with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    w=csv.writer(dst);w.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for row in csv.DictReader(src):
        result=decide(row);counts[result[:3]]+=1;w.writerow((row['query_id'],*result))
    for k,v in sorted(counts.items()):print(*k,v,sep='\t')
