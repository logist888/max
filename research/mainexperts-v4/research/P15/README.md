# MainExperts CJM v4 · P15

Подбор финансирования · Q15/J04. Платный R11 принадлежит P24 и привязан к конкретному фонду. Сумма поддержки, сбор оператора, стоимость независимой работы и условия возвратного финансирования учитываются отдельно.

## Запуск

```sh
python study.py /path/to/study.duckdb work/data
python review.py work/data/queries_pending.csv work/review_labels.csv
python landings.py work --queue --per-domain 3
python assemble.py work release
python interactive/build.py release mainexperts-p15-interactive.html
```

Исходный массив v4 состоит из 245 выгрузок в 14 папках. Для сборки нужны закрытые реестры, журнал веб-проверки, карточки обзора и манифесты публичных снимков. Независимая выборка подключается по query_id из work/data/ontology-probe-candidates.csv. Регистрация, платёжный экран и факт заказа учитываются по отдельности. Исходные запросы, скриншоты и закрытые данные не входят в ветку.
