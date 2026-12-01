#!/usr/bin/env python3
"""Карта сайта по онтологии: визуальные схемы-деревья (стиль карт UK и Франции) + реестр.

Данные: docs/site-tree/site-tree.json (собирается scripts/build_site_tree.py).
Страницы: главная карта, разделы и ветви, профиль США, по странице на каждую ветвь (дерево до листьев),
сущности, кабинет, переходы, страны, правила чтения; затем реестр из docs/33-derevo-sajta.md
(страницы таблиц без титульной, собираются scripts/build_doc_pdf.py).
Запуск: python3 scripts/build_site_tree_pdf.py [выход.pdf]
"""
import os, sys, json, subprocess, tempfile, collections
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pypdf import PdfReader, PdfWriter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_site_tree as B  # разделы, шаблоны, переходы, загрузка единой модели

FD = "/usr/share/fonts/truetype/"
pdfmetrics.registerFont(TTFont("F", FD + "crosextra/Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("FB", FD + "crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("M", FD + "dejavu/DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("MB", FD + "dejavu/DejaVuSansMono-Bold.ttf"))
SW = pdfmetrics.stringWidth

W, H = 1155.0, 697.5
INK = HexColor("#1d3b3f"); MUT = HexColor("#5a6f6d"); EDGE = HexColor("#6f8582"); BG = HexColor("#eef2ee"); DOT = HexColor("#c9d3cc")
LINE = HexColor("#c4d0c8")
PAL = {  # заливка, рамка, акцент
    "root": ("#f6bb7e", "#c98a45", "#8a4f10"),
    "choose": ("#dbe8fb", "#8fb0e0", "#2a5ea6"), "careers": ("#f8dcea", "#d99bb9", "#9a2f63"),
    "study": ("#fde6a8", "#d9b560", "#8a6612"), "exams": ("#d8ebd6", "#93c08c", "#2f6d2a"),
    "admission": ("#fde0cc", "#e0a47c", "#a2511b"), "recognition": ("#d9efe9", "#8cc5b8", "#1f6e5d"),
    "money": ("#e6dff3", "#b3a3d6", "#5b3f9a"), "life": ("#f3e6cf", "#d1b283", "#7c5a1e"),
    "studying": ("#dfe6ec", "#9fb2c3", "#3c5a76"), "help": ("#f6d9d9", "#d9a0a0", "#9a3a3a"),
    "grey": ("#e6ebe8", "#b9c5be", "#4a5f5d"), "gold": ("#efe3c6", "#c9b27a", "#7d6226"),
}
PALTAB = {k: tuple(HexColor(x) for x in v) for k, v in PAL.items()}
SEC_ORDER = [s[0] for s in B.SECTIONS]
VERSION = "Версия 3.0 · 01.12.2026"

BR, LV = B.load()
IDX = {t: v[2] for t, v in B.TYPES.items()}

# ---------------------------------------------------------------- примитивы
def wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if SW(t, font, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit(text, font, size, width, maxlines, minsize=6.5):
    s = size
    while s >= minsize:
        ls = wrap(text, font, s, width)
        if len(ls) <= maxlines and all(SW(l, font, s) <= width + 0.5 for l in ls): return ls, s
        s -= 0.5
    ls = wrap(text, font, minsize, width)[:maxlines]
    if ls: ls[-1] = ls[-1].rstrip(" .,") + "…" if len(wrap(text, font, minsize, width)) > maxlines else ls[-1]
    return ls, minsize

class Doc:
    def __init__(self, path):
        self.c = canvas.Canvas(path, pagesize=(W, H)); self.c.setTitle("Карта сайта MainExperts · по онтологии")
        self.c.setAuthor("MainExperts"); self.n = 0
        self.c.beginForm("dots"); self.c.setFillColor(DOT)
        x = 14
        while x < W:
            y = 14
            while y < H * 2.2:
                self.c.circle(x, y, 0.7, stroke=0, fill=1); y += 16
            x += 16
        self.c.endForm()

    def page(self, title, subtitle, label="MAINEXPERTS / ДРЕВО САЙТА", foot="Сплошная стрелка показывает структуру. Адреса и условия — в реестре.", height=None):
        c = self.c
        if self.n: c.showPage()
        self.n += 1
        self.ph = height or H
        c.setPageSize((W, self.ph)); Hh = self.ph
        c.setFillColor(BG); c.rect(0, 0, W, Hh, stroke=0, fill=1); c.doForm("dots")
        c.setFillColor(MUT); c.setFont("FB", 9.5)
        xx = 40
        for ch in label:
            c.drawString(xx, Hh - 40, ch); xx += SW(ch, "FB", 9.5) + 1.3
        c.setFillColor(INK); fs = 31
        while SW(title, "FB", fs) > W - 80: fs -= 1
        c.setFont("FB", fs); c.drawString(40, Hh - 76, title)
        c.setFillColor(MUT); c.setFont("F", 12.5); c.drawString(41, Hh - 98, subtitle)
        c.setStrokeColor(LINE); c.setLineWidth(0.8); c.line(40, 42, W - 40, 42)
        c.setFillColor(MUT); c.setFont("F", 11); c.drawString(40, 24, foot)
        c.drawRightString(W - 40, 24, f"{VERSION} · стр. {self.n}")

    # узел
    def node(self, x, y, w, h, title, sub=None, pal="grey", dashed=False, tag=None, code=None, size=None, bold=True, codew=40):
        c = self.c; fill, edge, acc = PALTAB[pal]
        c.setFillColor(HexColor("#b9c4bd")); c.roundRect(x + 1.5, y - 1.5, w, h, 5, stroke=0, fill=1)
        c.setFillColor(fill); c.setStrokeColor(edge); c.setLineWidth(1)
        c.setDash(3, 2) if dashed else c.setDash()
        c.roundRect(x, y, w, h, 5, stroke=1, fill=1); c.setDash()
        left = x + 9; right = x + w - 8
        if code:
            c.setFillColor(acc); c.setFont("MB", 6.8); c.drawString(left, y + h / 2 - 2.4, code); left += codew
        if tag:
            tw = SW(tag, "MB", 6) + 8
            c.setFillColor(acc); c.roundRect(right - tw, y + h / 2 - 5, tw, 10, 3, stroke=0, fill=1)
            c.setFillColor(HexColor("#ffffff")); c.setFont("MB", 6); c.drawString(right - tw + 4, y + h / 2 - 2, tag); right -= tw + 6
        avail = right - left
        subh = 8 if sub else 0
        maxl = max(1, int((h - 6 - subh) // 10.5))
        ls, s = fit(title, "FB" if bold else "F", size or (13 if h >= 44 else 10.5), avail, maxl)
        lead = s * 1.12; blockh = lead * len(ls) + subh
        ty = y + h / 2 + blockh / 2 - s * 0.88
        c.setFillColor(INK); c.setFont("FB" if bold else "F", s)
        for i, l in enumerate(ls): c.drawString(left, ty - i * lead, l)
        if sub:
            sub_s = 7.2
            while SW(sub, "MB", sub_s) > avail and sub_s > 5: sub_s -= 0.3
            c.setFillColor(acc); c.setFont("MB", sub_s); c.drawString(left, ty - lead * len(ls) - 1.2, sub)

    def edge(self, x1, y1, x2, y2, label=None, dashed=False, arrow=True, color=EDGE):
        c = self.c; c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(0.95)
        c.setDash(3.5, 3) if dashed else c.setDash()
        dx = (x2 - x1) * 0.5
        p = c.beginPath(); p.moveTo(x1, y1); p.curveTo(x1 + dx, y1, x2 - dx, y2, x2 - (4 if arrow else 0), y2); c.drawPath(p, stroke=1, fill=0); c.setDash()
        if arrow:
            a = c.beginPath(); a.moveTo(x2, y2); a.lineTo(x2 - 6, y2 + 3); a.lineTo(x2 - 6, y2 - 3); a.close(); c.drawPath(a, stroke=0, fill=1)
        if label:
            c.setFillColor(MUT); c.setFont("F", 8.5); c.drawRightString(x2 - 9, y2 + 3.5, label)

    def save(self): self.c.save()

# ---------------------------------------------------------------- дерево-раскладка
class N:
    def __init__(self, title, sub=None, pal="grey", **kw):
        self.title, self.sub, self.pal, self.kw, self.ch = title, sub, pal, kw, []
    def add(self, n): self.ch.append(n); return n

def layout(root, cols, area_top, area_bot, maxslot=60, leafh=None, boxh=None):
    leaves = []
    def dfs(n, d):
        n.d = d
        if not n.ch: leaves.append(n)
        for k in n.ch: dfs(k, d + 1)
    dfs(root, 0)
    total = area_top - area_bot; slot = min(maxslot, total / len(leaves)); block = slot * len(leaves)
    y0 = area_top - (total - block) / 2
    for i, l in enumerate(leaves): l.yc = y0 - slot * (i + 0.5)
    def up(n):
        if n.ch:
            for k in n.ch: up(k)
            n.yc = (n.ch[0].yc + n.ch[-1].yc) / 2
    up(root)
    return slot

def draw_tree(doc, root, cols, area_top=H - 125, area_bot=62, maxslot=60, hs=None, labels=None):
    """cols: список (x, w) по глубине; hs: высоты узлов по глубине (функция от slot)."""
    slot = layout(root, cols, area_top, area_bot, maxslot)
    def hfor(d, n):
        if hs: return hs[d] if hs[d] < slot - 3 or hs[d] > 0 and d == 0 else slot - 4
        return slot - 4
    def walk(n):
        x, w = cols[n.d]; h = hfor(n.d, n); n.h = h
        for k in n.ch: walk(k)
    walk(root)
    def draw_edges(n, first_label=True):
        x, w = cols[n.d]
        for i, k in enumerate(n.ch):
            kx, kw = cols[k.d]
            lab = labels[n.d] if (labels and i == 0 and n.d < len(labels)) else None
            doc.edge(x + w, n.yc, kx, k.yc, lab)
            draw_edges(k)
    draw_edges(root)
    def draw_nodes(n):
        x, w = cols[n.d]
        doc.node(x, n.yc - n.h / 2, w, n.h, n.title, n.sub, n.pal, **n.kw)
        for k in n.ch: draw_nodes(k)
    draw_nodes(root)

def pal_of(sec): return sec if sec in PALTAB else "grey"
def sec_of_branch(b): return B.SEC_OF[b]
def short(u, maxlen=44):
    return u if len(u) <= maxlen else "…" + u[-(maxlen - 1):]

# ---------------------------------------------------------------- страницы
def page_main(doc):
    doc.page("Единая карта сайта MainExperts", "Главная, десять разделов навигации и опорные страницы · по онтологии образовательного выбора")
    pick = {"choose": ["Q01.05", "Q02.01"], "careers": ["Q19.01", "Q19.06"], "study": ["Q06.02a", "Q04.01"], "exams": ["Q10.01", "Q20.01"],
            "admission": ["Q09.02", "Q11.06"], "recognition": ["Q13.04", "Q13.07"], "money": ["Q14.06", "Q15.01"],
            "life": ["Q16.02", "Q18.01"], "studying": ["Q22.01a", "Q17.01"], "help": ["Q21.02", "Q21.04"]}
    verbs = {"choose": "Определить цель", "careers": "Узнать профессию", "study": "Искать и сравнивать", "exams": "Сдать и подготовиться",
             "admission": "Проверить допуск и подать", "recognition": "Признать документ", "money": "Посчитать и покрыть",
             "life": "Въехать и жить", "studying": "Учиться и переходить", "help": "Получить помощь"}
    r = N("Поиск обучения и профессии", "/", "root", size=17)
    for s in B.SECTIONS:
        n = r.add(N(s[1], f"/{s[0]}/", s[0], size=14)); n.verb = verbs[s[0]]
        for c in pick[s[0]]:
            x = LV[c]; n.add(N(x["name"], None, s[0], size=11, dashed=not IDX[x["type"]]))
    cols = [(40, 175), (350, 215), (665, 445)]
    slot = layout(r, cols, H - 122, 60, 30)
    for n in r.ch:
        doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, n.verb)
        for k in n.ch: doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], k.yc)
    doc.node(cols[0][0], r.yc - 38, cols[0][1], 76, r.title, r.sub, "root", size=17)
    for n in r.ch:
        doc.node(cols[1][0], n.yc - 21, cols[1][1], 42, n.title, n.sub, n.pal, size=14)
        for k in n.ch: doc.node(cols[2][0], k.yc - (slot - 5) / 2, cols[2][1], slot - 5, k.title, None, k.pal, **k.kw)

def sect_branch_pages(doc):
    groups = [("choose", "careers", "study", "exams"), ("admission", "recognition", "money", "life", "studying", "help")]
    bd = {b["code"]: b for b in BR}
    for i, grp in enumerate(groups, 1):
        doc.page("Разделы и ветви" + f" · {i} из 2", "Ветви единого дерева: код, название, число листьев и адрес. Метка «нов.» — ветвь, которой нет в глобальной онтологии v2.0",
                 foot="Сплошная стрелка — раздел или ветвь. Страница каждой ветви — далее.")
        r = N("Главная", "/", "root", size=17)
        for sl in grp:
            s = next(x for x in B.SECTIONS if x[0] == sl)
            n = r.add(N(s[1], f"/{sl}/", sl, size=13))
            for bc in s[3]:
                b = bd[bc]; nl = sum(len(g["leaves"]) for g in b["groups"])
                n.add(N(b["name"], B.burl(b), sl, code=bc, tag=("нов. " if b["new"] else "") + str(nl)))
        cols = [(40, 135), (255, 220), (570, 545)]
        slot = layout(r, cols, H - 122, 60, 46)
        for n in r.ch:
            doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc)
            for k in n.ch: doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], k.yc, "Включает" if k is n.ch[0] else None)
        doc.node(cols[0][0], r.yc - 30, cols[0][1], 60, r.title, r.sub, "root", size=15)
        for n in r.ch:
            doc.node(cols[1][0], n.yc - 19, cols[1][1], 38, n.title, n.sub, n.pal, size=12.5)
            for k in n.ch: doc.node(cols[2][0], k.yc - (slot - 5) / 2, cols[2][1], slot - 5, k.title, k.sub, k.pal, **k.kw)

