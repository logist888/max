#!/usr/bin/env python3
"""Вся карта сайта на одном листе: глобальное дерево (327 листьев) и профиль США (203 листа), сущности, кабинет, страны.

Размер листа считается по содержимому. Данные — docs/site-tree/site-tree.json, раскладка и стиль — scripts/build_site_tree_pdf.py.
Запуск: python3 scripts/build_site_tree_poster.py [выход.pdf]
"""
import os, sys, json, math, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_site_tree as B
import build_site_tree_pdf as P
from reportlab.lib.colors import HexColor

K = 4          # колонок листьев в группе
LW = 246       # ширина листа
SLOT = 17.5    # шаг строки
GAPC = 4       # зазор между листьями
CW = dict(root=118, sec=132, br=168, grp=150)
CG = 34        # зазор между колонками узлов
SEC_GAP, BR_GAP, GR_GAP = 26.0, 12.0, 5.0
TOPH, BOTH = 290.0, 70.0

JT = json.load(open(os.path.join(B.D, "global-tree.json"), encoding="utf8"))
UT = json.load(open(os.path.join(B.D, "us-tree.json"), encoding="utf8"))
data = json.load(open(os.path.join(ROOT, "docs/site-tree/site-tree.json"), encoding="utf8"))
GL = {x["code"]: x for x in data["global"]}; UL = {x["code"]: x for x in data["us"]}

def struct(layer):
    """[(секция, [(код ветви, название, адрес, [(группа, [лист...])])])]"""
    out = []
    for s in B.SECTIONS:
        brs = []
        if layer == "global":
            for bc in s[3]:
                b = next(x for x in JT if x["code"] == bc)
                brs.append((bc, b["name"], f"/{s[0]}/{B.QBR[bc][0]}/", [(g["name"], [GL[l["code"]] for l in g["leaves"]]) for g in b["groups"]]))
        else:
            for b in UT:
                sec, slug = B.USBR[b["code"]]
                if sec == s[0]:
                    brs.append((b["code"], b["name"], f"/us/{sec}/{slug}/", [(g["name"], [UL[l["code"]] for l in g["leaves"]]) for g in b["groups"]]))
        if brs: out.append((s, brs))
    return out

def measure(st):
    h = 0.0
    for si, (s, brs) in enumerate(st):
        for bi, (bc, bn, bu, grs) in enumerate(brs):
            for gi, (gn, ls) in enumerate(grs):
                h += math.ceil(len(ls) / K) * SLOT + (GR_GAP if gi < len(grs) - 1 else 0)
            h += BR_GAP if bi < len(brs) - 1 else 0
        h += SEC_GAP if si < len(st) - 1 else 0
    return h

def panel_w():
    return CW["root"] + CW["sec"] + CW["br"] + CW["grp"] + 4 * CG + K * (LW + GAPC)

