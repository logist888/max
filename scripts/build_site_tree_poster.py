#!/usr/bin/env python3
"""Единая карта сайта на одном листе: 27 ветвей и 406 листьев в одном дереве, сущности, кабинет, страны.

Размер листа считается по содержимому. Данные — docs/site-tree/site-tree.json, раскладка и стиль — scripts/build_site_tree_pdf.py.
Запуск: python3 scripts/build_site_tree_poster.py [выход.pdf]
"""
import os, sys, json, math, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_site_tree as B
import build_site_tree_pdf as P
from reportlab.lib.colors import HexColor

K = 10         # колонок листьев в группе
LW = 246       # ширина листа
SLOT = 17.5    # шаг строки
GAPC = 4       # зазор между листьями
CW = dict(root=118, sec=132, br=190, grp=200)
CG = 34        # зазор между колонками узлов
SEC_GAP, BR_GAP, GR_GAP = 26.0, 12.0, 5.0
TOPH, BOTH = 290.0, 70.0

BR, LV = B.load()
import build_site_tree as BS

def struct():
    """[(секция, [(код ветви, название, адрес, [(группа, [лист...])])])]"""
    out = []
    for sec in B.SECTIONS:
        brs = []
        for c in sec[3]:
            b = next(x for x in BR if x["code"] == c)
            brs.append((c, b["name"], B.burl(b), [(g["name"], [LV[k] for k in g["leaves"]]) for g in b["groups"]]))
        out.append((sec, brs))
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

def draw_panel(doc, st, x0, ytop, root_title, root_sub):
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
        doc.node(xs["sec"], sc - 25, CW["sec"], 50, sname(s), f"/{s[0]}/", s[0], size=12.5)
        for b in brs:
            bn_leaves = sum(len(g[1]) for g in b[3])
            span = b[3][0][2] - (b[3][-1][2] - b[3][-1][3]); bh = min(44, max(26, span - 3))
            doc.node(xs["br"], bc_(b) - bh / 2, CW["br"], bh, b[1], f"{b[0]} · {bn_leaves}" + (" · нов." if b[0].startswith("N") else ""), s[0], size=10.5)
            for g in b[3]:
                gh = g[3] - 2.6
                doc.node(xs["grp"], gc(g) - gh / 2, CW["grp"], gh, g[0], None, s[0], size=7.8, tag=str(len(g[1])))
                for i, leaf in enumerate(g[1]):
                    col, row = i % K, i // K
                    lx = gx + col * (LW + GAPC); ly = g[2] - (row + 1) * SLOT + 1.2
                    dashed = not P.IDX[leaf["type"]]
                    doc.node(lx, ly, LW, SLOT - 2.4, leaf["name"], None, s[0], dashed=dashed, code=leaf["code"] + {"us-added": "·д", "country-added": "·к"}.get(leaf["origin"], ""), size=8, codew=(49 if leaf["origin"] in ("us-added", "country-added") else 38))
                    if leaf["ncountries"]:
                        cx, cy = lx + LW - 8.5, ly + (SLOT - 2.4) / 2
                        c.setFillColor(HexColor("#b8860b")); c.circle(cx, cy, 5.2, stroke=0, fill=1)
                        c.setFillColor(HexColor("#ffffff")); c.setFont("FB", 6.6); c.drawCentredString(cx, cy - 2.2, str(leaf["ncountries"]))
    return y

