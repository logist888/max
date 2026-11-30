"""Generate the Russian Markdown, print source and workbook input for one CJM point (config: point.json)."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('release', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--point', type=Path, required=True, help='point.json with prose blocks')
args = parser.parse_args()
CFG = json.loads(args.point.read_text(encoding='utf-8'))
CODE = CFG['code']
LOW = CODE.lower()
args.output.mkdir(parents=True, exist_ok=True)
data = args.release / 'data'

def rows(name, optional=False):
    file = data / f'{name}.csv'
    if optional and not file.is_file():
        return []
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def n(value):
    return f'{int(value or 0):,}'.replace(',', '\u202f')

def safe(value):
    return str(value if value not in (None, '') else '—').replace('|', r'\|').replace('\n', ' ').strip()

def table(headers, records):
    return '\n'.join('| ' + ' | '.join(map(safe, r)) + ' |' for r in (headers, ['---'] * len(headers), *records))

def link(title, url):
    if not url:
        return title
    try:
        host = urlsplit(url).hostname
    except ValueError:
        return title
    if not host or not url.startswith(('https://', 'http://')):
        return title
    label = str(title).replace('[', r'\[').replace(']', r'\]')
    target = quote(url, safe=":/#?&=%!$*+,;@-._~")
    return f'[{label}](<{target}>)'

def num(value):
    return float(value) if value not in ('', None) else None

def cols(*keys):
    return [(k, k) for k in keys]

def fields(spec):
    return [tuple(pair.split('=', 1)) for pair in spec.split('|')]

def workbook_tab(name, title, description, pairs, records, widths=None, height=None):
    return dict(name=name,title=title,description=description,headers=[h for _,h in pairs],
                rows=[[r.get(k,'') for k,_ in pairs] for r in records],widths=widths,rowHeight=height)

m = json.loads((data / 'coverage.json').read_text(encoding='utf-8'))
queries, obs, clusters, sites, routes, steps, landings, markets, folders, sources, shots = [
    rows(label) for label in ('queries','observations','clusters','projects','pathways','steps','landings',
                              'markets','regions','source_coverage','screenshots')]
subgroups = rows('cluster_markets', True)
trace = rows('path_observations', True)
qmap = {r['QUERY_ID']: r for r in queries}
smap = {r['source_id']: r for r in sources}
rmap = {r['PATH_ID']: r for r in routes}
landing_col = next((k for k in sites[0] if k.endswith('_LANDING_URLS')), CODE+'_LANDING_URLS') if sites else CODE+'_LANDING_URLS'
by_family = defaultdict(list)
steps_at = defaultdict(list)
shots_at = defaultdict(list)
routes_at = defaultdict(list)
matches_at = defaultdict(set)
examples_at = {}
for r in queries:
    by_family[r['CLUSTER_BASE_ID']].append(r)
for r in steps:
    steps_at[r['PATH_ID']].append(r)
for r in shots:
    shots_at[r['PATH_ID']].append(r)
for r in routes:
    routes_at[r['PROJECT_ID']].append(r)
for r in trace:
    matches_at[r['PATH_ID']].add(r['QUERY_ID'])
for r in obs:
    if r.get('target_url') and r.get('PROJECT_ID') not in examples_at:
        examples_at[r['PROJECT_ID']] = r

mechanisms = {
    'none_observed':'Без зафиксированной цены или оплаты', 'public_answer':'Публичный ответ',
    'free_result_observed':'Бесплатная выдача наблюдалась', 'official_free_channel':'Официальный бесплатный канал',
    'public_referral':'Публичный переход', 'official_exam_fee':'Официальный внешний сбор', 'official_paid_operation':'Официальный внешний сбор', 'official_application_fee':'Сбор официального оператора подачи', 'official_fee':'Официальный внешний сбор', 'external_official_fee':'Официальный внешний сбор',
    'official_booking':'Официальная регистрация', 'official_application':'Подача у официального оператора', 'cart_observed':'Публичная корзина наблюдалась', 'login_gate':'Требуется вход', 'priced_precondition':'Цена опубликована, следующий платёжный шаг не наблюдался',
    'priced_lead':'Цена и контакт', 'checkout_observed':'Открытый экран оформления наблюдался',
    'adjacent_monetization':'Оплата смежной услуги', 'adjacent_content':'Смежная задача', 'partner_lead':'Партнёрский переход',
    'access_limited':'Доступ ограничен', 'registration_gate':'Требуется вход',
}
scopes = {'exact_included_url':'Точный URL принятого наблюдения',
          'external_benchmark':'Внешний пример', 'additional_route_of_corpus_project':'Дополнительный адрес проекта корпуса'}
def mechanism(r):
    raw = r.get('PAYMENT_MODEL_RAW') or ''
    mapped = r.get('MONETIZATION') or ''
    return mechanisms.get(mapped, mechanisms.get(raw, raw or mapped or 'Не установлено'))

freq_status = Counter('missing' if num(q['VOLUME']) is None else 'zero' if num(q['VOLUME']) == 0 else 'positive' for q in queries)
levels = Counter(q['EVIDENCE_LEVEL'] for q in queries)
stats = [
    ('Корпус',f"{n(m['scanned_files'])} выгрузок · {n(m['source_folders'])} папок · {n(m['corpus_keys'])} ключей · {n(m['corpus_observations'])} наблюдений"),
    ('Разметка',(f"{n(m['v4_direct'])} исходных ключей {CODE} · " if m['v4_direct'] else "разметка v4 не воспроизведена · ")+f"{n(m['candidates'])} кандидатов · {n(len(queries))} принятых"),
    ('Распределение D',f"D1 — {n(levels['D1'])} · D2 — {n(levels['D2'])} · D3 — {n(levels['D3'])}"),
    ('Данные запросов',f"{n(len(obs))} наблюдений · {n(m['raw_unique'])} оригинальных формулировок · {n(m['files_with_hits'])} выгрузок с принятыми ключами"),
    ('География и метрики',f"{n(m.get('folder_hits'))} папок с совпадениями · {n(m.get('market_count'))} явно заданных рынков · {n(len(subgroups))} подгрупп"),
    ('Частотность',f"{n(freq_status['positive'])} ненулевых · {n(freq_status['zero'])} нулей · {n(freq_status['missing'])} пропусков"),
    ('Проекты',f"{n(m['project_rows_total'])} в реестре · {n(m['project_rows_included'])} с ключами · {n(m['project_rows_with_evidence'])} с интерфейсным свидетельством"),
    ('Публичная проверка',f"{n(m['accepted_landings'])} пригодных адресов · {n(m['reader_attempts'])} пакетно просмотрено · {n(m['reader_readable'])} дали читаемый текст"),
    ('Маршруты',f"{n(len(routes))} маршрутов · {n(m['exact_routes'])} точных URL · {n(len(steps))} шагов · {n(len(shots))} скриншотов"),
]
def cluster_coverage():
    project_ids = defaultdict(set)
    seen_ids = {row['QUERY_ID']:row['CLUSTER_BASE_ID'] for row in queries}
    for item in obs:
        family = seen_ids.get(item['query_id'])
        if family:
            project_ids[family].add(item['PROJECT_ID'])
    result = []
    for cluster in clusters:
        k=cluster['Кластер']
        population=by_family.get(k,[])
        levels=Counter(row['EVIDENCE_LEVEL'] for row in population)
        missing=sum(row['VOLUME'] in ('',None) for row in population)
        result.append((k,cluster['Задача'],cluster['Название'],n(len(population)),n(len(project_ids[k])),n(levels['D1']),n(levels['D2']),n(levels['D3']),n(missing)))
    return result

mark = [f"""# MainExperts {CODE}. {CFG['title']}