def branch_page(doc, b):
    sec = b["section"]; sname = next(s[1] for s in B.SECTIONS if s[0] == sec)
    nl = sum(len(g["leaves"]) for g in b["groups"]); nus = sum(1 for g in b["groups"] for k in g["leaves"] if LV[k]["countries"])
    height = max(H, 176 + nl * 27)
    new = " · новая ветвь (предложение v2.1)" if b["new"] else ""
    doc.page(b["name"], f"Ветвь {b['code']} · раздел «{sname}» · {nl} страниц-листьев, из них с данными национальных онтологий: {nus}{new} · пунктир — рабочий экран вне индекса",
             foot="Лист — неделимая страница ветви. Метки у кода: «д» — дополнение из онтологии США, «к» — из национальной онтологии. Элементы ответа, источники и условия — в реестре.", height=height)
    ph = doc.ph
    r = N(b["name"], B.burl(b), sec, size=15)
    for g in b["groups"]:
        gn = r.add(N(g["name"], None, sec, size=12.5))
        for k in g["leaves"]:
            x = LV[k]; sub = x["url"].replace(B.burl(b), "…/")
            if x["countries"]: sub += f"   стран {x['ncountries']}" + (f" · США {x['phrases_us']}" if x["us"] else "")
            lab = x["code"] + {"us-added": "·д", "country-added": "·к"}.get(x["origin"], "")
            gn.add(N(x["name"], sub, sec, code=lab, tag=x["type"], dashed=not IDX[x["type"]]))
    cols = [(40, 185), (305, 215), (600, 515)]
    slot = layout(r, cols, ph - 118, 58, 40)
    for gn in r.ch:
        doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], gn.yc, "Включает" if gn is r.ch[0] else None)
        for k in gn.ch: doc.edge(cols[1][0] + cols[1][1], gn.yc, cols[2][0], k.yc, "Страницы" if k is gn.ch[0] else None)
    doc.node(cols[0][0], r.yc - 44, cols[0][1], 88, r.title, f"{b['code']} · {nl} стр.", sec, size=15)
    for gn in r.ch:
        gh = min(58, max(30, min(46, len(gn.ch) * slot * 0.9)))
        doc.node(cols[1][0], gn.yc - gh / 2, cols[1][1], gh, gn.title, f"{len(gn.ch)} стр.", sec, size=12.5)
        for k in gn.ch:
            doc.node(cols[2][0], k.yc - (slot - 4) / 2, cols[2][1], slot - 4, k.title, k.sub, sec, code=k.kw["code"], tag=k.kw["tag"], dashed=k.kw["dashed"], size=10.5 if slot > 24 else 9.5, codew=44)