def draw_panel(doc, st, x0, ytop, layer, root_title, root_sub):
    c = doc.c
    xs = {}
    x = x0
    for k in ("root", "sec", "br", "grp"):
        xs[k] = x; x += CW[k] + CG
    gx = x
    y = ytop
    sec_pos = []
    for s, brs in st:
        br_pos = []
        for bc, bn, bu, grs in brs:
            gr_pos = []
            for gn, ls in grs:
                rows = math.ceil(len(ls) / K); top = y; hh = rows * SLOT
                gr_pos.append((gn, ls, top, hh)); y -= hh + GR_GAP
            y += GR_GAP; br_pos.append((bc, bn, bu, gr_pos)); y -= BR_GAP
        y += BR_GAP; sec_pos.append((s, br_pos)); y -= SEC_GAP
    y += SEC_GAP
    # центры
    def gc(g): return g[2] - g[3] / 2
    def bc_(b): return (gc(b[3][0]) + gc(b[3][-1])) / 2
    def sc_(s): return (bc_(s[1][0]) + bc_(s[1][-1])) / 2
    rc = (sc_(sec_pos[0]) + sc_(sec_pos[-1])) / 2
    # рёбра
    for s, brs in sec_pos:
        doc.edge(xs["root"] + CW["root"], rc, xs["sec"], sc_((s, brs)))
        for b in brs:
            doc.edge(xs["sec"] + CW["sec"], sc_((s, brs)), xs["br"], bc_(b))
            for g in b[3]:
                doc.edge(xs["br"] + CW["br"], bc_(b), xs["grp"], gc(g))
                # скобка к сетке листьев
                sx = gx - 11; rows = math.ceil(len(g[1]) / K)
                c.setStrokeColor(P.EDGE); c.setLineWidth(0.8)
                c.line(xs["grp"] + CW["grp"], gc(g), sx, gc(g))
                top_c = g[2] - SLOT / 2; bot_c = g[2] - g[3] + SLOT / 2
                c.line(sx, top_c, sx, bot_c)
                for r in range(rows):
                    yy = g[2] - (r + 0.5) * SLOT
                    c.line(sx, yy, gx - 1, yy)
    # узлы
    sname = lambda s: s[1]
    doc.node(xs["root"], rc - 46, CW["root"], 92, root_title, root_sub, "root", size=15)
    for s, brs in sec_pos:
        sc = sc_((s, brs)); nl = sum(len(ls) for b in brs for g in b[3] for ls in [g[1]])
        doc.node(xs["sec"], sc - 25, CW["sec"], 50, sname(s), f"/{'us/' if layer == 'us' else ''}{s[0]}/", s[0], size=12.5)
        for b in brs:
            bn_leaves = sum(len(g[1]) for g in b[3])
            doc.node(xs["br"], bc_(b) - 21, CW["br"], 42, b[1], f"{b[0]} · {bn_leaves}", s[0], size=10.5)
            for g in b[3]:
                gh = max(20, min(34, g[3]))
                doc.node(xs["grp"], gc(g) - gh / 2, CW["grp"], gh, g[0], f"{len(g[1])}", s[0], size=8.5)
                for i, leaf in enumerate(g[1]):
                    col, row = i % K, i // K
                    lx = gx + col * (LW + GAPC); ly = g[2] - (row + 1) * SLOT + 1.2
                    dashed = not P.IDX[leaf["type"]]
                    doc.node(lx, ly, LW, SLOT - 2.4, leaf["name"], None, s[0], dashed=dashed, code=leaf["code"], size=8, codew=34)
    return y

