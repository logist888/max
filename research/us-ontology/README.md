# Онтология образовательного выбора США v2.0 · код воспроизведения

Порядок запуска (Python 3.13, pandas, reportlab, pdftotext):

```bash
python3 research/us-ontology/ingest.py <папка_с_CSV> <work>            # единый корпус наблюдений, паспорт источников
python3 research/us-ontology/build_tree.py research/us-ontology/v11_tree.json <work>/tree.json
python3 research/us-ontology/classify.py <work>                         # разметка уникальных формулировок
python3 research/us-ontology/export.py <work> <work>/out                # разметка наблюдений, счётчики, примеры, проверки
python3 research/us-ontology/build_report.py <work> <work>/out          # PDF, Markdown, HTML, схема (нужны audit_final.csv и stats.json)
```

- `rules_core.py` — правила листьев US01–US23 (сохранены коды v1.1), `rules_ext.py` — US24–US28 и исходы вне дерева, `classify.py` — порядок применения.
- `parse_v11.py` — разбор дерева v1.1 из PDF в `v11_tree.json`.
- `audit_labels.py` — вердикты по контрольной выборке (seed 2027, правила заморожены до выборки).
- Любое изменение правил требует новой контрольной выборки.
