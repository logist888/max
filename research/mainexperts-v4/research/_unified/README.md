# Сквозная семантика P01–P26

Объединённый обозреватель по всем точкам: переключение точек, оригинал и английская версия, интент-группы.

Порядок сборки:

```sh
python build_unified.py --kits kits.json --out uni            # сквозная таблица и связи запрос × точка
python prepare_translation.py uni --nonzero-only              # язык латиницей, пакеты для перевода (проход 1)
# перевод пакетов in_NNNN.tsv -> out_NNNN.tsv (id<TAB>перевод), здесь выполнен субагентами малой модели
python prepare_remainder.py uni                               # проход 2: пакеты in_zNNN.tsv для нулевых частотностей
cp translation_overrides.tsv uni/overrides.tsv                # исправления перевода по проверке
python group_intents.py uni                                   # склейка по интенту (fastembed, порог 0,92 + защитные признаки)
python build_extras.py dirs.json --uni uni --out extras       # данные вкладок и миниатюры скриншотов
python build_html.py --uni uni --repo .. --extras extras --out unified.html [--nonzero-only]
```

`kits.json` — словарь {код точки: путь к data/queries.csv}. Данные и переводы в ветку не входят.

Ограничения: перевод машинный, склейка по текстовой близости объединяет иногда близкие названия вузов; сумма оценок считается только по одной метрике и одному поисковику; рынок «не задан» относится к выгрузкам Keys.

Результаты независимой проверки — в [QA.md](QA.md).