def page_entities(doc):
    doc.page("Шаблоны сущностей", "Экземпляры с устойчивым идентификатором: задачи ведут на карточки, карточки ведут на задачи", foot="Имя и адрес без контекста не доказывают тождества объектов. Идентичность — в реестре.")
    r = N("Каталоги сущностей", "/ (корень)", "root", size=15)
    colmap = {"Q03": "study", "Q04": "study", "Q05": "study", "Q10": "exams", "Q13": "recognition", "Q15": "money", "Q19": "careers", "Q09": "admission"}
    for e in B.ENTITIES:
        pal = colmap.get(e[3].split(",")[0].strip(), "grey")
        r.add(N(e[2], e[1], pal, code=e[0], tag=e[3].split(",")[0]))
    cols = [(40, 170), (330, 310), (780, 335)]
    slot = layout(r, cols, H - 122, 60, 50)
    for n in r.ch: doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, "Шаблон" if n is r.ch[0] else None)
    doc.node(cols[0][0], r.yc - 36, cols[0][1], 72, r.title, r.sub, "root", size=15)
    for n, e in zip(r.ch, B.ENTITIES):
        doc.node(cols[1][0], n.yc - (slot - 6) / 2, cols[1][1], slot - 6, n.title, n.sub, n.pal, code=n.kw["code"], tag=n.kw["tag"])
        doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], n.yc, None, dashed=True)
        doc.node(cols[2][0], n.yc - (slot - 6) / 2, cols[2][1], slot - 6, e[4], None, "grey", size=9.5, bold=False)

