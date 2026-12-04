"""Интерактивная карта v4.0: python3 -I build_html4.py <schema.json> <data_dir> <out.html>"""
import sys, json, os, html
import pandas as pd
sc = json.load(open(sys.argv[1])); d = sys.argv[2]
lm = pd.read_csv(os.path.join(d, 'leaf_market_matrix.csv'))
mk = sc['metrics']['markets']
mat = {}
for r in lm.itertuples():
    mat.setdefault(r.v_leaf, {})[r.source_region] = int(r.phrases)
data = {'sc': sc, 'mat': mat, 'mk': mk}
J = json.dumps(data, ensure_ascii=False)
page = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Онтология образовательного выбора v4.0</title>
<style>
:root{--bg:#f8f8f8;--fg:#101010;--card:#fff;--gold:#c0a870;--mut:#6b6b6b;--line:#e2e0da}
@media(prefers-color-scheme:dark){:root{--bg:#101010;--fg:#f2f2f2;--card:#1b1b1b;--mut:#a0a0a0;--line:#333}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;padding:16px;max-width:1100px;margin:auto}
h1{font-size:20px;margin:0 0 4px}p.s{color:var(--mut);margin:0 0 12px}
input{width:100%;box-sizing:border-box;padding:10px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);font-size:15px}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;margin:8px 0;padding:6px 10px}
details details{margin:6px 0 6px 10px}summary{cursor:pointer;font-weight:600}
.g{color:var(--gold);font-weight:700}.m{color:var(--mut);font-weight:400;font-size:13px}
.leaf{padding:6px 0;border-top:1px solid var(--line)}.leaf .n{font-weight:600}
.heat{display:flex;gap:2px;margin-top:4px;flex-wrap:wrap}.heat span{width:38px;text-align:center;font-size:11px;padding:2px 0;border-radius:3px;color:#111}
.tag{font-size:12px;border:1px solid var(--gold);border-radius:10px;padding:0 6px;margin-left:6px}
.hide{display:none}
</style></head><body>
<h1>Глобальная онтология образовательного выбора v4.0</h1>
<p class="s">8 доменов, 20 ветвей, 96 листьев. Тепловая полоса — фраз листа по 14 рынкам-источникам (RU, US, FR, UK, DE, IT, AU, ES, CN, HK, AE, SG, CA, CH). Проект на проверку, разметка не независимая.</p>
<input id="q" placeholder="Поиск по листьям и ветвям">
<div id="t"></div>
<script>
const D=__DATA__;const sc=D.sc,mk=D.mk,mat=D.mat;
function col(n){if(!n)return '#eee';const k=Math.min(1,Math.log10(n+1)/4);const a=Math.round(255-k*95),b=Math.round(255-k*150);return `rgb(${a},${Math.round(230-k*60)},${b})`}
const t=document.getElementById('t');
function render(f){f=(f||'').toLowerCase();let h='';
for(const dm of sc.domains){let bh='';
for(const b of sc.branches.filter(x=>x.domain===dm.id)){let lh='';
const bm=(b.name+' '+b.act).toLowerCase().includes(f);
for(const l of sc.leaves.filter(x=>x.branch===b.id)){
if(f&&!bm&&!(l.name+' '+l.need).toLowerCase().includes(f)&&!l.id.toLowerCase().includes(f))continue;
const m=mat[l.id]||{};
lh+=`<div class="leaf"><span class="g">${l.id}</span> <span class="n">${l.name}</span><span class="tag">${l.class||'-'}</span><div class="m">${l.need} Из v3.0: ${l.from_v3.join(', ')}. Фраз: ${l.phrases.toLocaleString('ru')}, рынков: ${l.markets_ge3}.</div><div class="heat">${mk.map(r=>`<span style="background:${col(m[r])}" title="${r}: ${m[r]||0}">${r}</span>`).join('')}</div></div>`}
if(lh)bh+=`<details ${f?'open':''}><summary><span class="g">${b.id}</span> ${b.name} <span class="m">· фраз ${b.phrases.toLocaleString('ru')}, рынков ≥30 фраз: ${b.markets_ge30}/14</span></summary><div class="m">${b.act}</div>${lh}</details>`}
if(bh)h+=`<details ${f?'open':''}><summary>Домен ${dm.id}. ${dm.name} <span class="m">· ${dm.verbs.join('; ')}</span></summary><div class="m">${dm.desc}</div>${bh}</details>`}
t.innerHTML=h||'<p class="m">Ничего не найдено</p>'}
render('');document.getElementById('q').addEventListener('input',e=>render(e.target.value));
</script></body></html>"""
open(sys.argv[3], 'w').write(page.replace('__DATA__', J))
print('ok', len(page) // 1024, 'КБ')
