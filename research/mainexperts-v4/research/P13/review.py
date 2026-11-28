"""Adjudicate recognition, comparability and document prerequisites across source projects."""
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

FAMILY={'K062':'I01','K063':'I04','K064':'I04','K065':'I08','K132':'I01','P13-K66':'I15','P13-K67':'I10','P13-K68':'I08','P13-K69':'I01','P13-K70':'I04'}
PROF=rx(r'nurs(?:e|ing).{0,25}licen|license to practice|medical board|recognition of professional qualifications|reconnaissance des qualifications professionnelles|anerkennung.{0,23}(?:approbation|berufsausüb)|approbation|licencia profesional|reconocimiento profesional|лицензи.{0,25}(?:врач|медсестр|юрист)|диплом.{0,8}врач|(?:медицинск\w*|мед) диплом|berufsanerkennung|skilled migration skills assessment')
IMM=rx(r'canadian immigration|for immigration|ircc|express entry|skilled migrant|\bvisa\b|immigrat|иммиграц|виз[аыуы]')
ADJ=rx(r'diploma (?:of |in )?training and assessment|buy (?:a )?(?:fake )?diploma|fake diploma generator|check my grades|балл.{0,12}аттестат|аттестат.{0,10}балл|олимпиад|рсош|аттестат.{0,17}(?:оценк|средн)|нкр лицензия|verification.{0,15}employment|notary near me|проверя(?:ют|ется).{0,27}аттестат.{0,16}при поступлен|application deadline|driver.{0,14}licen|psychological diploma')
ED=rx(r'dipl[oô]m|degree|credential|academic|qualific|school certificate|transcript|educati|titre|t[ií]tulo|zeugnis|abschluss|uni[çv]|laurea|ностриф|диплом|аттестат|образован|вуз|университ|перезач|学[历位]|學[歷位]|[毕畢][业業]证|شهاد|مؤهلات')
GUIDE=rx(r'^(?:what|how|ка[кк]|что|как(?:ие|ой)|comment|qu[eé]|c[oó]mo|wie|was|che cosa|如何|怎么|كيفية)\b|meaning|requirements|procedure|процедур')
FEE=rx(r'cost|how much|price|fee|charges|cu[aá]nto cuesta|buy|order|tarif|prix|preis|kosten|precio|tasa|сколько|стоимост|оплат|пошлин|цен[ауые]|заказать|费用|費用|رسوم')
ACTION=rx(r'(?:apply|register|order|request|verify|check|lookup|validation|search|solicitar|r[eé]clamer|beantragen|demander|провер|поиск|получ|восстанов|заказ|подат|查[询詢]|申請|申请|معادلة)\w*')
OPERATORS=rx(r'(?<!\w)(?:wes|ece|ecctis|uk enic|zab|anabin|cimea|cicic|iqas|ices|naces|cscse|chsi|cas|sqaa|enic.naric)(?!\w)|фрдо|главэкспертцентр|главэксперт центр|рособрнадзор.{0,13}диплом')
URL_PROOF=rx(r'anabin|zab\.kmk|/(academic|international|credential)[^?#]{0,70}(?:recognition|evaluation)|nic\.gov\.ru|nic\.org\.ru|cicic\.ca|unesco.{0,30}recognition|ecctis|enic-naric|wes\.org|cimea|equivalen|homologac|nostrif|nostrif|qualification.recogni|nostrifi|nostrifi|chsi\.com|cscse\.edu')
RECOG=rx(r'educational credential (?:assessment|evaluation)|academic recognition|for (?:college|university|higher education)|recognition.{0,25}diploma|recognition.{0,18}foreign|nostrif|ностриф|for recognition|при признани|для признани|признани.{0,16}диплом|homologaci|anabin|zab\b|cimea|cscse|学历认证|學歷認證')