def page_account(doc):
    doc.page("Кабинет", "Состояния личных объектов по главе 6 онтологии. Вне индекса; переход записывается событием с исполнителем, основанием и моментом")
    r = N("Кабинет", "/account/", "root", size=17)
    for a in B.ACCOUNT:
        r.add(N(a[1], a[0], "gold", tag=a[3].split(",")[0].strip() if a[3] != "—" else None, dashed=True))
    cols = [(40, 150), (290, 270), (640, 475)]
    slot = layout(r, cols, H - 122, 60, 46)
    for n in r.ch: doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, "Содержит" if n is r.ch[0] else None)
    doc.node(cols[0][0], r.yc - 34, cols[0][1], 68, r.title, r.sub, "root", size=16)
    for n, a in zip(r.ch, B.ACCOUNT):
        doc.node(cols[1][0], n.yc - (slot - 5) / 2, cols[1][1], slot - 5, n.title, n.sub, "gold", tag=n.kw["tag"], dashed=True)
        doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], n.yc, None, dashed=True)
        doc.node(cols[2][0], n.yc - (slot - 5) / 2, cols[2][1], slot - 5, a[2], None, "grey", size=9.5, bold=False)

def page_flows(doc):
    parts = [B.FLOWS[:3], B.FLOWS[3:]]
    for pi, fl in enumerate(parts, 1):
        doc.page("Переходы между страницами" + f" · {pi} из 2", "Сценарии из листьев онтологии. Последующий шаг зависит от ответа и состояния человека", foot="Пунктир показывает возможное действие, ссылку на следующий экран или выход к официальному каналу.")
        top = H - 130; rowh = (top - 60) / 3
        for ri, (nm, note, codes) in enumerate(fl):
            y = top - rowh * ri
            doc.c.setFillColor(INK); doc.c.setFont("FB", 12.5); doc.c.drawString(40, y - 2, nm)
            doc.c.setFillColor(MUT); doc.c.setFont("F", 10.5); doc.c.drawString(300, y - 2, note)
            n = len(codes); gap = 22; bw = (W - 80 - gap * (n - 1)) / n; bh = rowh - 56
            for i, c in enumerate(codes):
                x = LV[c]; bx = 40 + i * (bw + gap); by = y - 14 - bh
                doc.node(bx, by, bw, bh, x["name"], None, "grey" if i else x["section"], size=13, dashed=not IDX[x["type"]])
                doc.c.setFillColor(MUT); doc.c.setFont("M", 6.8); doc.c.drawString(bx, by - 11, f"{c} · {x['type']}")
                if i < n - 1: doc.edge(bx + bw, by + bh / 2, bx + bw + gap, by + bh / 2, None, dashed=True)

