#!/usr/bin/env python3
"""Карта сайта для раздела «репетиторы и персональное обучение» по онтологии спроса v1.0 (08.12.2026).
Вход: счётчики листьев из PDF (зашиты ниже). Выход: data/tutor-sitemap/tree.json,
docs/44-karta-sajta-tyutory.md, docs/html/tutor-sitemap.html."""
import json, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]

LEAF = {  # лист: (название, строки наблюдений)
 'I1':('Понять вид помощи',509),'I2':('Найти предложение',88153),'I3':('Оценить предложение',3039),
 'I4':('Узнать цену',5295),'I51':('Связаться с исполнителем',164),'I52':('Записаться на сессию',71),
 'I53':('Создать учётную запись',84),'I61':('Отменить запись',50),'I62':('Перенести запись',0),
 'I63':('Вернуть оплату',6),'I64':('Заменить исполнителя',0),'I65':('Продлить доступ',0),
 'I66':('Восстановить оплату',0),'I7':('Внести оплату',10),
 'O01':('Программа для учебной организации',78),'O02':('Программа для работодателя',72),
 'S01':('Найти вакансию или заказ',8937),'S02':('Условия заработка',100),'S03':('Право оказывать услугу',1306),'S04':('Привлечь учеников',43),
 'B01':('Разобраться в содержании',24404),'B02':('Получить решение задания',5124),'B03':('Воспользоваться инструментом',5664),
 'B04':('Материал для практики',9706),'B05':('Учебная справка',1559),
 'N01':('Открыть сервис',6459),'N02':('Войти в аккаунт',3260),'N04':('Установить приложение',45),'N05':('Поддержка сервиса',15),
 'X01':('Бытовой подрядчик',42982),'X02':('Редактирование текста',4041),'X03':('Одноимённый товар или транспорт',7),
 'X04':('Плата за обучение в учреждении',363),'X06':('Плата за экзамен',289),
 'U01':('Уточнить объект или действие',1803427),'U02':('Проверить персональный характер помощи',67990),
}
CTX = {'subject':55816,'exam':5685,'lang':10140,'admission':1009,'path':24,'creative':7460,'sport':4218,
       'research':10,'career':400,'coach':9903,'none':2716}
def d(*ids): return sum(LEAF[i][1] for i in ids)