def decide(r):
    q=r['query_normalized']
    url=r['target_url'] or ''
    f=r['lexical_cluster'] or r['cluster']
    if ADJ.search(q) or r['resolution']=='excluded' or 'early-childhood-education' in url and re.search(r'\bece\b',q):
        return 'adjacent',f,'','','Смежная задача или иной объект: проверка оценок, учебная программа или сторонние документы'
    if PROF.search(q) or IMM.search(q):
        return 'adjacent',f,'','','Отдельная профессиональная или миграционная процедура. Оператор и применимость отличаются'
    if not f:
        controls=[
            ('K065',r'بدل فاقد|بدل مفقود|replacement of school certificate'),
            ('K063',r'[ée]quivalence.{0,35}dipl[oô]me|dipl[oô]me.{0,20}[ée]quivalence'),
            ('K062',r'признани\w*.{0,28}диплом|признани\w*.{0,30}образован'),
            ('P13-K67',r'^tasa.{0,16}homolog.{0,15}bachiller'),
            ('P13-K70',r'recognition of prior learning|перезач[её]т.{0,18}(?:дисциплин|кредит|результат)|convalidaci[oó]n de estudios|credit transfer evaluation|riconoscimento.{0,16}crediti'),
            ('P13-K68',r'(?:تصديق|توثيق).{0,20}(?:شهاد|الشهاد)|attestation.{0,20}(?:khda|dipl[oô]me)|khda.{0,18}(?:certificate|attestation)'),
            ('K062',r'留服认[证證]|留服認[证證]|overseas qualification unit|overseas degree assessment|diplom anerkennung|riconoscimento laurea estera|اعتراف.{0,15}الشهادات|معادلة المؤهلات'),
            ('K063',r'credential assessment report|international credential evaluation service|anerkennung diplom.{0,16}schweiz'),
            ('P13-K67',r'\b(?:wes|ece|ecctis|zab|cimea|cscse|anabin)\b.{0,18}(?:fees?|cost|prices?|tarif|preis|kosten)|(?:fees?|cost|prices?|tarif).{0,18}\b(?:wes|ece|ecctis|zab|cimea)\b|学历.{0,18}(?:认证费|認證費)|признан.{0,17}диплом.{0,14}цен'),
            ('P13-K66',r'\b(?:wes|ece|cimea|ecctis)\b.{0,25}(?:order|apply|application|registration)|portal.{0,16}(?:anabin|wes|ecctis)|学信网学历认证|境外学历认证'),
            ('K064',r'фрдо|проверка.{0,22}диплом|проверить.{0,20}диплом|学信网.{0,20}(?:验证|查)|(?:学位|學位).{0,8}(?:验证|驗證)|квалифицированн.{0,20}реестр.{0,18}диплом'),
            ('K063',r'\b(?:anabin|zeugnisbewertung|cimea comparability|qualification check|ecctis|cicic)\b|reconocimiento.{0,20}(?:diploma|t[ií]tulo)|qualifica.{0,15}comparab|anabin university'),
            ('K062',r'\b(?:wes evaluation|cimea|ecctis uk enic)\b|prestazione.{0,15}cimea|reconnaissance.{0,30}dipl[oô]me|境外学历|境外學歷|dichiarazione di valore|معادلة.{0,20}شهاد'),
            ('K065',r'восстанов.{0,24}диплом|дубликат.{0,24}диплом|duplicata.{0,18}dipl|duplicar.{0,16}t[ií]tulo'),
        ]
        f=next((family for family,pattern in controls if re.search(pattern,q,re.I)),f)
    trusted=bool(OPERATORS.search(q) or URL_PROOF.search(url))
    edu=bool(ED.search(q) or trusted or f in ('P13-K67','P13-K68') and ('ciencia.gob.es/Universidades' in url or 'khda.gov.ae' in url) or f=='K065' and 'khda.gov.ae' in url or re.search(r'留服认[证證]|留服認[证證]|overseas qualification unit|diplom anerkennung',q))
    if f=='K062' and re.search(r'convalidaci[oó]n de estudios|recognition of prior learning|перезач[её]т',q):
        f='P13-K70'
    if f in ('K062','K063') and re.search(r'^(?:solicitar (?:la )?homologaci[oó]n|solicitud de (?:la )?homologaci[oó]n|apply for (?:a )?credential evaluation|подать.{0,20}признани|(?:学位|學位)认证申请|(?:学位|學位)認證申請)',q):
        f='P13-K66'
    if f=='K062' and FEE.search(q) and re.search(r'cu[aá]nto cuesta|^tasa|стоимост',q):
        f='P13-K67'
    if re.search(r'(?:homologaci|homologar).{0,30}(?:medicina|enfermer|psic[oó]log|psicolog|abogad|odont[oó]log|fisioterap)',q):
        return 'adjacent',f,'','','Смежная профессиональная ветвь: допуск к регулируемой профессии'
    if f=='K064' and 'cicic.ca/137' in url and re.search(r'credential|degree verification',q):
        f='K063'
    if re.search(r'^international credential evaluation service$',q):
        return 'accept','K063','D1','I12','Название службы ICES; исходная D3 сохранена в журнале, цена или заказ в запросе не выражены'

    if f not in FAMILY or not edu:
        return 'ambient',f,'','','Объект квалификации или намерение признания не подтверждены'
    if re.search(r'^\s*(?:wes|ece|uk enic|ecctis|cimea|anabin)\s*$',q) and not URL_PROOF.search(url):
        return 'ambient',f,'','','Краткий бренд без контекста оценивания'
    if f=='P13-K68' and not (RECOG.search(q) or URL_PROOF.search(url) or re.search(r'khda\.gov\.ae|ciencia\.gob\.es/Universidades/Legalizaciones',url)):
        return 'adjacent',f,'','','Оформление образовательного документа без установленной цели признания; проверить как соседний Q13.16/P25'
    if f=='K064' and re.search(r'(?:境外|国外|出国|海外|留学).{0,16}(?:学历|學歷|学位|學位)',q):
        f='K062'
    if f=='K062' and re.search(r'^\s*(?:wes evaluation|wes credential evaluation|ece evaluation|cimea evaluation)\s*$',q):
        return 'accept',f,'D1','I12','Поиск известного оценщика. Цель и готовность платить не следуют из запроса'
    if f=='P13-K67' and FEE.search(q):
        if re.search(r'bachiller',q) and 'Universidades/validate/tasa' in url:
            return 'accept',f,'D3','I10','Школьный тариф запрошен явно; URL относится к ставке университета. Применимость не подтверждена'
        return 'accept',f,'D3','I10','Явно запрошена цена или пошлина, получатель определяется по источнику'
    if f in ('P13-K66','P13-K68','P13-K69') and FEE.search(q):
        return 'accept',f,'D3','I11','Запрошена цена или заказ процедуры, платежи поставщика или органа различаются'
    if f=='K064' and ACTION.search(q) and not GUIDE.search(q):
        return 'accept',f,'D2','I04','Запрошена проверка подлинности документа'
    if f in ('P13-K66','K065','P13-K68') and ACTION.search(q) and not GUIDE.search(q):
        return 'accept',f,'D2',FAMILY[f],'Запрошена операция, документ или рабочий канал'
    return 'accept',f,'D1',FAMILY[f] if f!='P13-K67' else 'I01','Справочный запрос о процедуре, сопоставимости или документе'

with a.candidates.open(encoding='utf-8-sig',newline='') as src,a.output.open('w',encoding='utf-8',newline='') as dst:
    writer=csv.writer(dst)
    writer.writerow(('query_id','decision','cluster','evidence','intent','note'))
    counts=Counter()
    for r in csv.DictReader(src):
        result=decide(r)
        writer.writerow((r['query_id'],*result))
        counts[result[:3]]+=1
    for key,value in sorted(counts.items()):print(*key,value,sep='\t')
