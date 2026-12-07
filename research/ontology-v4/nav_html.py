# Интерактивная схема меню и блоков (HTML, автономная). Вход: spec.json из nav_spec.py. Аргумент 1 — spec.json, 2 — выход.
import sys, json, html
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from nav_calc import *
EN = json.load(open("/tmp/claude-0/-home-user-max/e19f5360-055f-58d1-90c9-77c90b587161/scratchpad/nav/src_en.json"))
SP = json.load(open(sys.argv[1])); esc = html.escape
ST = EN["stages"]; pc = lambda x, d=1: f"{x*100:.{d}f}%"
LN = lambda l: EN["v4_leaves"][l]["name"]; FN = lambda f: EN["functions"][f]["name"].split(":")[0]; SVN = lambda s: EN["services"][s]["name"]
META = SP["META"]; RS = SP["RS"]; TB = SP["TB"]
def chip(txt, cls, title=""): return f'<span class="chip {cls}" title="{esc(title)}">{esc(txt)}</span>'
tb = "".join(chip(f"{r[0]} {r[1].split(' (')[0]}", "shell" if r[2].startswith("Shell") else "cross" if r[2].startswith("Cross") else "role", r[4]) for r in TB)
secs = "".join(chip(SVN(s), "cross", f"First-level section, weight {pc(svc_tab.loc[s,'macro'])}") for s in SP["TOPSVC"])
bar = chip("Home", "shell") + chip("Activity", "shell") + chip("Cart", "shell")
panels = "".join(f'<div class="pn"><b>{esc(SVN(s["id"]))}</b><br>' + chip("← Home", "shell") + "".join(chip(i, "stage") for i in EN["services"][s["id"]]["nav_items"]) + "</div>" for s in D["services"] if s["id"] not in ("R0", "GST", "TEEN", "EXP") and s.get("nav_items"))
foot = "".join(f'<div class="fc"><b>{esc(r[0])}</b><div>{esc(r[1].replace('**',''))}</div><i>{esc(r[3].replace('**',''))}</i></div>' for r in SP["FT_ROWS"])
BL = [("B1", "Stage header", "goal"), ("B2", "Task entry", "entry"), ("B3", "Results", "card"), ("B4", "Detail and compare", "compare"), ("B5", "Actions and gates", "gate"), ("B6", "Save and next step", None), ("B7", "Trust and source", "trust"), ("B8", "Help and expert", "expert")]
BC = {"B1": "cross", "B2": "stage", "B3": "cross", "B4": "cross", "B5": "cross", "B6": "shell", "B7": "cross", "B8": "cross"}
BCN = {"shell": "same everywhere", "cross": "same pattern, content changes", "stage": "built per stage"}
head = "<tr><th></th>" + "".join(f'<th><span class="sn">{s[1]}</span>{esc(ST[s].split(". ",1)[1])}<br><small>{pc(stage_tab.loc[s,"macro"])} of search intent</small></th>' for s in STAGES) + "</tr>"
body = ""
for b, name, key in BL:
    body += f'<tr><th class="rh {BC[b]}"><span>{b}</span> {name}<br><small>{BCN[BC[b]]}</small></th>'
    for s in STAGES:
        m = META[s]
        if key: txt = m[key]
        else: txt = "Reminders; hand-over to " + ST[m["nxt"]].split(". ", 1)[1]
        if b == "B2": txt += "<br><b>Top intents:</b> " + "; ".join(f"{l} {esc(LN(l))} ({pc(MACRO[l])})" for l in RS[s]["top"][:2])
        body += f'<td class="{BC[b]}">{txt if b=="B2" else esc(txt)}</td>'
    body += "</tr>"
