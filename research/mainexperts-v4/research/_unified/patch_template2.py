"""Правки интерфейса единого обозревателя по результатам независимой проверки (применяются к unified_template.html)."""
s=open('unified_template.html',encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:80],s.count(a))
    s=s.replace(a,b)
rep('table{width:100%;border-collapse:collapse;','.tw{overflow-x:auto}table{width:100%;border-collapse:collapse;')
rep('nav button.on,.chip.on{background:#101010;color:#c0a870;border-color:#101010}','nav button.on,.chip.on{background:#101010;color:#c0a870;border-color:#101010}\n@media (prefers-color-scheme:dark){nav button.on,.chip.on,.seg button.on{background:#c0a870;color:#101010;border-color:#c0a870}}\n.click:focus-visible,figure:focus-visible{outline:2px solid #c0a870;outline-offset:-2px}\nth.n{text-align:right}')
rep('function tbl(heads,rows,note){return `<table>','function tbl(heads,rows,note){return `<div class="tw"><table>')
rep('${rows.join("")}</tbody></table>`+(note||"")}','${rows.join("")}</tbody></table></div>`+(note||"")}')
rep('const TR={original_english:"исходно английский",translated:"переведён",not_translated:"не переведён"};','const TR={original_english:"исходно английский",translated:"переведён",unchanged_term:"оставлен без изменений (имя или термин)",not_translated:"не переведён"};')
rep('und:"не определён"};','und:"не определён",hi:"хинди",th:"тайский",uk:"украинский",kk:"казахский",fa:"персидский",he:"иврит",bn:"бенгальский",ms:"малайский",ro:"румынский",cs:"чешский",sv:"шведский",da:"датский",fi:"финский",el:"греческий",hu:"венгерский",no:"норвежский"};')
rep('${sel("qlang","Язык исходного запроса",[["","Все"],...D.langV.map(v=>[v,LANG[v]||v])],S.qlang)}','${sel("qlang","Язык исходного запроса",[["","Все"],...D.langV.map(v=>[v,LANG[v]||v]).sort((a,b)=>a[1].localeCompare(b[1],"ru"))],S.qlang)}')
rep('document.getElementById("sub").textContent=`${num(N)} уникальных запросов · ','document.getElementById("sub").textContent=`${num(N)} запросов (фраза × рынок × поисковик; различных фраз ${num(new Set(D.orig).size)}) · ')
rep('["present","Есть оценка"],["missing","Без оценки"]],S.est)','["present","Есть оценка (включая 0)"],["positive","Только ненулевая"],["zero","Нулевая оценка"],["missing","Без оценки (пропуск)"]],S.est)')
rep('if(S.est==="missing"&&v!==null)continue;','if(S.est==="missing"&&v!==null)continue;\n    if(S.est==="positive"&&!(v>0))continue;\n    if(S.est==="zero"&&v!==0)continue;')
rep('if(hasW&&!lowTxt(i,en).includes(w)&&!(en?false:lowTxt(i,true).includes(w)))continue;','if(hasW&&!lowTxt(i,false).includes(w)&&!lowTxt(i,true).includes(w))continue;')
rep('inp("words","Поиск по тексту",S.words,S.lang==="en"?"e.g. student visa":"например, общежитие")','inp("words","Поиск по тексту (оригинал и English)",S.words,"student visa · общежитие")')
rep('''  for(let k=0;k<NL;k++){const q=D.lq[k];if(!f.qok[q]||!S.points.has(D.lp[k])||D.g[q]<0)continue;gm.get(D.g[q])?.pts.add(D.lp[k])}''','''  const cl=S.cluster===""?-1:Number(S.cluster), it=S.intent===""?-1:Number(S.intent), lv=S.level===""?-1:Number(S.level);
  for(let k=0;k<NL;k++){const q=D.lq[k];if(!f.qok[q]||!S.points.has(D.lp[k])||D.g[q]<0)continue;if(cl>=0&&D.lc[k]!==cl)continue;if(it>=0&&D.li[k]!==it)continue;if(lv>=0&&D.ld[k]!==lv)continue;gm.get(D.g[q])?.pts.add(D.lp[k])}''')
