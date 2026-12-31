// ================= CENÁRIO: o rio, a cidade, os fogos =================
const IM={};const imgLoad=(k,src)=>new Promise(r=>{const i=new Image();i.onload=()=>{IM[k]=i;r()};i.onerror=()=>{console.log('ERR img '+src);r()};i.src=src});
const mix=(a,b,k)=>{const p=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16));const A=p(a),B=p(b);return'#'+A.map((v,i)=>Math.round(lerp(v,B[i],k)).toString(16).padStart(2,'0')).join('')};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const SK=mk(1080,1500),sk=SK.getContext('2d');
const STARS=Array.from({length:170},(_,i)=>({x:rnd(i,1)*1080,y:Math.pow(rnd(i,2),1.4)*1100,r:.7+rnd(i,3)*1.7,p:rnd(i,4)*6.3,f:1+rnd(i,5)*2.5}));
// fogos: {t,x,y(acima do horizonte),R,c,k}
const GO='#FFC94A',GR='#35F08E',BL='#7C8BFF',WH='#FFFFFF',PK='#FF6FA8',CY='#5FE3FF';
function burst(g,b,t,hy,flat=1){const u=t-b.t;const X=b.x,Y=hy-b.y;
  if(u<0&&u>-.5&&b.up!==0){const k=(u+.5)/.5,q=E.out3(k);g.lineCap='round';for(let j=0;j<7;j++){const a=Math.max(0,q-j*.035),y=lerp(hy,Y,a);g.strokeStyle=`rgba(255,214,140,${(.85-j*.12)*(1-k*.4)})`;g.lineWidth=4.5-j*.5;g.beginPath();g.moveTo(X+Math.sin(a*9+b.x)*5,y);g.lineTo(X+Math.sin(a*9+b.x)*5,y+16);g.stroke()}return}
  const life=b.k=='salgueiro'?2.3:1.65;if(u<0||u>life)return;
  const big=b.R>380?1:.42;const fl=big*Math.min(1,u/.07)*Math.exp(-u*4.2);if(fl>.02){const G=g.createRadialGradient(X,Y,0,X,Y,b.R*(1.1+big));G.addColorStop(0,`rgba(255,255,255,${fl})`);G.addColorStop(.13,hexa(b.c,.62*fl));G.addColorStop(1,hexa(b.c,0));g.fillStyle=G;g.fillRect(X-b.R*2.1,Y-b.R*2.1,b.R*4.2,b.R*4.2)}
  const n=b.n||(b.k=='anel'?44:96),kd=b.k=='salgueiro'?2.3:3.3,gr=b.k=='salgueiro'?210:78;g.lineCap='round';
  const pos=(i,s)=>{let vx,vy;const a=i*2.39996+b.t*7;if(b.k=='anel'){const w=i/n*Math.PI*2;vx=Math.cos(w);vy=Math.sin(w)*.55}else{const z=1-2*(i+.5)/n,r=Math.sqrt(1-z*z)*(.86+.2*rnd(i,b.x));vx=Math.cos(a)*r;vy=Math.sin(a)*r}
    const q=b.R*(1-Math.exp(-kd*s))/(1-Math.exp(-kd*1.2));return[X+vx*q,Y+vy*q+gr*s*s*.5*(b.R/300)]};
  const tr=b.k=='salgueiro'?.34:.13,sg=b.k=='salgueiro'?7:4;
  for(let i=0;i<n;i++){const lf=life*(.72+.28*rnd(i,9)),al=clamp(1.15*(1-Math.pow(u/lf,2.2)));if(al<=0)continue;const tw=u>.55?(.55+.45*Math.sin(t*46+i*2.1)):1;const c=(b.c2&&i%3==0)?b.c2:b.c;let p=pos(i,u);
    for(let j=1;j<=sg;j++){const s=Math.max(0,u-tr*j/sg);const q=pos(i,s);g.strokeStyle=hexa(j==1&&u<.5?mix(c,WH,.75*(1-u/.5)):c,al*tw*(1-(j-1)/sg)*.95);g.lineWidth=(b.w||(b.k=='salgueiro'?5:7.2)*(b.R>380?1.25:1))*(1-(j-1)/sg*.72);g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(q[0],q[1]);g.stroke();p=q}const h=pos(i,u),rr=(b.R>380?8:6.2)*(1-u/lf*.5);g.fillStyle=hexa(mix(c,WH,.65),al*tw);g.beginPath();g.arc(h[0],h[1],rr*.62,0,7);g.fill();g.fillStyle=hexa(c,al*tw*.22);g.beginPath();g.arc(h[0],h[1],rr*2,0,7);g.fill()}
}
const hexa=(c,a)=>`rgba(${parseInt(c.substr(1,2),16)},${parseInt(c.substr(3,2),16)},${parseInt(c.substr(5,2),16)},${a})`;
const FAR=Array.from({length:109},(_,i)=>26+22*rnd(i,31)+26*Math.sin(i*.31)*Math.sin(i*.083)+16*Math.sin(i*.9));
const HOUSES=[[-13,-9.6],[-8.55,-5.55],[-4.5,-.7],[.35,3.25],[4.3,7.8],[8.85,12.05]].map(([a,b])=>[(a-.52+13.5)/27,(b+.52+13.5)/27]);
// w: {hy,dawn,strip:{x,w,on:[..]|1,a},boats:[{x,w,flip}],star,stars}
function world(ctx,t,w){const hy=Math.round(w.hy),d=w.dawn||0;const g=sk;g.globalCompositeOperation='source-over';g.globalAlpha=1;
  const G=g.createLinearGradient(0,0,0,hy);G.addColorStop(0,mix('#070836','#2A2FC9',d));G.addColorStop(.45,mix('#141766','#5A5CF2',d));G.addColorStop(.78,mix('#2B2FB4','#FF9C8A',d));G.addColorStop(1,mix('#5A62F0','#FFD79A',d));g.fillStyle=G;g.fillRect(0,0,1080,hy);
  if(d<.95)for(const s of STARS){if(s.y>hy*.86)continue;g.globalAlpha=(.35+.45*(.5+.5*Math.sin(t*s.f+s.p)))*(1-d);g.fillStyle='#fff';g.beginPath();g.arc(s.x,s.y,s.r,0,7);g.fill()}g.globalAlpha=1;
  // clarão da cidade
  {const r=g.createRadialGradient(540,hy+60,20,540,hy+60,760);r.addColorStop(0,hexa(d>.5?'#FFE9BD':'#FFB765',lerp(.50,.85,d)));r.addColorStop(1,hexa('#FFB765',0));g.fillStyle=r;g.fillRect(0,0,1080,hy)}
  if(w.sun){const y=hy-w.sun;const r=g.createRadialGradient(540,y,30,540,y,420);r.addColorStop(0,'rgba(255,250,225,1)');r.addColorStop(.24,'rgba(255,240,190,.95)');r.addColorStop(.27,'rgba(255,220,150,.45)');r.addColorStop(1,'rgba(255,200,140,0)');g.fillStyle=r;g.fillRect(0,0,1080,hy)}
  if(w.star){const{x,y,k}=w.star;g.save();g.translate(x,y);g.globalCompositeOperation='lighter';const r=g.createRadialGradient(0,0,0,0,0,330);r.addColorStop(0,`rgba(255,246,214,${.95*k})`);r.addColorStop(.06,`rgba(255,226,150,${.65*k})`);r.addColorStop(.3,`rgba(255,200,110,${.20*k})`);r.addColorStop(1,'rgba(255,200,110,0)');g.fillStyle=r;g.fillRect(-330,-330,660,660);
    const ray=(a,L,W,o)=>{g.save();g.rotate(a);const q=g.createLinearGradient(0,0,0,-L);q.addColorStop(0,`rgba(255,255,255,${o*k})`);q.addColorStop(1,'rgba(255,230,170,0)');g.fillStyle=q;g.beginPath();g.moveTo(-W,0);g.quadraticCurveTo(0,-L*.12,0,-L);g.quadraticCurveTo(0,-L*.12,W,0);g.fill();g.restore()};
    const s=1+.05*Math.sin(t*5);[0,Math.PI/2,-Math.PI/2].forEach(a=>ray(a,210*s*k,17,1));ray(Math.PI,430*s*k,17,1);for(let i=0;i<4;i++)ray(Math.PI/4+i*Math.PI/2,105*s*k,12,.9);g.restore();
    if(w.star.beam){const b=w.star.beam;const q=g.createLinearGradient(0,y,0,hy);q.addColorStop(0,`rgba(255,240,196,${.30*b})`);q.addColorStop(1,'rgba(255,226,150,0)');g.save();g.globalCompositeOperation='lighter';g.fillStyle=q;g.beginPath();g.moveTo(x-6,y);g.lineTo(x+6,y);g.lineTo(x+430,hy);g.lineTo(x-430,hy);g.fill();g.restore()}}
  {let f=0;for(const b of FW)if((!b.s&&w.id==0)||b.s==w.id)f+=(b.R>380?1:.16)*Math.min(1,Math.max(0,t-b.t)/.07)*pulse(t,b.t,6);if(f>.02){g.fillStyle=`rgba(150,140,255,${Math.min(.34,f*.22)})`;g.fillRect(0,0,1080,hy)}}
  g.save();g.globalCompositeOperation='lighter';for(const b of FW)if(t>b.t-.55&&t<b.t+2.5&&b.s===w.id)burst(g,b,t,hy);g.restore();
  g.fillStyle=mix('#0C0E45','#5B3F9E',d);g.beginPath();g.moveTo(0,hy);FAR.forEach((h,i)=>g.lineTo(i*10,hy-h*(w.far||1)));g.lineTo(1080,hy);g.fill();
  if(w.strip){const s=w.strip,W=s.w,H=W*IM.vila_on.height/IM.vila_on.width,y=hy-H*(1-.030);const put=im=>g.drawImage(im,s.x,y,W,H);
    if(d>=1)put(IM.vila_dawn);else{if(s.on===1)put(IM.vila_on);else{put(IM.vila_off);HOUSES.forEach(([a,b],i)=>{const k=s.on[i];if(k<=0)return;g.save();g.globalAlpha=k;const iw=IM.vila_on.width,ih=IM.vila_on.height;g.drawImage(IM.vila_on,a*iw,0,(b-a)*iw,ih,s.x+a*W,y,(b-a)*W,H);g.restore()})}
      if(d>0){g.save();g.globalAlpha=d;put(IM.vila_dawn);g.restore()}}
    if(s.dim){/* perspectiva aérea */}}
  for(const b of w.boats||[]){const H=b.w*IM.boat_on.height/IM.boat_on.width,y=hy-H*.90+Math.sin(t*1.7+b.w)*b.w*.004+(b.dy||0);g.save();g.translate(b.x,y+H*.9);g.rotate(Math.sin(t*1.3+b.x*.001)*.006);if(b.flip)g.scale(-1,1);g.drawImage(IM.boat_on,-b.w/2,-H*.9,b.w,H);if(d>0){g.globalAlpha=d;g.drawImage(IM.boat_dawn,-b.w/2,-H*.9,b.w,H)}g.restore()}
  ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;ctx.drawImage(SK,0,0,1080,hy,0,0,1080,hy);
  // água: reflexo ondulado em faixas
  const wb=ctx.createLinearGradient(0,hy,0,1920);wb.addColorStop(0,mix('#1A1D7C','#F7A98E',d));wb.addColorStop(.35,mix('#0D0F52','#6C5BE0',d));wb.addColorStop(1,mix('#05062B','#2C2FC4',d));ctx.fillStyle=wb;ctx.fillRect(0,hy,1080,1920-hy);
  let y=hy;while(y<1920){const z=(y-hy)/(1920-hy);const h=Math.round(2+z*3);const sy=hy-(y-hy)*lerp(1.02,1.30,z)-h;if(sy<0)break;const am=1.5+z*17;const ph=Math.pow(z,.55);const ox=Math.sin(ph*34-t*3.0)*am+Math.sin(ph*15+t*2.1)*am*.8+Math.sin(ph*78-t*5)*am*.22;ctx.globalAlpha=lerp(.88,.42,z)*(.90+.10*Math.sin(ph*60+t*3.4));ctx.drawImage(SK,0,Math.round(sy),1080,h,Math.round((ox-am*2.1)*2)/2,y,1080+am*4.2,h);y+=h}
  ctx.globalAlpha=1;for(let k=0;k<70;k++){const z=Math.pow(rnd(k,71),1.5),yy=hy+6+z*(1920-hy-6),s=.5+.5*Math.sin(t*(2+rnd(k,72)*3)+k*2.4);if(s<.35)continue;const L=14+z*90;ctx.fillStyle=`rgba(${d>.5?'255,244,214':'205,212,255'},${(s-.35)*.42*(1-z*.4)})`;const xx=(rnd(k,73)*1300-110+Math.sin(t*.6+k)*20);ctx.beginPath();ctx.ellipse(xx,yy,L/2,1+z*2.4,0,0,7);ctx.fill()}
  const e=ctx.createLinearGradient(0,hy-2,0,hy+26);e.addColorStop(0,`rgba(255,226,170,${lerp(.35,.7,d)})`);e.addColorStop(1,'rgba(255,226,170,0)');ctx.fillStyle=e;ctx.fillRect(0,hy-2,1080,28)}
