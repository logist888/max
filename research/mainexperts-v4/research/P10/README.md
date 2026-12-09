# MainExperts CJM v4 · P10

Организация экзаменов и оценивания. Q10/J04/R08, C-P10-F/O/A/C. Поисковые условия, официальная регистрация и оплата оператору, личные результаты и подготовка выделяются по предмету. Спрос на официальный сбор не доказывает спрос на подготовку. Сырые данные, снимки и реестр маршрутов остаются в отдельном пользовательском комплекте.

```bash
python study.py /path/to/mainexperts-v4.duckdb /path/to/p10/data
python review.py /path/to/p10/data/queries_pending.csv /path/to/p10/review_labels.csv
python landings.py /path/to/p10 --queue
python interactive/build.py /path/to/p10-evidence /path/to/mainexperts-p10-interactive.html
```