# статус: core — ядро спроса; need — нужен модели независимо от спроса; bet — ставка/решение владельца;
# content — контентная воронка; skip — не строить
T = lambda **k: k
TREE = T(id='home', url='/', title='Главная: выбор цели', status='core', leaves=['I1','I2'], note='Вход по цели (корень онтологии): найти помощь · стать исполнителем · для организации · учиться самому. Поле поиска, популярные предметы.', children=[
 T(id='catalog', url='/tutors/', title='Каталог помощи', status='core', leaves=['I2'], wave=1,
   note='Хаб поиска. Фильтры (не страницы): уровень, формат онлайн/очно, язык, группа, цена, время. Результаты поиска — noindex.', children=[
  T(id='c-subject', url='/tutors/{предмет}/', title='Предметная помощь', status='core', demand=CTX['subject'], wave=1,
    note='Шаблон: предмет → уровень → формат. Отдельная страница на сочетание только если есть различимые предложения (правило онтологии, раздел 6).'),
  T(id='c-exam', url='/exams/{экзамен}/', title='Подготовка к экзамену', status='core', demand=CTX['exam'], wave=2,
    note='Экзамен как отдельный объект цели. Внутри блоки: формат, сроки, стоимость экзамена (X06), подбор исполнителя.'),
  T(id='c-lang', url='/languages/{язык}/', title='Языковая практика', status='core', demand=CTX['lang'], wave=2, note='Язык как навык; разговорная практика, экзаменационные языковые треки.'),
  T(id='c-creative', url='/skills/{навык}/', title='Творческие навыки (музыка, рисунок и др.)', status='bet', demand=CTX['creative'], wave=3, note='Решение: входит ли в продукт. Иначе предложение собрать нечем.'),
  T(id='c-sport', url='/sports/{вид}/', title='Спортивные навыки', status='bet', demand=CTX['sport'], wave=3, note='Решение: тренеры — отдельная категория исполнителей и рисков; по профилю MainExperts не очевидно.'),
  T(id='c-adm', url='/admission/', title='Поступление', status='core', demand=CTX['admission'], wave=2, note='Мост к ядру MainExperts: подбор вуза, UCAS, профориентация. Совпадает с потоком 1 по предмету, но не по цене: не смешивать метрики потоков.'),
  T(id='c-career', url='/career-mentoring/', title='Карьерное наставничество', status='bet', demand=CTX['career'], wave=3, note='Пересечение с профориентацией; решить, наш ли это продукт или партнёрский.'),
  T(id='c-coach', url='/coaching-and-mentoring/', title='Коучинг и наставничество: чем отличается от репетитора', status='core', demand=CTX['coach'], wave=2, leaves=['U02'],
    note='Поиск по этим фразам двусмыслен (у онтологии — «требует проверки»). Страница-развилка: что нужно клиенту, ведёт к каталогу или объяснению.'),
  T(id='c-path', url='— (без страницы)', title='Траектория и саморегуляция; исследовательское наставничество', status='skip', demand=CTX['path']+CTX['research'], note='34 строки на два контекста. Отдельных страниц нет; единичные карточки в каталоге.'),
 ]),
 T(id='profile', url='/tutor/{id}/', title='Карточка исполнителя', status='core', leaves=['I3'], wave=1, note='Что подтверждено, а что заявлено: квалификация, формат, язык, тариф с единицей, отзывы, слоты. Подтверждение квалификации — отдельный объект онтологии.'),
 T(id='compare', url='/compare/', title='Сравнение и короткий список', status='core', leaves=['I3'], wave=2, note='Одинаковые единицы цены, подтверждения, отзывы; сохранение списка.', children=[
  T(id='reviews', url='/tutor/{id}/reviews/', title='Отзывы и результаты', status='need', wave=2, note='Источник доверия; спроса в корпусе не измеряет.'),
 ]),
 T(id='pricing', url='/pricing/', title='Цены', status='core', leaves=['I4'], wave=1, note='Тариф, валюта, единица (час, пакет, подписка), состав и условия возврата. Цена из карточки и цена на странице — одна версия предложения.', children=[
  T(id='price-subj', url='/pricing/{предмет}/', title='Цены по предмету', status='core', wave=2, note='Только где есть собственные данные о ценах; иначе страница пустая.'),
  T(id='price-exam', url='/exams/{экзамен}/fees/', title='Стоимость самого экзамена', status='content', leaves=['X06'], wave=3, note='Не наша услуга, но трафик соседний; блок внутри страницы экзамена, не отдельная страница на старте.'),
 ]),
 T(id='book', url='/book/', title='Связь и запись', status='core', leaves=['I51','I52','I53'], wave=1, note='Форма обращения → слот → подтверждение; регистрация по email после первого действия.', children=[
  T(id='book-contact', url='/book/contact/', title='Обращение к исполнителю', status='core', leaves=['I51'], wave=1),
  T(id='book-slot', url='/book/slot/', title='Выбор слота и подтверждение', status='core', leaves=['I52'], wave=1),
  T(id='book-reg', url='/signup/', title='Создание аккаунта', status='core', leaves=['I53'], wave=1),
 ]),
 T(id='pay', url='/checkout/', title='Оплата', status='need', leaves=['I7'], wave=1, note='Условия заказа и способ оплаты. Платёж, обязательство и возврат — разные объекты.'),
 T(id='cabinet', url='/account/', title='Личный кабинет (закрытый, noindex)', status='need', leaves=['I61','I62','I63','I64','I65','I66'], wave=1,
   note='Нулевой спрос в корпусе у шести функций — не повод их не строить: онтология прямо требует держать их в модели (особые случаи, раздел 7).', children=[
  T(id='acc-book', url='/account/bookings/', title='Записи: отмена, перенос', status='need', leaves=['I61','I62'], wave=1),
  T(id='acc-refund', url='/account/refunds/', title='Возврат оплаты', status='need', leaves=['I63'], wave=2),
  T(id='acc-switch', url='/account/tutor-change/', title='Смена исполнителя', status='need', leaves=['I64'], wave=2),
  T(id='acc-ext', url='/account/renew/', title='Продление доступа', status='need', leaves=['I65'], wave=2),
  T(id='acc-fix', url='/account/payment-issue/', title='Восстановление платежа', status='need', leaves=['I66'], wave=2),
 ]),
 T(id='what', url='/what-is-a-tutor/', title='Какая бывает помощь', status='core', leaves=['I1'], wave=2, note='Пять видов услуги: преподавание, сопровождение траектории, наставничество, коучинг, консультация по решению. Слово «тьютор» в выдаче — название роли пользователем, не тип.'),
 T(id='orgs', url='/for-organizations/', title='Для организаций', status='bet', leaves=['O01','O02'], wave=3, note='150 строк на обе ветки: одна страница с двумя блоками и формой запроса. Расширять только по появлению заказчиков.', children=[
  T(id='o-school', url='/for-organizations/#schools', title='Школам и вузам', status='bet', leaves=['O01']),
  T(id='o-emp', url='/for-organizations/#employers', title='Работодателям', status='bet', leaves=['O02']),
 ]),
 T(id='supply', url='/become-a-tutor/', title='Исполнителям', status='core', leaves=['S03'], wave=1, note='Предложение растёт из исполнителей: без них каталог пуст. Подключение, условия, профиль, проверка квалификации.', children=[
  T(id='s-join', url='/become-a-tutor/apply/', title='Заявка на подключение', status='core', leaves=['S03'], wave=1),
  T(id='s-earn', url='/become-a-tutor/earnings/', title='Условия заработка', status='core', leaves=['S02'], wave=2),
  T(id='s-students', url='/become-a-tutor/get-students/', title='Как платформа находит учеников', status='core', leaves=['S04'], wave=2),
  T(id='s-jobs', url='/jobs/', title='Заказы и вакансии', status='bet', leaves=['S01'], wave=3, note='8 937 строк, второй по спросу лист исполнителей. Требует доски заказов (спрос ищет работу, а не подключение). Решение: делаем ли обратный рынок.'),
 ]),
 T(id='study', url='/study/', title='Учёба самостоятельно (контент)', status='content', leaves=['B01','B02','B03','B04','B05'], wave=3,
   note='46 457 строк, но это другая задача: пользователь не ищет человека. Воронка в каталог — по предмету и уровню. Отдельный риск: ответы к заданиям.', children=[
  T(id='b-explain', url='/study/{предмет}/{тема}/', title='Объяснения тем и правил', status='content', leaves=['B01'], wave=3),
  T(id='b-solve', url='/study/solutions/', title='Решения заданий', status='bet', leaves=['B02'], note='Ставка. Нужны правила честности обучения и граница с задачей «купить готовое».'),
  T(id='b-tools', url='/tools/{инструмент}/', title='Калькуляторы и инструменты', status='content', leaves=['B03'], wave=3, note='Дёшево по программному SEO, но низкая связь с оплатой.'),
  T(id='b-practice', url='/practice/{предмет}/', title='Упражнения и тесты', status='content', leaves=['B04'], wave=3, note='Мост к пробному занятию: оценка стартового уровня — событие онтологии.'),
  T(id='b-ref', url='/study/reference/', title='Справка по учебному процессу', status='content', leaves=['B05'], wave=3),
 ]),
 T(id='help', url='/help/', title='Помощь, условия, о нас', status='need', wave=1, note='Условия возврата и отмены, правила платформы, контакты, о платформе, проверка исполнителей.'),
 T(id='out', url='— (не строим)', title='Вне границ', status='skip', leaves=['X01','X02','X03','N01','N02','N04','N05'],
   note='Бытовой подрядчик, редактирование текста, одноимённые товары, вход и приложения чужих сервисов. 56 809 строк (X01, X02, X03 и ветка N). Страницы под чужие бренды не строятся; сравнения «альтернатива X» — отдельное решение в разделе compare.'),
 T(id='unk', url='— (не карта)', title='Неопределённые запросы U', status='skip', leaves=['U01','U02'],
   note='1,87 млн строк (90 % корпуса) без достаточного основания: на них карта не опирается. Второй проход разметки — условие уверенных выводов о спросе.'),
])