// confete determinístico
const CC=['#FFD057','#2CE08A','#FFFFFF','#7C8BFF','#FF6FA8','#FFD057'];
function confete(g,t,t0,o){const n=o.n||90;for(let i=0;i<n;i++){const s=o.s||0;const u=t-t0-(o.d||0)*rnd(i,s+1);if(u<0||u>(o.life||3.2))continue;let x,y;
  if(o.k=='canhao'){const sd=i%2?1:-1;const a=(-Math.PI/2)+sd*(-.12-.55*rnd(i,s+2));const v=o.v*(.55+.6*rnd(i,s+3));const q=(1-Math.exp(-2.3*u))/2.3;x=(sd>0?1080+30:-30)+Math.cos(a)*v*q*1.0;y=o.y+Math.sin(a)*v*q+420*u*u*.55}
  else if(o.k=='estouro'){const a=rnd(i,s+2)*6.283,v=o.v*(.3+.9*rnd(i,s+3)),q=(1-Math.exp(-3*u))/3;x=o.x+Math.cos(a)*v*q;y=o.y+Math.sin(a)*v*q+380*u*u*.5}
  else{x=rnd(i,s+2)*1160-40+Math.sin(u*2+i)*40;y=-60+(o.v||620)*u*(.6+.7*rnd(i,s+3))}
  const w=12+14*rnd(i,s+4),h=20+18*rnd(i,s+5),f=Math.cos(u*(6+8*rnd(i,s+6))+i),al=1-P(u,(o.life||3.2)-.5,o.life||3.2);if(y>1980||y<-80)continue;g.save();g.translate(x,y);g.rotate(u*(2+4*rnd(i,s+7))*(i%2?1:-1)+i);g.scale(Math.abs(f)*.92+.08,1);g.globalAlpha=al*(o.a==null?1:o.a);g.fillStyle=f>0?CC[i%6]:mix(CC[i%6],'#1B1E8F',.28);if(i%5==0){g.beginPath();g.arc(0,0,w*.62,0,7);g.fill()}else g.fillRect(-w/2,-h/2,w,h);g.restore()}}
// balões
function bal(g,n,x,y,h,ang,o={}){const a=clamp((ang+40)/2.5,0,32),i=Math.floor(a),f=a-i;const A=IM[n+'_'+i],B=IM[n+'_'+Math.min(32,i+1)];if(!A)return;const w=h*A.width/A.height;g.save();g.translate(x,y);if(o.r)g.rotate(o.r);if(o.sx)g.scale(o.sx,o.sy||1);if(o.blur)g.filter=`blur(${o.blur}px)`;const al=o.a==null?1:o.a;if(o.sh){g.shadowColor=o.sh;g.shadowBlur=o.sb||60;g.shadowOffsetY=o.so||40}g.globalAlpha=al;g.drawImage(A,-w/2,-h/2,w,h);g.shadowColor='transparent';if(f>.04){g.globalAlpha=al*f;g.drawImage(B,-w/2,-h/2,w,h)}g.restore()}
