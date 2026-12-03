"""Интерактивная карта. python3 -I build_html.py <schema.json> <out.html>"""
import sys, json
S = json.load(open(sys.argv[1]))
slim = dict(version=S['version'], date=S['date'], coverage={k: S['coverage'][k] for k in ('observations', 'unique_phrases', 'sources_processed', 'unprocessed_data_files')},
            control=S['control'], branches=[], outcomes=S['outcomes'], types=S['types'], primitives=S['primitives'], transitions=S['transitions'], lifecycles=S['lifecycles'])
for b in S['branches']:
    slim['branches'].append(dict(id=b['id'], title=b['title'], q=b['q'], n=b['count_observations'], p=b['count_phrases'], leaves=[
        dict(id=l['id'], title=l['title'], spec=l['spec'], boundary=l['boundary'], q=l['q'], t=l['t'], n=l['count_observations'], p=l['count_phrases'],
             ex=[dict(t=e['text'], o=e['obs_id'], v=e['volume'], m=e['market']) for e in l['examples']], mk=l['top_markets']) for l in b['leaves']]))
for o in slim['outcomes']:
    o['examples'] = [dict(t=e['text'], o=e['obs_id'], v=e['volume'], m=e['market']) for e in o['examples']]
HTML = r'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Глобальная онтология v3.0</title>
<style>
:root{--bg:#f8f8f8;--fg:#101010;--mut:#6b6b6b;--card:#fff;--line:#e2e2e2;--gold:#c0a870;--hi:#fff3cf}
@media (prefers-color-scheme:dark){:root{--bg:#101010;--fg:#f0f0f0;--mut:#9a9a9a;--card:#1a1a1a;--line:#333;--hi:#4a3f1c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
header{padding:20px 16px 8px;max-width:1100px;margin:auto}h1{margin:0 0 4px;font-size:22px}.sub{color:var(--mut);font-size:13px}
.bar{position:sticky;top:0;background:var(--bg);padding:10px 16px;border-bottom:1px solid var(--line);z-index:5}
.bar div{max-width:1100px;margin:auto;display:flex;gap:8px;flex-wrap:wrap}
input,select,button{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
input{flex:1;min-width:200px}button{cursor:pointer}main{max-width:1100px;margin:auto;padding:12px 16px 60px}
details{background:var(--card);border:1px solid var(--line);border-radius:8px;margin:8px 0}
summary{cursor:pointer;padding:10px 12px;font-weight:600;list-style:none}summary::-webkit-details-marker{display:none}
summary:before{content:"▸";color:var(--gold);margin-right:8px}details[open]>summary:before{content:"▾"}
.cnt{float:right;color:var(--mut);font-weight:400;font-size:13px}.leaf{border-top:1px solid var(--line);padding:8px 12px 10px 24px}
.id{color:var(--gold);font-weight:600;margin-right:6px}.spec{color:var(--mut);font-size:13px}.bd{font-size:13px;margin:4px 0}
.ex{font-size:13px;margin:2px 0}.ex code{background:var(--bg);padding:1px 5px;border-radius:4px}mark{background:var(--hi);color:inherit}
h2{font-size:17px;margin:22px 0 6px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
.tag{font-size:11px;border:1px solid var(--line);border-radius:10px;padding:0 6px;color:var(--mut);margin-left:4px}
@media(max-width:600px){.cnt{float:none;display:block}}
</style></head><body>
<header><h1>Глобальная онтология образовательного выбора v3.0</h1><div class="sub" id="meta"></div></header>
<div class="bar"><div><input id="q" type="search" placeholder="Поиск: лист, определение, пример фразы, номер наблюдения (S012/345)"><select id="m"><option value="">Все рынки</option></select>
<button id="exp">Раскрыть все</button><button id="col">Свернуть</button></div></div>
<main><div id="tree"></div><h2>Исходы вне дерева</h2><div id="out"></div>
<h2>Первоосновы</h2><div id="prim"></div><h2>Дерево типов</h2><div id="types"></div><h2>Жизненные циклы и переходы</h2><div id="dyn"></div></main>
<script>
const D=__DATA__;
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const nf=n=>n.toLocaleString('ru-RU');
$('#meta').textContent=`версия ${D.version} · ${D.date} · ${nf(D.coverage.observations)} наблюдений · ${nf(D.coverage.unique_phrases)} фраз · выгрузок ${D.coverage.sources_processed} (не обработано файлов: ${D.coverage.unprocessed_data_files}) · точность по выборке ${(D.control.strict*100).toFixed(0)}% точно, ${(D.control.lenient*100).toFixed(0)}% допустимо`;
const mk=new Set();D.branches.forEach(b=>b.leaves.forEach(l=>Object.keys(l.mk).forEach(k=>mk.add(k))));[...mk].sort().forEach(k=>$('#m').insertAdjacentHTML('beforeend',`<option>${k}</option>`));
function hl(s,t){s=esc(s);if(!t)return s;const r=new RegExp('('+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig');return s.replace(r,'<mark>$1</mark>')}
function render(){
 const t=$('#q').value.trim(),mkt=$('#m').value;let html='',shown=0;
 for(const b of D.branches){let lh='',hit=0;
  for(const l of b.leaves){
   if(mkt&&!l.mk[mkt])continue;
   const blob=(l.id+' '+l.title+' '+l.spec+' '+l.boundary+' '+l.ex.map(e=>e.t+' '+e.o).join(' ')).toLowerCase();
   if(t&&!blob.includes(t.toLowerCase()))continue;hit++;
   lh+=`<div class="leaf"><div><span class="id">${l.id}</span>${hl(l.title,t)}<span class="cnt">${nf(l.p)} фраз · ${nf(l.n)} набл.</span></div>
   <div class="spec">${hl(l.spec,t)}</div>${l.boundary?`<div class="bd"><b>Граница:</b> ${hl(l.boundary,t)}</div>`:''}
   <div class="spec">Q ${l.q} · T ${l.t}${Object.keys(l.mk).length?' · рынки: '+Object.entries(l.mk).map(([k,v])=>k+' '+nf(v)).join(', '):''}</div>
   ${l.ex.map(e=>`<div class="ex"><code>${hl(e.t,t)}</code> <span class="tag">${e.o}</span><span class="tag">${e.m||'—'}</span><span class="tag">${nf(e.v)}</span></div>`).join('')}</div>`;}
  if(hit){shown+=hit;html+=`<details ${t||mkt?'open':''}><summary>${b.id} · ${b.title}<span class="cnt">${hit}/${b.leaves.length} листьев · ${nf(b.n)} набл.</span></summary>${lh}</details>`}}
 $('#tree').innerHTML=html||'<p>Ничего не найдено.</p>';}
$('#q').addEventListener('input',render);$('#m').addEventListener('change',render);
$('#exp').onclick=()=>document.querySelectorAll('#tree details').forEach(d=>d.open=true);
$('#col').onclick=()=>document.querySelectorAll('#tree details').forEach(d=>d.open=false);
render();
$('#out').innerHTML=D.outcomes.map(o=>`<details><summary>${o.id} · ${esc(o.title)}<span class="cnt">${nf(o.count_phrases)} фраз · ${nf(o.count_observations)} набл.</span></summary><div class="leaf"><div class="spec">${esc(o.definition)}</div>${o.examples.map(e=>`<div class="ex"><code>${esc(e.t)}</code> <span class="tag">${e.o}</span></div>`).join('')}</div></details>`).join('');
$('#prim').innerHTML='<table>'+D.primitives.map(p=>`<tr><th>${p.name}</th><td>${esc(p.distinguishes)}</td><td>${esc(p.loss)}</td></tr>`).join('')+'</table>';
$('#types').innerHTML='<table>'+D.types.map(t=>`<tr><td>${t.id}</td><td style="padding-left:${t.parent?24:8}px">${t.parent?'':'<b>'}${esc(t.name)}${t.parent?'':'</b>'}</td><td>${esc(t.definition)}</td></tr>`).join('')+'</table>';
$('#dyn').innerHTML='<table>'+D.lifecycles.map(l=>`<tr><th>${l.object}</th><td>${esc(l.sequence)}</td><td>${esc(l.branches)}</td></tr>`).join('')+'</table><br><table><tr><th>Состояние</th><th>Событие</th><th>Условие</th><th>Новое состояние</th><th>Статус</th></tr>'+D.transitions.map(t=>`<tr><td>${esc(t.state)}</td><td>${esc(t.event)}</td><td>${esc(t.condition)}</td><td>${esc(t.next)}</td><td>${t.status}</td></tr>`).join('')+'</table>';
</script></body></html>'''
open(sys.argv[2], 'w', encoding='utf8').write(HTML.replace('__DATA__', json.dumps(slim, ensure_ascii=False)))
print('ok', len(HTML))
