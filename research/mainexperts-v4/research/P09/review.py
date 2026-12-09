"""Adjudicate P09 queries. Formal rules, prior selection and forecasts are separate."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--signals',type=Path)
a=p.parse_args()
if a.signals:
    with a.signals.open() as f:
        signals={r['query_id']: r for r in csv.DictReader(f)}
else:
    signals={}

def rx(s):return re.compile(s,re.I)

EDU=rx(r'поступ|гимназ|лице[йя]|колледж|вуз|универ|институт|магист|бакалавр|при[её]м в|[а-я]*школ|college|undergraduate|graduate school|school|univer[sc]|admission|admit|enrol|applicant|course|programme|program|student|ATAR|candidature|[ée]tud|parcoursup|formation|concours|studium|studieng|hochschul|abitur|zulassung|ausbildung|grado|universit[aàà]|cap d.etud|cut.?off|целева[яые] квот|قُبول|القبول|جامع|高考|入学|入學|招生|录取|錄取|報考|报考|校網|学区')
NON_ED=rx(r'hospital admission|hospital admissions|nationality requirements for passport|lottery admission|immigration entry requirements|entry requirements (?:to visit|for tourism)|ticket (?:entry|admission)|при[её]м на работу|стерилизация|конкурс красоты|зачисление средств|pola?nd entry requirements for travelers|covid entry requirements')
WAIT=rx(r'списк[а-я]+ поступающ|рейтингов[а-я]+ списк[аи] абитуриент|конкурсн.{0,15}спис|liste d.attente|waitlist|wait.list|rang dans la liste|graduatoria|(?:录取|錄取).{0,10}(?:排名|位次)')
TIE=rx(r'равенств.{0,25}(?:балл|конкурс)|tie.?break|формул.{0,25}конкурс|порядок.{0,16}ранжир|classement.{0,18}ex [aæ]equo|criterios de desempate')
CATCH=rx(r'catchment|enrolment zone|enrollment zone|закреплен|закреплён|прописке|carte scolaire|校網|学区')
FORECAST=rx(r'chance|probabilit|predict|predictor|simulateur parcoursup|parcoursup.{0,18}simulateur|шанс|вероятност|概率.{0,15}录取|錄取.{0,15}機率')
CONVERSION=rx(r'шкала.{0,10}перевод|перевод.{0,14}балл|первичн.{0,22}балл|тестов.{0,12}первич|как рассчитать баллы егэ|how to convert|convert .{0,18}score|raw score|score conversion|sat score calculator|sat score range|сдать егэ на|балл.{0,15}для аттестат|(?:minimum|lowest|highest|perfect) sat score$|сколько баллов егэ нужно чтобы сдать')
SUBJECT=rx(r'(?:(?:русск|математик|истори[ия]|обществ[а-я]*|физик|хими[ия]|информатик|биологи[ия]|литератур|английск|географи|немецк).{0,28}(?:егэ|огэ|балл)|(?:егэ|огэ).{0,35}(?:русск|математик|истори[ия]|обществ|физик|хими[ия]|информатик|биологи[ия]|литератур|английск|географи|немецк))')
NAMED=rx(r'универ|институт|вуз|колледж|специальност|поступ|мг[ути]|спб[гг]|мфти|мгимо|мэи|медицинск|ранхигс|вшэ|рг[агс]|(?:^|\b)(?:ucla|mit|oxford|cambridge)\b|университет|курса|программ|бакалавр|магистр')
GENERIC_CALC=rx(r'калькулятор.{0,15}(?:егэ|огэ|балл)|(?:ege|exam|sat|atar).{0,16}calculator|ucas tariff calculator|калькулятор поступлен')
HISTORY=rx(r'проходн.{0,18}балл|проходнои.{0,15}бал|notas? de cortes?|notes? de tall|rang du dernier|cut.?off|numerus clausus|\bnc (?:werte|tabelle|nachrück)|分数线|分數線|lowest admitted|نسب.{0,16}القبول|historical entry grades')
MINIMUM=rx(r'минимальн.{0,20}балл|порогов.{0,20}балл|(?:minimum|threshold|required).{0,18}(?:grade|score|atar|gpa|ielts|ib points|points)|(?:admission|entry).{0,30}minimum|note minimale|nota m[ií]nima|minimum d.admission|(?:最低|最低的).{0,12}(?:入学|入學|录取|錄取)')
SEATS=rx(r'бюджетн.{0,8}мест|число мест|мест.{0,12}бюджет|сколько мест|контрольные цифры|число платн|admissions? seats|seats available|capacit[ée] d.accueil|plazas ofertadas|名额|招生计划')
LIST=rx(r'\b(?:list|best|top|which universities|universities with)\b|^(?:вузы|университеты|колледжи|институты).{0,35}(?:\bс\b|где)|(?:каталог|список|куда).{0,24}(?:вуз|поступ|балл)')
QUOTA=rx(r'квот|льгот.{0,18}поступ|целев[а-я]* набор|quota|cupos|配额|名額限制|حصة.{0,15}القبول')
ALTERNATIVE=rx(r'fachabi|без (?:егэ|огэ|аттестат|собеседован|экзамен|бакалав)|without (?:ielts|toefl|sat|abitur|a levels?)|test.?optional|alternative (?:entry|admission|access)|zweiter bildungsweg|ohne (?:abitur|nc|matura|ausbildung)|sans (?:le )?bac|senza test|sin selectividad|\bdaeu\b|через подготовител|по внутренним экзамен|по собеседованию|免試|免试|无需雅思')
INTERVIEW=rx(r'interview|собеседован|entretien|vorstellungsgespr|colloqui[oa]')
PREP=rx(r'подготов|вопросы.{0,14}собесед|как пройт|tips|sample questions|practice|prepar|réussir.{0,22}entretien|mock interview')
PERSONAL=rx(r'am i eligible|do i qualify|can i (?:get in|apply|enrol|admit|enter|study)|could i apply|можно ли поступ|могу ли поступ|подхожу ли|с [0-9]{2,3} балл|проверка допуска|существует ли допуск|kann ich mit|was kann ich mit|eligibility (?:checker|check|audit)|admission (?:assessment|audit)|simulateur.{0,12}admissibil|个人.{0,18}资格')
TOOL=rx(r'калькулятор|рассчитать|\bcalculator\b|\bchecker\b|\bpredictor\b|simulateur|rechner|finder|провер[а-я]*.{0,12}по адресу|check.{0,24}by (?:postcode|address)')
OFFICIAL=rx(r'entry requirements|admission requirements|условия.{0,10}поступ|правила.{0,12}при[её]м|требования.{0,13}поступ|requirements.{0,18}admission|voraussetzungen|requisitos|conditions d.admission|入[学學]|录取|錄取|报考|報考|申請|申请|شروط.{0,10}القبول')
P13=rx(r'\b(?:wes|zab|ecctis)\b|academic credential evaluation|credential evaluation report|recognition of (?:my|foreign) degree|foreign diploma equivalence|апостил|нострификац|подлинность диплома|оценка диплома для иммиграции')
P11=rx(r'application (?:fee|deadline|form)|пошлин|документы для зачисления|как подать заявление|admission form|dossier d.inscription')
RATE=rx(r'acceptance rate|admission rate|admit rate|taux d.acc[eè]s|admission statistics|overall offer rate')
AUDIT=rx(r'admissions? eligibility (?:assessment|check|audit|verification)|(?:eligibility|formal entry) assessment.{0,20}(?:university|admission)|review of (?:my|your) (?:entry|admissions?) eligibility|проверка (?:индивидуального )?допуска к поступлению|аудит соответствия.{0,20}требованиям.{0,15}поступления|провер[а-я]*.{0,18}(?:допуск|соответств).{0,25}(?:в вуз|поступлен|требован)')
BUY=rx(r'price|pricing|fee for|how much|\bbuy\b|\border\b|pay for|\bpaid\b|стоимост|сколько стоит|цен[аыу]|заказ[а-я]*|купить|(?<!бес)платн|prix|tarif|preis|kosten')

def have(signal,k):
    return signal.get(k) in ('true','True','1')

def classify(row):
    q=row['query_normalized']; lexical=row['lexical_cluster']; prior=row['prior_cluster']; fam=lexical or row['cluster']
    uri=row['target_url'] or ''; signal=signals.get(row['query_id'],{})
    edu=bool(EDU.search(q) or NAMED.search(q) or have(signal,'edu_url'))
    if NON_ED.search(q) or row['resolution']=='excluded':
        return 'exclude',fam,'','','Не относится к образовательному приёму'
    if re.search(r'visa interview|interview.{0,24}(?:student visa|study permit)|виз.{0,15}собеседован',q):
        return 'adjacent',fam,'','','P16: собеседование на визу'
    if P13.search(q) and not (PERSONAL.search(q) or OFFICIAL.search(q)):
        return 'adjacent',fam,'','','P13: признание либо оценка выданной квалификации'
    if BUY.search(q) and AUDIT.search(q) and not (P11.search(q) or P13.search(q)): 
        return 'accept','K033','D3','I10' if re.search(r'price|cost|сколько|стоимост|цен|tarif|prix|preis',q) else 'I11','Запрос цены или покупки индивидуальной проверки требований'
    if CONVERSION.search(q):
        return 'adjacent',fam,'','','P10: пересчёт, шкала или порог отдельного экзамена'
    if SUBJECT.search(q) and not NAMED.search(q) and not re.search(r'для поступл|последнего зачис',q) and fam in ('K037','K126','K038'):
        if MINIMUM.search(q) and (re.search(r'для поступ|для вуза|рособрнадзор',q) or have(signal,'formal_url')):
            return 'accept','K126','D1','I01','Официальный порог участия; год и мера подтверждаются источником'
        return 'adjacent',fam,'','','P10: предметный балл без определённой программы или процедуры'
    if P11.search(q) and not OFFICIAL.search(q):
        return 'adjacent',fam,'','','P11: сбор, форма либо административная подача'
    if RATE.search(q) and not (FORECAST.search(q) or HISTORY.search(q)):
        return 'adjacent',fam,'','','P07: агрегат приёма без индивидуального прогноза'
    if fam=='P09-K40' and WAIT.search(q) and (edu or have(signal,'competition_url')) and not re.search(r'приказ.{0,15}зачислен|список зачисленных|final offer',q):
        return 'accept',fam,'D1','I04','Положение в опубликованном конкурсе, срез или метод чтения очереди'
    if fam=='P09-K41' and TIE.search(q) and edu:
        return 'accept',fam,'D1','I01','Формула отбора или разрешение равенства'
    if fam=='P09-K42' and re.search(r'排名|rankings?|рейтинг',q) and not TOOL.search(q):
        return 'adjacent',fam,'','','P07: рейтинг школ; округ остаётся контекстом'
    if fam=='P09-K42' and (CATCH.search(q) or re.search(r'прописка|priority distance|schulbezirk',q)):
        tool=bool(TOOL.search(q) or re.search(r'по адресу|по прописке|查[询詢]',q))
        return 'accept',fam,'D2' if tool else 'D1','I07' if tool else 'I04','Территория и право участия в школьном распределении'
    if FORECAST.search(q) and (fam=='K038' or edu):
        return 'accept','K038','D2','I06','Явный запрос индивидуального прогноза или симулятора'
    if fam=='P09-K43':
        if re.search(r'^(?:c[oó]mo calcular|how to calculate|как рассчит)',q):
            return 'accept',fam,'D1','I01','Запрос правила или объяснения формулы. Инструмент в формулировке не запрошен.'
        return 'accept',fam,'D2','I06','Расчёт конкурсного балла либо сравнение с исторической границей. Вероятность не следует из формулировки.'
    if GENERIC_CALC.search(q) and not FORECAST.search(q):
        if have(signal,'conversion_url'):
            return 'adjacent',fam,'','','P10: интерфейс пересчёта баллов; конкурсный прогноз не следует из запроса'
        return 'ambient',fam,'','','Калькулятор ЕГЭ или набора без определённого результата либо каталожный ввод'
    if re.search(r'最低.{0,8}(?:录取|錄取)分|(?:录取|錄取).{0,8}最低分',q) and (have(signal,'history_url') or '/provinceline' in uri):
        return 'accept','K037','D1','I01','Минимум фактически зачисленных по региону, не условие участия'
    if MINIMUM.search(q) and (edu or have(signal,'formal_url')):
        return 'accept','K126','D1','I01','Установленный порог или минимальное правило участия, требует сверки процедуры и года'
    if HISTORY.search(q) or lexical=='K037' and re.search(r'indicative grade profile|provisional cut',q):
        if not edu and not have(signal,'history_url') and not lexical:
            return 'ambient',fam,'','','Нет образовательного объекта, года или исторической посадочной'
        return 'accept','K037','D1','I01','Исторический конкурсный результат; текущее правило и прогноз проверяются отдельно'
    if QUOTA.search(q) and (edu or prior=='K036' or lexical=='K036'):
        return 'accept','K036','D1','I01','Квота, особое основание или целевой режим поступления'
    if SEATS.search(q) and (edu or prior=='K035'):
        if (LIST.search(q) or re.search(r'(?:вузы|университеты|колледжи|институты).{0,44} с бюджетн',q)) and not re.search(r'сколько|числ|количеств|план|период|202[0-9]|контрольн',q):
            return 'adjacent','K035','','','P06: каталог с наличием мест как фильтром, без объёма набора'
        return 'accept','K035','D1','I01','План мест и категория набора'
    if INTERVIEW.search(q) and (edu or prior=='K039' or lexical=='K039'):
        if PREP.search(q) and not re.search(r'обязательн|required|mandatory|exigence|obligatoire',q):
            return 'adjacent','K039','','','P10/P20: подготовка к собеседованию, а не обязательность'
        return 'accept','K039','D1','I01','Условие или этап вступительного собеседования'
    if ALTERNATIVE.search(q) and (edu or prior in ('K034','K139') or lexical in ('K034','K139')):
        target='K139' if fam=='K139' or re.search(r'без|without|ohne|sans|senza|免試|免试|无需',q) else 'K034'
        return 'accept',target,'D1','I01','Действующее альтернативное основание либо обход типичного барьера'
    if re.search(r'^(?:можно ли|как|куда).{0,15}поступ.{0,36}после (?:колледж|техникум)',q) and not re.search(r'\d{2,3} балл|с моим|мой|моим|моего|аттестат|диплом',q):
        return 'accept','K034','D1','I01','Общее правило после СПО. Персональный ввод не запрошен.'
    if PERSONAL.search(q) and (edu or prior=='K033'):
        return 'accept','K033','D2','I07' if TOOL.search(q) else 'I04','Индивидуальное соответствие одному или нескольким условиям'
    if OFFICIAL.search(q) and (edu or prior=='K032'):
        return 'accept','K032','D1','I01','Условия конкретного образовательного допуска либо официальное объяснение'
    if lexical=='K032' and edu and (prior in ('K032','K033') or have(signal,'edu_url') or re.search(r'conditions d.admission|voraussetzungen|requisit[oi]|شر[وط]+|入学|入學|报考|報考|申请|申請',q)):
        return 'accept','K032','D1','I01','Местная формулировка условий допуска'
    if prior in ('K033','K034','K139') and edu and re.search(r'(?:допуск|поступ|принят|entry|admiss|zulass|studier)',q):
        return 'accept',prior,'D1','I04' if prior=='K033' else 'I01','Пограничный сценарий с применимой исходной задачей v4'
    return 'ambient',fam,'','','Навигация, широкая формулировка, вторичная связь либо неопределённая задача допуска'

with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    w=csv.writer(dst);w.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for r in csv.DictReader(src):
        result=classify(r);counts[result[:3]]+=1;w.writerow((r['query_id'],*result))
    for k,v in sorted(counts.items()):print(*k,v,sep='\t')
