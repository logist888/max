# Глубокая карта для репетиторов: 12 уровней. Данные — из PDF «Онтология спроса на тьюторов v1.0» (08.12.2026) и словаря кабинета docs/site-lk/ontology.json.
import json, html, collections, sys, os
from PIL import ImageFont
esc = html.escape
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
D = json.load(open("/home/user/max/docs/site-lk/ontology.json"))
V = {}; SV = {s["id"]: s for s in D["services"]}; TX = {t["id"]: t for t in D["tx"]}
F = {f["id"]: f for f in D["functions"]}
P = "Предложено (репетиторы): новой функции в кабинете нет"
for fid, svc, name in [
    ("FT-01", "SV06", "Сравнение исполнителей до 5: одинаковые единицы цены, подтверждения, отзывы; короткий список"),
    ("FT-02", "SV06", "Цены исполнителя: тариф, валюта, единица (час, пакет, подписка), состав и условия возврата"),
    ("FT-03", "SV10", "Возврат оплаты: заявка, причина, решение полностью или частично, срок"),
    ("FT-04", "SV05", "Пробное занятие и оценка стартового уровня"),
    ("FT-07", "SV05", "Продление пакета или подписки: новый срок доступа"),
    ("FT-08", "SV10", "Повтор неудачного платежа и инструкция по оплате"),
    ("FT-09", "EXP", "Заявка исполнителя на подключение: профиль, проверка квалификации, договор"),
    ("FT-10", "EXP", "Доска заказов для исполнителя: открытые заявки с фильтрами"),
    ("FT-11", "SV08", "Запрос предложения для школы, вуза или команды: объём, участники, сроки"),
    ("FT-12", "SV05", "Материалы по предмету и уровню: объяснения, упражнения, справка, ведущие к каталогу"),
    ("FT-13", "SV05", "Инструменты: расчёт, преобразование, генерация по предмету"),
    ("FT-14", "SV06", "Страница «Какая бывает помощь»: пять видов услуги и развилка к каталогу")]:
    F[fid] = {"id": fid, "name": name, "service": svc, "status": P}
SVTX = {"GST": ["A1", "B2"], "R0": ["A1", "B2"], "SV06": ["B2", "A4"], "SV05": ["B4", "E1"], "SV10": ["B2", "E1"], "SV08": ["B3", "A4"], "EXP": ["A1", "B2"]}

DOMN = {"A": "Найти и выбрать помощь", "B": "Начать занятия", "C": "Управлять услугой", "D": "Организации", "E": "Исполнители", "F": "Самостоятельная учёба", "G": "Вне границ", "H": "Не определено"}
DOMC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#fde8a6", "#d9a728", "#8a6410"), "C": ("#fad7e7", "#d46a9f", "#a8346f"), "D": ("#fcdcc4", "#e0894a", "#b2561a"),
        "E": ("#d6efe6", "#52a98a", "#1f7a5c"), "F": ("#e4dcf1", "#8a6fc0", "#5b3f95"), "G": ("#dde3ea", "#7a8aa0", "#46576f"), "H": ("#eceae4", "#b5b5ad", "#6a6a62")}
VDC = ["#2f5aa8", "#8a6410", "#a8346f", "#b2561a", "#1f7a5c", "#5b3f95"]
TXC = {"A": ("#dbe7fb", "#6f93d6", "#2f5aa8"), "B": ("#d9defa", "#4a5fc4", "#2a3a9a"), "C": ("#d6efe6", "#52a98a", "#1f7a5c"), "D": ("#fcdcc4", "#e0894a", "#b2561a"), "E": ("#e8d9f2", "#9a63c0", "#6a3a8a")}

