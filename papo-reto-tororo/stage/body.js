// ================= CORPO DO VÍDEO =================
const T0=6.0,T_END=87.8,T_SLAM=83.7;
let EDL,CAPS,FACE;
const M=x=>{for(const s of EDL.segs){if(x<s.a)return s.t+T0;if(x<=s.b)return s.t+x-s.a+T0}return EDL.dur+T0};
const src=t=>{const u=t-T0;let s=EDL.segs[0];for(const q of EDL.segs){if(u>=q.t)s=q;else break}return Math.min(s.a+Math.max(0,u-s.t),s.b)};
const segIx=t=>{const u=t-T0;let i=0;EDL.segs.forEach((q,k)=>{if(u>=q.t-1e-4)i=k});return i};
const B={sc:[]};
const LY={F:{x:0,y:0,w:1080,h:1920,r:0},C:{x:40,y:690,w:1000,h:1010,r:60},G:{x:40,y:2050,w:1000,h:1010,r:60}};
// [t fonte, modo]
const MODES=[[-9,'F'],[9.38,'C'],[18.9,'F'],[25.82,'C'],[29.30,'G'],[31.34,'F'],[33.7,'C'],[37.45,'F'],[41.99,'C'],[48.42,'G'],[52.66,'F'],[64.46,'C'],[69.87,'F'],[77.35,'C'],[82.73,'F']];
// zoom por trecho no modo F (índice de segmento -> zoom)
const ZF={0:1.06,1:1.10,2:1.26,3:1.10,7:1.12,8:1.30,9:1.12,10:1.24,12:1.30,14:1.12,15:1.30,20:1.10,21:1.22,22:1.12,23:1.30,26:1.14,27:1.28,30:1.22,31:1.40,32:1.24,33:1.10,34:1.26};
function faceAt(s){const F=FACE;let lo=0,hi=F.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(F[m][0]<=s)lo=m;else hi=m}const k=clamp((s-F[lo][0])/(F[hi][0]-F[lo][0]||1));return[lerp(F[lo][1],F[hi][1],k),lerp(F[lo][2],F[hi][2],k)]}
function rectAt(t){// mola encadeada entre modos
  let r={...LY.F};let mood='F';
  for(let i=1;i<B.modes.length;i++){const [tm,m]=B.modes[i];if(t<tm-.10)break;const k=spring(t-(tm-.10),1.75,.80);const q=LY[m];for(const p in r)r[p]=lerp(r[p],q[p],k);mood=m}
  return[r,mood]}
