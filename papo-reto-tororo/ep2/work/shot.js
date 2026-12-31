const {chromium}=require('playwright');const {execFileSync}=require('child_process');const fs=require('fs');
const [,,page,out,cols,...ts]=process.argv;
(async()=>{const b=await chromium.launch({args:['--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto('http://127.0.0.1:8124/'+page);await p.evaluate(()=>window.ready);fs.mkdirSync('/tmp/claude-0/s/042335082094/scratchpad/ep2/work/sh'+process.pid,{recursive:true});let i=0;const d='/tmp/claude-0/s/042335082094/scratchpad/ep2/work/sh'+process.pid+'/';const T=Date.now();
for(const t of ts){await p.evaluate(t=>window.seek(t),+t);await p.screenshot({path:d+String(i++).padStart(3,'0')+'.jpg',type:'jpeg',quality:85})}
console.log('ms/quadro',(Date.now()-T)/ts.length);await b.close();
execFileSync('ffmpeg',['-v','error','-y','-start_number','0','-i',d+'%03d.jpg','-frames:v','1','-vf',`scale=360:-1,tile=${cols}x${Math.ceil(ts.length/cols)}`,out]);for(const f of fs.readdirSync(d))fs.unlinkSync(d+f);fs.rmdirSync(d)})();
