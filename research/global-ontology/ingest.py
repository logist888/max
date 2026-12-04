"""Единый корпус наблюдений глобальной онтологии v3.
Вход: папка raw/<папка Диска>/<файл>, manifest.json (id Диска, название, размер, папка).
Выход: obs.csv.gz (все наблюдения), passport.csv (паспорт источников).
Запуск: python3 -I ingest.py <raw> <manifest.json> <out_dir>"""
import sys, os, io, csv, json, re, gzip, hashlib, unicodedata
import pandas as pd
csv.field_size_limit(10**9)

SYSTEM = {'Australia':'AU','China':'CN','De':'DE','Fr':'FR','HK':'HK','It':'IT','Singapore':'SG','Esp':'ES','Swiss':'CH',
          'Canada':'CA','ОАЭ':'AE','USA':'US','UK Keys':'GB','Москва':'RU'}
SYS_MARKETS = {'GB':{'GB','UK'}}
ENGINE_RE = re.compile(r' - (Google|Яндекс)\.csv$')

def sniff(raw, folder):
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'): return raw.decode('utf-16'), '\t'
    txt = raw.decode('utf-8-sig')
    first = txt.split('\n', 1)[0]
    return txt, (';' if first.count(';') > first.count(',') else ',')

def num(x):
    try: return float(str(x).replace(' ', '').replace(',', '.')) if str(x).strip() not in ('', 'n/a', 'None') else None
    except ValueError: return None

def read_one(path, folder):
    raw = open(path, 'rb').read()
    if path.endswith('.xlsx'):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        out = []
        ws = wb.worksheets[0]
        rows = list(ws.iter_rows(values_only=True))
        # строка 1 — заголовок листа, строка 2 — заголовки столбцов (по образцу bigfuture)
        hdr_i = next(i for i, r in enumerate(rows[:6]) if r and any(isinstance(c, str) and 'Ключевое' in c for c in r))
        h = list(rows[hdr_i]); ix = {c: i for i, c in enumerate(h) if c}
        for n, r in enumerate(rows[hdr_i + 1:], start=hdr_i + 2):
            kw = r[ix['Ключевое слово']]
            if kw is None: continue
            out.append(dict(row=n, kw=str(kw), volume=num(r[ix.get('Объём (Volume)')]) if 'Объём (Volume)' in ix else None,
                            kd=num(r[ix['KD']]) if 'KD' in ix else None, cpc=None,
                            pos=num(r[ix['Позиция']]) if 'Позиция' in ix else None,
                            url=str(r[ix['URL']]) if 'URL' in ix and r[ix['URL']] else '', market='', lang='', traffic=num(r[ix['Трафик']]) if 'Трафик' in ix else None,
                            engine='semrush-xlsx'))
        return out, 'xlsx'
    txt, dl = sniff(raw, folder)
    rd = csv.reader(io.StringIO(txt), delimiter=dl)
    h = next(rd); out = []
    if h and h[0] == '#': kind0 = 1
    ix = {c: i for i, c in enumerate(h)}
    def g(r, c):
        i = ix.get(c); return r[i] if i is not None and i < len(r) else ''
    eng = ''
    m = ENGINE_RE.search(os.path.basename(path))
    if m: eng = m.group(1).lower().replace('яндекс', 'yandex')
    if 'Top location code' in ix: kind = 'semrush-agg'
    elif 'Country' in ix: kind = 'semrush-full'
    else: kind = 'wordstat'
    for n, r in enumerate(rd, start=2):
        if not r: continue
        kw = g(r, 'Keyword') or g(r, 'Ключевое слово')
        if kind == 'semrush-full':
            out.append(dict(row=n, kw=kw, volume=num(g(r, 'Volume')), kd=num(g(r, 'KD')), cpc=num(g(r, 'CPC')), pos=num(g(r, 'Current position')),
                            url=g(r, 'Current URL'), market=g(r, 'Country').upper(), lang=g(r, 'Language'), traffic=num(g(r, 'Organic traffic')), engine='semrush'))
        elif kind == 'semrush-agg':
            out.append(dict(row=n, kw=kw, volume=num(g(r, "Top location's volume")) or num(g(r, 'Volume')), kd=None, cpc=None, pos=num(g(r, 'Average position')),
                            url='', market=g(r, 'Top location code').upper(), lang='', traffic=num(g(r, "Top location's traffic")), engine='semrush-agg'))
        else:
            out.append(dict(row=n, kw=kw, volume=num(g(r, 'Frequency') or g(r, 'Частотность')), kd=None, cpc=None, pos=num(g(r, 'Position') or g(r, 'Позиция')),
                            url=g(r, 'Relevant URL') or g(r, 'Релевантный URL'), market='RU', lang='ru', traffic=None, engine='wordstat-' + (eng or 'unknown')))
    return out, kind

def main(raw, manifest, outd, start=1):
    start = int(start)
    os.makedirs(outd, exist_ok=True)
    man = json.load(open(manifest))
    bytitle = {}
    for f in man: bytitle.setdefault((f['folder'], f['title']), f)
    files = []
    for folder in sorted(os.listdir(raw)):
        if folder == 'Онтологии': continue
        for fn in sorted(os.listdir(os.path.join(raw, folder))):
            files.append((folder, fn))
    # устойчивые коды источников: по порядку (система, дата-время в названии, имя)
    def key(t):
        m = re.search(r'(\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d)', t[1]); return (t[0], m.group(1) if m else '', t[1])
    files.sort(key=key)
    allrows = []; passport = []
    for sid, (folder, fn) in enumerate(files, start=start):
        p = os.path.join(raw, folder, fn)
        rows, kind = read_one(p, folder)
        code = f'S{sid:03d}'
        meta = bytitle.get((folder, fn)) or bytitle.get((folder, fn.rsplit('.csv', 1)[0])) or {}
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12]
        sysc = SYSTEM[folder]
        for r in rows:
            r['obs'] = f"{code}/{r['row']}"; r['src'] = code; r['system'] = sysc
            allrows.append(r)
        mk = pd.Series([r['market'] for r in rows]).value_counts().to_dict() if rows else {}
        passport.append(dict(src=code, folder=folder, system=sysc, file=fn, drive_id=meta.get('id', ''), bytes=os.path.getsize(p), sha12=h, kind=kind,
                             rows=len(rows), top_markets=json.dumps(dict(list(mk.items())[:5]), ensure_ascii=False), limit30k=int(len(rows) in (29999, 30000))))
    df = pd.DataFrame(allrows)[['obs', 'src', 'row', 'system', 'kw', 'volume', 'kd', 'cpc', 'pos', 'url', 'market', 'lang', 'traffic', 'engine']]
    df.to_csv(os.path.join(outd, 'obs.csv.gz'), index=False, compression='gzip')
    pd.DataFrame(passport).to_csv(os.path.join(outd, 'passport.csv'), index=False)
    print(len(df), 'наблюдений из', len(files), 'файлов')

if __name__ == '__main__':
    main(*sys.argv[1:5])
