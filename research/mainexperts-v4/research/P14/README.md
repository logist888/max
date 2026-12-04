# MainExperts CJM v4 · P14

Персональный бюджет · Q14/J03 · связанные продукты R07 и R03. Свободная смета включает период, валюту, тариф, обязательные сборы, проживание и подтверждённую помощь. Оплата учреждения, стоимость платного продукта и итог сценария учитываются отдельно.

## Запуск

```sh
python study.py /path/to/study.duckdb work/data
python review.py work/data/queries_pending.csv work/review_labels.csv
python landings.py work --queue --per-domain 3
python assemble.py work release
python interactive/build.py release mainexperts-p14-interactive.html
```

Нужен закрытый корпус v4 и журнал проверки. Независимые кандидаты подключаются по query_id из work/data/ontology-probe-candidates.csv. Входы итоговой сборки — web_audit.json, реестры europe.json, supplement.json, commercial.json, extra.json, highlights.json и, при наличии, манифесты публичных снимков. Числовая оценка и признаки пропуска сохраняются отдельными полями. Публичная цена, экран оформления и покупка учитываются отдельно.

Закрытые данные, исходные ключи и скриншоты в ветку не входят.