body += '<tr><th class="rh stage"><span>F</span> Account functions<br><small>by stage reach</small></th>' + "".join('<td class="stage">' + "<br>".join(f"{f} {esc(FN(f))[:60]}" for f in RS[s]["funcs"][:5]) + "</td>" for s in STAGES) + "</tr>"
mk = "".join(f'<tr><td>{r.market}</td><td>{r.observations:,}</td><td>{esc(ST[r.stage1])} ({pc(r.stage1_share,0)})</td><td>{r.top_leaf} {esc(LN(r.top_leaf))} ({pc(r.top_leaf_share,0)})</td><td>{" · ".join(esc(SVN(x)) for x in str(r.sections).split() if x in EN["services"])}</td></tr>' for r in pd.read_csv("/home/user/max/data/site-nav/market_variants.csv", keep_default_na=False).sort_values("observations", ascending=False).itertuples())
fn = pd.read_csv("/home/user/max/data/site-nav/function_classes.csv")
fr = "".join(f'<tr class="{r.cls}"><td>{r.function}</td><td>{esc(str(r.name).split(":")[0])[:90]}</td><td>{r.service}</td><td>{r.cls}</td><td>{r.stages}</td></tr>' for r in fn.itertuples())
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Site menus and page blocks, global ontology V4</title>
<style>
:root{{--bg:#f8f8f8;--ink:#101010;--gold:#c0a870;--mut:#6a6a62;--card:#fff;--shell:#101010;--cross:#c0a870;--stage:#2f5aa8;--role:#8a6fc0}}
@media(prefers-color-scheme:dark){{:root{{--bg:#151515;--ink:#f1f1ec;--card:#1f1f1f;--mut:#a5a59c;--shell:#f1f1ec}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 "DejaVu Sans",system-ui,sans-serif;padding:24px 16px 60px}}
h1{{margin:0 0 4px;font-size:26px}}h2{{margin:34px 0 8px;font-size:18px;border-bottom:2px solid var(--gold);padding-bottom:4px}}p.l{{color:var(--mut);max-width:980px}}
.chip{{display:inline-block;margin:2px 4px 2px 0;padding:3px 9px;border-radius:12px;font-size:12px;border:1.5px solid;background:var(--card)}}
.chip.shell{{border-color:var(--shell)}}.chip.cross{{border-color:var(--cross);background:#c0a87022}}.chip.stage{{border-color:var(--stage)}}.chip.role{{border-color:var(--role);border-style:dashed}}
.frame{{background:var(--card);border:1px solid #8884;border-radius:10px;padding:12px;margin:8px 0}}.frame h3{{margin:0 0 6px;font-size:12px;letter-spacing:1px;text-transform:uppercase;color:var(--mut)}}
.pn{{display:inline-block;vertical-align:top;margin:4px 8px 4px 0;padding:6px 8px;border:1px solid #8884;border-radius:8px;font-size:12px;min-width:150px}}
.fcs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px}}.fc{{border:1px solid #8884;border-radius:8px;padding:8px;font-size:12px}}.fc i{{display:block;color:var(--mut);margin-top:4px}}
.leg{{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0;font-size:12px}}.leg button{{font:inherit;background:none;border:0;color:inherit;cursor:pointer;padding:0}}
.wrap{{overflow:auto;max-height:80vh;border:1px solid #8884;border-radius:8px}}table{{border-collapse:collapse;font-size:12px}}th,td{{border:1px solid #8883;padding:6px 8px;vertical-align:top;text-align:left;background:var(--card)}}
.mx td,.mx th{{min-width:200px;max-width:240px}}.mx thead th{{position:sticky;top:0;z-index:2;background:var(--ink);color:var(--bg)}}.mx th.rh{{position:sticky;left:0;z-index:1;min-width:150px}}.mx thead th:first-child{{left:0;z-index:3}}
.sn{{display:inline-block;background:var(--gold);color:#101010;border-radius:50%;width:20px;height:20px;text-align:center;margin-right:4px;font-weight:700}}
td.cross,th.cross{{border-left:4px solid var(--cross)}}td.stage,th.stage{{border-left:4px solid var(--stage)}}td.shell,th.shell{{border-left:4px solid var(--shell)}}
body[data-iso=shell] .frame .chip:not(.shell),body[data-iso=shell] .mx td:not(.shell),body[data-iso=shell] tbody tr:not(.shell) td{{opacity:.15}}body[data-iso=cross] .frame .chip:not(.cross),body[data-iso=cross] .mx td:not(.cross),body[data-iso=cross] tbody tr:not(.cross) td{{opacity:.15}}body[data-iso=stage] .frame .chip:not(.stage),body[data-iso=stage] .mx td:not(.stage),body[data-iso=stage] tbody tr:not(.stage) td{{opacity:.15}}body[data-iso=role] .frame .chip:not(.role),body[data-iso=role] .mx td:not(.role),body[data-iso=role] tbody tr:not(.role) td{{opacity:.15}}small{{color:var(--mut)}}td.shell small,.mx td small{{color:var(--mut)}}
</style></head><body>
<h1>Site menus and page blocks</h1>
<p class="l">Global ontology V4 (route «intent», 14 markets, equal weight), journey stages of docs/26 and docs/32. Web and app share one structure. Search-intent weights size entry points, not in-process blocks. Built 07.12.2026. Hover a chip for the variability rule; click a legend item to isolate a class.</p>
<div class="leg"><button data-c="shell"><span class="chip shell">Shell: same everywhere</span></button><button data-c="cross"><span class="chip cross">Cross-cutting: pattern same, content changes</span></button><button data-c="stage"><span class="chip stage">Stage-specific or recurring</span></button><button data-c="role"><span class="chip role">Role or market dependent</span></button></div>
<h2>1. Frame: top bar, bottom bar, footer</h2>
<div class="frame"><h3>Top bar (every page)</h3>{tb}<div style="margin-top:6px"><small>First-level sections, global default:</small> {secs}</div></div>
<div class="frame"><h3>Bottom bar at the root</h3>{bar}</div>
<div class="frame"><h3>Bottom bar inside a service (static within the service)</h3>{panels}</div>
<div class="frame"><h3>Footer (every page)</h3><div class="fcs">{foot}</div></div>
<h2>2. Blocks by stage</h2>
<p class="l">Rows are block types, columns are the nine stages. Gold edge: the pattern is shared and the content changes. Blue edge: built for the stage. Black edge: identical everywhere.</p>
<div class="wrap"><table class="mx"><thead>{head}</thead><tbody>{body}</tbody></table></div>
<h2>3. Markets differ</h2>
<div class="wrap"><table><thead><tr><th>Market</th><th>Observations</th><th>Largest stage</th><th>Largest leaf</th><th>Sections passing the 5% rule</th></tr></thead><tbody>{mk}</tbody></table></div>
<p class="l">AE, CA, CH, CN, ES, HK, SG have under 50,000 observations: indicative only.</p>
<h2>4. Account functions by variability class</h2>
<div class="wrap"><table><thead><tr><th>ID</th><th>Function</th><th>Service</th><th>Class</th><th>Stages reached</th></tr></thead><tbody>{fr}</tbody></table></div>
<script>
document.querySelectorAll('.leg button').forEach(b=>b.onclick=()=>{{const c=b.dataset.c;document.body.dataset.iso=document.body.dataset.iso===c?'':c}});
</script></body></html>'''
open(sys.argv[2], "w").write(page); print(len(page))