**Исследование точки CJM · {CFG['date']}**

{CFG['scope']}

**Рекомендация.** {CFG['recommendation']}

**Метод и ограничение.** {CFG['method_note']}

## Покрытие

{table(['Показатель','Результат'], stats)}

Частотность исходной метрики сохраняется раздельно. Ноль означает зафиксированную нулевую оценку, пустое поле означает отсутствие оценки. Папка выгрузки, поисковый рынок и страна обучения учитываются раздельно. Адрес выдачи связывает запрос с источником, факт работы интерфейса устанавливается отдельно.

## Границы {CODE} · {CFG['branch']}

{table(['Ветвь','Содержание'], CFG['boundaries'])}

{CFG['levels_note']}

## Кластеры корпуса

{table(['Кластер','Задача','Содержание','Ключи','Проекты','D1','D2','D3','Без оценки'],cluster_coverage())}

Нулевые значения по семействам показывают отсутствие принятого ключа в обработанном корпусе.

## Папки исходных выгрузок

{table(['Папка','Выгрузки','Ключи','Наблюдения','Проекты'],[(r['Папка источника'],r['Выгрузки'],n(r['Ключи']),n(r['Наблюдения']),r['Проекты']) for r in folders])}
"""]
sample = []
for family, records in by_family.items():
    seen = set()
    for q in sorted(records, key=lambda x:(x['EVIDENCE_LEVEL'],num(x['VOLUME']) if x['VOLUME'] else -1), reverse=True):
        k = (q['EVIDENCE_LEVEL'],q['LANGUAGE'],q['SEARCH_MARKET'])
        if k in seen:
            continue
        seen.add(k)
        sample.append((family,q['QUERY_RAW'],q['LANGUAGE'],q['SEARCH_MARKET'] or 'Не указан',
                       q['SEARCH_ENGINE'],q['VOLUME'],q['VOLUME_METRIC'],q['EVIDENCE_LEVEL']))
        if len(seen) == 3:
            break
mark.append('## Примеры ключей по кластерам\n\n' + table(
    ['Кластер','Формулировка','Язык','Рынок','Поисковик','Оценка','Вид оценки','Уровень'], sample))

observed_checkout = [r for r in routes if r.get('MONETIZATION')=='checkout_observed']
highlights = [item for item in m.get('highlights', []) if item.get('route') in rmap]
if highlights:
    mark.append('## Наблюдения по публичным интерфейсам\n\n' + '\n'.join(
        f"- **{item['title']}.** {item['body']} {link(item.get('provider') or 'Публичный источник',rmap[item['route']]['ENTRY_URL'])}"
        for item in highlights))
mark.append('## Что требует перепроверки\n\n' + '\n'.join('- '+x for x in CFG['caveats']))
mark.append('## Проверенные маршруты\n\n' + (
    f'В реестре {n(len(observed_checkout))} маршрутов с отдельно подтверждённым открытым экраном оформления. '
    if observed_checkout else 'Открытый экран оплаты не подтверждён в проверенной выборке. '
    ) + 'Перечень включает только наблюдаемый участок. Успешные отправки формы и платежи не проверялись.')
for r in routes:
    rid = r['PATH_ID']
    sample_ids = sorted(matches_at[rid])[:2]
    linked = ', '.join(qmap[qid]['QUERY_RAW'] for qid in sample_ids if qid in qmap)
    observed = steps_at[rid]
    title = f"### {r['PROJECT_NAME']} · {rid}"
    material = [
        title,
        f"**Связь с корпусом.** {scopes.get(r['SCOPE'], r['SCOPE'])}. Кластеры — {r.get('CLUSTERS_HINT') or '—'}. Связанные ключи — {n(r.get('EXACT_LINKED_KEYS'))}. {linked}",
        f"**Бесплатный результат и действие.** {r['FREE_OUTCOME'] or 'Результат не зафиксирован.'} {r.get('CTA_NATIVE') or 'Действие не зафиксировано.'}",
        f"**Предмет, цена и получатель.** {r['PAID_PRODUCT'] or 'Предложение не зафиксировано.'} {r['PRICE'] or 'Цена не зафиксирована.'} {r.get('PUBLIC_PROVIDER') or ''}",
        f"**Условия и граница проверки.** {mechanism(r)}. {r['VERIFICATION']} {r['LIMITS']}",
        ' · '.join(filter(None,[link('Посадочная',r['ENTRY_URL']),
            link('Адрес следующего шага',r['FINAL_URL']) if r['FINAL_URL'] else '',
            *[link('Источник',u.strip()) for u in r.get('EVIDENCE_URLS','').split('|') if u.strip().startswith(('https://','http://'))]])),
    ]
    if observed:
        material.append(table(['Шаг','Публичный элемент','Действие','Результат','Цена','Статус проверки'], [
            (link(s['STEP_ID'],s['URL']),s['ELEMENT'],s['CTA_NATIVE'],s['OUTCOME'],s['PRICE'],s['VERIFICATION']) for s in observed]))
    mark.append('\n\n'.join(material))

mark.append(f"""## Маршрут MainExperts

