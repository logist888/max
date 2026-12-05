# Матрица весов: ценности, сервисы кабинета, транзакции × 14 рынков (и среднее). Цвет — отношение к среднему по рынкам.
import sys, math, html, json
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from weights import compute, NAME, R, d, V
esc = html.escape
X = {c: compute(c) for c in R}; A0 = compute("ALL")
ORD = sorted(R, key=lambda c: -X[c]["obs"])
fmt = lambda w: ("%.1f" % (100 * w)).replace(".", ",")
SVN = {s["id"]: s["name"] for s in d["services"]}; TXN = {t["id"]: t["name"] for t in d["tx"]}
blocks = [("02  ЦЕННОСТИ", "wv", [(v, f"{v}  {V[v]['name']}") for v in sorted(V, key=lambda v: -A0["wv"].get(v, 0)) if A0["wv"].get(v, 0) > 0]),
          ("03  СЕРВИСЫ КАБИНЕТА", "ws", [(s, f"{s}  {SVN[s]}") for s in sorted(SVN, key=lambda s: -A0["ws"].get(s, 0)) if A0["ws"].get(s, 0) > 0]),
          ("04  ТРАНЗАКЦИИ", "wt", [(t, f"{t}  {TXN[t]}") for t in sorted(TXN, key=lambda t: -A0["wt"].get(t, 0)) if A0["wt"].get(t, 0) > 0])]
W = 2500; XL, WL = 60, 560; XM = XL + WL + 10; CW = 118; RH = 27; TOP = 470
H = TOP + sum(60 + len(b[2]) * RH + 30 for b in blocks) + 330
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#f4f6f8"/>']; A = o.append
A('<text x="60" y="84" font-size="21" letter-spacing="3.4" fill="#4b5a55" font-weight="700">MAINEXPERTS / ВЕСА ПО РЫНКАМ</text>')
A('<text x="60" y="160" font-size="60" font-weight="700" fill="#16313a">Какие ценности важны в какой стране</text>')
A('<text x="60" y="214" font-size="17" fill="#4b5a55">Число — доля спроса рынка (%), дошедшая до строки; колонки рынков упорядочены по числу наблюдений. Цвет — отношение к простому среднему по 14 рынкам: оранжевый — выше, синий — ниже, белый — около среднего.</text>')
A('<text x="60" y="240" font-size="17" fill="#4b5a55">Вес ценности — разметка листьев автором (вывод); сервисы и транзакции — расчёт по счёту атомов карты сайта и ЛК (вывод, не наблюдение). Рынки с наблюдениями менее 50 000 помечены ▲ — профиль шумный. Среднее — по рынкам поровну, не по объёму.</text>')
def colr(r):
    if r <= 0: return "#ffffff"
    t = max(-1.6, min(1.6, math.log2(r))) / 1.6
    if t >= 0: a = (255, 255, 255); b = (233, 132, 52)
    else: a = (255, 255, 255); b = (86, 140, 214); t = -t
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
y = TOP
for title, key, rows in blocks:
    A(f'<text x="{XL}" y="{y-22}" font-size="28" font-weight="700" fill="#16313a">{title}</text>')
    A(f'<text x="{XM+CW/2}" y="{y+8}" text-anchor="middle" font-size="14" font-weight="700" fill="#16313a">среднее</text>')
    for k, c in enumerate(ORD):
        x = XM + (k + 1) * CW + 14; fl = "▲ " if X[c]["obs"] < 50000 else ""
        A(f'<text x="{x+CW/2-7}" y="{y-8}" text-anchor="middle" font-size="15" font-weight="700" fill="#16313a">{esc(fl + NAME[c])}</text><text x="{x+CW/2-7}" y="{y+8}" text-anchor="middle" font-size="11.5" fill="#5a6a66">{X[c]["obs"]:,}</text>'.replace(",", " "))
    y += 18
    for rid, lab in rows:
        m = A0[key].get(rid, 0)
        A(f'<text x="{XL}" y="{y+18}" font-size="14" fill="#1c2b2f" font-weight="600">{esc(lab[:70])}</text>')
        A(f'<rect x="{XM}" y="{y+1}" width="{CW-4}" height="{RH-3}" rx="4" fill="#e9eef3" stroke="#c6d0d8"/><text x="{XM+CW/2-2}" y="{y+18}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#16313a">{fmt(m)}</text>')
        for k, c in enumerate(ORD):
            x = XM + (k + 1) * CW + 14; w = X[c][key].get(rid, 0); r = w / m if m else 0
            tcol = "#7a8a86" if w < 0.0005 else "#16313a"
            A(f'<rect x="{x}" y="{y+1}" width="{CW-4}" height="{RH-3}" rx="4" fill="{colr(r) if w >= 0.0005 else "#fbfbfb"}" stroke="#d3dadf"/><text x="{x+CW/2-2}" y="{y+18}" text-anchor="middle" font-size="13.5" font-weight="{700 if r >= 1.5 or (0 < r <= 0.6) else 500}" fill="{tcol}">{fmt(w) if w >= 0.0005 else "—"}</text>')
        y += RH
    y += 90
by = y - 40
A(f'<text x="60" y="{by}" font-size="22" font-weight="700" fill="#16313a">Что видно</text>')
def top(c, n=3): return ", ".join(f"{v} ({fmt(w)} %)" for v, w in sorted(X[c]["wv"].items(), key=lambda a: -a[1])[:n])
lines = ["Подборка вариантов V07 — главная ценность почти везде; Италия — исключение: там первые места у подготовки к экзамену V12 и развития навыков V31 (учебные материалы и язык).",
         "Проверка статуса и репутации V09 весит заметно больше в Китае, ОАЭ, Австралии, Гонконге и США (24–38 %). Причину данные не дают; возможное объяснение (гипотеза) — выбор организации за рубежом с проверкой её репутации.",
         "Первое знакомство с направлениями V01 и содержание профессии V05 весят больше в Швейцарии и Франции (V01 — 24 % и 16 %), то есть спрос смещён к выбору профессии. Швейцария — малая выборка (8 321 наблюдение).",
         "Транзакции почти не различаются между рынками (A3 около 30–45 %): они выведены через сервисы, а сервисы одинаково размазаны по ценностям. Это ограничение метода, не вывод о рынках.",
         "Веса ценностей зависят от разметки листьев автором (вывод) и машинного перевода фраз. Для решений о приоритетах рынка нужна проверка человеком хотя бы по топ-5 ценностям."]
for i, t in enumerate(lines): A(f'<text x="60" y="{by+34+i*27}" font-size="15.5" fill="#2b3b3f">· {esc(t)}</text>')
A(f'<line x1="60" y1="{H-62}" x2="{W-60}" y2="{H-62}" stroke="#c4cdc9"/><text x="60" y="{H-30}" font-size="16" fill="#5a6a66">Источники: data/ontology-v4 (leaf_by_country_share.csv, leaf_value_links.json), docs/site-lk/ontology.json. Версия 3.0 · 05.12.2026</text></svg>')
open(sys.argv[1] + ".svg", "w", encoding="utf-8").write("\n".join(o)); print("H", H)
json.dump({c: dict(obs=X[c]["obs"], wv=X[c]["wv"], ws=X[c]["ws"], wt=X[c]["wt"]) for c in R}, open("/home/user/max/data/ontology-v4/country_weights.json", "w", encoding="utf-8"), ensure_ascii=False)
