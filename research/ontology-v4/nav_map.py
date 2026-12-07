# Карта меню и блоков на одном листе (SVG). Вход: spec.json (nav_spec.py). Аргументы: spec.json, выход.svg
import sys, json, html
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from nav_calc import *
from PIL import ImageFont
esc = html.escape
EN = json.load(open("/tmp/claude-0/-home-user-max/e19f5360-055f-58d1-90c9-77c90b587161/scratchpad/nav/src_en.json"))
SP = json.load(open(sys.argv[1])); ST = EN["stages"]; META = SP["META"]; RS = SP["RS"]
pc = lambda x, d=1: f"{x*100:.{d}f}%"
LN = lambda l: EN["v4_leaves"][l]["name"]; FN = lambda f: EN["functions"][f]["name"].split(":")[0]; SVN = lambda s: EN["services"][s]["name"]
FP = {False: "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", True: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}
_f = {}
def tw(t, sz, b=False):
    k = (sz, b)
    if k not in _f: _f[k] = ImageFont.truetype(FP[b], int(sz * 4))
    return _f[k].getlength(t) / 4
def wrap(t, sz, w, b=False):
    out = []
    for para in str(t).split("\n"):
        cur = ""
        for word in para.split(" "):
            tr = (cur + " " + word).strip()
            if tw(tr, sz, b) <= w or not cur: cur = tr
            else: out.append(cur); cur = word
        out.append(cur)
    return out
COL = {"shell": ("#101010", "#ffffff"), "cross": ("#c0a870", "#fbf6ea"), "stage": ("#2f5aa8", "#eef3fc"), "role": ("#8a6fc0", "#f3effa")}
X0, LW, CWD, GP = 40, 190, 300, 10
W = X0 + LW + 9 * (CWD + GP) + 30
o = []; y = 0
def txt(x, y, lines, sz, fill="#222", b=False, lh=None, anchor="start"):
    lh = lh or sz * 1.3
    return "".join(f'<text x="{x}" y="{y + i * lh:.1f}" font-size="{sz}" fill="{fill}"{" font-weight=\"700\"" if b else ""} text-anchor="{anchor}">{esc(l)}</text>' for i, l in enumerate(lines)), len(lines) * lh
