const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();for(const n of process.argv.slice(2)){const svg=fs.readFileSync(n+'.svg','utf8');const m=svg.match(/viewBox="0 0 (\d+) (\d+)"/);const W=+m[1],H=+m[2];
let p=await b.newPage({viewport:{width:W,height:H}});await p.setContent('<html><body style="margin:0">'+svg+'</body></html>');await p.screenshot({path:n+'.png'});
p=await b.newPage();await p.setContent(`<html><head><style>@page{size:${W}px ${H}px;margin:0}html,body{margin:0}svg{display:block}</style></head><body>`+svg+'</body></html>');
await p.pdf({path:n+'.pdf',width:W+'px',height:H+'px',printBackground:true,margin:{top:0,right:0,bottom:0,left:0}});}
await b.close()})();
