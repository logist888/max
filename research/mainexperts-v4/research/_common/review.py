"""Универсальная адъюдикация кандидатов точки по правилам spec.json."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('candidates', type=Path)
p.add_argument('output', type=Path)
p.add_argument('--spec', type=Path, required=True)
a = p.parse_args()
S = json.loads(a.spec.read_text(encoding='utf-8'))
F = S['families']
def rx(x):
    return re.compile(x, re.I) if x else None
EXC, CTX, TOOL, ACT, PAID, GUIDE = (rx(S.get(k)) for k in ('exclude', 'context', 'tool', 'action', 'paid', 'guide'))
PAID_CL = set(S.get('paid_clusters', []))

def decide(row):
    q = row['query_normalized']
    url = row['target_url'] or ''
    f = row['lexical_cluster'] or row['cluster']
    if (EXC and EXC.search(q)) or row['resolution'] == 'excluded':
        return 'adjacent', f, '', '', S.get('exclude_note', 'Смежный предмет вне границ точки')
    if f not in F:
        return 'ambient', f, '', '', 'Семейство вне каталога точки'
    if CTX and not (CTX.search(q) or CTX.search(url)):
        return 'ambient', f, '', '', 'Образовательный контекст запроса не установлен'
    intent = F[f][2]
    if PAID and PAID.search(q) and f in PAID_CL:
        return 'accept', f, 'D3', 'I09', 'Явный запрос платной помощи или специалиста'
    if TOOL and TOOL.search(q):
        return 'accept', f, 'D2', 'I07', 'Запрошен инструмент, калькулятор, тест или персональная проверка'
    if ACT and ACT.search(q) and not (GUIDE and GUIDE.search(q)):
        return 'accept', f, 'D2', intent, 'Запрошен переход к действию; успешность не наблюдалась из поисковой строки'
    return 'accept', f, 'D1', intent, 'Справочный спрос по задаче точки'

with a.candidates.open(encoding='utf-8-sig', newline='') as src, a.output.open('w', encoding='utf-8', newline='') as dst:
    w = csv.writer(dst)
    w.writerow(('query_id', 'decision', 'cluster', 'evidence', 'intent', 'note'))
    counts = Counter()
    for r in csv.DictReader(src):
        res = decide(r)
        w.writerow((r['query_id'], *res))
        counts[res[:3]] += 1
for k, v in sorted(counts.items()):
    print(*k, v, sep='\t')