rep('rows.sort((a,b)=>S.sort==="asc"?a.sum-b.sum:b.sum-a.sum);','rows.sort((a,b)=>{if(!a.withSum!==!b.withSum)return a.withSum?-1:1;return S.sort==="asc"?a.sum-b.sum:(b.sum-a.sum||b.n-a.n)});')
rep('<th>Интент-группа (English)</th><th>Точки</th>','<th>Интент-группа (English)</th><th>Кластер · намерение</th><th>Точки</th>')
rep('<tr class="click" data-g="${e.g}"><td>${esc(D.gTitle[e.g])}</td>','<tr class="click" tabindex="0" data-g="${e.g}"><td>${esc(D.gTitle[e.g])}</td><td><small>${esc((D.gBucket[e.g]||"").replace("|"," · "))}</small></td>')
rep('Object.assign(S,{market:"*",engine:"",metric:"",est:"",vmin:"",vmax:"",sort:"desc",cluster:"",intent:"",level:"",qlang:"",tr:"",words:"",page:1,gpage:1});render();return}','Object.assign(S,{market:"*",engine:"",metric:"",est:"",vmin:"",vmax:"",sort:"desc",cluster:"",intent:"",level:"",qlang:"",tr:"",words:"",page:1,gpage:1,xp:1,xw:"",xstatus:"",xmon:"",xscope:"",xver:"",lang:"orig",sumMetric:"ahrefs_volume",sumEngine:"Google",points:new Set(D.pointNames.map((_,i)=>i))});render();return}')
rep('function viewQueries(f){','function empty(msg){return `<div class="panel">${msg||"По этим условиям совпадений нет. Измените запрос или сбросьте фильтры."}</div>`}\nfunction viewQueries(f){')
rep('''  return `<div class="head"><span role="status">Совпадений · ${num(idx.length)}</span>${pager(idx.length,S.page,"q")}</div>`+(bad?''','''  if(!idx.length)return `<div class="head"><span role="status">Совпадений · 0</span></div>`+empty(bad?"Минимальная частотность должна быть не выше максимальной.":S.points.size?null:"Не выбрана ни одна точка.");
  return `<div class="head"><span role="status">Совпадений · ${num(idx.length)}</span>${pager(idx.length,S.page,"q")}</div>`+(bad?''')
rep('''  const start=(S.gpage-1)*PER, page=rows.slice(start,start+PER);
  const ctl=''','''  const start=(S.gpage-1)*PER, page=rows.slice(start,start+PER);
  if(!rows.length)return `<div class="head"><span role="status">Групп · 0</span></div>`+empty(S.points.size?null:"Не выбрана ни одна точка.");
  const ctl=''')
