// SVG -> PDF одним листом. node pdf_one.js in.svg out.pdf [масштаб]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{let svg=fs.readFileSync(process.argv[2],'utf8');const m=svg.match(/viewBox="0 0 (\d+) (\d+)"/);const W=+m[1],H=+m[2];
const s=+(process.argv[4]||0.85),w=Math.round(W*s),h=Math.round(H*s);
svg=svg.replace(`width="${W}" height="${H}"`,`width="${w}" height="${h}"`);
const b=await chromium.launch();const p=await b.newPage();
await p.setContent(`<html><head><style>@page{size:${w}px ${h}px;margin:0}html,body{margin:0}svg{display:block}</style></head><body>`+svg+'</body></html>');
await p.pdf({path:process.argv[3],width:w+'px',height:h+'px',printBackground:true,pageRanges:'1'});await b.close();console.log(w,h)})();