def main():
    final = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "vault/40-reports/2026-12-01-karta-sajta-A0.pdf")
    out = final + ".native.pdf"
    stg, stu = struct("global"), struct("us")
    hg, hu = measure(stg), measure(stu)
    pw = panel_w(); strip = 330
    Wp = 60 + pw + 56 + pw + 56 + strip + 60
    Hp = TOPH + max(hg, hu) + BOTH
    P.W, P.H = Wp, Hp
    doc = P.Doc(out)
    c = doc.c; c.setTitle("Карта сайта MainExperts · вся карта на одном листе"); c.setAuthor("MainExperts")
    c.setFillColor(P.BG); c.rect(0, 0, Wp, Hp, stroke=0, fill=1); c.doForm("dots")
    doc.n = 1
    # шапка
    xx = 60
    c.setFillColor(P.MUT)
    for ch in "MAINEXPERTS / ДРЕВО САЙТА / ВСЯ КАРТА НА ОДНОМ ЛИСТЕ":
        c.setFont("FB", 17); c.drawString(xx, Hp - 62, ch); xx += P.SW(ch, "FB", 17) + 2.4
    c.setFillColor(P.INK); c.setFont("FB", 58); c.drawString(60, Hp - 140, "Карта сайта MainExperts по онтологии образовательного выбора")
    ng, nu = len(data["global"]), len(data["us"])
    c.setFillColor(P.MUT); c.setFont("F", 22)
    c.drawString(62, Hp - 185, f"Слева — глобальное дерево: 10 разделов, 22 ветви, {ng} страниц-листьев. Справа — профиль США: 28 ветвей, {nu} листа. Крайний столбец — сущности, кабинет, страны.")
    c.setFont("F", 17); c.drawString(62, Hp - 215, "Лист — неделимая страница. Сплошная рамка — в индекс после проверки содержания и источника, пунктир — рабочий экран вне индекса. Адреса, типы и элементы ответа — в реестре.")
    # легенда секций справа в шапке
    lx = Wp - 60 - strip; ly = Hp - 70
    c.setFillColor(P.INK); c.setFont("FB", 14); c.drawString(lx, ly, "Разделы")
    for i, s in enumerate(B.SECTIONS):
        yy = ly - 22 - (i % 5) * 20; xx2 = lx + (i // 5) * 170
        fill, edge, acc = P.PALTAB[s[0]]
        c.setFillColor(fill); c.setStrokeColor(edge); c.roundRect(xx2, yy - 4, 20, 13, 3, stroke=1, fill=1)
        c.setFillColor(P.INK); c.setFont("F", 11.5); c.drawString(xx2 + 26, yy - 1, s[1])
    # панели
    ytop = Hp - TOPH
    xg = 60; xu = 60 + pw + 56; xs = xu + pw + 56
    yb1 = draw_panel(doc, stg, xg, ytop, "global", "Главная", "/")
    yb2 = draw_panel(doc, stu, xu, ytop, "us", "США", "/us/")
    c.setFillColor(P.INK); c.setFont("FB", 20)
    c.drawString(xg, ytop + 18, f"Глобальная онтология v2.0 · {ng} листьев"); c.drawString(xu, ytop + 18, f"Онтология США v2.0 · {nu} листа")
    # боковая полоса: сущности, кабинет, страны
    y = ytop; sw = strip
    c.setFont("FB", 20); c.setFillColor(P.INK); c.drawString(xs, y + 18, "Вне дерева задач")
    def block(title, items, pal, y, sub=False):
        c.setFont("FB", 14); c.setFillColor(P.MUT); c.drawString(xs, y - 4, title); y -= 14
        for t, s2, tag in items:
            doc.node(xs, y - 30, sw, 30, t, s2, pal, size=10.5, tag=tag, dashed=(pal == "gold"))
            y -= 34
        return y - 14
    y = block("Шаблоны сущностей", [(e[2], e[1], e[0]) for e in B.ENTITIES], "grey", y)
    y = block("Кабинет · вне индекса", [(a[1], a[0], None) for a in B.ACCOUNT], "gold", y)
    y = block("Профили стран", [(h[1], f"/{h[0]}/", "раскрыт" if h[0] == "us" else ("карта" if h[0] in ("uk", "fr") else None)) for h in B.COUNTRY_HUBS], "choose", y)
    # подвал
    c.setStrokeColor(P.LINE); c.setLineWidth(1); c.line(60, 52, Wp - 60, 52)
    c.setFillColor(P.MUT); c.setFont("F", 14)
    c.drawString(60, 28, "Источники: глобальная онтология v2.0 (26.11.2026), онтология США v2.0 (30.11.2026). Названия, адреса и типы страниц — выбор сборки, ручной проверки нет. Листья UK, Франции и других стран не раскрыты.")
    c.drawRightString(Wp - 60, 28, "Версия 1.0 · 01.12.2026")
    doc.save()
    mm = lambda p: p / 72 * 25.4
    # вписать в A0 альбомный (1189×841 мм) без искажения, по центру
    from pypdf import PdfReader, PdfWriter, Transformation, PageObject
    A0W, A0H = 841 / 25.4 * 72 * 1.0, 1189 / 25.4 * 72
    A0W, A0H = max(A0W, A0H), min(A0W, A0H)
    f = min(A0W / Wp, A0H / Hp)
    src = PdfReader(out).pages[0]
    page = PageObject.create_blank_page(width=A0W, height=A0H)
    page.merge_transformed_page(src, Transformation().scale(f, f).translate((A0W - Wp * f) / 2, (A0H - Hp * f) / 2))
    w = PdfWriter(); w.add_page(page); w.add_metadata({"/Title": "Карта сайта MainExperts · вся карта на одном листе A0", "/Author": "MainExperts"}); w.write(final)
    os.remove(out)
    print("PDF:", final, f"исходный размер {mm(Wp):.0f}×{mm(Hp):.0f} мм, масштаб на A0 {f:.3f}, шрифт листа ≈ {8*f:.1f} pt", "bytes:", os.path.getsize(final))

if __name__ == "__main__":
    main()
