// node shots.js jobs.json   [{url,out,w,h,s,wait}]
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8').replaceAll('@RAIZ@',process.cwd()).replaceAll('@SAIDA@',process.cwd()+'/..'));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:j.s||1});p.on('pageerror',e=>console.log('ERR',j.out,e.message));p.on('requestfailed',r=>console.log('FAIL',r.url()));
await p.goto('file://'+j.url);await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))});await p.waitForTimeout(j.wait||250);
await p.screenshot({path:j.out,omitBackground:true,...(j.clip?{clip:j.clip}:{})});await p.close()}await b.close()})()
