const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3100,height:1400}});
await p.goto('file:///home/user/max/docs/html/ontology-v4-vesa.html');await p.waitForTimeout(400);
await p.addStyleTag({content:'#panel{display:none!important}body{padding-bottom:0!important}#tabsbar{position:static!important}svg{min-width:0!important}'});
await p.evaluate(()=>{const n=document.createElement('div');n.className='note';n.style.color='#5a6a66';n.textContent='PDF-версия интерактивной карты: по странице на вкладку. Подсветка цепочек и разложение узла — в HTML-файле (docs/html/ontology-v4-vesa.html).';document.getElementById('info').appendChild(n)});
const tabs=await p.$$eval('#tabs button',bs=>bs.map(x=>x.dataset.t));
for(const t of tabs){await p.click(`button[data-t="${t}"]`);await p.waitForTimeout(150);
 const h=await p.evaluate(()=>Math.ceil(document.documentElement.scrollHeight));
 await p.pdf({path:`ip/${t}.pdf`,width:'3100px',height:(h+2)+'px',printBackground:true,margin:{top:0,right:0,bottom:0,left:0}});}
await b.close();console.log(tabs.join(' '))})();