def main():
    final = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "vault/40-reports/2026-12-01-karta-sajta-A0.pdf")
    out = final + ".native.pdf"
    st = struct(); h = measure(st); pw = panel_w(); strip = 330
    Wp = 60 + pw + 56 + strip + 60; Hp = TOPH + h + BOTH
    P.W, P.H = Wp, Hp
    doc = P.Doc(out)
    c = doc.c; c.setTitle("Единая карта сайта MainExperts · на одном листе"); c.setAuthor("MainExperts")
    c.setFillColor(P.BG); c.rect(0, 0, Wp, Hp, stroke=0, fill=1); c.doForm("dots")
    doc.n = 1
    nl = len(LV); ng = sum(1 for x in LV.values() if x["origin"] == "global"); nus = sum(1 for x in LV.values() if x["countries"])
    xx = 60; c.setFillColor(P.MUT)
    for ch in "MAINEXPERTS / ЕДИНАЯ ОНТОЛОГИЧЕСКАЯ КАРТА САЙТА":
        c.setFont("FB", 17); c.drawString(xx, Hp - 62, ch); xx += P.SW(ch, "FB", 17) + 2.4
    c.setFillColor(P.INK); c.setFont("FB", 58); c.drawString(60, Hp - 140, "Единая карта сайта MainExperts по онтологии образовательного выбора")
    c.setFillColor(P.MUT); c.setFont("F", 22)
    c.drawString(62, Hp - 185, f"Одно дерево: 10 разделов, {len(BR)} ветвей (22 глобальные и 5 новых), {nl} страниц-листьев. Золотой кружок у листа — число национальных онтологий, где есть его узел ({nus} листьев).")
    c.setFont("F", 17)
    c.drawString(62, Hp - 215, f"Лист — неделимая страница. Сплошная рамка — в индекс после проверки содержания и источника, пунктир — рабочий экран вне индекса. Метки у кода: «д» — дополнение из онтологии США, «к» — из национальных онтологий. Из {nl} листьев: {ng} глобальных, {sum(1 for x in LV.values() if x['origin']=='us-added')} дополнений США, {sum(1 for x in LV.values() if x['origin']=='country-added')} дополнений стран, {sum(1 for x in LV.values() if x['origin']=='us-branch')} в новых ветвях.")
    lx = Wp - 60 - strip; ly = Hp - 70
    c.setFillColor(P.INK); c.setFont("FB", 14); c.drawString(lx, ly, "Разделы")
    for i, sec in enumerate(B.SECTIONS):
        yy = ly - 22 - (i % 5) * 20; xx2 = lx + (i // 5) * 170
        fill, edge, acc = P.PALTAB[sec[0]]
        c.setFillColor(fill); c.setStrokeColor(edge); c.roundRect(xx2, yy - 4, 20, 13, 3, stroke=1, fill=1)
        c.setFillColor(P.INK); c.setFont("F", 11.5); c.drawString(xx2 + 26, yy - 1, sec[1])
    ytop = Hp - TOPH; xs = 60 + pw + 56
    draw_panel(doc, st, 60, ytop, "Главная", "/")
    c.setFillColor(P.INK); c.setFont("FB", 20)
    c.drawString(60, ytop + 18, f"Единое дерево · {nl} листьев"); c.drawString(xs, ytop + 18, "Вне дерева задач")
    y = ytop; sw = strip
    def block(title, items, pal, y):
        c.setFont("FB", 14); c.setFillColor(P.MUT); c.drawString(xs, y - 4, title); y -= 14
        for t, s2, tag in items:
            doc.node(xs, y - 30, sw, 30, t, s2, pal, size=10.5, tag=tag, dashed=(pal == "gold")); y -= 34
        return y - 14
    y = block("Шаблоны сущностей", [(e[2], e[1], e[0]) for e in B.ENTITIES], "grey", y)
    y = block("Кабинет · вне индекса", [(a[1], a[0], None) for a in B.ACCOUNT], "gold", y)
    cm = json.load(open(os.path.join(B.D, "unified.json"), encoding="utf8"))["countries"]
    y = block("Национальные онтологии", [(m["name"], f"{m['nodes']} узл. · с парой {m['mapped']} · новых {m['added']}", m["cc"]) for m in cm.values()], "choose", y)
    c.setStrokeColor(P.LINE); c.setLineWidth(1); c.line(60, 52, Wp - 60, 52)
    c.setFillColor(P.MUT); c.setFont("F", 14)
    c.drawString(60, 28, "Источники: глобальная онтология v2.0 (26.11.2026), онтология США v2.0 (30.11.2026), национальные онтологии 13 стран (23–26.11.2026). Названия, адреса, типы страниц и сопоставление — выбор сборки; выборка сопоставлений стран проверена независимо, полной ручной проверки нет.")
    c.drawRightString(Wp - 60, 28, "Версия 3.0 · 01.12.2026")
    doc.save()
    mm = lambda p: p / 72 * 25.4
    from pypdf import PdfReader, PdfWriter, Transformation, PageObject
    A0W, A0H = 1189 / 25.4 * 72, 841 / 25.4 * 72
    f = min(A0W / Wp, A0H / Hp)
    src = PdfReader(out).pages[0]
    page = PageObject.create_blank_page(width=A0W, height=A0H)
    page.merge_transformed_page(src, Transformation().scale(f, f).translate((A0W - Wp * f) / 2, (A0H - Hp * f) / 2))
    w = PdfWriter(); w.add_page(page); w.add_metadata({"/Title": "Единая карта сайта MainExperts · один лист A0", "/Author": "MainExperts"}); w.write(final)
    os.remove(out)
    print("PDF:", final, f"исходный размер {mm(Wp):.0f}×{mm(Hp):.0f} мм, масштаб на A0 {f:.3f}, шрифт листа ≈ {8*f:.1f} pt", "bytes:", os.path.getsize(final))

if __name__ == "__main__":
    main()
