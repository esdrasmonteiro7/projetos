const {chromium}=require('playwright');const fs=require('fs');const [,,w,n,rg]=process.argv;const RG=rg?JSON.parse(rg):[[0,99]];const W=+w,N=+n;const D=__dirname+'/out/';
// quadros com borrão de movimento: transições rápidas (4 subquadros)
const FAST=[[3.36,3.95],[5.66,6.15],[7.70,8.15],[10.14,11.05],[11.92,12.60],[14.10,14.55],[16.26,16.70],[20.12,20.60],[21.80,22.25],[22.88,23.35]];
const jobs=[];for(let f=0;f<1946;f++){const t=f/60;if(!RG.some(([a,b])=>t>=a&&t<b))continue;if(FAST.some(([a,b])=>t>=a&&t<b))for(let k=0;k<4;k++)jobs.push([f,k]);else jobs.push([f,-1])}
// intercala blocos para dividir bem o peso
const mine=jobs.filter((_,i)=>Math.floor(i/40)%N==W);
(async()=>{fs.mkdirSync(D+'sub',{recursive:true});const br=await chromium.launch({args:['--force-color-profile=srgb']});const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('C',m.text()));await p.goto('http://127.0.0.1:8125/index.html');await p.evaluate(()=>window.ready);const c=await p.context().newCDPSession(p);const T=Date.now();let k=0;
for(const[f,s]of mine){const path=s<0?`${D}${String(f).padStart(5,'0')}.jpg`:`${D}sub/${String(f).padStart(5,'0')}_${s}.jpg`;k++;if(fs.existsSync(path))continue;const t=f/60+1e-4+(s>0?s/480:0);await p.evaluate(t=>window.seek(t),t);const r=await c.send('Page.captureScreenshot',{format:'jpeg',quality:96});fs.writeFileSync(path,Buffer.from(r.data,'base64'));if(k%100==0)console.log(W,k,mine.length,((Date.now()-T)/1000).toFixed(0)+'s')}
console.log('fim',W,((Date.now()-T)/1000).toFixed(0));await br.close()})();
