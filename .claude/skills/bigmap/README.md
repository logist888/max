# bigmap

Карта связей «онтология V4 → ценность → личный кабинет → транзакция» с весами спроса по 14 рынкам. Подробная работа — `SKILL.md`. Зависимости: Python 3 с pandas; для PNG и PDF — node и playwright. Передача: папку целиком.

```bash
python scripts/selfcheck.py
python scripts/bigmap.py ALL out/all --png --pdf
python scripts/bigmap.py RU out/ru
```