rep('function pg(total,key){','function pg(total,key){if(!total)return `<div class="head"><span role="status">Записей · 0</span></div>`+empty(S.points.size?null:"Не выбрана ни одна точка.");')
# overview
a=s.index('function viewOverview(){'); b=s.index('function viewProjects(){')
s=s[:a]+'''function viewOverview(){
  const keys=D.pointNames.map(()=>new Set()),dd=D.pointNames.map(()=>[0,0,0]);
  for(let k=0;k<NL;k++){keys[D.lp[k]].add(D.lq[k]);if(D.ld[k]>=0)dd[D.lp[k]][D.ld[k]]++}
  const cnt=(arr,i)=>arr.reduce((n,r)=>n+(r[0]===i),0);
  const rows=D.pointNames.map((n,i)=>{if(!S.points.has(i))return "";const p=X.points[i],st=X.stats[p]||{};
    const pj=X.projects.filter(r=>r[0]===i),withKeys=pj.filter(r=>r[8]>0).length;
    return `<tr><td>${esc(n)}</td><td class="n">${num(keys[i].size)}</td><td class="n">${num(dd[i][0])} / ${num(dd[i][1])} / ${num(dd[i][2])}</td><td class="n">${num(withKeys)} / ${num(pj.length)}</td><td class="n">${num(cnt(X.routes,i))}</td><td class="n">${num(cnt(X.steps,i))}</td><td class="n">${num(cnt(X.shots,i))}</td><td class="n">${st.reader_attempts?num(st.reader_readable)+" / "+num(st.reader_attempts):"не фиксировалось"}</td><td><button class="chip" data-only="${i}">Только эта точка</button></td></tr>`});
  return `<p class="note">Итоги исследований по точкам. Принятые ключи: D1 / D2 / D3 (связей запрос × точка). Один запрос может относиться к нескольким точкам, поэтому суммы по точкам больше числа уникальных запросов (${num(N)}). Фильтры запросов (рынок, язык, оценка и другие) действуют на вкладках «Запросы» и «Интент-группы».</p>`+tbl(["Точка","Принятые ключи","D1 / D2 / D3","Проекты с ключами / в реестре","Маршруты","Шаги","Скриншоты","Страниц прочитано / просмотрено",""],rows);
}
'''+s[b:]
# убрать вторую заметку в панели фильтров
i=s.index('+(S.view==="overview"?"<p class='); j=s.index(':"");',i)+len(':"");')
s=s[:i]+';'+s[j:]
rep('<td>${esc(r[3])}</td><td><small>${esc(r[4])}</small></td><td class="n">${num(r[5])}</td><td class="n">${num(r[8])}</td>','<td>${esc(r[3].startsWith("unresolved-sha")?"не установлен (общий массив под разными именами)":r[3])}</td><td><small>${esc(r[4])}</small></td><td class="n">${num(r[5])}</td><td class="n">${num(r[8])}</td>')
rep('if(S.view==="sources")extra=sel("xstatus","Статус выгрузки",opt(X.sources.map(r=>r[3]),"Все"),S.xstatus);','if(S.view==="sources")extra=sel("xstatus","Статус выгрузки",opt(X.sources.map(r=>r[3]),"Все"),S.xstatus)+sel("xver","Показывать",[["","Только выгрузки с принятыми ключами"],["all","Все выгрузки корпуса"]],S.xver);')
rep('let rows=X.sources.filter(r=>S.points.has(r[0])&&(!S.xstatus||r[3]===S.xstatus)&&hit(','let rows=X.sources.filter(r=>S.points.has(r[0])&&(S.xver==="all"||r[4]>0)&&(!S.xstatus||r[3]===S.xstatus)&&hit(')
rep('"Файл выгрузки","Папка","Домен","Статус","Строк","Ключей","Наблюдений"','"Файл выгрузки","Регион папки","Домен","Статус","Строк","Ключей","Наблюдений"')
rep('const ptShort=','''const MECH={none_observed:"Без зафиксированной цены или оплаты",public_answer:"Публичный ответ",free_result_observed:"Бесплатная выдача наблюдалась",official_free_channel:"Официальный бесплатный канал",public_referral:"Публичный переход",official_paid_operation:"Официальный внешний сбор",checkout_observed:"Экран оформления наблюдался",priced_precondition:"Цена опубликована, оплата не наблюдалась",priced_lead:"Цена и контакт",adjacent_monetization:"Оплата смежной услуги",adjacent_content:"Смежная задача",partner_lead:"Партнёрский переход",public_lead:"Публичная заявка или контакт",access_limited:"Доступ ограничен",registration_gate:"Требуется вход",buy_cta_only:"Кнопка покупки без оформления",institutional_paid:"Платит организация"};
const SCOPE={exact_included_url:"Точный URL принятого наблюдения",external_benchmark:"Внешний пример",additional_route_of_corpus_project:"Другой адрес проекта корпуса",adjacent_or_excluded:"Смежный или исключённый маршрут",other_observed_route:"Отдельная проверка"};
const mech=v=>MECH[v]||v, scope=v=>SCOPE[v]||v;
const cut=(t,n)=>{t=String(t||"");return t.length>n?esc(t.slice(0,n).replace(/\\s+\\S*$/,""))+"…":esc(t)};
const CN=Object.fromEntries(D.clusters);
const ptShort=''')
rep('extra=sel("xmon","Механизм монетизации",opt(X.routes.map(r=>r[13]),"Все"),S.xmon,true)+sel("xscope","Связь с корпусом",opt(X.routes.map(r=>r[5]),"Все"),S.xscope)','extra=sel("xmon","Механизм монетизации",opt(X.routes.map(r=>r[13]),"Все").map(([v,t])=>[v,v?mech(v):t]),S.xmon,true)+sel("xscope","Связь с корпусом",opt(X.routes.map(r=>r[5]),"Все").map(([v,t])=>[v,v?scope(v):t]),S.xscope)')
rep('<td><small>${esc(r[10].slice(0,160))}</small></td><td><small>${esc(r[11].slice(0,120))}${r[12]?"<br><b>"+esc(r[12].slice(0,60))+"</b>":""}</small></td><td><small>${esc(r[13])}</small></td>','<td><small>${cut(r[10],160)}</small></td><td><small>${cut(r[11],120)}${r[12]?"<br><b>"+cut(r[12],60)+"</b>":""}</small></td><td><small>${esc(mech(r[13]))}</small></td>')
rep('<tr class="click" data-route="${i}">','<tr class="click" tabindex="0" data-route="${i}">')
rep('<tr class="click" data-q="${i}">','<tr class="click" tabindex="0" data-q="${i}">')
rep('${f("Связь с корпусом",esc(r[5]))}','${f("Связь с корпусом",esc(scope(r[5])))}')
rep('${f("Механизм",esc(r[13]))}','${f("Механизм",esc(mech(r[13]))+" <small>("+esc(r[13])+")</small>")}')
rep('${f("Кластеры",esc(r[19]))}','${f("Кластеры",esc((r[19]||"").split("|").filter(Boolean).map(k=>k+(CN[k]?" · "+CN[k]:"")).join("; ")))}')
rep('const rows=X.shots.map((r,i)=>[r,i]).filter(([r])=>S.points.has(r[0])&&hit([r[1],r[2],r[4],r[8]],w));','const rows=X.shots.map((r,i)=>[r,i]).filter(([r])=>!r[10]&&S.points.has(r[0])&&hit([r[1],r[2],r[4],r[8],domOf(r[4])],w));')
rep('function viewGallery(){','const domOf=u=>{try{return new URL(u).hostname.replace(/^www\\./,"")}catch(e){return ""}};\nfunction viewGallery(){')
rep('<figcaption><b>${ptShort(r[0])}</b> · ${esc(r[2])}<br><small>${esc(r[8].slice(0,110))}</small></figcaption></figure>`).join("")+`</div>`;','<figcaption><b>${ptShort(r[0])}</b> · ${esc(domOf(r[4])||r[2])}<br><small>${esc(r[2])}</small></figcaption></figure>`).join("")+`</div><p class="note">Кадры, на которых страница не отрисовалась (полностью пустые), скрыты: ${X.shots.filter(r=>r[10]).length}.</p>`;')
rep('<figure data-shot="${i}">','<figure tabindex="0" data-shot="${i}">')
rep('${esc(r[6])} · ${esc(r[7])} · ${esc(r[5])}</small></p>','${esc(r[6])} · ${esc(r[7])} · ${esc(String(r[5]).slice(0,10))}</small></p>')
rep('let timer;','document.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.matches("tr.click,figure[data-shot]"))e.target.click()});\nlet timer;')
open('unified_template.html','w',encoding='utf-8').write(s)
b=open('build_html.py',encoding='utf-8').read()
if 'gBucket' not in b:
    b=b.replace('D["gTitle"] = [titles[g]["TITLE_EN"] for g in gids]','D["gTitle"] = [titles[g]["TITLE_EN"] for g in gids]\nD["gBucket"] = [titles[g]["BUCKET"] for g in gids]')
    open('build_html.py','w',encoding='utf-8').write(b)
print("patched")
