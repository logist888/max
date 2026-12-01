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
import build_site_tree as B  # разделы, ветви, шаблоны, переходы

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
VERSION = "Версия 1.0 · 01.12.2026"

data = json.load(open(os.path.join(ROOT, "docs/site-tree/site-tree.json"), encoding="utf8"))
GLOB, US = data["global"], data["us"]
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
            while y < H:
                self.c.circle(x, y, 0.7, stroke=0, fill=1); y += 16
            x += 16
        self.c.endForm()

    def page(self, title, subtitle, label="MAINEXPERTS / ДРЕВО САЙТА", foot="Сплошная стрелка показывает структуру. Адреса и условия — в реестре."):
        c = self.c
        if self.n: c.showPage()
        self.n += 1
        c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1); c.doForm("dots")
        c.setFillColor(MUT); c.setFont("FB", 9.5)
        xx = 40
        for ch in label:
            c.drawString(xx, H - 40, ch); xx += SW(ch, "FB", 9.5) + 1.3
        c.setFillColor(INK); fs = 31
        while SW(title, "FB", fs) > W - 80: fs -= 1
        c.setFont("FB", fs); c.drawString(40, H - 76, title)
        c.setFillColor(MUT); c.setFont("F", 12.5); c.drawString(41, H - 98, subtitle)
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
    doc.page("Карта сайта MainExperts", "Главная, десять разделов навигации и опорные страницы · по онтологии образовательного выбора")
    pick = {"choose": ["Q01.05", "Q02.01"], "careers": ["Q19.01", "Q19.06"], "study": ["Q06.02a", "Q04.01"], "exams": ["Q10.01", "Q20.01"],
            "admission": ["Q09.02", "Q11.06"], "recognition": ["Q13.04", "Q13.07"], "money": ["Q14.06", "Q15.01"],
            "life": ["Q16.02", "Q18.01"], "studying": ["Q22.01a", "Q17.01"], "help": ["Q21.02", "Q21.04"]}
    g = {x["code"]: x for x in GLOB}
    verbs = {"choose": "Определить цель", "careers": "Узнать профессию", "study": "Искать и сравнивать", "exams": "Сдать и подготовиться",
             "admission": "Проверить допуск и подать", "recognition": "Признать документ", "money": "Посчитать и покрыть",
             "life": "Въехать и жить", "studying": "Учиться и переходить", "help": "Получить помощь"}
    r = N("Поиск обучения и профессии", "/", "root", size=17)
    for s in B.SECTIONS:
        n = r.add(N(s[1], f"/{s[0]}/", s[0], size=14))
        for c in pick[s[0]]:
            x = g[c]; n.add(N(x["name"], None, s[0], size=11, dashed=not IDX[x["type"]]))
    for s, n in zip(B.SECTIONS, r.ch): n.verb = verbs[s[0]]
    cols = [(40, 175), (350, 215), (665, 445)]
    slot = layout(r, cols, H - 122, 60, 30)
    for i, n in enumerate(r.ch):
        doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, n.verb)
        for k in n.ch: doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], k.yc)
    doc.node(cols[0][0], r.yc - 38, cols[0][1], 76, r.title, r.sub, "root", size=17)
    for n in r.ch:
        doc.node(cols[1][0], n.yc - (slot * 2 - 8) / 2 if False else n.yc - 21, cols[1][1], 42, n.title, n.sub, n.pal, size=14)
        for k in n.ch: doc.node(cols[2][0], k.yc - (slot - 5) / 2, cols[2][1], slot - 5, k.title, None, k.pal, **k.kw)

def sect_branch_pages(doc):
    groups = [("choose", "careers", "study", "exams"), ("admission", "recognition", "money", "life", "studying", "help")]
    gb = {b["code"]: b for b in json.load(open(os.path.join(B.D, "global-tree.json"), encoding="utf8"))}
    for i, grp in enumerate(groups, 1):
        doc.page("Разделы и ветви глобального дерева" + (f" · {i} из 2"), "Ветви онтологии v2.0: код, название, число листьев и адрес. Пунктир на листе — рабочий экран вне индекса", foot="Сплошная стрелка — раздел или ветвь. Страница каждой ветви — далее.")
        r = N("Главная", "/", "root", size=17)
        for sl in grp:
            s = next(x for x in B.SECTIONS if x[0] == sl)
            n = r.add(N(s[1], f"/{sl}/", sl, size=13))
            for bc in s[3]:
                b = gb[bc]; nl = sum(len(g["leaves"]) for g in b["groups"])
                n.add(N(b["name"], f"/{sl}/{B.QBR[bc][0]}/", sl, code=bc, tag=f"{nl}"))
        cols = [(40, 135), (255, 220), (570, 545)]
        slot = layout(r, cols, H - 122, 60, 46)
        for n in r.ch:
            doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc)
            for k in n.ch: doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], k.yc, "Включает" if k is n.ch[0] else None)
        doc.node(cols[0][0], r.yc - 30, cols[0][1], 60, r.title, r.sub, "root", size=15)
        for n in r.ch:
            doc.node(cols[1][0], n.yc - 19, cols[1][1], 38, n.title, n.sub, n.pal, size=12.5)
            for k in n.ch: doc.node(cols[2][0], k.yc - (slot - 5) / 2, cols[2][1], slot - 5, k.title, k.sub, k.pal, **k.kw)

