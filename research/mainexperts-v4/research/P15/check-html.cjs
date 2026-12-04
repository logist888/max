const {chromium}=require(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES+"/playwright");
const {readFileSync,writeFileSync}=require("node:fs");
const {gunzipSync,gzipSync}=require("node:zlib");
const {pathToFileURL}=require("node:url");
const assert=require("node:assert/strict");

async function main(){
 const original=process.argv[2];
 const html=readFileSync(original,"utf8");
 const m=html.match(/id="research-data">([^<]+)/);
 const data=JSON.parse(gunzipSync(Buffer.from(m[1].trim(),"base64")));
 const [head,rows]=data.queries;
 if(!rows.some(record=>record[head.indexOf("volume")]===null)){
  rows[0][head.indexOf("volume")]=null;
 }
 const fixture="/tmp/mainexperts-p15-filters.html";
 writeFileSync(fixture,html.replace(m[1],gzipSync(JSON.stringify(data)).toString("base64")));
 const keys=rows.map(row=>Object.fromEntries(head.map((name,index)=>[name,row[index]])));
 const b=await chromium.launch({executablePath:process.env.P15_CHROMIUM_PATH||"/usr/bin/chromium",args:["--no-sandbox","--disable-dev-shm-usage"],headless:true});
 try{
  const page=await b.newPage({offline:true,viewport:{width:1280,height:820}});
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  const queryView=async(path)=>{
    await page.goto(pathToFileURL(path).href);
    await page.locator("#app .hero").waitFor();
    await page.locator("[data-tab=queries]").click();
  };
  await queryView(original);
  assert.match(await page.locator("body").innerText(),/Реестр запросов|Запросы/);
  await queryView(fixture);
  const select=(key,value)=>page.locator("#f-"+key).selectOption(value);
  const fill=(key,value)=>page.locator("#f-"+key).fill(value);
  const count=(n)=>page.waitForFunction(n=>document.querySelector("#results [role=status]")?.textContent.replace(/[\s·]/g,"")==="Совпадений"+n,n);
  const expected=fn=>keys.filter(fn).length;
  await count(keys.length);
  await select("estimate","missing");await count(expected(q=>q.volume===null));
  await select("estimate","present");await count(expected(q=>q.volume!==null));
  await fill("volumeMin","0");await fill("volumeMax","0");await count(expected(q=>q.volume===0));
  await fill("volumeMin","100");await count(0);
  assert.match(await page.locator("#results").innerText(),/Минимальная частотность/);
  await fill("volumeMax","200");
  const metric="ahrefs_volume";await select("metric",metric);
  await count(expected(q=>q.metric===metric&&q.volume>=100&&q.volume<=200));
  const volumes=keys.map(q=>[q.id,q.volume]);
  for(const direction of ["asc","desc"]){
   await select("volumeSort",direction);
   const vals=await page.locator("#results tr button[data-action=query]").evaluateAll((nodes,data)=>{const map=new Map(data);return nodes.map(n=>map.get(n.dataset.value));},volumes);
   assert.ok(vals.length>1);
   assert.deepEqual(vals,[...vals].sort((x,y)=>direction==="asc"?x-y:y-x));
  }
  await select("level","D3");await count(expected(q=>q.metric===metric&&q.volume>=100&&q.volume<=200&&q.level==="D3"));
  await page.locator("[data-action=reset]").click();await count(keys.length);
  for(const level of ["D1","D3","D2"]){
   await select("level",level);await count(expected(q=>q.level===level));
  }
  await page.locator("#results [data-action=query]").first().click();
  assert.match(await page.locator("#detail").innerText(),/Исходные наблюдения/);
  await page.locator("[data-close=detail]").click();
  await page.setViewportSize({width:390,height:844});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.locator("[data-tab=gallery]").click();
  await page.locator("#results [data-action=shot]").first().click();
  await page.waitForFunction(()=>document.querySelector("#shot-canvas img")?.naturalWidth>0);
  assert.deepEqual(errors,[]);
  console.log("Live offline Chromium passed: dimensions, filters, exact zero vs missing, metric, D2/D3, sorting, query details, screenshot.");
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