COUNTRIES = json.load(open(os.path.join(B.D, "unified.json"), encoding="utf8"))["countries"]
ORDER = list(B.U.COUNTRY_RU)

def country_branches(cc):
    """локальная ветвь -> множество ветвей единого дерева; по свидетельствам листьев."""
    if cc == "US":
        ut = json.load(open(os.path.join(B.D, "us-tree.json"), encoding="utf8")); mp = json.load(open(os.path.join(B.D, "us-to-q.json"), encoding="utf8"))
        loc = {b["code"]: b["name"] for b in ut}; link = collections.defaultdict(collections.Counter)
        for b in ut:
            for g in b["groups"]:
                for l in g["leaves"]:
                    m = mp.get(l["code"]); qb = (m["branch"] if m else B.U.NEW_BRANCH[b["code"]])
                    link[b["code"]][qb] += 1
        return loc, link
    d = json.load(open(os.path.join(B.D, "countries", cc + ".json"), encoding="utf8"))
    loc = {x["code"]: x["name"] for x in d["branches"]}; bc = {n["code"]: n["branch_code"] for n in d["nodes"]}
    link = collections.defaultdict(collections.Counter)
    for x in LV.values():
        for e in x["countries"]:
            if e["cc"] == cc and e["code"] in bc: link[bc[e["code"]]][x["branch"]] += 1
    for n in d["nodes"]:
        if n["branch_code"] not in loc: loc[n["branch_code"]] = n["branch_code"]
    return loc, link

