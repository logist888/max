# Глобальная онтология v4.0 (универсальные ветви, английская семантика)

Отчёт: `vault/40-reports/2026-12-04-global-ontology-v4.{md,pdf,html}`. Код: `research/global-ontology/` (`tree4.py`, `map37.py`, `classify_en.py`, `build4.py`, `report4.py`, `build_html4.py`).

- `ontology_global_v4_schema.json` — домены, ветви, листья, грани, исходы, метрики.
- `markup_phrases.csv.gz` — 2 697 891 уникальная английская фраза: лист v4, ветвь, домен, форма запроса, источник метки (G — правила v3, D37 — разметка документа 37), прежние метки.
- `markup_phrase_market.csv.gz` — фраза × рынок-источник: наблюдения, объём Ahrefs (Keys.so по России в объём не входит).
- `leaf_market_matrix.csv`, `universality_by_leaf.csv`, `branch_share_by_market.csv`, `market_divergence.csv`, `branch_ahrefs_volume_by_market.csv`, `branch_by_form.csv`, `scope_by_market.csv`, `residual_ngrams.csv`, `summary.json`.
- `audit_control_sample_{a,b}.csv` — 180 фраз с ручными вердиктами (2 точно, 1 допустимо, 0 неверно); разметчик — автор правил, оценка не независимая.

Вход: `data/semantics-en` и `data/ontology-semantics` из ветки `research/mainexperts-cjm-v4` (PR 19). Перевод машинный; «рынок» — страна источника выгрузки.