{table(['Код','Результат','Действие'], CFG['mx_routes'])}

**Бесплатный результат.** {CFG['free_value']}

**Платный результат.** {CFG['paid_value']}

## Две независимые перепроверки и ограничения

{CFG['review_ontology']}

{CFG['review_commercial']}

## Три причины провала пилота

{chr(10).join(f"{i}. {x}" for i,x in enumerate(CFG['failures'],1))}

## Реестр проектов
""")
mark.append(table(['Проект','Ключи','Наблюдения','Посадочные','Маршруты','Статус','Пример исходного запроса'],[
    (r['NAME'],n(r['QUERY_KEYS']),n(r['OBSERVATIONS']),n(r.get(landing_col)),n(len(routes_at[r['PROJECT_ID']])),
     r['STATUS'],link(examples_at[r['PROJECT_ID']]['query_raw'],examples_at[r['PROJECT_ID']]['target_url']) if r['PROJECT_ID'] in examples_at else '')
    for r in sites]))
mark.append("""## Файлы исследования

Интерактивный HTML включает диапазон частотности, выбор вида и наличия оценки, D1–D3 и сортировку по возрастанию и убыванию. Нули и пропуски учитываются отдельно. XLSX содержит полный список принятых ключей, сводки и первые 5 000 исходных наблюдений. В HTML и архиве есть полный массив наблюдений. Полные наблюдения, разметка, проверка маршрутов и свидетельства сохранены в архиве доказательств.""")
report = '\n\n'.join(mark).strip() + '\n'
(args.output / f'mainexperts-{LOW}-report.md').write_text(report, encoding='utf-8')
visual = ['## Скриншоты проверенных маршрутов']
for route_id, frames in shots_at.items():
    for frame in frames:
        image = (args.release / frame['HTML_JPEG']).resolve()
        visual += [f"### {rmap[route_id]['PROJECT_NAME']} · {route_id}",
                   f"![{frame['PROVES']}]({image})", link('Исходная страница',frame['URL'])]
(args.output / f'{LOW}-print-source.md').write_text(report+'\n'+'\n\n'.join(visual)+'\n', encoding='utf-8')

for q in queries:
    q['VOLUME'] = num(q['VOLUME'])
    q['SOURCE_URL'] = smap.get(q['SOURCE_ID'], {}).get('source_url','')
for r in obs:
    r['row_no'] = int(r['row_no']) if r['row_no'] else None
    r['volume'] = num(r['volume'])
for r in sites:
    for f in ('QUERY_KEYS','OBSERVATIONS',landing_col,'ROUTES','SCREENSHOTS'):
        r[f] = int(r.get(f) or 0)
for r in routes:
    r['LINK_COUNT'] = len(matches_at[r['PATH_ID']])
    r['MECHANISM_LABEL'] = mechanism(r)
overview = [{'a':k,'b':v} for k,v in stats] + [{'a':'Принятые ключи','b':len(queries)},{'a':'Нули','b':freq_status['zero']},{'a':'Пропуски','b':freq_status['missing']}]
config = [
 workbook_tab('Сводка',f'MainExperts · {CODE}',f"{CFG['title']} · {CFG['date']}",fields('a=Показатель|b=Результат'),overview,[230,680],29),
 workbook_tab('Проекты','Доменные группы','Связь ключей и интерфейсного доказательства',fields(f'NAME=Проект|DOMAIN=Домен|SOURCE_FOLDERS=Папки|QUERY_KEYS=Ключи|OBSERVATIONS=Наблюдения|{landing_col}=Посадочные|ROUTES=Маршруты|SCREENSHOTS=Кадры|STATUS=Статус'),sites,[205,220,100,90,115,115,105,85,380]),
 workbook_tab('Маршруты','Публичные маршруты','Цена и следующий адрес не подразумевают покупку',fields('PATH_ID=Маршрут|PROJECT_NAME=Проект|REGION=Регион|SCOPE=Связь с корпусом|ENTRY_URL=Посадочная|FINAL_URL=Следующий адрес|CTA_NATIVE=Действие|FREE_OUTCOME=Бесплатный результат|PAID_PRODUCT=Предложение|PRICE=Цена|PUBLIC_PROVIDER=Поставщик|MECHANISM_LABEL=Механизм|LIMITS=Граница проверки|LINK_COUNT=Точные ключи|SCREENSHOT_IDS=Кадры|EVIDENCE_URLS=Источники'),routes,[175,180,115,170,390,390,190,410,330,210,185,235,430,110,210,430],66),
 workbook_tab('Шаги','Отдельные шаги публичных маршрутов','Действия и результаты, зафиксированные при просмотре',fields('PATH_ID=Маршрут|STEP_ID=ID шага|URL=Адрес|ELEMENT=Элемент|CTA_NATIVE=Действие|OUTCOME=Результат|PRICE=Цена|VERIFICATION=Статус'),steps,[170,170,390,165,180,360,185,200],55),
 workbook_tab('Запросы',f'Принятые ключи {CODE}','Частотность числовая. Ноль и пропуск различаются.',fields('QUERY_ID=ID ключа|QUERY_RAW=Формулировка|LANGUAGE=Язык|SEARCH_MARKET=Рынок|SEARCH_ENGINE=Поисковик|VOLUME=Частотность|VOLUME_METRIC=Метрика|CLUSTER_BASE_ID=Кластер|INTENT_ID=Намерение|EVIDENCE_LEVEL=Доказательность|SOURCE_ID=Выгрузка ID|SOURCE_URL=URL выгрузки|REASON=Основание'),queries,[215,390,85,85,110,105,180,110,105,140,255,350,390]),
 workbook_tab('Наблюдения','Исходные наблюдения','Первые 5 000 записей. Полный массив в архиве и интерактивном HTML.',fields('observation_id=ID наблюдения|query_id=ID ключа|PROJECT_ID=Проект|query_raw=Формулировка|source_id=Выгрузка|sheet=Лист|row_no=Строка|search_market=Рынок|search_engine=Поисковик|volume=Частотность|volume_metric=Метрика|target_url=Посадочная'),obs[:5000],[200,215,180,370,230,120,85,85,110,105,180,470]),
 workbook_tab('Проекты × кластеры','Проект и кластер','Данные по рынку, языку и виду исходной метрики',fields('PROJECT_ID=Проект|CLUSTER_ID=Кластер|MARKET=Рынок|LANGUAGE=Язык|ENGINE=Поисковик|METRIC=Вид исходной метрики|D=Доказательность|QUERY_KEYS=Ключи|OBSERVATIONS=Наблюдения|EXAMPLE_URL=Пример URL'),rows('project_clusters'),[230,140,90,90,110,180,150,100,125,430]),
 workbook_tab('Пробелы','Проекты без доказанного маршрута','Реестр посадочных и конкретные ошибки в ZIP',fields('PROJECT_ID=Проект|KEYS=Ключи|ROUTES=Попытки маршрута|REASON=Граница проверки|EXAMPLE_URL=Пример URL'),rows('project_gap_summary'),[240,130,155,410,430]),
 workbook_tab('Кластеры',f'Семейства и задачи {CODE}','Исходные коды v4 и проверенные расширения',cols('Кластер','Задача','Название','Ключи'),clusters,[155,120,410,110]),
 workbook_tab('Подгруппы','Кластер, рынок и исходная метрика','Не объединять частотности разных источников',list(cols(*list(subgroups[0]))) if subgroups else cols('Кластер','Рынок','Ключи'),subgroups),
 workbook_tab('Рынки','Поисковый рынок и язык','Пустой рынок отражает исходный пропуск',cols('Поисковик','Поисковый рынок','Язык','Ключи','Наблюдения'),markets,[145,170,100,120,130]),
 workbook_tab('Папки','География выгрузок','Папка источника отдельно от рынка поиска',cols('Папка источника','Выгрузки','Ключи','Наблюдения','Проекты'),folders,[200,100,100,120,115]),
 workbook_tab('Источники','Реестр исходных выгрузок','URL, число исходных строк и принятых наблюдений',fields('title=Название|region=Папка|nominal_domain=Домен|status=Статус|query_rows=Строки|included_keys=Ключи '+CODE+'|included_observations=Наблюдения '+CODE+'|source_url=URL'),sources,[395,110,225,140,120,130,150,430]),
 workbook_tab('Скриншоты','Журнал публичных экранов','Оригиналы входят в архив',fields('SCREENSHOT_ID=Кадр|PATH_ID=Маршрут|STEP_ID=Шаг|URL=Адрес|PROVES=Что видно'),shots,[310,180,170,460,500],44),
]
(args.output / 'workbook-input.json').write_text(json.dumps(config,ensure_ascii=False),encoding='utf-8')