def page_countries_overview(doc):
    doc.page("Национальные онтологии", "14 стран сведены в единое дерево: узлы страны стали свидетельствами листьев либо новыми листьями. Метка — число узлов источника",
             foot="Узлы извлечены из PDF национальных онтологий на Drive; сопоставление модельное, выборка проверена независимо. Страницы стран — далее.")
    r = N("Страны", "/countries/", "root", size=17)
    for cc in ORDER:
        m = COUNTRIES[cc]
        sub = f"/{cc.lower()}/ · с парой {m['mapped']}, новых {m['added']}"
        r.add(N(m["name"], sub, "study" if cc == "US" else "choose", tag=str(m["nodes"])))
    cols = [(40, 160), (310, 300), (700, 415)]
    slot = layout(r, cols, H - 122, 60, 36)
    for n in r.ch: doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, "Онтология" if n is r.ch[0] else None)
    doc.node(cols[0][0], r.yc - 34, cols[0][1], 68, r.title, r.sub, "root", size=16)
    for n, cc in zip(r.ch, ORDER):
        m = COUNTRIES[cc]; rv = m["review"]
        doc.node(cols[1][0], n.yc - (slot - 4) / 2, cols[1][1], slot - 4, n.title, n.sub, n.pal, tag=n.kw["tag"])
        doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], n.yc, None, dashed=True)
        txt = "число фраз выборки США" if cc == "US" else f"проверено {rv.get('verified', 0) + rv.get('corrected', 0) + rv.get('unsure', 0)}, исправлено {rv.get('corrected', 0)}; {m['granularity']}"
        doc.node(cols[2][0], n.yc - (slot - 4) / 2, cols[2][1], slot - 4, txt, None, "grey", size=9.5, bold=False)