# ценности (предложены автором; в канонических V01–V36 для репетиторов нет)
VG = {"VD1": "Понять и выбрать", "VD2": "Начать занятия", "VD3": "Управлять услугой", "VD4": "Вести дело исполнителя", "VD5": "Закупка организации", "VD6": "Учиться самостоятельно"}
VAL = {  # id: (группа, название, результат, [функции])
 "T01": ("VD1", "Понять, какая помощь нужна", "Человек отличает преподавание, сопровождение, наставничество, коучинг и консультацию и выбирает свой вид помощи", ["FT-14", "F-69"]),
 "T02": ("VD1", "Найти подходящего исполнителя", "Человек получает короткий список исполнителей под предмет, уровень, формат и время", ["F-38", "F-69"]),
 "T03": ("VD1", "Убедиться в качестве", "Человек видит подтверждённую квалификацию и отзывы и сравнивает варианты в одинаковых единицах", ["F-38", "FT-01"]),
 "T04": ("VD1", "Узнать цену заранее", "Человек видит цену, единицу тарификации, состав пакета и условия возврата до записи", ["FT-02", "F-38"]),
 "T05": ("VD2", "Быстро связаться", "Человек отправляет обращение исполнителю и видит подтверждение отправки", ["F-46", "F-40"]),
 "T06": ("VD2", "Записаться на удобное время", "Человек занимает свободный слот и получает подтверждённую запись", ["F-39", "F-40"]),
 "T07": ("VD2", "Войти и оплатить без риска", "Человек создаёт аккаунт, оплачивает услугу и получает чек", ["F-67", "F-42"]),
 "T08": ("VD3", "Изменить запись без потерь", "Человек переносит или отменяет запись по понятным правилам и видит остаток", ["F-43", "F-74"]),
 "T09": ("VD3", "Вернуть деньги", "Человек получает решение о полном или частичном возврате с причиной и сроком", ["FT-03", "F-19"]),
 "T10": ("VD3", "Сменить исполнителя или продлить доступ", "Человек продолжает услугу с другим исполнителем или на новый срок", ["F-72", "FT-07"]),
 "T11": ("VD3", "Решить проблему с платежом", "Человек устраняет препятствие оплате или получает точную инструкцию", ["FT-08", "F-19"]),
 "T12": ("VD4", "Подключиться к платформе", "Исполнитель подаёт заявку, проходит проверку и получает доступ к кабинету", ["FT-09", "F-63"]),
 "T13": ("VD4", "Понять свой доход", "Исполнитель видит условия заработка, выплаты и акты", ["F-61", "F-62"]),
 "T14": ("VD4", "Получать учеников", "Исполнитель получает заявки и показывает себя в каталоге", ["F-57", "F-63"]),
 "T15": ("VD4", "Найти заказ", "Исполнитель видит открытые заказы и откликается", ["FT-10", "F-57"]),
 "T16": ("VD5", "Подобрать программу для группы", "Организация получает предложение с объёмом, участниками и условиями", ["FT-11", "F-37"]),
 "T17": ("VD6", "Разобраться в теме", "Человек получает объяснение понятия, правила или способа", ["FT-12"]),
 "T18": ("VD6", "Проверить решение задания", "Человек сверяет своё решение; ответ без работы над заданием не является целью (ставка)", ["FT-12"]),
 "T19": ("VD6", "Посчитать или преобразовать", "Человек получает результат расчёта в инструменте", ["FT-13"]),
 "T20": ("VD6", "Потренироваться", "Человек получает упражнение, тест, ключ и оценку стартового уровня", ["FT-04", "FT-12"]),
 "T21": ("VD6", "Найти справку по учёбе", "Человек получает программу, сроки или справку об учебном процессе", ["FT-12"]),
}
VDIDX = {k: i for i, k in enumerate(VG)}

# листья: id -> (домен, ветвь, название, строки, объект [вывод], формулировка [PDF], ценности)
BRN = {"I": "Получить персональную помощь", "O": "Заказать поддержку для организации", "S": "Предлагать персональную помощь",
       "B": "Получить самостоятельную учебную помощь", "N": "Перейти к известному сервису", "X": "Решить задачу вне границ поддержки", "U": "Уточнить задачу"}