def us_overview_pages(doc):
    ut = json.load(open(os.path.join(B.D, "us-tree.json"), encoding="utf8"))
    groups = [("choose", "careers", "study", "exams"), ("admission", "recognition", "money", "life", "studying")]
    for i, grp in enumerate(groups, 1):
        doc.page("Профиль США" + f" · {i} из 2", "Онтология США v2.0: ветви по разделам. Число в метке — листьев; в подписи — адрес. Покрытие глобальных ветвей — в реестре", foot="Ветви US24–US28 в глобальной модели не покрыты. Фраз по ветви — в реестре.")
        r = N("США", "/us/", "root", size=17)
        for sl in grp:
            bs = [b for b in ut if B.USBR[b["code"]][0] == sl]
            if not bs: continue
            sname = next(x[1] for x in B.SECTIONS if x[0] == sl)
            n = r.add(N(sname, f"/us/{sl}/", sl, size=12.5))
            for b in bs:
                nl = sum(len(g["leaves"]) for g in b["groups"])
                n.add(N(b["name"], f"/us/{sl}/{B.USBR[b['code']][1]}/", sl, code=b["code"], tag=str(nl)))
        cols = [(40, 120), (240, 215), (550, 565)]
        slot = layout(r, cols, H - 122, 60, 44)
        for n in r.ch:
            doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc)
            for k in n.ch: doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], k.yc, "Включает" if k is n.ch[0] else None)
        doc.node(cols[0][0], r.yc - 28, cols[0][1], 56, r.title, r.sub, "root", size=16)
        for n in r.ch:
            doc.node(cols[1][0], n.yc - 18, cols[1][1], 36, n.title, n.sub, n.pal, size=12)
            for k in n.ch: doc.node(cols[2][0], k.yc - (slot - 5) / 2, cols[2][1], slot - 5, k.title, k.sub, k.pal, **k.kw)

def branch_page(doc, code, layer):
    """дерево ветви: ветвь → группы → листья"""
    if layer == "global":
        tree = json.load(open(os.path.join(B.D, "global-tree.json"), encoding="utf8")); b = next(x for x in tree if x["code"] == code)
        sec = B.SEC_OF[code]; bslug = B.QBR[code][0]; base = f"/{sec}/{bslug}/"
        leaves = {x["code"]: x for x in GLOB}
    else:
        tree = json.load(open(os.path.join(B.D, "us-tree.json"), encoding="utf8")); b = next(x for x in tree if x["code"] == code)
        sec, bslug = B.USBR[code]; base = f"/us/{sec}/{bslug}/"
        leaves = {x["code"]: x for x in US}
    sname = next(s[1] for s in B.SECTIONS if s[0] == sec)
    nl = sum(len(g["leaves"]) for g in b["groups"])
    doc.page(b["name"], f"{'Глобальная онтология' if layer == 'global' else 'Онтология США'} · ветвь {code} · раздел «{sname}» · {nl} страниц-листьев · пунктир — рабочий экран вне индекса",
             label=("MAINEXPERTS / " + ("ДРЕВО САЙТА" if layer == "global" else "ДРЕВО САЙТА / США")),
             foot="Лист — неделимая страница ветви. Элементы ответа, источники и условия — в реестре.")
    r = N(b["name"], base, sec, size=15)
    for g in b["groups"]:
        gn = r.add(N(g["name"], None, sec, size=12.5))
        for l in g["leaves"]:
            x = leaves[l["code"]]
            tag = x["type"] if layer == "global" else f"{x['type']}"
            sub = short(x["url"].replace(base, "…/"), 58)
            if layer == "us" and x.get("phrases") is not None: sub += f"   {x['phrases']} фраз"
            gn.add(N(x["name"], sub, sec, code=x["code"], tag=tag, dashed=not IDX[x["type"]], bold=True))
    cols = [(40, 185), (305, 215), (600, 515)]
    slot = layout(r, cols, H - 118, 58, 48)
    for gn in r.ch:
        doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], gn.yc, "Включает" if gn is r.ch[0] else None)
        for k in gn.ch: doc.edge(cols[1][0] + cols[1][1], gn.yc, cols[2][0], k.yc, "Страницы" if k is gn.ch[0] else None)
    rh = 88
    doc.node(cols[0][0], r.yc - rh / 2, cols[0][1], rh, r.title, f"{code} · {nl} стр.", sec, size=15)
    for gn in r.ch:
        gh = min(46, max(30, (len(gn.ch) * slot) * 0.9))
        gh = min(gh, 58)
        doc.node(cols[1][0], gn.yc - gh / 2, cols[1][1], gh, gn.title, f"{len(gn.ch)} стр.", sec, size=12.5)
        for k in gn.ch:
            doc.node(cols[2][0], k.yc - (slot - 4) / 2, cols[2][1], slot - 4, k.title, k.sub, sec, code=k.kw["code"], tag=k.kw["tag"], dashed=k.kw["dashed"], size=10.5 if slot > 24 else 9.5)