def walk(n, f, depth=0):
    f(n, depth)
    for c in n.get('children', []): walk(c, f, depth+1)

def own(n):
    return n.get('demand', d(*n['leaves']) if n.get('leaves') else None)

SCOPE = d('I1','I2','I3','I4','I51','I52','I53','I61','I62','I63','I64','I65','I66','I7','O01','O02','S01','S02','S03','S04','B01','B02','B03','B04','B05')
ST = {'core':'ядро спроса','need':'нужно модели','bet':'ставка / решение','content':'контентная воронка','skip':'не строить'}

def fmt(x): return f'{x:,}'.replace(',', ' ')
def share(x): return f'{x/SCOPE*100:.1f} %'

def main():
    out = ROOT/'data/tutor-sitemap'; out.mkdir(exist_ok=True)
    flat = []
    def f(n, dep):
        flat.append(dict(id=n['id'], depth=dep, url=n['url'], title=n['title'], status=n['status'],
                         leaves=n.get('leaves', []), rows=own(n), wave=n.get('wave'), note=n.get('note','')))
    walk(TREE, f)
    json.dump(dict(source='mainexperts-tutor-ontology-v1.pdf, 08.12.2026', scope_rows=SCOPE, leaves=LEAF, contexts=CTX, nodes=flat),
              open(out/'tree.json','w'), ensure_ascii=False, indent=1)

    # --- markdown таблица
    rows = []
    for n in flat:
        r = n['rows']
        rows.append(f"| {'· '*n['depth']}{n['title']} | `{n['url']}` | {ST[n['status']]} | "
                    f"{', '.join(n['leaves']) or '—'} | {fmt(r) if r is not None else '—'} | "
                    f"{share(r) if r is not None and n['status']!='skip' else '—'} | {n['wave'] or '—'} |")
    table = '\n'.join(rows)
    md = MD.format(scope=fmt(SCOPE), table=table, nodes=len(flat),
                   pages=sum(1 for n in flat if n['status']!='skip'))
    (ROOT/'docs/44-karta-sajta-tyutory.md').write_text(md)

    # --- html
    def li(n, dep=0):
        r = own(n)
        bar = f'<span class="bar"><i style="width:{min(100, r/SCOPE*100*3):.1f}%"></i></span>' if r and n['status']!='skip' else ''
        meta = f'<span class="n">{fmt(r)}</span>' if r is not None else ''
        w = f'<span class="w">волна {n["wave"]}</span>' if n.get('wave') else ''
        lv = ' '.join(f'<code>{x}</code>' for x in n.get('leaves', []))
        note = f'<p>{html.escape(n.get("note",""))}</p>' if n.get('note') else ''
        head = (f'<span class="t">{html.escape(n["title"])}</span> <span class="u">{html.escape(n["url"])}</span> '
                f'<span class="s s-{n["status"]}">{ST[n["status"]]}</span> {w} {lv} {meta}{bar}')
        if n.get('children'):
            kids = ''.join(li(c, dep+1) for c in n['children'])
            return f'<details data-st="{n["status"]}" {"open" if dep<2 else ""}><summary>{head}</summary>{note}<div class="k">{kids}</div></details>'
        return f'<div class="leaf" data-st="{n["status"]}">{head}{note}</div>'
    (ROOT/'docs/html/tutor-sitemap.html').write_text(HTML.format(body=li(TREE), scope=fmt(SCOPE)))
    print('ok', len(flat), 'узлов; scope', SCOPE)