L = [
 ("I1", "A", "I", "Понять вид помощи", 509, "вид помощи", "Получить определение функции или различия между видами помощи.", ["T01"]),
 ("I2", "A", "I", "Найти предложение", 88153, "исполнитель, занятия, программа", "Получить хотя бы один релевантный вариант занятий, исполнителя или программы.", ["T02"]),
 ("I3", "A", "I", "Оценить предложение", 3039, "вариант предложения", "Получить основание выбора между вариантами или оценку одного варианта.", ["T03"]),
 ("I4", "A", "I", "Узнать цену", 5295, "тариф услуги", "Установить денежные условия доступа к услуге.", ["T04"]),
 ("I51", "B", "I", "Связаться с исполнителем", 164, "исполнитель", "Получить канал связи или отправить обращение.", ["T05"]),
 ("I52", "B", "I", "Записаться на сессию", 71, "слот сессии", "Получить подтверждение записи на выбранный слот.", ["T06"]),
 ("I53", "B", "I", "Создать учётную запись", 84, "аккаунт", "Получить доступ к собственному новому аккаунту.", ["T07"]),
 ("I7", "B", "I", "Внести оплату", 10, "обязательство оплаты", "Провести платёж по обязательству или получить инструкцию именно к платежу.", ["T07"]),
 ("I61", "C", "I", "Отменить запись", 50, "запись", "Перевести действующую запись в статус отменённой.", ["T08"]),
 ("I62", "C", "I", "Перенести запись", 0, "запись", "Получить новый интервал активной записи.", ["T08"]),
 ("I63", "C", "I", "Вернуть оплату", 6, "платёж", "Получить решение о полном или частичном возврате платежа.", ["T09"]),
 ("I64", "C", "I", "Заменить исполнителя", 0, "исполнитель в услуге", "Назначить другого исполнителя действующей услуги.", ["T10"]),
 ("I65", "C", "I", "Продлить доступ", 0, "срок действия услуги", "Получить новый срок действия услуги.", ["T10"]),
 ("I66", "C", "I", "Восстановить оплату", 0, "платёж", "Устранить препятствие для прохождения платежа.", ["T11"]),
 ("O01", "D", "O", "Найти программу для учебной организации", 78, "программа для школы или вуза", "Получить предложение для школы, вуза или учащихся организации.", ["T16"]),
 ("O02", "D", "O", "Найти программу для работодателя", 72, "программа для команды", "Получить предложение для команды или сотрудников.", ["T16"]),
 ("S01", "E", "S", "Найти вакансию или заказ", 8937, "заказ, вакансия", "Получить список открытых возможностей для исполнителя.", ["T15"]),
 ("S02", "E", "S", "Узнать условия заработка", 100, "ставка, доход", "Получить ответ о ставке или доходе исполнителя.", ["T13"]),
 ("S03", "E", "S", "Получить право оказывать услугу", 1306, "право оказывать услугу", "Узнать условия входа или отправить заявку на подключение.", ["T12"]),
 ("S04", "E", "S", "Привлечь учеников", 43, "ученики", "Получить способ находить получателей помощи.", ["T14"]),
 ("B01", "F", "B", "Разобраться в содержании", 24404, "понятие, правило, способ", "Получить объяснение понятия, правила или способа.", ["T17"]),
 ("B02", "F", "B", "Получить решение задания", 5124, "учебное задание", "Получить решение конкретного учебного задания.", ["T18"]),
 ("B03", "F", "B", "Воспользоваться инструментом", 5664, "инструмент", "Выполнить расчёт, преобразование или генерацию в инструменте.", ["T19"]),
 ("B04", "F", "B", "Получить материал для практики", 9706, "упражнение, тест, ключ", "Найти упражнение, тест, ключ или тренировочный вариант.", ["T20"]),
 ("B05", "F", "B", "Получить учебную справку", 1559, "программа, сроки, справка", "Найти программу, заметки, сроки или справку об учебном процессе.", ["T21"]),
 ("N01", "G", "N", "Открыть сервис", 6459, "чужой сервис", "Найти главную страницу или официальную точку входа сервиса.", []),
 ("N02", "G", "N", "Войти в существующую учётную запись", 3260, "чужой аккаунт", "Получить доступ к собственному аккаунту.", []),
 ("N04", "G", "N", "Установить приложение", 45, "чужое приложение", "Получить официальную ссылку для установки приложения.", []),
 ("N05", "G", "N", "Связаться с поддержкой сервиса", 15, "чужая поддержка", "Получить канал поддержки известного сервиса.", []),
 ("X01", "G", "X", "Найти бытового подрядчика", 42982, "бытовая работа", "Найти исполнителя физической или бытовой работы.", []),
 ("X02", "G", "X", "Отредактировать текст", 4041, "текст", "Получить обработку текста как самостоятельную поставку.", []),
 ("X03", "G", "X", "Найти одноимённый товар или транспорт", 7, "товар, транспорт", "Уточнить объект, для которого coach имеет иной смысл.", []),
 ("X04", "G", "X", "Узнать плату за обучение в учреждении", 363, "плата учреждения", "Установить цену образовательной программы учреждения.", []),
 ("X06", "G", "X", "Узнать плату за экзамен", 289, "экзаменационный сбор", "Установить сумму экзаменационного сбора.", []),
 ("U01", "H", "U", "Уточнить объект или действие", 1803427, "не определён", "Фраза не даёт достаточного основания определить нужную услугу или действие.", []),
 ("U02", "H", "U", "Проверить персональный характер помощи", 67990, "не определён", "Образовательный или URL-контекст есть, участие человека в искомой услуге не установлено.", []),
 ("U03", "H", "U", "Запросить отсутствующую фразу", 0, "не определён", "В исходном наблюдении поле запроса пустое.", []),
]
# контексты внутри ветки I (PDF, раздел 7): (название, строки I, пример)
CTXI = [("Предметная помощь", 55816, "tutor ming (US)"), ("Экзаменационная подготовка", 5685, "ap environmental science tutor (US)"), ("Языковая практика", 10140, "ap chinese tutor (US)"),
        ("Поступление", 1009, "college admission consultants near me (US)"), ("Учебная траектория и саморегуляция", 24, "executive function coach (US)"), ("Творческий навык", 7460, "ap music theory tutor (US)"),
        ("Спортивный навык", 4218, "soccer coach (US)"), ("Исследовательское наставничество", 10, "research mentorship program high school (US)"), ("Карьерное наставничество", 400, "anton career coaching (US)"),
        ("Коучинг или наставничество, функция требует проверки", 9903, "apply now coaching (US)"), ("Функция не уточнена", 2716, "")]