def page_entities(doc):
    doc.page("Шаблоны сущностей", "Экземпляры с устойчивым идентификатором: задачи ведут на карточки, карточки ведут на задачи", foot="Имя и адрес без контекста не доказывают тождества объектов. Идентичность — в реестре.")
    r = N("Каталоги сущностей", "/ (корень)", "root", size=15)
    colmap = {"Q03": "study", "Q04": "study", "Q05": "study", "Q10": "exams", "Q13": "recognition", "Q15": "money", "Q19": "careers", "Q09": "admission"}
    for e in B.ENTITIES:
        pal = colmap.get(e[3].split(",")[0].strip(), "grey")
        n = r.add(N(e[2], e[1], pal, code=e[0], tag=e[3].split(",")[0]))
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
    g = {x["code"]: x for x in GLOB}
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
                x = g[c]; bx = 40 + i * (bw + gap); by = y - 14 - bh
                sec = x["section"]
                pal = sec if i == 0 else ("root" if i == n - 1 and x["type"] in ("HAND", "FLOW", "TRACK") and False else "grey")
                doc.node(bx, by, bw, bh, x["name"], None, "grey" if i else sec, size=13, dashed=not IDX[x["type"]])
                doc.c.setFillColor(MUT); doc.c.setFont("M", 6.8); doc.c.drawString(bx, by - 11, f"{c} · {x['type']}")
                if i < n - 1: doc.edge(bx + bw, by + bh / 2, bx + bw + gap, by + bh / 2, None, dashed=True)

def page_countries(doc):
    doc.page("Профили стран", "Общее дерево — слой правил. Страна добавляет локальный профиль /{cc}/ со своими правилами, источниками и листьями", foot="Раскрыт профиль США. UK и Франция подключены по присланным картам, остальные профили ещё не раскрыты.")
    r = N("Страны", "/countries/", "root", size=17)
    for h in B.COUNTRY_HUBS:
        pal = "study" if h[0] == "us" else ("choose" if h[0] in ("uk", "fr") else "grey")
        r.add(N(h[1], f"/{h[0]}/", pal, tag="раскрыт" if h[0] == "us" else ("карта" if h[0] in ("uk", "fr") else "—")))
    cols = [(40, 160), (310, 240), (650, 465)]
    slot = layout(r, cols, H - 122, 60, 34)
    for n in r.ch: doc.edge(cols[0][0] + cols[0][1], r.yc, cols[1][0], n.yc, "Профиль" if n is r.ch[0] else None)
    doc.node(cols[0][0], r.yc - 34, cols[0][1], 68, r.title, r.sub, "root", size=16)
    for n, h in zip(r.ch, B.COUNTRY_HUBS):
        doc.node(cols[1][0], n.yc - (slot - 4) / 2, cols[1][1], slot - 4, n.title, n.sub, n.pal, tag=n.kw["tag"])
        doc.edge(cols[1][0] + cols[1][1], n.yc, cols[2][0], n.yc, None, dashed=True)
        txt = h[3] if len(h[3]) < 150 else h[3][:147] + "…"
        doc.node(cols[2][0], n.yc - (slot - 4) / 2, cols[2][1], slot - 4, txt, None, "grey", size=9, bold=False)