def page_country(doc, cc):
    m = COUNTRIES[cc]; loc, link = country_branches(cc)
    lcodes = [c for c in loc if link.get(c)] or list(loc)
    ubr = sorted({qb for c in lcodes for qb in link.get(c, {})}, key=lambda c: [x for x in B.SECTIONS for k in x[3]].index(next(x for x in B.SECTIONS if c in x[3])) * 100 + next(x for x in B.SECTIONS if c in x[3])[3].index(c))
    rows = max(len(lcodes), len(ubr)); sp = m["specifics"]
    height = max(H, 122 + rows * 27 + (260 if sp else 70))
    doc.page(f"{m['name']} · национальная онтология", f"Файл Drive: {m['source_file']} · версия {m['source_version']} · узлов {m['nodes']}, с парой {m['mapped']}, новых листьев {m['added']}",
             foot="Слева ветви онтологии страны, справа ветви единого дерева, в которые ложатся её узлы. Список узлов и особенности — в реестре.", height=height)
    top = doc.ph - 122; bot = 260 if sp else 70
    n1 = len(lcodes); n2 = len(ubr)
    s1 = min(40, (top - bot) / max(n1, 1)); s2 = min(40, (top - bot) / max(n2, 1))
    y1 = {c: top - s1 * (i + 0.5) - ((top - bot) - s1 * n1) / 2 for i, c in enumerate(lcodes)}
    y2 = {c: top - s2 * (i + 0.5) - ((top - bot) - s2 * n2) / 2 for i, c in enumerate(ubr)}
    xr, wr = 40, 150; xl, wl = 270, 330; xu, wu = 740, 375
    yr = (top + bot) / 2
    for c in lcodes: doc.edge(xr + wr, yr, xl, y1[c])
    for c in lcodes:
        for qb in link.get(c, {}): doc.edge(xl + wl, y1[c], xu, y2[qb], None, dashed=False, color=HexColor("#9fb3ae"))
    doc.node(xr, yr - 44, wr, 88, m["name"], f"{cc} · {m['nodes']} узл.", "study" if cc == "US" else "choose", size=15)
    for c in lcodes:
        doc.node(xl, y1[c] - (s1 - 4) / 2, wl, s1 - 4, loc[c], None, "grey", code=c, tag=str(sum(link.get(c, {}).values())) if link.get(c) else None, size=9.5, codew=44)
    bd = {b["code"]: b for b in BR}
    for c in ubr:
        b = bd[c]
        doc.node(xu, y2[c] - (s2 - 4) / 2, wu, s2 - 4, b["name"], None, b["section"], code=c, size=10, codew=34)
    if sp:
        y = 205; doc.c.setFillColor(INK); doc.c.setFont("FB", 12); doc.c.drawString(40, y + 24, "Особенности страны, названные в источнике")
        cw = (W - 80 - 30) / 2
        for i, it in enumerate(sp):
            col, row = i % 2, i // 2; x = 40 + col * (cw + 30); yy = y - row * 40
            doc.c.setFillColor(INK); doc.c.setFont("FB", 9.5); doc.c.drawString(x, yy, it["title"][:70])
            ls = wrap(it["text"], "F", 9, cw); doc.c.setFillColor(MUT); doc.c.setFont("F", 9)
            for j, l in enumerate(ls[:2]): doc.c.drawString(x, yy - 12 - j * 11, l)

