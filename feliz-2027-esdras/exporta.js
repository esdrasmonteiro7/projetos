const {chromium}=require('playwright');(async()=>{const s=+process.argv[2]||1;const b=await chromium.launch();
await Promise.all([['feed',1350],['story',1920]].map(async([n,h])=>{const p=await b.newPage({viewport:{width:1080,height:h},deviceScaleFactor:s});
await p.goto('file://'+__dirname+'/flyer.html#'+n);await p.waitForSelector('body[data-ok]');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
console.log(n,await p.evaluate(()=>document.body.dataset.ok));await p.screenshot({path:n+'.png'})}));await b.close()})()