def page_rules(doc):
    doc.page("Правила чтения карты", "На схемах — страницы, группы, листья и переходы. Подробности листьев — в реестре после схем", foot="Реестр: код, адрес, тип, элементы ответа каждой страницы — далее.")
    blocks = [
        ("Лист и страница", "Лист онтологии возвращает один тип проверяемого результата на одном носителе, поэтому ему соответствует одна страница или один рабочий экран. Ниже листа лежат элементы ответа и экземпляры сущностей."),
        ("Адреса", "Задачи — /{раздел}/{ветвь}/{лист}/. Сущности — плоские пространства /institutions/, /programmes/, /intakes/, /assessments/. Профиль страны — /{cc}/ и тот же путь. Язык интерфейса отделён от языка обучения."),
        ("Сплошная и пунктирная рамка", "Сплошная рамка — страница в индекс после проверки содержания и источника (каталог, карточка, справка, выход). Пунктир — рабочий экран вне индекса: проверка, расчёт, сравнение, процедура, план, состояние дела."),
        ("Типы страниц", "CAT каталог · CARD карточка · GUIDE справка · HAND выход к оператору · REG проверка в реестре · CHECK проверка по профилю человека · CALC расчёт · CMP сравнение · FLOW процедура · PLAN план · TRACK состояние дела."),
        ("Внешние действия", "Подачу заявки, решение, разрешение на пребывание, признание документа и платёж выполняют официальные операторы. Портал показывает условия, проверенный статус и переход; он не подтверждает результат вместо оператора."),
        ("Статус знания", "Коды, формулировки и число фраз США взяты из онтологий. Разделы, адреса, типы и элементы ответа — выбор сборки, проверены автоматически на полноту и уникальность; ручной проверки нет. Спрос онтологии не агрегируют: число фраз — видимость, не спрос."),
    ]
    cw = (W - 80 - 40) / 2; y0 = H - 150
    for i, (t, txt) in enumerate(blocks):
        col, row = i % 2, i // 2
        x = 40 + col * (cw + 40); y = y0 - row * 150
        doc.c.setFillColor(INK); doc.c.setFont("FB", 17); doc.c.drawString(x, y, t)
        ls = wrap(txt, "F", 13.5, cw)
        doc.c.setFillColor(MUT); doc.c.setFont("F", 13.5)
        for j, l in enumerate(ls): doc.c.drawString(x, y - 24 - j * 18, l)
    # легенда типов
    ly = 112; x = 40
    doc.c.setFillColor(INK); doc.c.setFont("FB", 11); doc.c.drawString(40, ly + 24, "Число страниц по типу (глобальных / США)")
    cnt = collections.Counter((p["type"]) for p in GLOB); cu = collections.Counter(p["type"] for p in US)
    bw = (W - 80 - 10 * 8) / 11
    for i, (t, v) in enumerate(B.TYPES.items()):
        bx = 40 + i * (bw + 8)
        doc.node(bx, ly - 22, bw, 40, f"{cnt.get(t, 0)} / {cu.get(t, 0)}", t, "study" if v[2] else "grey", dashed=not v[2], size=11.5)

def page_registry_divider(doc):
    doc.page("Реестр страниц", "Код, название, адрес, тип и элементы ответа каждого листа; глобальное дерево, профиль США, сущности, кабинет, переходы, страны",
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
    order = []
    for s in B.SECTIONS:
        order += [b for b in s[3]]
    for code in order: branch_page(doc, code, "global")
    us_overview_pages(doc)
    uorder = []
    for s in B.SECTIONS:
        uorder += [b for b, (sec, _) in B.USBR.items() if sec == s[0]]
    for code in uorder: branch_page(doc, code, "us")
    page_entities(doc); page_account(doc); page_flows(doc); page_countries(doc); page_rules(doc); page_registry_divider(doc)
    doc.save()
    env = dict(os.environ, DOC_FOOTER="MainExperts · Древо сайта по онтологии · реестр · проект структуры")
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts/build_doc_pdf.py"), os.path.join(ROOT, "docs/33-derevo-sajta.md"), reg, "ДРЕВО САЙТА"], check=True, env=env, capture_output=True)
    w = PdfWriter()
    for p in PdfReader(vis).pages: w.add_page(p)
    rr = PdfReader(reg)
    for p in rr.pages[1:]: w.add_page(p)
    w.add_metadata({"/Title": "Карта сайта MainExperts · по онтологии", "/Author": "MainExperts"})
    w.write(out)
    print("PDF:", out, "страниц схем:", len(PdfReader(vis).pages), "реестра:", len(rr.pages) - 1, "bytes:", os.path.getsize(out))

if __name__ == "__main__":
    main()
