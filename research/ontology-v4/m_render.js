const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const svg=fs.readFileSync('map_v4.svg','utf8');const b=await chromium.launch();
let p=await b.newPage({viewport:{width:3370,height:2384}});
await p.setContent('<html><body style="margin:0">'+svg+'</body></html>');await p.screenshot({path:'map_v4.png'});
p=await b.newPage();
await p.setContent('<html><head><style>@page{size:1189mm 841mm;margin:0}html,body{margin:0}svg{width:1189mm;height:841mm;display:block}</style></head><body>'+svg+'</body></html>');
await p.pdf({path:'map_v4.pdf',width:'1189mm',height:'841mm',printBackground:true,margin:{top:0,right:0,bottom:0,left:0}});
await b.close()})();