# контрольные строки корпуса (PDF, раздел 7): лист -> [(фраза, страна)]
EX = {"I2": [("online tutoring", "NG"), ("math tutor near me", "GB"), ("gcse maths tutor near me", "GB"), ("korepetycje z matematyki", "PL"), ("nachhilfe mathematik privat", "DE"), ("cours particuliers", "FR"), ("les privat matematika", "ID"), ("college admissions consultant", "US")],
      "X06": [("how much is ielts in nigeria", "NG")], "S01": [("tutor jobs online", "US")], "I4": [("how much does varsity tutors cost", "US")], "I1": [("what is a tutor", "AU")],
      "X02": [("proofreading services", "US")], "I51": [("varsity tutors contact", "US")], "I63": [("varsity tutors refund", "US")], "O01": [("varsity tutors for schools", "US")], "O02": [("corporate english training", "IN")]}
def nk(n):
    if n >= 1e6: return f"{n/1e6:.1f} млн".replace(".", ",")
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(int(n))
K = 99

COLS = [("Домен", 168), ("Ветвь", 206), ("Задача посетителя (лист)", 318), ("Объект (вывод)", 138), ("Формулировка задачи (PDF)", 236), ("Тема: контексты и примеры корпуса", 300),
        ("Группа ценностей", 176), ("Ценность посетителя", 236), ("Результат для посетителя", 310), ("Сервис кабинета", 184), ("Функция кабинета", 360), ("Транзакция", 250)]
GAP = 36; X0 = 40; XS = []; x = X0
for _, w in COLS: XS.append(x); x += w + GAP
WTOT = int(x - GAP + 40); CW = [w for _, w in COLS]
cx = lambda i: XS[i]; cr = lambda i: XS[i] + CW[i]

