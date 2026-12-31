// ================= CORPO DO VÍDEO =================
const T0=6.0,T_END=62.6,T_SLAM=58.5;
let EDL,CAPS,FACE;
const M=x=>{for(const s of EDL.segs){if(x<s.a)return s.t+T0;if(x<=s.b)return s.t+x-s.a+T0}return EDL.dur+T0};
const src=t=>{const u=t-T0;let s=EDL.segs[0];for(const q of EDL.segs){if(u>=q.t)s=q;else break}return Math.min(s.a+Math.max(0,u-s.t),s.b)};
const segIx=t=>{const u=t-T0;let i=0;EDL.segs.forEach((q,k)=>{if(u>=q.t-1e-4)i=k});return i};
const B={sc:[]};
const LY={F:{x:0,y:0,w:1080,h:1920,r:0},C:{x:40,y:690,w:1000,h:1010,r:60},G:{x:40,y:2050,w:1000,h:1010,r:60}};
// [t saída, modo]
const MODES=[[-99,'F'],[8.02,'C'],[10.38,'F'],[12.72,'C'],[17.02,'F'],[19.42,'G'],[21.86,'F'],[25.92,'C'],[28.34,'F'],[30.0,'G'],[34.10,'C'],[43.86,'F'],[48.30,'C'],[55.98,'F']];
// zoom no modo F: [t saída, zoom]
const ZP=[[0,1.06],[10.3,1.24],[11.53,1.10],[17.0,1.12],[18.25,1.30],[21.8,1.10],[23.03,1.28],[24.33,1.12],[28.3,1.20],[28.86,1.40],[43.8,1.10],[45.0,1.28],[47.02,1.12],[55.9,1.10]];
function faceAt(s){const F=FACE;let lo=0,hi=F.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(F[m][0]<=s)lo=m;else hi=m}const k=clamp((s-F[lo][0])/(F[hi][0]-F[lo][0]||1));return[lerp(F[lo][1],F[hi][1],k),lerp(F[lo][2],F[hi][2],k)]}
function rectAt(t){// mola encadeada entre modos
  let r={...LY.F};let mood='F';
  for(let i=1;i<B.modes.length;i++){const [tm,m]=B.modes[i];if(t<tm-.10)break;const k=spring(t-(tm-.10),1.75,.80);const q=LY[m];for(const p in r)r[p]=lerp(r[p],q[p],k);mood=m}
  return[r,mood]}
function buildBody(root){
  B.root=root;B.modes=MODES;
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
const SHK=[];// tremores [t, amp]
function mod(){}
function bars(n,cls){return Array.from({length:n},()=>`<i class="${cls}"></i>`).join('')}
/*CENAS*/
function seekBody(t,imgReady){
  const on=t>=5.75&&t<T_SLAM;show(B.root,on);if(!on)return;
  // tremor
  let sx=0,sy=0;for(const [b,a] of SHK){const s=pulse(t,b,9)*a;if(s>.2){sx+=s*Math.sin((t-b)*92);sy+=s*Math.cos((t-b)*77)}}B.root.style.transform=`translate(${sx}px,${sy}px) scale(${1+Math.max(Math.abs(sx)/540,Math.abs(sy)/960)*1.02})`;
  // fundo
  show(B.red,false);B.blobs.forEach((d,i)=>{const a=t*.32+i*1.6;d.style.transform=`translate(${540+430*Math.cos(a*(.8+.13*i))-450}px,${520+420*Math.sin(a*(1-.1*i)+i)-450}px)`});B.dots.style.backgroundPosition=`${t*9}px ${-t*6}px`;
  // cartão com o vídeo
  const tt=Math.max(t,6);const [r,mood]=rectAt(t);const s=src(tt),ix=segIx(tt),sg=EDL.segs[ix];
  let last=ZP[0];for(const q of ZP)if(tt>=q[0])last=q;
  const kF=clamp((r.h-1010)/910);let zf=last[1]+.014*(tt-Math.max(6,last[0]));if(t<7)zf+=.35*(1-E.out5(P(t,5.8,6.75)));const zc=1.16+.008*(tt-(sg.t+T0));const z=lerp(zc,zf,kF);
  for(const p of['x','y','w','h'])B.card.style[{x:'left',y:'top',w:'width',h:'height'}[p]]=r[p]+'px';B.card.style.borderRadius=Math.max(0,r.r)+'px';show(B.card,r.y<1915);
  const W=Math.max(2,Math.round(r.w)),H=Math.max(2,Math.round(r.h));if(B.cv.width!=W||B.cv.height!=H){B.cv.width=W;B.cv.height=H}
  if(B.img&&r.y<1915){const S=Math.max(W/1080,H/1920)*z;const [fx,fy]=faceAt(s);let X=W/2-fx*1.5*S,Y=lerp(H*.40,H*.415,kF)-fy*1.5*S;X=clamp(X,W-1080*S,0);Y=clamp(Y,H-1920*S,0);B.cx.imageSmoothingQuality='high';B.cx.drawImage(B.img,X,Y,1080*S,1920*S)}
  B.vig.style.opacity=.30;
  B.shade.style.opacity=1;B.card.style.boxShadow=`0 40px 90px rgba(0,0,0,${.45*(1-kF)}), 0 0 0 ${3*(1-kF)}px rgba(255,255,255,.16)`;
  show(B.sir,false);
  seekScenes(t);seekIsland(t);
  // sobreposições: pedras + cacos + fechamento em pixels
  const g=B.ovg;g.clearRect(0,0,1080,1920);
  floats(g,t);
  const pk=P(t,T_SLAM-.44,T_SLAM-.02);if(pk>0){const c=90;for(let y=0;y<1920;y+=c)for(let x=0;x<1080;x+=c){const d=Math.hypot(x+45-540,y+45-960)/1150;const th=(1-d)*.62+.25*rnd(x/90,y/90+2);const q=clamp((pk-th*.85)/.13);if(q>0){const m=c*q;g.fillStyle=q<1?['#FFD21F','#19DDF2','#FF8A1E','#fff'][Math.floor(rnd(x/90,y/90+3)*4)]:'#1a63ff';g.fillRect(x+(c-m)/2-.5,y+(c-m)/2-.5,m+1,m+1)}}}
  // legendas
  CAPS.forEach((p,i)=>{const d=B.capx[i];const v=t>=p.a-.06&&t<p.b;show(d,v);if(!v)return;const o=1-P(t,p.b-.09,p.b);d.style.opacity=o;d.style.transform=`translate(-50%,-50%) translateY(${-14*(1-o)}px)`;
    p.ws.forEach(w=>{const u=t-(w.t-.05);const k=E.out3(P(u,0,.22));w.e.style.opacity=P(u,0,.12);w.e.style.filter=k<.98?`blur(${(1-k)*12}px)`:'none';const pop=w.c?1+.16*Math.exp(-Math.max(0,u-.05)*9)*P(u,0,.05):1;w.e.style.transform=`translateY(${(1-k)*26}px) scale(${pop})`})});
}
