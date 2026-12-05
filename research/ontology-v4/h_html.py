import json, pandas as pd
H = json.load(open("html_data.json")); D = H["D"]; T = H["T"]
sch = json.load(open("/home/user/max/data/ontology-v4/ontology_v4_schema.json")); st = {l["id"]: l["status"] for l in sch["leaves"]}; ty = {l["id"]: l["type"] for l in sch["leaves"]}
al = pd.read_csv("/home/user/max/data/ontology-v4/agent_labels_train.csv").fillna("")
rec = [[r.id, r.country, r.phrase, r.leaf, r.secondary, r.conf, r.rule] for r in al.itertuples()]
leaves = [{"id": l["id"], "b": l["branch"], "n": l["name"], "d": l["definition"], "bd": l["boundary"], "t": ty[l["id"]], "s": st[l["id"]], "o": l["obs"], "sa": round(l["share_all"], 5), "bal": round(l["bal"] if "bal" in l else 0, 5),
           "cp": l["countries_present"], "cl": l["clusters"], "ag": l["agent_n"], "bc": l["by_country"], "ex": l["examples"][:8], "ce": l["country_examples"]} for l in D["leaves"]]
share = pd.read_csv("/tmp/claude-0/-home-user-max/e19f5360-055f-58d1-90c9-77c90b587161/scratchpad/o3/leaf_by_country_share.csv", index_col=0)
for l in leaves: l["bal"] = round(float(share.loc[l["id"]].mean()), 5)
data = {"leaves": leaves, "branches": D["branches"], "types": {c: n for c, n, p in T}, "ctry": D["ctry"], "audit": D["ac3"], "rec": rec, "extra": dict(json.load(open("tree_v1.json"))["extra"])}
js = json.dumps(data, ensure_ascii=False, default=float).replace("</", "<\\/")
html = r'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Онтология образовательного выбора V4</title>
<style>
:root{--bg:#f8f8f8;--card:#fff;--ink:#101010;--mut:#5f5f5f;--line:#e0e0e0;--gold:#c0a870;--goldd:#8f7640;--goldl:#ede3cc;--warn:#b5651d}
@media (prefers-color-scheme:dark){:root{--bg:#141414;--card:#1d1d1d;--ink:#f1f1f1;--mut:#a5a5a5;--line:#333;--gold:#c0a870;--goldd:#d6bd85;--goldl:#2c261a;--warn:#e0a060}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 -apple-system,Segoe UI,Roboto,DejaVu Sans,sans-serif}
header{padding:14px 16px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center}
h1{font-size:17px;margin:0}.sub{color:var(--mut);font-size:12px}
main{display:grid;grid-template-columns:minmax(280px,380px) 1fr;gap:0;min-height:calc(100vh - 60px)}
@media(max-width:800px){main{grid-template-columns:1fr}}
#left{border-right:1px solid var(--line);padding:12px;overflow:auto;max-height:calc(100vh - 60px)}@media(max-width:800px){#left{max-height:none;border-right:0}}
#right{padding:16px;overflow:auto}
input,select{width:100%;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);font:inherit}
.b{margin-top:8px}.bh{cursor:pointer;font-weight:600;padding:6px 4px;display:flex;gap:6px;align-items:center}.bh:before{content:"▸";color:var(--goldd)}.b.open>.bh:before{content:"▾"}
.bh small{margin-left:auto;color:var(--mut);font-weight:400}
.ls{display:none;margin-left:14px}.b.open .ls{display:block}
.l{padding:5px 6px;border-radius:5px;cursor:pointer;display:flex;gap:6px}.l:hover{background:var(--goldl)}.l.sel{background:var(--goldl);outline:1px solid var(--gold)}.l .c{color:var(--goldd);min-width:52px;font-variant-numeric:tabular-nums}.l.weak .n{color:var(--warn)}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;margin-bottom:14px}
h2{font-size:16px;margin:0 0 6px}h3{font-size:13px;margin:12px 0 6px;color:var(--goldd);text-transform:uppercase;letter-spacing:.04em}
.kv{display:flex;flex-wrap:wrap;gap:6px 18px;color:var(--mut);font-size:12px}.kv b{color:var(--ink)}
.tag{display:inline-block;border:1px solid var(--gold);color:var(--goldd);border-radius:10px;padding:0 8px;font-size:11px;margin-right:4px}.tag.w{border-color:var(--warn);color:var(--warn)}
.bar{display:grid;grid-template-columns:34px 1fr 52px;gap:6px;align-items:center;font-size:12px;margin:2px 0}.bar i{display:block;height:8px;background:var(--gold);border-radius:3px}
table{border-collapse:collapse;width:100%;font-size:12px}th,td{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{color:var(--mut);font-weight:600}
tr.hit{background:var(--goldl)}.rid{color:var(--mut);font-variant-numeric:tabular-nums}
.hits .h{padding:4px 6px;border-radius:5px;cursor:pointer;font-size:12px}.hits .h:hover{background:var(--goldl)}.hits .h span{color:var(--mut)}
.note{color:var(--mut);font-size:12px}.btn{cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 10px;border-radius:6px;font:inherit;font-size:12px}
</style></head><body>
<header><div><h1>Онтология образовательного выбора V4</h1><div class="sub">14 ветвей, 70 листьев, выведено из объединённой английской семантики 14 стран · версия 4.0 · 2026-12-04</div></div>
<div class="sub" id="audit"></div></header>
<main><div id="left"><input id="q" placeholder="Поиск: лист, определение, фраза, номер записи (t00123)"><div class="note" style="margin:6px 0">Раскрывайте ветви; поиск ищет по листьям и 14 000 размеченным фразам.</div>
<div id="hits" class="hits"></div><div id="tree"></div></div><div id="right"><div class="card"><h2>Как читать</h2><p class="note">Лист — это задача: что человек хочет получить в ответ, независимо от страны. Страна, ступень, язык, формат — признаки записи, не листья. «Наблюдений» — сумма появлений фраз в выгрузках (Россия даёт 64 %), поэтому для сравнения стран смотрите долю внутри страны и среднее по странам (bal). Точность разметки: слепая выборка, лист — <span id="a1"></span>, ветвь — <span id="a2"></span>, верный лист в топ‑3 — <span id="a3"></span>; эталон не человеческий, цифры — верхняя граница.</p></div><div id="detail"></div></div></main>
<script>
const DATA=__DATA__;
const L=DATA.leaves,B=DATA.branches,REC=DATA.rec;const $=s=>document.querySelector(s);
const fm=(x,d=1)=>(x*100).toFixed(d).replace('.',',')+' %',nf=x=>Math.round(x).toLocaleString('ru');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
$('#a1').textContent=fm(DATA.audit.leaf);$('#a2').textContent=fm(DATA.audit.branch);$('#a3').textContent=fm(DATA.audit.top3);$('#audit').textContent='слепая проверка: '+DATA.audit.n+' фраз';
const byLeaf={};REC.forEach(r=>{(byLeaf[r[3]]=byLeaf[r[3]]||[]).push(r)});
function buildTree(filter){const t=$('#tree');t.innerHTML='';B.forEach(b=>{const ls=L.filter(l=>l.b===b.id&&(!filter||filter(l)));if(!ls.length)return;
const e=document.createElement('div');e.className='b'+(filter?' open':'');e.innerHTML='<div class="bh"><span>'+b.id+' '+esc(b.name)+'</span><small>'+fm(b.obs/DATA.leaves.reduce((a,l)=>a+l.o,0),1)+'</small></div><div class="ls"></div>';
e.querySelector('.bh').onclick=()=>e.classList.toggle('open');const box=e.querySelector('.ls');
ls.forEach(l=>{const d=document.createElement('div');d.className='l'+(l.s==='weak_support'?' weak':'');d.dataset.id=l.id;d.innerHTML='<span class="c">'+l.id+'</span><span class="n">'+esc(l.n)+'</span>';d.onclick=()=>show(l.id);box.appendChild(d)});t.appendChild(e)});}
function show(id,focusRec){const l=L.find(x=>x.id===id);if(!l)return;document.querySelectorAll('.l').forEach(e=>e.classList.toggle('sel',e.dataset.id===id));
const bo=document.querySelector('.l[data-id="'+id+'"]');if(bo){bo.closest('.b').classList.add('open')}
const ct=Object.entries(l.bc).sort((a,b)=>b[1]-a[1]);const mx=Math.max(...ct.map(x=>x[1]),0.01);
let h='<div class="card"><h2>'+l.id+' · '+esc(l.n)+'</h2><div><span class="tag">'+esc(DATA.types[l.t]||l.t)+' ('+l.t+')</span>'+(l.s==='weak_support'?'<span class="tag w">слабая опора: менее 10 стран</span>':'<span class="tag">active</span>')+'</div>';
h+='<p><b>Ответ:</b> '+esc(l.d)+'</p>'+(l.bd?'<p><b>Граница:</b> '+esc(l.bd)+'</p>':'');
h+='<div class="kv"><span>Наблюдений: <b>'+nf(l.o)+'</b></span><span>Доля корпуса: <b>'+fm(l.sa,2)+'</b></span><span>Среднее по странам (bal): <b>'+fm(l.bal,2)+'</b></span><span>Стран с ≥5 наблюдений: <b>'+l.cp+' из 14</b></span><span>Кластеров-источников: <b>'+l.cl+'</b></span><span>Размечено агентом: <b>'+l.ag+'</b></span></div>';
h+='<h3>Доля листа в наблюдениях страны</h3>'+ct.map(([c,v])=>'<div class="bar"><span>'+c+'</span><i style="width:'+(v/mx*100)+'%"></i><span>'+v.toFixed(2).replace('.',',')+' %</span></div>').join('');
h+='<h3>Примеры (номер интента в markup_intents.parquet)</h3>'+l.ex.map(e=>'<div>'+esc(e[1])+' <span class="rid">#'+e[0]+'</span></div>').join('');
if(l.ce.length)h+='<h3>Примеры по странам</h3>'+l.ce.map(e=>'<div><b>'+e[0]+'</b> · '+esc(e[2])+' <span class="rid">#'+e[1]+'</span></div>').join('');
h+='</div><div class="card"><h3>Записи разметки агента ('+(byLeaf[id]||[]).length+')</h3><div style="max-width:200px;margin-bottom:8px"><select id="cf"><option value="">все страны</option>'+DATA.ctry.map(c=>'<option>'+c.r+'</option>').join('')+'</select></div><div id="rt"></div></div>';
$('#detail').innerHTML=h;const draw=()=>{const f=$('#cf').value;let rs=(byLeaf[id]||[]).filter(r=>!f||r[1]===f);const foc=focusRec;if(foc){const i=rs.findIndex(r=>r[0]===foc);if(i>20){const x=rs.splice(i,1)[0];rs.unshift(x)}}
$('#rt').innerHTML='<table><tr><th>ID</th><th>Страна</th><th>Фраза</th><th>Допы</th><th>Увер.</th><th>Правило</th></tr>'+rs.slice(0,150).map(r=>'<tr id="r'+r[0]+'" class="'+(r[0]===foc?'hit':'')+'"><td class="rid">'+r[0]+'</td><td>'+r[1]+'</td><td>'+esc(r[2])+'</td><td>'+(r[4]==='-'?'':esc(r[4]))+'</td><td>'+r[5]+'</td><td>'+esc(r[6])+'</td></tr>').join('')+'</table>'+(rs.length>150?'<div class="note">Показано 150 из '+rs.length+'; сузьте по стране.</div>':'');
if(foc){const e=document.getElementById('r'+foc);if(e)e.scrollIntoView({block:'center'})}};$('#cf').onchange=()=>draw();draw();if(!focusRec)window.scrollTo(0,0)}
$('#q').oninput=e=>{const q=e.target.value.trim().toLowerCase();const hits=$('#hits');hits.innerHTML='';if(!q){buildTree();return}
buildTree(l=>(l.id+' '+l.n+' '+l.d+' '+l.bd).toLowerCase().includes(q));
const rh=REC.filter(r=>r[0].toLowerCase()===q||r[2].toLowerCase().includes(q)).slice(0,40);
if(rh.length){hits.innerHTML='<h3>Записи ('+rh.length+(rh.length===40?'+':'')+')</h3>'+rh.map(r=>'<div class="h" data-id="'+r[0]+'" data-leaf="'+r[3]+'">'+esc(r[2])+' <span>'+r[1]+' · '+r[3]+'</span></div>').join('');
hits.querySelectorAll('.h').forEach(x=>x.onclick=()=>{const lf=x.dataset.leaf;if(lf.startsWith('W'))show(lf,x.dataset.id);else{$('#detail').innerHTML='<div class="card"><h2>'+lf+'</h2><p>'+esc(DATA.extra[lf]||'')+'</p><p class="note">Запись '+x.dataset.id+': вне дерева.</p></div>'}})}};
buildTree();show('W04.03');
</script></body></html>'''.replace("__DATA__", js)
open("/home/user/max/docs/html/ontology-v4.html", "w", encoding="utf-8").write(html); print(len(html) // 1024, "КБ")