def page_rules(doc):
    doc.page("Правила чтения карты", "На схемах — страницы, группы, листья и переходы. Подробности листьев — в реестре после схем", foot="Реестр: код, адрес, тип, элементы ответа каждой страницы — далее.")
    blocks = [
        ("Лист и страница", "Лист онтологии возвращает один тип проверяемого результата на одном носителе, поэтому ему соответствует одна страница или один рабочий экран. Ниже листа лежат элементы ответа и экземпляры сущностей."),
        ("Страна внутри дерева", "Узлы национальных онтологий 14 стран встроены в листья: число узлов, фраз США, уверенность и статус проверки. Лист без пары добавлен как дополнение («д» — из США, «к» — из национальных онтологий), школьные и дошкольные ветви — как новые."),
        ("Сплошная и пунктирная рамка", "Сплошная рамка — страница в индекс после проверки содержания и источника (каталог, карточка, справка, выход). Пунктир — рабочий экран вне индекса: проверка, расчёт, сравнение, процедура, план, состояние дела."),
        ("Типы страниц", "CAT каталог · CARD карточка · GUIDE справка · HAND выход к оператору · REG проверка в реестре · CHECK проверка по профилю человека · CALC расчёт · CMP сравнение · FLOW процедура · PLAN план · TRACK состояние дела."),
        ("Внешние действия", "Подачу заявки, решение, разрешение на пребывание, признание документа и платёж выполняют официальные операторы. Портал показывает условия, проверенный статус и переход; он не подтверждает результат вместо оператора."),
        ("Статус знания", "Коды, формулировки и число фраз США взяты из онтологий. Разделы, адреса, типы, элементы ответа и сопоставление — выбор сборки; выборка сопоставлений стран проверена независимо (спорных около 2 % при высокой уверенности, около 20 % при средней), полной ручной проверки нет. Число фраз — видимость, не спрос."),
    ]
    cw = (W - 80 - 40) / 2; y0 = H - 150
    for i, (t, txt) in enumerate(blocks):
        col, row = i % 2, i // 2
        x = 40 + col * (cw + 40); y = y0 - row * 150
        doc.c.setFillColor(INK); doc.c.setFont("FB", 17); doc.c.drawString(x, y, t)
        ls = wrap(txt, "F", 13.5, cw)
        doc.c.setFillColor(MUT); doc.c.setFont("F", 13.5)
        for j, l in enumerate(ls): doc.c.drawString(x, y - 24 - j * 18, l)
    ly = 112
    doc.c.setFillColor(INK); doc.c.setFont("FB", 11); doc.c.drawString(40, ly + 24, "Число страниц по типу")
    cnt = collections.Counter(x["type"] for x in LV.values())
    bw = (W - 80 - 10 * 8) / 11
    for i, (t, v) in enumerate(B.TYPES.items()):
        bx = 40 + i * (bw + 8)
        doc.node(bx, ly - 22, bw, 40, str(cnt.get(t, 0)), t, "study" if v[2] else "grey", dashed=not v[2], size=12.5)

def page_registry_divider(doc):
    doc.page("Реестр страниц", "Код, название, адрес, тип, данные США и элементы ответа каждого листа; сопоставление листьев США; сущности, кабинет, переходы, страны",
             foot="Следующие страницы — таблицы. Для работы с реестром удобнее docs/33-derevo-sajta.md и docs/html/site-tree.html.")
    doc.c.setFillColor(INK); doc.c.setFont("F", 14)
    for i, l in enumerate(["Схемы выше показывают структуру; реестр ниже даёт полные данные.", "",
                           "Разметка: известно — из онтологий дословно; вывод — выбор сборки; гипотеза — предположение об использовании; пробел — чего нет в источниках."]):
        doc.c.drawString(40, H - 150 - i * 22, l)

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "vault/40-reports/2026-12-01-derevo-sajta.pdf")
    tmpd = tempfile.mkdtemp(); vis = os.path.join(tmpd, "vis.pdf"); reg = os.path.join(tmpd, "reg.pdf")
    doc = Doc(vis)
    page_main(doc); sect_branch_pages(doc)
    for b in BR: branch_page(doc, b)
    page_entities(doc); page_account(doc); page_flows(doc); page_countries_overview(doc)
    for cc in ORDER: page_country(doc, cc)
    page_rules(doc); page_registry_divider(doc)
    doc.save()
    env = dict(os.environ, DOC_FOOTER="MainExperts · Единая карта сайта по онтологии · реестр · проект структуры")
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts/build_doc_pdf.py"), os.path.join(ROOT, "docs/33-derevo-sajta.md"), reg, "ЕДИНАЯ КАРТА САЙТА"], check=True, env=env, capture_output=True)
    w = PdfWriter()
    for p in PdfReader(vis).pages: w.add_page(p)
    rr = PdfReader(reg)
    for p in rr.pages[1:]: w.add_page(p)
    w.add_metadata({"/Title": "Единая карта сайта MainExperts · по онтологии", "/Author": "MainExperts"})
    w.write(out)
    print("PDF:", out, "страниц схем:", len(PdfReader(vis).pages), "реестра:", len(rr.pages) - 1, "bytes:", os.path.getsize(out))

if __name__ == "__main__":
    main()
