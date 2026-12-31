const {chromium}=require('playwright');const fs=require('fs');const [,,w,n,mode]=process.argv;const W=+w,N=+n;const D=''+(process.env.BASE||'..')+'/work/';
const jobs=[];if(mode=='solo'){for(let f=314;f<480;f++)jobs.push([f,-1])}else{for(let f=0;f<5268;f++){const mb=f<352||(f>=5022&&f<5112);if(mb)for(let k=0;k<4;k++)jobs.push([f,k]);else jobs.push([f,-1])}}
const a=Math.floor(jobs.length*W/N),b=Math.floor(jobs.length*(W+1)/N);
(async()=>{const br=await chromium.launch({args:['--force-color-profile=srgb']});const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://127.0.0.1:8123/index.html'+(mode=='solo'?'?solo':''));await p.evaluate(()=>window.ready);const c=await p.context().newCDPSession(p);const T=Date.now();let k=0;
for(let i=a;i<b;i++){const [f,s]=jobs[i];const path=mode=='solo'?`${D}solo/${String(f).padStart(5,'0')}.jpg`:s<0?`${D}out/${String(f).padStart(5,'0')}.jpg`:`${D}sub/${String(f).padStart(5,'0')}_${s}.jpg`;if(fs.existsSync(path)){k++;continue}
const t=f/60+1e-4+(s>0?s/480:0);await p.evaluate(t=>window.seek(t),t);const r=await c.send('Page.captureScreenshot',{format:'jpeg',quality:96});fs.writeFileSync(path,Buffer.from(r.data,'base64'));k++;if(k%150==0)console.log(W,k,b-a,((Date.now()-T)/1000).toFixed(0)+'s')}
console.log('fim',W,((Date.now()-T)/1000).toFixed(0));await br.close()})();