# --- измерение текста
FP = {(False, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", (True, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
      (False, True): "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", (True, True): "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"}
_fc = {}
def tw(s, fs, bold=False, mono=False):
    k = (bold, mono)
    if k not in _fc: _fc[k] = ImageFont.truetype(FP[k], 100)
    return _fc[k].getlength(s) * fs / 100 * 1.03
def wrapx(s, fs, bold, mono, maxw):
    out = []; cur = ""
    for w in str(s).split():
        t = (cur + " " + w) if cur else w
        if tw(t, fs, bold, mono) <= maxw: cur = t; continue
        if cur: out.append(cur); cur = ""
        while tw(w, fs, bold, mono) > maxw:       # слово длиннее ячейки: рвём по символам
            n = len(w)
            while n > 1 and tw(w[:n], fs, bold, mono) > maxw: n -= 1
            out.append(w[:n]); w = w[n:]
        cur = w
    if cur: out.append(cur)
    return out or [""]
def nk(n):
    if n >= 1e6: return f"{n/1e6:.1f} млн".replace(".", ",")
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(int(n))

class N:
    def __init__(s, nid, parent, col, blocks, fill, stroke, sw=1.5, dash=False, rx=6, w=None, tip="", pad=5):
        s.id = nid; s.parent = parent; s.col = col; s.blocks = blocks; s.fill = fill; s.stroke = stroke; s.sw = sw; s.dash = dash; s.rx = rx
        s.w = w or CW[col]; s.tip = tip; s.kids = []; s.pad = pad; s.terms = []
        # blocks: (text, fs, bold, fill, mono, indent, right_text)
        s.lines = []; h = pad
        for (t, fs, bold, fill, mono, ind, *rt) in blocks:
            lh = fs * 1.25; right = rt[0] if rt else None
            rw = tw(right, fs * 0.92) + 10 if right else 0
            ls = wrapx(t, fs, bold, mono, s.w - 16 - ind - (rw if not mono and right else 0))
            for j, l in enumerate(ls):
                s.lines.append((h + fs * 0.98, l, fs, bold, fill, mono, ind, right if j == 0 else None)); h += lh
            h += 1.5
        s.h = h - 1.5 + pad
        if parent: parent.kids.append(s)
    def svg(s):
        o = [f'<g class="n" data-id="{esc(s.id)}" data-p="{esc(s.parent.id) if s.parent else ""}">' + (f'<title>{esc(s.tip)}</title>' if s.tip else "")
             + f'<rect x="{s.x}" y="{s.y:.1f}" width="{s.w}" height="{s.h:.1f}" rx="{s.rx}" fill="{s.fill}" stroke="{s.stroke}" stroke-width="{s.sw}"' + (' stroke-dasharray="5 3"' if s.dash else '') + '/>']
        for (dy, t, fs, bold, fill, mono, ind, right) in s.lines:
            fam = ' font-family="Liberation Mono, monospace"' if mono else ''
            o.append(f'<text x="{s.x + 8 + ind}" y="{s.y + dy:.1f}" font-size="{fs}"{fam}' + (' font-weight="700"' if bold else '') + f' fill="{fill}">{esc(t)}</text>')
            if right: o.append(f'<text x="{s.x + s.w - 8}" y="{s.y + dy:.1f}" font-size="{fs*0.92:.1f}" fill="#5a6a66" text-anchor="end">{esc(right)}</text>')
        o.append('</g>'); return "".join(o)

def gapfor(ch): return 16 if ch.kind == "leaf" else 4
def layout(n):
    groups = collections.OrderedDict()
    for c in n.kids: groups.setdefault(c.col, []).append(c)
    n.groups = groups; gt = 0
    for col, cs in groups.items():
        for c in cs: layout(c)
        tot = sum(c.sub for c in cs) + sum(gapfor(c) for c in cs[:-1]); gt = max(gt, tot)
    n.sub = max(n.h, gt); n.gt = gt
def place(n, ytop):
    n.y = ytop + (n.sub - n.h) / 2
    for col, cs in n.groups.items():
        tot = sum(c.sub for c in cs) + sum(gapfor(c) for c in cs[:-1]); yy = ytop + (n.sub - tot) / 2
        for c in cs: place(c, yy); yy += c.sub + gapfor(c)
def leaves_of(n): return [n] if not n.kids else [t for c in n.kids for t in leaves_of(c)]

def build_tree(domains):
    root = N("ROOT", None, 0, [("", 1, False, "#000", False, 0)], "#fff", "#fff"); root.kind = "root"; root.x = 0
    STAT = collections.Counter()
    for dm in domains:
        c = DOMC[dm]; dl = [l for l in L if l[1] == dm]
        dn = N(f"D:{dm}", root, 0, [(dm, 11, True, "#ffffffcc", True, 0), (DOMN[dm], 13, True, "#ffffff", False, 0), (f"{nk(sum(l[4] for l in dl))} строк", 10, False, "#ffffffcc", False, 0)], c[2], c[2], 1, False, 9); dn.kind = "dom"
        for b in dict.fromkeys(l[2] for l in dl):
            bl = [l for l in dl if l[2] == b]
            bn = N(f"B:{dm}:{b}", dn, 1, [(b, 10.5, True, c[2], True, 0, f"{nk(sum(l[4] for l in bl))} строк"), (BRN[b], 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 8); bn.kind = "br"
            for (l, _d, _b, name, n, obj, defin, vals) in bl:
                ln = N(f"L:{l}", bn, 2, [(l, 10.5, True, c[2], True, 0, f"{nk(n)} строк"), (name, 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 7, tip=l + " " + name + " · " + defin); ln.kind = "leaf"
                oo = N(f"O:{l}", ln, 3, [(obj, 11, True, c[2], False, 0)], c[0], c[1], 1.4, False, 6, tip=f"{obj}: вывод автора по формулировке листа"); oo.kind = "obj"
                tn = N(f"T:{l}", oo, 4, [(defin, 10.8, False, "#26363a", False, 0)], "#ffffff", c[1], 1.3, False, 5); tn.kind = "task"
                if l == "I2":
                    for (nm, r, ex) in CTXI:
                        N(f"M:{l}:{nm}", tn, 5, [(nm, 10.8, False, "#26363a", False, 0), (f"{nk(r)} строк ветки I" + (f" · пример: {ex}" if ex else ""), 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                    N(f"M:{l}:ex", tn, 5, [("контрольные строки корпуса", 10.8, True, "#26363a", False, 0), ("; ".join(f"{p} ({k})" for p, k in EX[l]), 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                elif l in EX:
                    for p, k in EX[l]:
                        N(f"M:{l}:{p}", tn, 5, [(p, 10.8, False, "#26363a", False, 0), (f"контрольная строка · {k}", 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                else:
                    N(f"M:{l}:gap", tn, 5, [("пробел: тем и числа фраз по листу в PDF нет (нужна построчная таблица из архива)", 10, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.1, True, 4).kind = "theme"
                if not vals:
                    nv = N(f"G:{l}:none", ln, 6, [("вне границ продукта: ценность не назначается" if dm in "GH" else "ценность не назначена", 10, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.1, True, 7); nv.kind = "vd"; continue
                vdn = {}
                for v in vals:
                    g, vn_, res, fl = VAL[v]
                    k = VDC[VDIDX[g] % len(VDC)]
                    if g not in vdn:
                        vdn[g] = N(f"G:{l}:{g}", ln, 6, [(g, 9, True, "#ffffffcc", True, 0), (VG[g], 10.8, True, "#ffffff", False, 0)], k, k, 1, False, 7); vdn[g].kind = "vd"
                    vn = N(f"V:{l}:{v}", vdn[g], 7, [(v, 9.5, True, k, True, 0), (vn_, 11.2, True, "#16313a", False, 0)], "#ffffff", k, 1.8, False, 7); vn.kind = "v"
                    N(f"RS:{l}:{v}", vn, 8, [(res, 10.5, False, "#33423e", False, 0)], "#fbfaf6", k, 1.2, False, 6).kind = "rs"
                    groups = collections.OrderedDict()
                    for f in fl: groups.setdefault(F[f]["service"], []).append(f)
                    for s, fs_ in groups.items():
                        sn = N(f"S:{l}:{v}:{s}", vn, 9, [(s, 9, True, "#c5cdea", True, 0), (SV[s]["name"], 11, True, "#ffffff", False, 0)], "#27345a", "#27345a", 1, False, 6, tip=s + " " + SV[s]["name"]); sn.kind = "sv"
                        for f in fs_:
                            prop = not F[f]["status"].startswith("Работает")
                            fn = N(f"F:{l}:{v}:{f}", sn, 10, [(F[f]["name"], 10.6, False, "#2b3b3f", False, 44)], "#fff6ee" if prop else "#f4f6fb", "#e0894a" if prop else "#9aa6c4", 1.1, prop, 4, tip=f + " " + F[f]["name"] + " · " + F[f]["status"]); fn.kind = "f"; fn.code = f; STAT["функций показано"] += 1
                            if prop: STAT["из них предложено"] += 1
                        for t in SVTX.get(s, [])[:2]:
                            k2 = TXC[TX[t]["cls"]]; pay = TX[t]["payee"] if TX[t]["payee"] != "—" else "без оплаты"
                            tn2 = N(f"X:{l}:{v}:{s}:{t}", sn, 11, [(TX[t]["name"], 10.6, False, "#26363a", False, 34)], k2[0], k2[1], 1.2, False, 5, tip=f"{t} {TX[t]['name']} · {TX[t]['cls_name']} · {pay}"); tn2.kind = "tx"; tn2.code = t; STAT["транзакций показано"] += 1
                    STAT["ценностных вхождений"] += 1
                STAT["листьев с ценностью"] += 1
            STAT["листьев"] += len(bl)
    return root, STAT

def code_text(n):  # код функции/транзакции слева от имени
    fam = ' font-family="Liberation Mono, monospace"'
    col = "#27345a" if n.kind == "f" else TXC[TX[n.code]["cls"]][2]
    return f'<text x="{n.x + 6}" y="{n.y + n.pad + 10.6 * 0.98:.1f}" font-size="9.8"{fam} font-weight="700" fill="{col}">{n.code}</text>'

def render(domains, fname_svg, fname_html=None):
    root, STAT = build_tree(domains); layout(root); TOP = 232
    place(root, TOP)
    allN = []
    def walk(n):
        for c in n.kids: allN.append(c); walk(c)
    walk(root)
    for n in allN: n.x = cx(n.col)
    E = []; O = []
    def edge(sid, tid, p1, p2, col, w, op):
        x1, y1 = p1; x2, y2 = p2; xm = (x1 + x2) / 2
        E.append(f'<path class="e" data-s="{esc(sid)}" data-t="{esc(tid)}" d="M{x1:.1f},{y1:.1f} H{xm:.1f} V{y2:.1f} H{x2:.1f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"/>')
    def ymid(n): return n.y + n.h / 2
    for n in allN:
        p = n.parent
        if p is root: continue
        if n.kind == "vd":     # шина: спрос листа целиком -> группы ценностей листа
            continue
        edge(p.id, n.id, (p.x + p.w, ymid(p)), (n.x, ymid(n)), n.stroke if n.stroke != "#ffffff" else "#8a96a0", 1.4, 0.8)
    for ln in [n for n in allN if n.kind == "leaf"]:
        vds = [c for c in ln.kids if c.kind == "vd"]; dem = [c for c in ln.kids if c.col == 3]
        terms = []
        for d in dem: terms += [(t.x + t.w, ymid(t)) for t in leaves_of(d)]
        xbus = cr(5) + GAP / 2 - 6; xv = cx(6) - GAP / 2 + 6
        for (tx_, ty_) in terms: E.append(f'<path class="eb" d="M{tx_:.1f},{ty_:.1f} H{xbus:.1f}" fill="none" stroke="#b9b49a" stroke-width="1" stroke-dasharray="3 3"/>')
        if terms:
            ys = [t[1] for t in terms]; lo, hi = min(ys), max(ys); ymb = (lo + hi) / 2
            E.append(f'<path class="eb" d="M{xbus:.1f},{lo:.1f} V{hi:.1f}" fill="none" stroke="#b9b49a" stroke-width="1.2" stroke-dasharray="3 3"/>')
            for vd in vds:
                E.append(f'<path class="e" data-s="{esc(ln.id)}" data-t="{esc(vd.id)}" d="M{xbus:.1f},{ymb:.1f} H{xv:.1f} V{ymid(vd):.1f} H{cx(6):.1f}" fill="none" stroke="{vd.stroke}" stroke-width="1.5" opacity="0.8"/>')
    for n in allN:
        O.append(n.svg())
        if getattr(n, "code", None): O.append(code_text(n))
    HT = int(max(n.y + n.h for n in allN) + 24)
    leg_y = HT + 20
    notes = NOTES
    foot = [f'<text x="{X0}" y="{leg_y}" font-size="13" font-weight="700" fill="#16313a">Как читать</text>'] + [f'<text x="{X0}" y="{leg_y + 22 + i * 19}" font-size="12.5" fill="#44524e">{esc(s)}</text>' for i, s in enumerate(notes)]
    H = int(leg_y + 22 + len(notes) * 19 + 30)
    foot.append(f'<text x="{WTOT-40}" y="{H-14}" font-size="12" text-anchor="end" fill="#6a756f">Версия 1.0 · 08.12.2026 · репетиторы и персональное обучение</text>')
    sub = SUB
    hdr = list(HDR)
    for a, b, t, col in [(0, 2, "ДЕРЕВО ОНТОЛОГИИ СПРОСА", "#46576f"), (3, 5, "СПРОС: ЧТО ИЩУТ (из PDF онтологии v1.0; построчных данных нет)", "#8a6410"), (6, 11, "ЦЕННОСТИ И РЕАЛИЗАЦИЯ В КАБИНЕТЕ (разметка автора, не проверена)", "#5b3f95")]:
        hdr.append(f'<rect x="{cx(a)}" y="196" width="{cr(b)-cx(a)}" height="6" rx="3" fill="{col}"/><text x="{cx(a)}" y="190" font-size="12.5" font-weight="800" letter-spacing="1" fill="{col}">{esc(t)}</text>')
    for i, (nm, w) in enumerate(COLS): hdr.append(f'<text x="{cx(i)}" y="222" font-size="12" font-weight="700" fill="#16313a"><tspan fill="#c0a870" font-size="15" font-weight="800">{i+1}</tspan>  {esc(nm)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WTOT} {H}" width="{WTOT}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">'
           f'<rect width="{WTOT}" height="{H}" fill="#f8f8f6"/>' + "".join(hdr) + '<g id="edges">' + "".join(E) + '</g><g id="nodes">' + "".join(O) + '</g>' + "".join(foot) + '</svg>')
    open(fname_svg, "w").write(svg)
    if fname_html:
        tpl = open("/home/user/max/research/ontology-v4/m_deep_tpl.html").read()
        open(fname_html, "w").write(tpl.replace("<!--SVG-->", svg))
    return WTOT, H, STAT, len(allN)

SUB = "8 доменов, 7 ветвей PDF, 37 листьев"
NOTES = ["Каждая полоса — один лист онтологии спроса на тьюторов v1.0 (PDF от 08.12.2026). Числа листьев — строки наблюдений с повторами выгрузок; объём — оценка источника, между доменами не складывался.",
         "Уровни 4–6 (объект, формулировка, тема): формулировка — дословно из PDF; объект — вывод автора из формулировки; тема есть только у I2 (11 контекстов ветки I — они считаются по всей ветке, не только по I2) и у листьев с контрольными строками. Остальное — пробел: построчной таблицы в PDF нет, кластеров нет.",
         "Домены A–H — группировка автора по этапам пути (вывод), в PDF их нет. Уровни 7–12: ценности T01–T21 предложены автором (в каноне V01–V36 репетиторов нет); сервисы, функции и транзакции взяты из словаря кабинета (docs/site-lk/ontology.json), функции FT-01…FT-14 с оранжевой пунктирной рамкой предложены (в кабинете их нет).",
         "Привязка лист → ценность → функция → транзакция — разметка автора, независимо не проверена; цифры спроса на ценности, функции и транзакции не переносятся. Транзакции показаны по классам реестра A1–E3; транзакции «возврат оплаты» в реестре нет — пробел.",
         "Листья вне границ (N, X) и неопределённые (U): 1,93 млн строк из 2,08 млн, ценность не назначена. Источники: mainexperts-tutor-ontology-v1.pdf, docs/site-lk/ontology.json, docs/44."]
HDR = [f'<text x="{X0}" y="40" font-size="13" font-weight="700" letter-spacing="1.5" fill="#6a756f">MAINEXPERTS / ОНТОЛОГИЯ СПРОСА НА ТЬЮТОРОВ V1 / ГЛУБОКАЯ КАРТА (12 УРОВНЕЙ)</text>',
       f'<text x="{X0}" y="88" font-size="38" font-weight="800" fill="#16313a">От домена до транзакции: {esc(SUB)}</text>',
       f'<text x="{X0}" y="116" font-size="14" fill="#44524e">Слева направо: дерево задач (уровни 1–3) → что именно ищут, насколько это известно из PDF (4–6) → какие ценности закрывает лист и как это реализуется в кабинете (7–12, разметка автора, независимо не проверена).</text>',
       f'<text x="{X0}" y="136" font-size="14" fill="#44524e">Серые пунктирные ячейки — пробелы данных или решения вне границ. Оранжевая пунктирная функция — предложена, в кабинете её нет. Нужна построчная таблица из архива, чтобы заполнить уровни 4–6 по всем листьям.</text>']
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    r = render(list("ABCDEFGH"), f"{OUT}/all.svg", f"{OUT}/all.html"); print("ALL", r[0], r[1], dict(r[2]), r[3])