MD = """# Карта сайта: репетиторы и персональное обучение (проект на согласование)

> 08.12.2026. Основа — «Онтология спроса на тьюторов и персональное обучение v1.0» (PDF, 8.12.2026). Сами 303 выгрузки на Диске **не перечитывались**: карта строится по агрегатам из PDF (счётчики листьев, контексты, правила). Разметка: факт — из PDF; вывод — структура карты; ставка — помечена.

## 1. Что известно, что выведено, чего не хватает

**Известно (из PDF).** Корпус: 303 файла (11 пустых, 19 дублей), 2 083 252 строки, 1 805 927 уникальных пар «фраза × страна». Дерево задач: 37 листьев в шести ветках (I помощь, O организации, S исполнители, B самостоятельная учёба, N известные сервисы, X вне границ) и U — неопределённые. Правило одной страницы на сочетание признаков: только при различимых предложениях.

**Выведено.** Карта ниже: 1 страница = 1 непосредственная задача (лист), признаки (предмет, уровень, формат, язык, место) — фильтры или шаблонные параметры. Объём «охвата» (строки листьев I, O, S, B) — {scope}; доли в таблице считаются от него.

**Не хватает для уверенных решений.**
1. 90 % корпуса (1,87 млн строк) — U01: карта на них не опирается. Спрос по объёму занижен и может смещать структуру.
2. Разбивки по странам и языкам в PDF нет. Для СНГ и MENA (рынки проекта) нельзя сказать, какие ветки там сильны. Среди выгрузок есть российские домены (profi.ru, youdo.com) — вероятно, из них идёт X01 (бытовой подрядчик, 42 982 строки); это предположение, не проверено.
3. Объём — оценка по источнику, повторы между доменами не складывались; это наблюдения выдачи, а не спрос и не оплата. Позиции и цены, конверсия, качество исполнителей — только из собственных данных.
4. Решения владельца: границы продукта (спорт, творчество, карьера, обратный рынок заказов, контент для самостоятельной учёбы, ответы к заданиям).

## 2. Принципы построения карты

- Корень — задача, не предмет: «найти помощь / стать исполнителем / для организации / учиться самому».
- Лист онтологии → страница, если у задачи свой критерий завершения; признаки (предмет, класс, онлайн, цена) — параметры и фильтры.
- Страницы, которые нужны модели независимо от спроса (кабинет: перенос, смена исполнителя, продление, восстановление оплаты — ноль строк в корпусе), помечены «нужно модели».
- Закрытые части (кабинет, оплата, результаты поиска) — noindex.
- Спрос ветки не равен доходу: контентная ветка B даёт 46 457 строк, но решает другую задачу и конвертируется иначе.

## 3. Карта сайта

Всего узлов: {nodes}, из них строится: {pages}. Волна 1 — минимальный рабочий контур, 2 — расширение, 3 — по результатам.

| Страница | Адрес | Статус | Листья | Строки | Доля охвата | Волна |
|---|---|---|---|---|---|---|
{table}

Интерактивная версия: `docs/html/tutor-sitemap.html`. Данные: `data/tutor-sitemap/tree.json`. Сборка: `scripts/build_tutor_sitemap.py`.

## 4. Критический разбор

1. **Предметная помощь — львиная доля спроса** (55 816 из 97 381 строк ветки I, около 57 %), но каталог по предметам без исполнителей — пустые страницы. Узкое место — предложение: начинать с S03 (подключение), иначе программный каталог получит тонкие страницы и риск санкций за них.
2. **Ветка B (самостоятельная учёба)** — второй по объёму блок, самый дешёвый по контенту и самый слабый по связи с платежом. Рекомендую волну 3 и только как воронку в каталог; решения заданий (B02) — отдельное решение о честности обучения.
3. **Обратный рынок S01 (заказы и вакансии, 8 937 строк)** — спрос исполнителя ищет работу; платформа без доски заказов этот спрос не удовлетворит. Это отдельный продукт, не страница.
4. **Расхождение с каноном.** Репетиторы в `docs/33` и `docs/38` занимают малую долю (W13.06: 3 024 наблюдения, 0,03 %), а `CLAUDE.md` строит продукт на профориентации и двух потоках. Ветка репетиторов — новая товарная линия: её привязка к потокам (поток 2? партнёрская сеть?) не определена. Пока она не решена, показывать как проект, не как часть дерева v3.0.
5. **Центральная гипотеза** («скрининг оцифровывает страхи родителя → родитель покупает диагностику») этой картой не проверяется и не подтверждается.
6. **Смешение запросов.** Слово tutor/coach в выдаче двусмысленно (коучинг, спорт, бизнес-коучинг): 9 903 строки «требует проверки» + 2 716 «не уточнено». Страница-развилка снижает потери, но не снимает проблему.
7. **Цена ошибки.** Если построить каталог до подтверждения предложения — потеря индексации и времени разработки (около месяца и сроки вебинара); если сначала собрать 20–30 исполнителей вручную и запустить две-три предметные страницы — цена ошибки минимальна.

**Условия, при которых рекомендация изменится:** второй проход разметки U01 покажет, что реальный спрос иной; появятся страновые разрезы (СНГ, MENA) с другим профилем; владелец отнесёт репетиторов к премиальному потоку (тогда карта сжимается до портфолио экспертов и заявки).

## 5. Вопросы владельцу

1. Репетиторы — часть Потока 2, партнёрская сеть или самостоятельный продукт?
2. Какие предметы и рынки берём первыми?
3. Спорт, творчество, карьерное наставничество — в границах продукта?
4. Нужен ли обратный рынок (заказы для исполнителей)?
5. Нужна ли контентная ветка самостоятельной учёбы и допустимы ли решения заданий?
6. Страновой разрез и второй проход по U01 — запускаем?
"""