function buildBody(root){
  B.root=root;B.modes=MODES.map(([s,m])=>[s<0?-99:M(s),m]);
  B.bg=el('div','full',root);B.bg.id='bgm';B.blobs=[0,1,2,3].map(i=>{const d=el('div','blob',B.bg);return d});B.dots=el('div','full dots',B.bg);
  B.red=el('div','full',B.bg);B.red.style.background='radial-gradient(900px 900px at 50% 18%,#7a1020,transparent 70%),linear-gradient(#22040c,#0b0208)';
  B.pan=el('div','full',root);         // painel superior
  B.card=el('div','card',root);B.cv=el('canvas','',B.card);B.cx=B.cv.getContext('2d');B.cv.width=1080;B.cv.height=1920;
  B.vig=el('div','full',B.card);B.vig.id='vig';B.sir=el('div','full',B.card);B.shade=el('div','full',B.card);B.shade.id='shade';
  B.over=el('div','full',root);
  B.cap=el('div','full',root);B.capx=CAPS.map(p=>{const d=el('div','cap',B.cap);p.ws.forEach(w=>{const s=el('span','w '+(w.c||''),d);s.textContent=w.w;w.e=s;d.appendChild(document.createTextNode(' '))});d.style.display='none';return d});
  B.isl=el('div','isl',root);B.islIn=[];
  buildScenes();
}
// ---------- Ilha dinâmica ----------
const ISL=[];// {a,b,w,h,html,upd}
function island(a,b,w,h,html,upd){const d=el('div','islc',B.isl,html);d.style.width=w+'px';d.style.height=h+'px';ISL.push({a,b,w,h,d,upd})}
function seekIsland(t){
  let w=0,h=0,on=false,cur=null,op=0;const base={w:120,h:44};
  let W=base.w,H=base.h,V=0;
  for(const q of ISL){if(t<q.a)break;const ki=spring(t-q.a,2.3,.68),ko=t>q.b?spring(t-q.b,2.3,.85):0;
    const nx=ISL.find(z=>z.a>q.a&&z.a-q.b<.05);
    if(t<q.b+.7){const from=ISL.find(z=>Math.abs(z.b-q.a)<.05);const fw=from?from.w:base.w,fh=from?from.h:base.h;
      if(t<=q.b){W=lerp(fw,q.w,ki);H=lerp(fh,q.h,ki);V=from?1:P(t,q.a,q.a+.12);cur=q}
      else if(!nx){W=lerp(q.w,base.w,ko);H=lerp(q.h,base.h,ko);V=1-P(t,q.b+.12,q.b+.34);cur=null}}}
  const vis=V>0.001;show(B.isl,vis);
  if(vis){B.isl.style.width=W+'px';B.isl.style.height=H+'px';B.isl.style.left=(540-W/2)+'px';B.isl.style.opacity=V;B.isl.style.borderRadius=Math.min(H/2,64)+'px';}
  for(const q of ISL){const v=t>=q.a&&t<q.b+.2;show(q.d,v&&vis);if(!v)continue;const o=P(t,q.a+.10,q.a+.34)*(1-P(t,q.b-.02,q.b+.14));q.d.style.opacity=o;q.d.style.filter=o<1?`blur(${(1-o)*14}px)`:'none';q.d.style.transform=`translate(-50%,-50%) scale(${lerp(.86,1,E.out3(P(t,q.a+.05,q.a+.45)))})`;q.upd&&q.upd(t-q.a,q.d,t)}
}
// ---------- Painel superior / tela cheia ----------
function scene(a,b,html,upd,cls='pan'){const d=el('div',cls,B.pan,html);B.sc.push({a,b,d,upd,q:[...d.querySelectorAll('[data-i]')]})}
function seekScenes(t){for(const s of B.sc){const v=t>=s.a-.05&&t<s.b+.32;show(s.d,v);if(!v)continue;const o=1-E.in2(P(t,s.b,s.b+.26));s.d.style.opacity=o;s.d.style.transform=o<1?`translateY(${-60*(1-o)}px) scale(${lerp(.95,1,o)})`:'none';s.d.style.filter=o<1?`blur(${(1-o)*16}px)`:'none';
  s.q.forEach(e=>{const t0=e.dataset.t?+e.dataset.t:s.a+(+e.dataset.i);const u=t-t0;const kind=e.dataset.k||'up';show(e,u>0);if(u<=0)return;const k=spring(u,kind=='pop'?2.6:2.0,kind=='pop'?.52:.86),b=1-E.out3(P(u,0,.42));
    if(kind=='pop')e.style.transform=`scale(${Math.max(0,k)}) rotate(${(1-k)*-14}deg)`;else if(kind=='up'){e.style.transform=`translateY(${(1-k)*70}px)`;e.style.filter=b>.01?`blur(${b*18}px)`:'none'}else if(kind=='slam'){const q=E.out5(P(u,0,.22));e.style.transform=`scale(${lerp(2.4,1,q)})`;e.style.filter=q<.98?`blur(${(1-q)*16}px)`:'none'}
    e.style.opacity=P(u,0,.16)});
  s.upd&&s.upd(t-s.a,s.d,t)}}
