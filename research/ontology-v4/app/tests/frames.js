// Кадры прототипа: node frames.js <html> <outdir>. Затем montage.py собирает лист.
const {chromium}=require('playwright');const path=require('path');
(async()=>{const html=path.resolve(process.argv[2]),out=process.argv[3];
const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const p=await c.newPage();
await p.goto('file://'+html+'?reset=1');await p.waitForFunction(()=>window.__app);
const F=[
['01-home-guest',()=>{}],
['02-find-universities',()=>{__app.go('svc:SV02:Universities',true)}],
['03-programme',()=>{__app.go('prog:'+__app.DATA.cat.progs[0].id,true)}],
['04-screening',()=>{__app.go('svc:SV01:Test',true)}],
['05-professions',()=>{__app.go('svc:SV01:Professions',true)}],
['06-experts',()=>{__app.go('svc:SV06:Matching',true)}],
['07-events',()=>{__app.go('svc:SV07:Events',true)}],
['08-exams',()=>{__app.go('svc:SV04:Exams',true)}],
['09-cart-empty',()=>{__app.go('cart',true)}],
['10-stage-3',()=>{__app.go('stage:p3',true)}],
];
for(const [n,f] of F){await p.evaluate(f);await p.waitForTimeout(150);await p.evaluate(()=>document.querySelectorAll('.toast').forEach(e=>e.remove()));await p.screenshot({path:`${out}/${n}.png`});}
await b.close()})();
