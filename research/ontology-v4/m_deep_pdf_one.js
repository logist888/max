const {chromium}=require('playwright');const fs=require('fs');
(async()=>{let svg=fs.readFileSync('all.svg','utf8');const m=svg.match(/viewBox="0 0 (\d+) (\d+)"/);const W=+m[1],H=+m[2];
const s=+(process.argv[2]||0.85),w=Math.round(W*s),h=Math.round(H*s);
svg=svg.replace(`width="${W}" height="${H}"`,`width="${w}" height="${h}"`);
const b=await chromium.launch();const p=await b.newPage();
await p.setContent(`<html><head><style>@page{size:${w}px ${h}px;margin:0}html,body{margin:0}svg{display:block}</style></head><body>`+svg+'</body></html>');
await p.pdf({path:'one.pdf',width:w+'px',height:h+'px',printBackground:true});await b.close();console.log(w,h)})();