const I=(n,s,x='')=>`<img src="a/i_${n}.png" style="width:${s}px;height:${s}px;${x}">`;
// ---------- cacos de vidro na tela ----------
const CR=[];function crack(t0,x,y,R,seed,till){CR.push({t0,x,y,R,seed,till})}
function drawCracks(t){const g=B.ovg;for(const c of CR){if(t<c.t0||t>c.till+.3)continue;const k=E.out5(P(t,c.t0,c.t0+.12)),o=1-P(t,c.till,c.till+.3);g.save();g.translate(c.x,c.y);g.globalAlpha=o;const n=15;const pts=[];
    for(let i=0;i<n;i++){const a0=(i+rnd(i,c.seed)*.7)*2*Math.PI/n;const L=c.R*(.45+.75*rnd(i,c.seed+1))*k;const pl=[[0,0]];let a=a0;const st=7;for(let j=1;j<=st;j++){a=a0+(rnd(i*9+j,c.seed+2)-.5)*.34;const r=L*j/st;pl.push([Math.cos(a)*r,Math.sin(a)*r])}pts.push(pl)}
    const line=(dx,col,w)=>{g.strokeStyle=col;pts.forEach((pl,i)=>{for(let j=1;j<pl.length;j++){g.lineWidth=w*(1.15-j/pl.length);g.beginPath();g.moveTo(pl[j-1][0]+dx,pl[j-1][1]+dx);g.lineTo(pl[j][0]+dx,pl[j][1]+dx);g.stroke()}});for(const jr of[1,2,4]){for(let i=0;i<n;i++){if(rnd(i,c.seed+jr+5)<.28)continue;const p=pts[i][jr],q=pts[(i+1)%n][jr];g.lineWidth=w*.62;g.beginPath();g.moveTo(p[0]+dx,p[1]+dx);g.lineTo(q[0]+dx,q[1]+dx);g.stroke()}}};
    pts.forEach((pl,i)=>{if(rnd(i,c.seed+9)>.5){const q=pts[(i+1)%n];g.fillStyle=`rgba(255,255,255,${.05+.12*rnd(i,c.seed+8)})`;g.beginPath();g.moveTo(...pl[1]);g.lineTo(...pl[4]);g.lineTo(...q[4]);g.lineTo(...q[1]);g.fill()}});
    line(3,'rgba(0,0,0,.45)',6);line(0,'rgba(255,255,255,.95)',5);
    const rg=g.createRadialGradient(0,0,0,0,0,60);rg.addColorStop(0,'rgba(255,255,255,.95)');rg.addColorStop(.4,'rgba(255,255,255,.5)');rg.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=rg;g.beginPath();g.arc(0,0,60*k,0,7);g.fill();
    // estilhaços
    const u=t-c.t0;if(u<.9)for(let i=0;i<26;i++){const a=rnd(i,c.seed+11)*6.28,v=500+1200*rnd(i,c.seed+12);const x=Math.cos(a)*v*u*.8,y=Math.sin(a)*v*u*.8+1300*u*u;g.save();g.translate(x,y);g.rotate(u*9*(rnd(i,3)-.5)+i);g.fillStyle=`rgba(225,240,255,${.85*(1-u/.9)})`;const s=8+22*rnd(i,c.seed+13);g.beginPath();g.moveTo(0,-s);g.lineTo(s*.7,s*.5);g.lineTo(-s*.5,s*.6);g.fill();g.restore()}
    g.restore()}}
