// node shot.mjs still out.jpg cols scale t1 t2 ...   |   node shot.mjs range outDir fps a b step off
import {createRequire} from 'node:module';import http from 'node:http';import fs from 'node:fs';import path from 'node:path';
const require=createRequire('/opt/');const {chromium}=require('playwright');const R=path.dirname(new URL(import.meta.url).pathname)+'/web';
const M={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.otf':'font/otf'};
const s=http.createServer((q,r)=>{const f=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(R)){r.writeHead(403);return r.end()}fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':M[path.extname(f)]||'application/octet-stream'});r.end(d)})});
await new Promise(k=>s.listen(0,'127.0.0.1',k));const [mode,out,...a]=process.argv.slice(2);
const b=await chromium.launch({args:['--font-render-hinting=none','--disable-lcd-text','--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});p.on('pageerror',e=>console.error('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.error('LOG',m.text()));
await p.goto(`http://127.0.0.1:${s.address().port}/${process.env.PAGE||'index.html'}?render`);await p.waitForFunction(()=>window.__ready,null,{timeout:50000});
if(mode==='cues'){fs.writeFileSync(out,JSON.stringify(await p.evaluate(()=>window.__cues)));await b.close();s.close();process.exit(0)}
const T0=Date.now();
if(mode==='still'){fs.mkdirSync(out,{recursive:true});for(const t of a){await p.evaluate(t=>window.__seek(t),+t);await p.screenshot({path:`${out}/${(+t).toFixed(3).padStart(7,'0')}.jpg`,type:'jpeg',quality:90})}console.log(a.length,'quadros',((Date.now()-T0)/a.length/1000).toFixed(2),'s/quadro')}
else{const [fps,x,y,step,off]=a.map(Number);fs.mkdirSync(out,{recursive:true});let n=0;let j=0;for(let i=Math.round(x*fps);i<Math.round(y*fps);i++){const f=`${out}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f)||fs.existsSync(f+".k"))continue;if(step>1){try{fs.writeFileSync(f+".k","",{flag:"wx"})}catch{continue}}await p.evaluate(t=>window.__seek(t),i/fps);const d=await p.screenshot({type:'jpeg',quality:95});fs.writeFileSync(f+'.t',d);fs.renameSync(f+".t",f);fs.rmSync(f+".k",{force:true});if(++n%100==0)console.log(n,((Date.now()-T0)/n/1000).toFixed(2))}}
await b.close();s.close();