def box(x, y, w, h, st, fill, sw=1.2, dash=None, r=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
def chips(x, y, items, maxw, kind="shell", sz=11.5):
    """раскладка плашек строками; возвращает конец по y"""
    cx, cy = x, y
    for it in items:
        k = kind if isinstance(kind, str) else kind
        label, kk = (it if isinstance(it, tuple) else (it, kind))
        w = tw(label, sz) + 18
        if cx + w > x + maxw: cx = x; cy += 26
        st, fl = COL[kk]
        o.append(box(cx, cy, w, 21, st, fl, 1.3, "3 2" if kk == "role" else None, 10.5)); o.append(f'<text x="{cx+9}" y="{cy+14.5}" font-size="{sz}" fill="#1c1c1c">{esc(label)}</text>')
        cx += w + 6
    return cy + 26
# --- шапка
o.append(f'<text x="{X0}" y="44" font-size="13" font-weight="700" letter-spacing="1.5" fill="#6a756f">MAINEXPERTS / SITE AND APP STRUCTURE / GLOBAL ONTOLOGY V4 (ROUTE «INTENT», 14 MARKETS, EQUAL WEIGHT)</text>')
o.append(f'<text x="{X0}" y="92" font-size="38" font-weight="800" fill="#101010">Menus and page blocks across the nine stages: one sheet</text>')
sub = ["Web and app share one structure. Frame (top bar, bottom bar, footer) is the shell; the matrix shows what each stage page holds. Search-intent weights size entry points, not in-process blocks (stages 3, 4, 5, 7, 9 together hold only 10% of search intent but are where the platform keeps people).",
       "Edge colour = variability class. Source: docs/40-site-menus-and-blocks.md, 07.12.2026. Facts from files, blocks content is design inference; no behavioural data yet; central hypothesis (screening → parent buys diagnostics) is not validated."]
yy = 122
for s_ in sub:
    t, h = txt(X0, yy, wrap(s_, 13.5, W - 2 * X0 - 20), 13.5, "#44524e"); o.append(t); yy += h + 4
# легенда
yy += 6; lx = X0
for k, nm in [("shell", "Shell: same everywhere"), ("cross", "Cross-cutting: pattern same, content changes"), ("stage", "Stage-specific or recurring"), ("role", "Depends on role or market")]:
    st, fl = COL[k]; o.append(box(lx, yy, 26, 16, st, fl, 2, "3 2" if k == "role" else None, 4)); o.append(f'<text x="{lx+34}" y="{yy+13}" font-size="12.5" fill="#222">{nm}</text>'); lx += 34 + tw(nm, 12.5) + 28
y = yy + 40
# --- 1. верхняя панель
def band(title, y):
    o.append(f'<rect x="{X0}" y="{y}" width="{W-2*X0}" height="30" rx="5" fill="#101010"/><text x="{X0+14}" y="{y+20}" font-size="14" font-weight="800" letter-spacing="1" fill="#c0a870">{esc(title)}</text>'); return y + 42
y = band("1  TOP BAR · every page, every stage, every role", y)
tbi = [(f"{r[0]}  {r[1].split(' (')[0]}", "shell" if r[2].startswith("Shell") and "role" not in r[2] else "role" if "role" in r[2] or r[2].startswith("Role") else "cross") for r in SP["TB"]]
y = chips(X0, y, tbi, W - 2 * X0)
o.append(f'<text x="{X0}" y="{y+14}" font-size="12" font-weight="700" fill="#6a756f">FIRST-LEVEL SECTIONS · global default, 5% weight and 6 markets rule (varies by market):</text>'); y += 22
y = chips(X0, y, [(f"{SVN(s)}  {pc(svc_tab.loc[s,'macro'])}", "cross") for s in SP["TOPSVC"]], W - 2 * X0) + 4
nm = {"SV02": 0}
mk = pd.read_csv("/home/user/max/data/site-nav/market_variants.csv", keep_default_na=False).sort_values("observations", ascending=False)
t = "Market variants (sections passing the rule): " + " · ".join(f"{r.market}: {', '.join(SVN(s) for s in str(r.sections).split() if s in EN['services']) or '—'}" for r in mk.itertuples())
tt, h = txt(X0, y + 12, wrap(t, 11.5, W - 2 * X0), 11.5, "#44524e"); o.append(tt); y += h + 20
# --- 2. матрица
y = band("2  PAGE BLOCKS BY STAGE · rows are block types, columns are the nine journey stages", y)
cx = lambda i: X0 + LW + i * (CWD + GP)
# заголовки этапов со шкалой спроса
for i, s in enumerate(STAGES):
    r = stage_tab.loc[s]
    o.append(box(cx(i), y, CWD, 96, "#101010", "#101010", 1, None, 6))
    o.append(f'<circle cx="{cx(i)+20}" cy="{y+22}" r="13" fill="#c0a870"/><text x="{cx(i)+20}" y="{y+27}" font-size="15" font-weight="800" text-anchor="middle" fill="#101010">{i+1}</text>')
    t1, _ = txt(cx(i) + 40, y + 20, wrap(ST[s].split(". ", 1)[1], 13, CWD - 52, True), 13, "#ffffff", True, 16); o.append(t1)
    bw = (CWD - 24) * min(1, r["macro"] / 0.6)
    o.append(f'<rect x="{cx(i)+12}" y="{y+62}" width="{CWD-24}" height="8" rx="4" fill="#3a3a3a"/><rect x="{cx(i)+12}" y="{y+62}" width="{max(bw,3):.1f}" height="8" rx="4" fill="#c0a870"/>')
    o.append(f'<text x="{cx(i)+12}" y="{y+88}" font-size="11" fill="#e8e0c8">{pc(r["macro"])} of search intent · markets {pc(r["min"],0)}–{pc(r["max"],0)}</text>')
    if i < 8: o.append(f'<path d="M{cx(i)+CWD+1},{y+48} l8,0" stroke="#c0a870" stroke-width="2" marker-end="url(#ar)"/>')
y += 104
ROWS = [("B1", "Stage header", "goal", "cross", "same pattern, text changes"), ("B2", "Task entry", "entry", "stage", "built per stage"), ("B3", "Results", "card", "cross", "same pattern, card type changes"),
        ("B4", "Detail and compare", "compare", "cross", "same pattern, fields change"), ("B5", "Actions and gates", "gate", "cross", "gate rules G-1…G-5 shared"), ("B6", "Save and next step", None, "shell", "same everywhere"),
        ("B7", "Trust and source", "trust", "cross", "source line shared, source changes"), ("B8", "Help and expert", "expert", "cross", "same position, expert type changes"), ("F", "Account functions reached", "F", "stage", "non-shell, by leaf → value → function")]
SZ = 11.2
for b, name, key, kind, note in ROWS:
    cells = []
    for s in STAGES:
        m = META[s]
        if key == "F": ls = [f"{f} {FN(f)}" for f in RS[s]["funcs"][:6]]; t = "\n".join(ls)
        elif key: t = m[key]
        else: t = "Reminders; hand-over to " + ST[m["nxt"]].split(". ", 1)[1]
        if b == "B2": t += "\n" + "\n".join(f"▸ {l} {LN(l)} ({pc(MACRO[l])})" for l in RS[s]["top"][:2])
        if b == "B5": t += "\nTx: " + "; ".join(f"{c} {EN['tx'][c]['name']}" for c in RS[s]["tx"][:2])
        cells.append(wrap(t, SZ, CWD - 20))
    hmax = max(max(len(c) for c in cells) * SZ * 1.32 + 16, 30 + len(wrap(b + "  " + name, 12.5, LW - 30, True)) * 16 + len(wrap(note, 10.5, LW - 30)) * 13)
    st, fl = COL[kind]
    o.append(box(X0, y, LW - 8, hmax, st, fl, 2, None, 6)); tl = wrap(b + "  " + name, 12.5, LW - 30, True); a, _ = txt(X0 + 10, y + 20, tl, 12.5, "#101010", True, 16); o.append(a)
    a, _ = txt(X0 + 10, y + 22 + len(tl) * 16, wrap(note, 10.5, LW - 30), 10.5, "#555", False, 13); o.append(a)
    for i, c in enumerate(cells):
        o.append(box(cx(i), y, CWD, hmax, "#d6d2c6", "#ffffff", 1, None, 5)); o.append(f'<rect x="{cx(i)}" y="{y}" width="4" height="{hmax}" rx="2" fill="{st}"/>')
        a, _ = txt(cx(i) + 12, y + 17, c, SZ, "#222", False, SZ * 1.32); o.append(a)
    y += hmax + 6
y += 14
# --- 3. нижняя панель
y = band("3  BOTTOM BAR · root: Home, Activity, Cart · inside a service: panel static within the service (rule: items never lead to another service)", y)
y = chips(X0, y, [("Root:  Home", "shell"), ("Activity", "shell"), ("Cart", "shell")], W - 2 * X0) + 2
px, py, rowh = X0, y, 0
svs = [s for s in D["services"] if s["id"] not in ("R0", "GST", "TEEN", "EXP") and s.get("nav_items")]
pw = (W - 2 * X0 - 5 * 10) / 6
for i, s in enumerate(svs):
    items = ["← Home"] + EN["services"][s["id"]]["nav_items"]
    lines = wrap(" · ".join(items), 11, pw - 20)
    h = 24 + len(lines) * 14 + 8
    gx = X0 + (i % 6) * (pw + 10); gy = py + (i // 6) * 72
    o.append(box(gx, gy, pw, 64, COL["stage"][0], COL["stage"][1], 1.3, None, 6))
    a, _ = txt(gx + 10, gy + 18, [f"{s['id']}  {SVN(s['id'])}"], 11.5, "#101010", True); o.append(a)
    a, _ = txt(gx + 10, gy + 38, lines, 11, "#222", False, 14); o.append(a)
y = py + ((len(svs) - 1) // 6 + 1) * 72 + 14
# --- 4. подвал
y = band("4  FOOTER · every page, every stage · links below the content", y)
fw = (W - 2 * X0 - 6 * 10) / 7; fh = 0; fc = []
for r in SP["FT_ROWS"]:
    body = wrap(r[1].replace('**', ''), 11, fw - 20); var = wrap(('Varies: ' + r[3]).replace('**', ''), 10.5, fw - 20)
    fc.append((r[0], body, var)); fh = max(fh, 28 + len(body) * 14 + 8 + len(var) * 13 + 10)
for i, (n, body, var) in enumerate(fc):
    gx = X0 + i * (fw + 10)
    o.append(box(gx, y, fw, fh, "#101010", "#ffffff", 1.6, None, 6)); a, _ = txt(gx + 10, y + 18, wrap(n, 12, fw - 20, True), 12, "#101010", True); o.append(a)
    a, _ = txt(gx + 10, y + 40, body, 11, "#222", False, 14); o.append(a)
    a, _ = txt(gx + 10, y + 40 + len(body) * 14 + 6, var, 10.5, "#6a5a30", False, 13); o.append(a)
y += fh + 24
# --- 5. выводы и ограничения
y = band("5  READING NOTES · what the sheet does not say", y)
notes = [
 "Fact: stage 2 holds 59.0% of in-scope search intent; leaf W04.03 (find out about a specific institution) alone 23.5%, hence search sits in the top bar. Italy is the only market where stage 2 is not largest (study materials W13: 72% of its intent in stage 8).",
 "Inference: sections follow the rule weight ≥5% and ≥6 markets with ≥5%. Sessions (SV05) leans on Italy; Exams (SV04) and several services have no computed weight (gap, not low demand). Markets AE, CA, CH, CN, ES, HK, SG have under 50,000 observations.",
 "Inference: block contents (card types, trust sources, gates) are proposals built from the stage's leaves and the account functions of docs/site-lk; leaf → value → function links are the author's markup, not independently verified.",
 "Gap: no platform behaviour data; footer legal texts and non-UK prices not drafted; notification bell has no source in the canon; journey tracker TB09 is a hypothesis."]
for n in notes:
    a, h = txt(X0 + 8, y + 12, wrap("•  " + n, 12.5, W - 2 * X0 - 20), 12.5, "#222", False, 16.5); o.append(a); y += h + 6
y += 24
o.append(f'<text x="{W-40}" y="{y}" font-size="12" text-anchor="end" fill="#6a756f">Version 1.0 · 07.12.2026 · sheet map of docs/40</text>')
H = int(y + 16)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif"><defs><marker id="ar" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c0a870"/></marker></defs>'
       f'<rect width="{W}" height="{H}" fill="#f8f8f8"/>' + "".join(o) + "</svg>")
open(sys.argv[2], "w").write(svg); print(W, H)
