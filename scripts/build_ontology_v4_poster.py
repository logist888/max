#!/usr/bin/env python3
"""Карта онтологии v4.0 на одном листе A0: домены → ветви → листья с полосой присутствия на 14 рынках.

Данные: data/global-ontology-v4/ontology_global_v4_schema.json, leaf_market_matrix.csv, market_divergence.csv.
Раскладка и стиль — scripts/build_site_tree_pdf.py. Запуск: python3 scripts/build_ontology_v4_poster.py [выход.pdf]
"""
import os, sys, json, math
import csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_site_tree_pdf as P
from reportlab.lib.colors import HexColor

D = os.path.join(ROOT, "data/global-ontology-v4")
SC = json.load(open(os.path.join(D, "ontology_global_v4_schema.json"), encoding="utf8"))
MK = SC["metrics"]["markets"]
MAT = {}
for r in csv.DictReader(open(os.path.join(D, "leaf_market_matrix.csv"), encoding="utf8")):
    MAT.setdefault(r["v_leaf"], {})[r["source_region"]] = int(r["phrases"])
DIV = {r["market"]: float(r["jsd_to_mean"]) for r in csv.DictReader(open(os.path.join(D, "market_divergence.csv"), encoding="utf8"))}

PALOF = {"A": "choose", "B": "study", "C": "careers", "D": "admission", "E": "recognition", "F": "money", "G": "studying", "H": "help"}
K = 3; LW = 262; HW = 8.0; HEATW = HW * 14 + 6; GAPC = 14
SLOT = 20.0
CW = dict(root=120, dom=250, br=210)
CG = 36
DOM_GAP, BR_GAP = 26.0, 10.0
TOPH, BOTH = 300.0, 70.0

def fm(x): return format(int(x), ",").replace(",", " ")

domains = SC["domains"]
branches = SC["branches"]; leaves = SC["leaves"]
lv_by = {}
for l in leaves: lv_by.setdefault(l["branch"], []).append(l)

def bh(b): return math.ceil(len(lv_by[b["id"]]) / K) * SLOT

def measure():
    h = 0.0
    for di, d in enumerate(domains):
        bs = [b for b in branches if b["domain"] == d["id"]]
        for bi, b in enumerate(bs):
            h += bh(b) + (BR_GAP if bi < len(bs) - 1 else 0)
        h += DOM_GAP if di < len(domains) - 1 else 0
    return h

def dom_node(doc, x, cy, w, d, nph, pal):
    """ячейка домена: название, три инфинитива, число фраз"""
    c = doc.c; fill, edge, acc = P.PALTAB[pal]; h = 84.0; y = cy - h / 2
    c.setFillColor(HexColor("#b9c4bd")); c.roundRect(x + 1.5, y - 1.5, w, h, 5, stroke=0, fill=1)
    c.setFillColor(fill); c.setStrokeColor(edge); c.setLineWidth(1); c.roundRect(x, y, w, h, 5, stroke=1, fill=1)
    c.setFillColor(P.INK); c.setFont("FB", 12.5); c.drawString(x + 9, y + h - 17, d["name"])
    c.setFillColor(acc); c.setFont("MB", 6.8); c.drawString(x + w - 9 - P.SW(f"{d['id']}", "MB", 6.8), y + h - 16, d["id"])
    c.setFillColor(P.INK); c.setFont("F", 9.6)
    for i, v in enumerate(d["verbs"]):
        c.drawString(x + 9, y + h - 33 - i * 12, "· " + v)
    c.setFillColor(acc); c.setFont("MB", 6.8); c.drawString(x + 9, y + 6, f"{fm(nph)} фраз")


def heat(c, x, y, h, m):
    """полоса из 14 клеток: насыщенность по log10 числа фраз; ≥30 — тёмная рамка точки"""
    for i, r in enumerate(MK):
        n = m.get(r, 0)
        if n == 0: col = HexColor("#e6e6e0")
        else:
            k = min(1.0, math.log10(n + 1) / 4.2)
            col = HexColor("#%02x%02x%02x" % (int(247 - k * 70), int(236 - k * 90), int(200 - k * 150)))
        c.setFillColor(col); c.setStrokeColor(HexColor("#c4c0b0")); c.setLineWidth(0.3)
        c.rect(x + i * HW, y, HW - 0.6, h, stroke=1, fill=1)
        if n >= 30:
            c.setFillColor(HexColor("#7d6226")); c.circle(x + i * HW + (HW - 0.6) / 2, y + h / 2, 1.0, stroke=0, fill=1)