HTML = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Карта сайта: репетиторы и персональное обучение</title>
<style>
body{{font:15px/1.45 system-ui,sans-serif;background:#f8f8f8;color:#101010;margin:0;padding:24px;max-width:1100px;margin-inline:auto}}
h1{{font-size:22px}} .sub{{color:#555}} summary,.leaf{{padding:6px 8px;border-radius:6px;cursor:pointer}} summary:hover{{background:#fff}}
.k{{margin-left:22px;border-left:2px solid #c0a870;padding-left:10px}} p{{margin:2px 8px 8px;color:#444;font-size:13px}}
.t{{font-weight:600}} .u{{color:#777;font-family:monospace;font-size:12px}} code{{background:#101010;color:#c0a870;border-radius:3px;padding:0 4px;font-size:11px}}
.s{{font-size:11px;border-radius:9px;padding:1px 8px;background:#e8e8e8}} .s-core{{background:#c0a870}} .s-need{{background:#d9e4ee}} .s-bet{{background:#f5d9a8}} .s-content{{background:#dfeedd}} .s-skip{{background:#ddd;color:#666}}
.w{{font-size:11px;color:#777}} .n{{font-size:12px;color:#333;margin-left:6px}} .bar{{display:inline-block;width:90px;height:6px;background:#e4e4e4;border-radius:3px;margin-left:6px;vertical-align:middle}} .bar i{{display:block;height:100%;background:#c0a870;border-radius:3px}}
.f button{{border:1px solid #c0a870;background:#fff;border-radius:14px;padding:3px 12px;margin:0 6px 8px 0;cursor:pointer}} .f button.on{{background:#101010;color:#c0a870}}
</style></head><body>
<h1>Карта сайта: репетиторы и персональное обучение</h1>
<div class="sub">Проект на согласование · 08.12.2026 · по онтологии спроса v1.0 · охват (строки листьев I, O, S, B): {scope}. Столбик — доля охвата ×3. Выгрузки напрямую не перечитывались.</div>
<div class="f" style="margin:14px 0"><button class="on" data-f="all">Все</button><button data-f="core">Ядро спроса</button><button data-f="need">Нужно модели</button><button data-f="bet">Ставки</button><button data-f="content">Контент</button><button data-f="skip">Не строим</button></div>
<div id="tree">{body}</div>
<script>
document.querySelectorAll('.f button').forEach(b=>b.onclick=()=>{{
 document.querySelectorAll('.f button').forEach(x=>x.classList.remove('on'));b.classList.add('on');
 const f=b.dataset.f;document.querySelectorAll('#tree [data-st]').forEach(e=>{{
  const hit=f==='all'||e.dataset.st===f||e.querySelector('[data-st="'+f+'"]');e.style.display=hit?'':'none';
  if(e.tagName==='DETAILS'&&f!=='all')e.open=true;}});}});
</script></body></html>"""

if __name__ == '__main__':
    main()
