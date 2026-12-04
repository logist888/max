# MainExperts CJM v4 · P13

Сопровождение признания квалификации · Q13/J04 · связанный продукт R09. Бесплатный маршрут уточняет цель, происхождение документа, получателя и допустимый результат. Ведомственный сбор, независимая оценка и вспомогательные документы учитываются отдельно.

## Воспроизведение

```sh
python study.py /path/to/study.duckdb work/data
python review.py work/data/queries_pending.csv work/review_labels.csv
python landings.py work --queue --per-domain 500
python assemble.py work release
python interactive/build.py release mainexperts-p13-interactive.html
```

Требуются закрытый корпус v4 и журнал проверок. На вход сборки передаются `work/data/web_audit.json`, реестры `europe.json`, `supplement.json`, `commercial.json`, `extra.json`, `highlights.json` и при наличии манифесты публичных снимков. Независимые кандидаты подключаются по `query_id` из `work/data/ontology-probe-candidates.csv`. В исследовании просмотрены 245 выгрузок из 14 папок. Публичная цена и видимый экран оплаты не подтверждают покупку. HTML фильтрует числовой диапазон, источник оценки, её наличие и D1–D3.

Исходные данные, формулировки запросов, списки посадочных из закрытого корпуса и скриншоты хранятся в закрытом комплекте.