def main():
    final = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "vault/40-reports/2026-12-04-karta-ontologii-v4-A0.pdf")
    out = final + ".native.pdf"
    h = measure()
    gx = 60 + CW["root"] + CW["dom"] + CW["br"] + 3 * CG
    pw = gx - 60 + K * (LW + HEATW + GAPC)
    strip = 360
    Wp = 60 + pw + 40 + strip + 60; Hp = TOPH + h + BOTH
    P.W, P.H = Wp, Hp
    doc = P.Doc(out); c = doc.c
    c.setTitle("Карта онтологии образовательного выбора v4.0"); c.setAuthor("MainExperts")
    c.setFillColor(P.BG); c.rect(0, 0, Wp, Hp, stroke=0, fill=1); c.doForm("dots"); doc.n = 1
    M = SC["metrics"]
    nl = len(leaves); nu = sum(1 for l in leaves if l["class"] == "универсальный")
    xx = 60; c.setFillColor(P.MUT)
    for ch in "MAINEXPERTS / КАРТА ОНТОЛОГИИ ОБРАЗОВАТЕЛЬНОГО ВЫБОРА v4.0":
        c.setFont("FB", 17); c.drawString(xx, Hp - 62, ch); xx += P.SW(ch, "FB", 17) + 2.4
    c.setFillColor(P.INK); c.setFont("FB", 50); c.drawString(60, Hp - 140, "Онтология образовательного выбора v4.0: 8 доменов, 20 ветвей, 96 листьев")
    c.setFillColor(P.MUT); c.setFont("F", 22)
    c.drawString(62, Hp - 185, f"Основа: английская семантика ({fm(M['phrases'])} уникальных фраз, 14 рынков-источников). Полоса справа от листа — число фраз листа по рынкам; точка — не менее 30 фраз.")
    c.setFont("F", 17)
    c.drawString(62, Hp - 215, f"Ветвь — универсальный акт над универсальным объектом; названия экзаменов, порталов и организаций — экземпляры, а не ветви. Универсальных листьев (≥3 фраз в ≥10 рынках): {nu} из {nl}. Разметка не независимая, перевод машинный.")
    # домены в шапке справа
    lx = Wp - 60 - strip; ly = Hp - 70
    c.setFillColor(P.INK); c.setFont("FB", 14); c.drawString(lx, ly, "Домены (этапы пути)")
    for i, d in enumerate(domains):
        yy = ly - 22 - (i % 4) * 20; xx2 = lx + (i // 4) * 178
        fill, edge, acc = P.PALTAB[PALOF[d["id"]]]
        c.setFillColor(fill); c.setStrokeColor(edge); c.roundRect(xx2, yy - 4, 20, 13, 3, stroke=1, fill=1)
        c.setFillColor(P.INK); c.setFont("F", 11.5); c.drawString(xx2 + 26, yy - 1, f"{d['id']}. {d['name']}")
    # раскладка
    ytop = Hp - TOPH
    xs_root = 60; xs_dom = xs_root + CW["root"] + CG; xs_br = xs_dom + CW["dom"] + CG
    y = ytop; dpos = []
    for d in domains:
        bs = [b for b in branches if b["domain"] == d["id"]]; bp = []
        for b in bs:
            hh = bh(b); bp.append((b, y, hh)); y -= hh + BR_GAP
        y += BR_GAP; dpos.append((d, bp)); y -= DOM_GAP
    y += DOM_GAP
    bcen = lambda t: t[1] - t[2] / 2
    dcen = lambda dp: (bcen(dp[1][0]) + bcen(dp[1][-1])) / 2
    rc = (dcen(dpos[0]) + dcen(dpos[-1])) / 2
    c.setFillColor(P.INK); c.setFont("FB", 20); c.drawString(60, ytop + 18, f"Дерево вопросов · {nl} листьев")
    # подписи рынков над сеткой (вертикально)
    for k in range(K):
        hx = gx + k * (LW + HEATW + GAPC) + LW + 3
        for i, r in enumerate(MK):
            c.saveState(); c.translate(hx + i * HW + HW / 2 + 2.5, ytop + 4); c.rotate(90)
            c.setFillColor(P.MUT); c.setFont("FB", 7.2); c.drawString(0, 0, r); c.restoreState()
    for d, bp in dpos:
        doc.edge(xs_root + CW["root"], rc, xs_dom, dcen((d, bp)))
        for b, top, hh in bp:
            doc.edge(xs_dom + CW["dom"], dcen((d, bp)), xs_br, top - hh / 2)
            sx = gx - 14; c.setStrokeColor(P.EDGE); c.setLineWidth(0.8)
            c.line(xs_br + CW["br"], top - hh / 2, sx, top - hh / 2)
            rows = math.ceil(len(lv_by[b["id"]]) / K)
            c.line(sx, top - SLOT / 2, sx, top - hh + SLOT / 2)
            for r in range(rows):
                yy = top - (r + 0.5) * SLOT; c.line(sx, yy, gx - 1, yy)
    doc.node(xs_root, rc - 46, CW["root"], 92, "Образовательный выбор", "онтология v4.0", "root", size=15)
    for d, bp in dpos:
        pal = PALOF[d["id"]]
        nph = sum(b["phrases"] for b, _, _ in bp)
        dom_node(doc, xs_dom, dcen((d, bp)), CW["dom"], d, nph, pal)
        for b, top, hh in bp:
            nodeh = min(46, max(28, hh - 3))
            doc.node(xs_br, top - hh / 2 - nodeh / 2, CW["br"], nodeh, b["name"], f"{b['id']} · {fm(b['phrases'])} · рынков {b['markets_ge30']}/14", pal, size=11)
            for i, l in enumerate(lv_by[b["id"]]):
                col, row = i % K, i // K
                lx2 = gx + col * (LW + HEATW + GAPC); ly2 = top - (row + 1) * SLOT + 1.2
                cl = l["class"]
                doc.node(lx2, ly2, LW, SLOT - 2.4, l["name"], None, pal, dashed=(cl != "универсальный"), code=l["id"], size=8.3, codew=38, tag=str(l["markets_ge3"]))
                heat(c, lx2 + LW + 3, ly2 + 1, SLOT - 4.4, MAT.get(l["id"], {}))
    # правая колонка
    xs = 60 + pw + 40; sw = strip; yy = ytop
    def block(title, items, pal, yy, dashed=False):
        c.setFont("FB", 14); c.setFillColor(P.MUT); c.drawString(xs, yy - 4, title); yy -= 14
        for t, s2, tag in items:
            doc.node(xs, yy - 30, sw, 30, t, s2, pal, size=10.5, tag=tag, dashed=dashed); yy -= 34
        return yy - 14
    c.setFillColor(P.INK); c.setFont("FB", 20); c.drawString(xs, ytop + 18, "Вне дерева задач")
    yy = block("Исходы вне дерева", [(o["name"], o["id"], None) for o in SC["outcomes"]], "gold", yy, True)
    yy = block("Грани (ортогональные признаки)", [(k, "; ".join(v[:4]) + ("…" if len(v) > 4 else ""), str(len(v))) for k, v in SC["facets"].items()], "grey", yy)
    rows = sorted(DIV.items(), key=lambda t: -t[1])
    yy = block("Расхождение профиля рынка со средним (0 — совпадение)", [(m, f"{v:.3f}", None) for m, v in rows], "choose", yy)
    c.setFont("FB", 14); c.setFillColor(P.MUT); c.drawString(xs, yy - 4, "Как читать"); yy -= 24
    c.setFillColor(P.INK); c.setFont("F", 11.5)
    for t in ["Число в метке листа — рынков из 14, где у листа не менее 3 фраз.",
              "Сплошная рамка — универсальный лист (≥10 рынков), пунктир — региональный или локальный.",
              "Полоса из 14 клеток: рынки AE, AU, CA, CH, CN, DE, ES, FR, HK, IT, RU, SG, UK, US;",
              "насыщенность — число фраз листа на рынке (логарифм), точка — не менее 30 фраз.",
              f"Контрольная выборка {M['control_n']} фраз: точно {M['control_exact'] * 100:.0f} %, допустимо {M['control_ok'] * 100:.0f} %."]:
        c.drawString(xs, yy, t); yy -= 17
    c.setStrokeColor(P.LINE); c.setLineWidth(1); c.line(60, 52, Wp - 60, 52)
    c.setFillColor(P.MUT); c.setFont("F", 14)
    c.drawString(60, 28, "Источники: английская семантика (документы 36–37, ветка research/mainexperts-cjm-v4), глобальная онтология v3.0. Рынок — страна источника выгрузки. Метки листьев — вывод правил и модели, независимой полной проверки нет.")
    c.drawRightString(Wp - 60, 28, "Версия 4.0 · 04.12.2026")
    doc.save()
    from pypdf import PdfReader, PdfWriter, Transformation, PageObject
    A0W, A0H = 1189 / 25.4 * 72, 841 / 25.4 * 72
    f = min(A0W / Wp, A0H / Hp)
    src = PdfReader(out).pages[0]
    page = PageObject.create_blank_page(width=A0W, height=A0H)
    page.merge_transformed_page(src, Transformation().scale(f, f).translate((A0W - Wp * f) / 2, (A0H - Hp * f) / 2))
    w = PdfWriter(); w.add_page(page); w.add_metadata({"/Title": "Карта онтологии образовательного выбора v4.0 · один лист A0", "/Author": "MainExperts"}); w.write(final)
    os.remove(out)
    print("PDF:", final, f"{Wp:.0f}x{Hp:.0f} pt, масштаб {f:.3f}, шрифт листа ≈ {8.3 * f:.1f} pt", os.path.getsize(final))

if __name__ == "__main__":
    main()