const SHK=[];// tremores [t, amp]
function mod(){}
function bars(n,cls){return Array.from({length:n},()=>`<i class="${cls}"></i>`).join('')}
function buildScenes(){
  const ov=el('canvas','full',B.over);ov.width=1080;ov.height=1920;B.ovg=ov.getContext('2d');
  // ===== ilhas =====
  island(6.42,8.30,640,128,`<div class="ir"><div class="av"><img src="a/head.png"></div><div class="tx"><b>Tororó</b><span>Papo Reto</span></div><div class="wv">${bars(7,'wb')}</div></div>`,(u,d,t)=>{d.querySelectorAll('.wb').forEach((e,i)=>{const v=B.lvl(t);e.style.height=(10+52*v*(.45+.55*Math.abs(Math.sin(t*9+i*1.7))))+'px'})});
  island(8.30,11.95,780,156,`<div class="ir">${I('hosp',112)}<div class="tx"><b>Secretaria de Saúde</b><span class="s2">“a mais difícil e tal”</span></div></div>`,(u,d,t)=>{const s=d.querySelector('.s2');s.style.opacity=P(t,10.85,11.1)});
  island(12.50,13.62,620,140,`<div class="ir">${I('clock',92)}<div class="tx" style="flex:1"><b>Período curto</b><div class="pb"><i></i></div></div></div>`,(u,d)=>{d.querySelector('.pb i').style.width=100*E.io3(P(u,.12,.95))+'%';d.querySelector('img').style.transform=`rotate(${180*E.io3(P(u,.45,.95))}deg)`});
  island(25.86,26.90,500,132,`<div class="ir">${I('building',96)}<div class="tx"><b>Política</b></div></div>`);
  island(26.90,27.40,500,132,`<div class="ir">${I('light',100)}<div class="tx"><b>Trânsito</b></div></div>`);
  island(33.15,34.62,740,150,`<div class="ir">${I('memo',108)}<div class="tx"><b>Minha autoria</b><span>Projeto do mototáxi</span></div><svg class="ck" width="72" height="72" viewBox="0 0 72 72"><circle cx="36" cy="36" r="34" fill="#2fd06b"/><path d="M20 37l11 11 21-23" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="60"/></svg></div>`,(u,d)=>{d.querySelector('.ck').style.transform=`scale(${spring(u-.62,2.6,.5)})`;d.querySelector('path').style.strokeDashoffset=60*(1-E.out3(P(u,.70,.98)))});
  island(38.52,40.22,760,150,`<div class="ir"><div class="tk">${I('taxi',124)}</div><div class="tx"><b>Rejeição</b><span>dos taxistas</span></div><div class="nx">${I('x',78)}</div></div>`,(u,d)=>{d.querySelector('.tk').style.transform=`translateX(${10*Math.sin(u*46)*Math.exp(-u*1.6)}px) rotate(${-6*Math.sin(u*30)*Math.exp(-u*1.6)}deg)`;d.querySelector('.nx').style.transform=`scale(${spring(u-.45,2.8,.5)})`});
  island(52.30,54.60,560,150,`<div class="ir">${I('siren',112)}<div class="tx"><b>Blitz</b><span>Trânsito</span></div><div class="nx2">${I('barrier',104)}</div></div>`,(u,d)=>{const f=Math.sin(u*16)>0;d.querySelector('img').style.filter=`drop-shadow(0 0 ${f?34:8}px ${f?'#ff3050':'#ff305055'})`;d.querySelector('.nx2').style.transform=`scale(${spring(u-.25,2.6,.5)})`});
  island(67.05,68.86,880,136,`<div class="ir sr"><svg width="58" height="58" viewBox="0 0 58 58"><circle cx="25" cy="25" r="17" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="6"/><path d="M38 38l13 13" stroke="#fff" stroke-opacity=".75" stroke-width="7" stroke-linecap="round"/></svg><div class="ty"></div></div>`,(u,d)=>{const T='mototáxi manacapuru blitz';const n=Math.floor(T.length*P(u,.35,1.25));d.querySelector('.ty').innerHTML=T.slice(0,n)+`<em style="opacity:${Math.sin(u*14)>-.3?1:0}"></em>`});
  island(80.72,83.10,740,150,`<div class="ir">${I('light',116)}<div class="tx"><b>IMTRANS</b><span>Muito desafiadora</span></div></div>`);
  // ===== painel: dificuldade -> IMTRANS -> Manacapuru =====
  scene(13.86,17.52,`<svg class="gauge" width="620" height="360" viewBox="0 0 620 360"><defs><linearGradient id="gg"><stop offset="0" stop-color="#2fd06b"/><stop offset=".5" stop-color="#FFD21F"/><stop offset="1" stop-color="#FF3B4E"/></linearGradient></defs><path d="M60 320A250 250 0 0 1 560 320" fill="none" stroke="#ffffff22" stroke-width="46" stroke-linecap="round"/><path class="gv" d="M60 320A250 250 0 0 1 560 320" fill="none" stroke="url(#gg)" stroke-width="46" stroke-linecap="round" stroke-dasharray="786"/><g class="nd"><path d="M300 320L310 110L320 320Z" fill="#fff"/><circle cx="310" cy="320" r="26" fill="#fff"/></g></svg><div class="big" style="top:548px" data-i="1.0"><span>Muita dificuldade</span></div><div class="fl" style="left:800px;top:150px" data-i="2.3" data-k="pop">${I('clock',170)}</div>`,(u,d)=>{const k=clamp(.06+.90*spring(u-.75,1.3,.42),0,1);d.querySelector('.gv').style.strokeDashoffset=786*(1-k);d.querySelector('.nd').setAttribute('transform',`rotate(${-90+180*k+1.6*Math.sin(u*31)*P(u,1.2,1.5)} 310 320)`);d.querySelector('.gauge').style.opacity=P(u,0,.25)});
  scene(17.72,19.92,`<div class="fl" style="left:420px;top:112px" data-i="0" data-k="pop">${I('light',300)}</div><div class="huge" style="top:430px" data-i="0.1" data-k="slam"><span>IMTRANS</span></div>`);
  scene(20.05,21.66,`<div class="fl" style="left:455px;top:92px" data-i="0.35" data-k="pop"><div class="pin">${I('pin',190)}</div></div><div class="big" style="top:300px" data-i="0.55"><span>Manacapuru</span><small>Amazonas</small></div><div class="road"><i></i></div>${['car','moto','taxi','moto','car'].map((n,i)=>`<div class="veh">${I(n,130)}</div>`).join('')}`,(u,d)=>{d.querySelector('.road i').style.backgroundPositionX=u*520+'px';d.querySelectorAll('.veh').forEach((e,i)=>{e.style.transform=`translate(${1150+i*260-u*(760)}px,${520+5*Math.sin(u*28+i*2)}px)`})});
  // ===== painel: maior projeto =====
  scene(27.62,30.86,`<div class="lab" data-i="0.75"><span>O maior projeto</span></div><div class="cht">${bars(7,'cb')}</div><div class="kp" style="top:300px" data-t="29.62" data-i="0"><span class="y">Emprego</span></div><div class="kp" style="top:425px" data-t="30.12" data-i="0"><span class="y">e renda</span></div><div class="fl" style="left:820px;top:118px" data-i="0.9" data-k="pop">${I('trophy',150)}</div>`,(u,d)=>{d.querySelectorAll('.cb').forEach((e,i)=>{const H=[70,110,150,205,265,330,410][i];e.style.height=H*spring(u-.10-i*.09,1.9,.62)+'px'})});
  // ===== tela cheia: MOTOTÁXI =====
  scene(30.94,32.86,`<canvas width="1080" height="1920" class="full"></canvas><div class="mt" style="top:270px"><span data-t="31.10" data-i="0" data-k="slam">MOTO</span></div><div class="mt" style="top:560px"><span class="n" data-t="31.36" data-i="0" data-k="slam">TÁXI</span></div><div class="mbig">${I('moto',760)}</div>`,(u,d)=>{const g=d.querySelector('canvas').getContext('2d');rays(g,540,1000,'#FFD21F','#FFC107',u*.35,18);halftone(g,'rgba(255,122,16,.75)',1250,2000,20,-u);halftone(g,'rgba(255,255,255,.55)',620,-60,18,u*.6);
     g.fillStyle='#17234f';g.fillRect(0,1290,1080,330);g.fillStyle='#fff';for(let i=-1;i<8;i++)g.fillRect(((i*220-u*1500)%1540+1540)%1540-220,1352,130,16);
     g.fillStyle='rgba(255,255,255,.85)';for(let i=0;i<16;i++){const y=860+rnd(i,1)*400,w=120+300*rnd(i,2),x=1300-((u*(2200+1200*rnd(i,3))+rnd(i,4)*1700)%1900);g.beginPath();g.roundRect(x,y,w,8,4);g.fill()}
     const kin=E.out3(P(u,0,.55)),ko=E.in3(P(u,1.42,1.90));const x=lerp(1250,160,kin)-1300*ko;d.querySelector('.mbig').style.transform=`translate(${x}px,${655+7*Math.sin(u*34)}px) rotate(${(1-kin)*-10+(ko>0?9*ko:0)+1.2*Math.sin(u*21)}deg)`},'fs');
  // ===== painel: trouxe -> zero =====
  scene(34.86,36.16,`<svg class="abs" style="left:0;top:0" width="1080" height="690"><path d="M190 470C330 210 640 210 850 430" fill="none" stroke="#ffffff55" stroke-width="10" stroke-dasharray="4 30" stroke-linecap="round"/></svg><div class="fl" style="left:100px;top:400px" data-i="0" data-k="pop">${I('bulb',180)}</div><div class="fl" style="left:760px;top:330px" data-i="0.18" data-k="pop">${I('pin',220)}</div><div class="veh">${I('moto',190)}</div><div class="big" style="top:575px;font-size:64px" data-i="0.45"><span>Manacapuru</span></div>`,(u,d)=>{const k=E.io3(P(u,.15,1.1));const x=(1-k)**3*190+3*(1-k)**2*k*330+3*(1-k)*k*k*640+k**3*850,y=(1-k)**3*470+3*(1-k)**2*k*210+3*(1-k)*k*k*210+k**3*430;d.querySelector('.veh').style.transform=`translate(${x-95}px,${y-150}px) scaleX(-1) rotate(${lerp(38,-38,k)}deg)`;d.querySelector('.veh').style.opacity=P(u,.1,.25)});
  scene(36.30,37.86,`<div class="zero" data-i="0" data-k="slam">0</div><div class="big" style="top:520px;font-size:72px" data-i="0.35"><span>mototáxi em Manacapuru</span></div><div class="gh">${I('moto',300)}</div>`,(u,d)=>{const e=d.querySelector('.gh');e.style.opacity=.30*P(u,.2,.5);e.style.transform=`translateX(${-40*u}px)`});
  // ===== painel: hoje, a cidade cheia de motos =====
  {let h='';for(let r=0;r<4;r++)for(let c=0;c<7;c++)h+=`<div class="gm" style="left:${50+c*143}px;top:${215+r*112}px">${I((r*7+c)%5==2?'house':'moto',118)}</div>`;
  scene(41.86,46.18,`<div class="lab" style="top:118px" data-i="0.05"><span>Manacapuru hoje</span></div>${h}`,(u,d)=>{d.querySelectorAll('.gm').forEach((e,i)=>{const o=Math.floor(rnd(i,2)*28);const k=spring(u-.35-o*.085,2.6,.55);e.style.transform=`translateY(${5*Math.sin(u*5+i)}px) scale(${Math.max(0,k)})`;e.style.opacity=k>0?1:0})});}
  scene(46.30,47.56,`<div class="fl" style="left:130px;top:300px" data-i="0" data-k="pop">${I('moto',330)}</div><div class="bub" data-t="47.02" data-i="0" data-k="pop">Tá ruim…</div>`,(u,d)=>{d.querySelector('.fl img').style.transform=`translateY(${5*Math.sin(u*26)}px)`});
  // ===== tela cheia: do dia para a noite =====
  scene(47.66,50.10,`<div class="full sky"></div><div class="full sk2"></div><div class="full sk3"></div><canvas width="1080" height="1920" class="full st"></canvas><div class="orb sun">${I('sun',330)}</div><div class="orb moon">${I('moon',280)}</div><div class="hill"></div><div class="hs">${I('house',430)}</div><div class="gd"></div><div class="mv">${I('moto',300)}<div class="ch">${I('chicken',190)}</div></div><div class="plate" data-t="49.50" data-i="0" data-k="pop">${I('plate',430)}<div class="ch2">${I('chicken',280)}</div></div>`,(u,d)=>{const q=s=>d.querySelector(s);const k=P(u,.45,1.15);q('.sk2').style.opacity=P(u,.38,.75);q('.sk3').style.opacity=P(u,.75,1.15);
     const a=E.io3(P(u,-.1,.95));q('.sun').style.transform=`translate(${lerp(120,900,a)}px,${430-250*Math.sin(Math.PI*clamp(a*.98+.02))+lerp(0,1000,E.in3(a))}px)`;const m=E.out3(P(u,.75,1.35));q('.moon').style.transform=`translate(${lerp(-300,150,m)}px,${lerp(700,230,m)}px) rotate(${-20*(1-m)}deg)`;
     const g=q('.st').getContext('2d');g.clearRect(0,0,1080,1920);const so=P(u,.8,1.2);for(let i=0;i<70;i++){g.globalAlpha=so*(.4+.6*Math.abs(Math.sin(u*3+i)));star(g,rnd(i,1)*1080,rnd(i,2)*1000,4+9*rnd(i,3),0,'#fff',4,.25)}g.globalAlpha=1;
     const go=E.in2(P(u,.05,.62)),bk=E.out3(P(u,.80,1.55));const back=u>.72;const x=back?lerp(1200,430,bk):lerp(380,1250,go);const mv=q('.mv');mv.style.transform=`translate(${x}px,${1130+6*Math.sin(u*36)*(back?1-bk:1)}px)`;q('.mv>img').style.transform=back?'none':'scaleX(-1)';show(q('.ch'),back);q('.ch').style.transform=`rotate(${14+7*Math.sin(u*20)*(1-bk)}deg)`;
     const pe=spring(u-1.84,2.4,.5);mv.style.opacity=1-P(u,1.80,1.95);d.style.setProperty('--z',1)},'fs');
  // ===== painel: Ministério Público =====
  scene(58.72,63.16,`<div class="fl" style="left:60px;top:150px" data-i="0.1" data-k="pop"><div class="sc">${I('scales',330)}</div></div><div class="mp" style="top:150px" data-i="0.5"><small>Ministério Público</small></div><div class="dc" style="top:228px" data-t="59.46" data-i="0">${I('memo',84)}<b>Recomendação</b></div><div class="dc" style="top:392px" data-t="61.42" data-i="0" data-k="slam">${I('scroll',84)}<b>Determinação</b></div><div class="dc r" style="top:556px;height:96px" data-t="62.50" data-i="0">${I('siren',62)}<b style="font-size:50px">Existia blitz</b></div>`,(u,d)=>{d.querySelector('.sc').style.transform=`rotate(${5*Math.sin(u*2.6)}deg)`});
  // ===== painel: a lista =====
  const LI=[['rock','Pedras na minha casa',69.30],['house2','Quebraram a casa',70.62],['car','Quebraram o carro',71.55],['door','Derrubaram o portão',72.20],['warn','Ameaça de morte',73.02]];
  scene(69.1,73.86,LI.map(([ic,tx,t],i)=>`<div class="ntw" style="top:${104+i*114}px"><div class="nt ${i==4?'r':''}" data-t="${t}" data-i="0" data-k="slam">${I(ic,74)}<b>${tx}</b><span>${i+1}</span></div></div>`).join(''));
  LI.forEach(([,,t],i)=>SHK.push([t+.1,[16,14,14,16,30][i]]));SHK.push([31.12,14],[31.38,14],[17.86,14],[36.36,14],[56.92,34],[57.44,26],[61.5,14],[83.7,0]);
  crack(56.92,870,300,440,3,58.40);crack(57.44,190,1130,430,8,58.40);
  crack(73.08,900,880,360,21,73.80);
  B.rocks=[[56.92,850,330,1300,-300],[57.44,190,1130,-400,300]];
}
function seekBody(t,imgReady){
  const on=t>=5.75&&t<T_SLAM;show(B.root,on);if(!on)return;
  // tremor
  let sx=0,sy=0;for(const [b,a] of SHK){const s=pulse(t,b,9)*a;if(s>.2){sx+=s*Math.sin((t-b)*92);sy+=s*Math.cos((t-b)*77)}}B.root.style.transform=`translate(${sx}px,${sy}px) scale(${1+Math.max(Math.abs(sx)/540,Math.abs(sy)/960)*1.02})`;
  const tens=E.io3(P(t,50.0,50.7))*(1-E.io3(P(t,78.0,78.7)));   // clima tenso
  const calm=E.io3(P(t,73.7,74.6))*(1-E.io3(P(t,78.0,78.7)));   // confissão
  // fundo
  B.red.style.opacity=tens;show(B.red,tens>.01);B.blobs.forEach((d,i)=>{const a=t*.32+i*1.6;d.style.transform=`translate(${540+430*Math.cos(a*(.8+.13*i))-450}px,${520+420*Math.sin(a*(1-.1*i)+i)-450}px)`});B.dots.style.backgroundPosition=`${t*9}px ${-t*6}px`;
  // cartão com o vídeo
  const tt=Math.max(t,6);const [r,mood]=rectAt(t);const s=src(tt),ix=segIx(tt),sg=EDL.segs[ix];
  let last=0;for(let i=ix;i>=0;i--)if(ZF[i]!=null){last=i;break}
  const kF=clamp((r.h-1010)/910);let zf=(ZF[last]||1.08)+.016*(tt-(EDL.segs[last].t+T0));if(t<7)zf+=.35*(1-E.out5(P(t,5.8,6.75)));zf+=.05*calm;const zc=1.14+.010*(tt-(sg.t+T0));const z=lerp(zc,zf,kF);
  for(const p of['x','y','w','h'])B.card.style[{x:'left',y:'top',w:'width',h:'height'}[p]]=r[p]+'px';B.card.style.borderRadius=Math.max(0,r.r)+'px';show(B.card,r.y<1915);
  const W=Math.max(2,Math.round(r.w)),H=Math.max(2,Math.round(r.h));if(B.cv.width!=W||B.cv.height!=H){B.cv.width=W;B.cv.height=H}
  if(B.img&&r.y<1915){const S=Math.max(W/1080,H/1920)*z;const [fx,fy]=faceAt(s);let X=W/2-fx*1.5*S,Y=lerp(H*.40,H*.415,kF)-fy*1.5*S;X=clamp(X,W-1080*S,0);Y=clamp(Y,H-1920*S,0);B.cx.imageSmoothingQuality='high';B.cx.drawImage(B.img,X,Y,1080*S,1920*S)}
  const sat=1-.24*tens-.14*calm;B.cv.style.filter=tens>.01?`saturate(${sat}) contrast(${1+.09*tens}) brightness(${1-.03*tens})`:'none';B.vig.style.opacity=.30+.38*tens*(.35+.65*kF);
  B.shade.style.opacity=1;B.card.style.boxShadow=`0 40px 90px rgba(0,0,0,${.45*(1-kF)}), 0 0 0 ${3*(1-kF)}px rgba(255,255,255,.16)`;
  // giroflex
  const si=P(t,51.6,52.3)*(1-P(t,54.4,55.2));show(B.sir,si>0);if(si>0){const q=t*8.2;const a=Math.max(0,Math.sin(q)),b=Math.max(0,-Math.sin(q));B.sir.style.background=`radial-gradient(900px 1300px at 0% 30%,rgba(255,30,60,${.85*a*si}),transparent 70%),radial-gradient(900px 1300px at 100% 30%,rgba(40,90,255,${.90*b*si}),transparent 70%)`}
  seekScenes(t);seekIsland(t);
  // sobreposições: pedras + cacos + fechamento em pixels
  const g=B.ovg;g.clearRect(0,0,1080,1920);
  drawCracks(t);
  for(const [t0,x,y,x0,y0] of B.rocks){const k=P(t,t0-.55,t0);if(k<=0||k>=1)continue;const e=E.in2(k);const X=lerp(x0,x,e),Y=lerp(y0,y,e)-260*Math.sin(Math.PI*e);const s=lerp(520,150,e);g.save();g.translate(X,Y);g.rotate(k*7);g.drawImage(B.rockImg,-s/2,-s/2,s,s);g.restore()}
  const pk=P(t,83.26,83.68);if(pk>0){const c=90;for(let y=0;y<1920;y+=c)for(let x=0;x<1080;x+=c){const d=Math.hypot(x+45-540,y+45-960)/1150;const th=(1-d)*.62+.25*rnd(x/90,y/90+2);const q=clamp((pk-th*.85)/.13);if(q>0){const m=c*q;g.fillStyle=q<1?['#FFD21F','#19DDF2','#FF8A1E','#fff'][Math.floor(rnd(x/90,y/90+3)*4)]:'#1a63ff';g.fillRect(x+(c-m)/2-.5,y+(c-m)/2-.5,m+1,m+1)}}}
  // legendas
  CAPS.forEach((p,i)=>{const d=B.capx[i];const v=t>=p.a-.06&&t<p.b;show(d,v);if(!v)return;const o=1-P(t,p.b-.09,p.b);d.style.opacity=o;d.style.transform=`translate(-50%,-50%) translateY(${-14*(1-o)}px)`;
    p.ws.forEach(w=>{const u=t-(w.t-.05);const k=E.out3(P(u,0,.22));w.e.style.opacity=P(u,0,.12);w.e.style.filter=k<.98?`blur(${(1-k)*12}px)`:'none';const pop=w.c?1+.16*Math.exp(-Math.max(0,u-.05)*9)*P(u,0,.05):1;w.e.style.transform=`translateY(${(1-k)*26}px) scale(${pop})`})});
}
