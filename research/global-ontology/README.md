# Глобальная онтология образовательного выбора v3.0 · код воспроизведения

Порядок запуска (Python 3.13, pandas, reportlab; `-I` обязателен для скриптов, читающих выгрузки):

```bash
python3 -I research/global-ontology/ingest.py <raw> <manifest.json> <work/out> [старт_кода]   # единый корпус, паспорт; второй прогон — старт 217, затем склейка obs.csv.gz
python3 -I research/global-ontology/classify.py <work/out/obs.csv.gz> <work/out2> # разметка: markup.csv.gz, phrases.csv.gz, merged.pkl
python3 -I research/global-ontology/build.py <work> <repo_root>                   # data/global-ontology-v3/, схема, счётчики, проверки
python3 -I research/global-ontology/report.py <schema.json> <border.json> <out.md>
python3 -I research/global-ontology/build_html.py <schema.json> <out.html>
python3 scripts/pdf_ru.py <out.md> <out.pdf> "Заголовок"
```

- `tree.py` — дерево вопросов G01–G20 (104 листа, привязка к Q и T глобальной v2.0) и исходы вне дерева.
- `lexicon.py` — мультиязычный словарь понятий (8 языков), `rules.py` — упорядоченные правила листьев, `classify.py` — применение, NAV по домену источника, подсказка `urlhint`.
- `content.py` — первоосновы, утверждения, связи, признаки, границы листьев, жизненные циклы, переходы, решения.
- Вход `raw/<папка>/` — выгрузки Drive (папка MainExperts), не хранятся в git (по размеру); `manifest.json` — листинг Drive. Не обработаны файлы больше 10 МБ (лимит коннектора): список — `data/global-ontology-v3/unprocessed_sources.csv`.
- Контрольная выборка и точечные проверки: `data/global-ontology-v3/audit_control_sample.csv`, `spot_check_new_rules.csv`. Вердикты поставлены разметчиком вручную; выборка взята после первого прогона, правила потом менялись (раздел 10 отчёта). Любое изменение правил требует новой выборки.
- Время полной классификации — около 6 минут на 4 ядрах.
