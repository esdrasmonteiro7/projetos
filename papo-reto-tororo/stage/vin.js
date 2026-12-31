// ================= VINHETA "PAPO RETO COM TORORÓ" =================
// t=0 corresponde à música em 7,20 s. Batidas: .6 .9 1.2 1.5 1.8 | drop 2.1 (música 9,30)
const VIN={};
const NAVY='#0b1640';
const PAL={am:['#FFD21F','#FFC107'],ci:['#19DDF2','#08C4E6'],la:['#FF8A1E','#FF7410'],az:['#1C6BFF','#0F55EA'],rosa:['#FF4D5E','#F23A50']};
function buildVin(root,meta){
  VIN.root=root;VIN.meta=meta;
  VIN.bg=el('canvas','full',root);VIN.bg.width=1080;VIN.bg.height=1920;VIN.g=VIN.bg.getContext('2d');
  VIN.cam=el('div','full',root);VIN.cam.style.transformOrigin='540px 960px';
  // grade pop-art
  VIN.grid=el('div','full',VIN.cam);VIN.tiles=[];
  for(let i=0;i<12;i++){const d=el('div','tile',VIN.grid);const im=el('img','',d);im.src='a/head.png';VIN.tiles.push([d,im])}
  // aneis + confete
  VIN.fx=el('canvas','full',VIN.cam);VIN.fx.width=1080;VIN.fx.height=1920;VIN.f=VIN.fx.getContext('2d');
  // cabeca
  VIN.head=el('img','abs',VIN.cam);VIN.head.src='a/head.png';VIN.head.style.cssText+='left:0;top:0;width:1024px;height:1024px;transform-origin:512px 512px';
  // oculos sozinho (cai antes da cabeça)
  VIN.gl=el('img','abs',VIN.cam);VIN.gl.src='a/oculos.png';VIN.gl.style.cssText+='left:0;top:0;width:1024px;height:1024px;transform-origin:460px 505px';
  // logo
  VIN.logo=el('div','abs',VIN.cam);VIN.logo.style.cssText+='left:0;top:0;width:1344px;height:756px;transform-origin:672px 378px;perspective:1400px';
  VIN.sh=el('img','abs',VIN.logo);VIN.sh.src='a/logo_base.png';VIN.sh.style.cssText+='left:0;top:0;width:1344px;height:756px;filter:brightness(0) blur(16px)';
  VIN.L=[];
  for(const p of meta.letters){const o=el('img','abs',VIN.logo);o.src='a/'+p.n+'_o.png';o.style.cssText+=`left:${p.ox}px;top:${p.oy}px;width:${p.ow}px;height:${p.oh}px`;VIN.L.push({p,o})}
  for(const q of VIN.L){const p=q.p,o=el('img','abs',VIN.logo);o.src='a/'+p.n+'.png';o.style.cssText+=`left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px`;q.i=o;
    const cx=p.x+p.w/2,cy=p.y+p.h/2;q.i.style.transformOrigin=`${cx-p.x}px ${cy-p.y+p.h*.4}px`;q.o.style.transformOrigin=`${cx-p.ox}px ${cy-p.oy+p.h*.4}px`;q.cx=cx;q.cy=cy}
  VIN.full=el('img','abs',VIN.logo);VIN.full.src='a/logo_full.png';VIN.full.style.cssText+='left:0;top:0;width:1344px;height:756px';
  VIN.sweep=el('div','abs',VIN.logo);VIN.sweep.style.cssText+='left:0;top:0;width:1344px;height:756px;-webkit-mask:url(a/logo_full.png) 0 0/1344px 756px;mask:url(a/logo_full.png) 0 0/1344px 756px;mix-blend-mode:soft-light';
  VIN.bits=[];for(const p of meta.bits){const o=el('img','abs',VIN.logo);o.src='a/'+p.n+'.png';o.style.cssText+=`left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px`;VIN.bits.push({p,o})}
  VIN.glint=el('canvas','full',VIN.cam);VIN.glint.width=1080;VIN.glint.height=1920;VIN.gg=VIN.glint.getContext('2d');
  VIN.flash=el('div','full',root);VIN.flash.style.background='#fff';
  VIN.pix=el('canvas','full',root);VIN.pix.width=1080;VIN.pix.height=1920;VIN.pg=VIN.pix.getContext('2d');
}
function rays(g,cx,cy,c1,c2,rot,n=18){g.fillStyle=c1;g.fillRect(-60,-60,1200,2040);g.fillStyle=c2;const R=2300;for(let i=0;i<n;i++){const a=rot+i*2*Math.PI/n;g.beginPath();g.moveTo(cx,cy);g.lineTo(cx+R*Math.cos(a),cy+R*Math.sin(a));g.lineTo(cx+R*Math.cos(a+Math.PI/n),cy+R*Math.sin(a+Math.PI/n));g.fill()}}
function halftone(g,col,y0,y1,maxr,ph=0,step=44){g.fillStyle=col;const up=y1<y0;for(let r=0,y=Math.min(y0,y1);y<=Math.max(y0,y1)+step;y+=step*.5,r++){const k=clamp((y-y0)/(y1-y0));const rad=maxr*k;if(rad<.8)continue;for(let x=((r%2)?step/2:0)-step+((ph*step)%step);x<1080+step;x+=step){g.beginPath();g.arc(x,y,rad,0,7);g.fill()}}}
function star(g,x,y,r,rot,col,n=4,inner=.2){g.save();g.translate(x,y);g.rotate(rot);g.fillStyle=col;g.beginPath();for(let i=0;i<n*2;i++){const q=i%2?r*inner:r,a=i*Math.PI/n-Math.PI/2;g[i?'lineTo':'moveTo'](q*Math.cos(a),q*Math.sin(a))}g.closePath();g.fill();g.restore()}
function seekVin(t,spec,endT,outro){
  const V=VIN;const on=t<endT;show(V.root,on);if(!on)return;
  const beat=k=>pulse(t,k,9);
  // ----- fundo
  const g=V.g;g.save();
  let c=PAL.am,cx=540,cy=900;
  if(t>=.9)c=PAL.ci;if(t>=1.2)c=PAL.la;
  if(t<2.1){rays(g,cx,cy,c[0],c[1],t*.5);halftone(g,'rgba(255,255,255,.55)',760,-60,19,t*.6);halftone(g,t<.9?'rgba(255,122,16,.8)':t<1.2?'rgba(15,85,234,.6)':'rgba(214,28,60,.55)',1250,2000,20,-t*.6)}
  else{cy=880;rays(g,cx,cy,'#1a63ff','#0d47d8',(t-2.1)*.22+.3,20);
    const gr=g.createRadialGradient(cx,cy,60,cx,cy,1250);gr.addColorStop(0,'rgba(60,205,255,.85)');gr.addColorStop(.38,'rgba(30,110,255,.25)');gr.addColorStop(1,'rgba(6,14,70,.86)');g.fillStyle=gr;g.fillRect(0,0,1080,1920);
    halftone(g,'rgba(25,221,242,.30)',560,-60,17,t*.35);
    // equalizador com o espectro real da musica
    if(spec){const n=spec.length,w=1080/n;const ap=E.out3(P(t,2.5,3.2));for(let i=0;i<n;i++){const h=(40+430*spec[i])*ap;const x=i*w;const step=30;for(let y=0;y<h;y+=step){const k=y/470;g.fillStyle=k>.62?'#FF8A1E':k>.36?'#FFD21F':'#19DDF2';g.globalAlpha=.92;g.beginPath();g.roundRect(x+5,1920-y-step+5,w-10,step-7,6);g.fill()}}g.globalAlpha=1}
  }
  g.restore();
  // ----- câmera
  let z=1,sx=0,sy=0,rot=0;
  for(const b of [.6,.9,1.2,1.5,1.8]){z+=.05*beat(b);const s=beat(b)*14;sx+=s*Math.sin((t-b)*95);sy+=s*Math.cos((t-b)*80)}
  for(const [b,a] of [[2.1,40],[2.4,20],[2.7,30],[3.0,10]]){const s=pulse(t,b,8)*a;sx+=s*Math.sin((t-b)*88);sy+=s*Math.cos((t-b)*71);rot+=pulse(t,b,8)*a*.03*Math.sin((t-b)*60)}
  if(t>1.92&&t<2.1){z*=1-.16*E.in2(P(t,1.92,2.1))}
  if(t>=2.1){z*=1+.03*P(t,2.1,5.2);z*=1+.10*pulse(t,2.1,7)}
  // zoom para dentro da lente
  const zk=outro?0:P(t,5.28,5.86);const zz=Math.pow(46,E.in3(zk));
  const HX=540,HY=610,HS=.86;           // cabeça final
  const lens=[HX+(517-512)*HS,HY+(508-512)*HS];
  const ox=lerp(540,lens[0],1),oy=lerp(960,lens[1],1);
  if(zk>0){const k=E.io3(P(t,5.28,5.72));V.cam.style.transform=`translate(${(540-ox)*k}px,${(960-oy)*k}px) translate(${ox}px,${oy}px) scale(${z*zz}) rotate(${-7*E.io3(zk)}deg) translate(${-ox}px,${-oy}px)`;V.cam.style.transformOrigin='0 0'}
  else{V.cam.style.transformOrigin='540px 960px';V.cam.style.transform=`translate(${sx}px,${sy}px) scale(${z}) rotate(${rot}deg)`}
  // ----- óculos caindo + cabeça
  const pre=t<1.5;const fin=t>=2.95;
  show(V.gl,t<1.2);show(V.head,(t>=.86&&pre)||fin);
  const S0=.98,Y0=930;
  if(t<1.2){const k=P(t,.12,.6);// queda em degraus, como pixel
    const st=Math.floor(E.in2(k)*9)/9;const y=lerp(-900,0,k<1?st:1)+(t>=.6?-46*Math.sin(Math.PI*P(t,.6,.78))*(1-P(t,.6,.78)*.3):0);
    V.gl.style.transform=`translate(${28+80*0}px,${Y0-512+y}px) scale(${S0*1.0})`}
  if(t>=.86&&pre){const k=spring(t-.86,3.2,.5);let s=S0*(.35+.65*k),r=-10*(1-k),x=28,y=Y0-512;
    if(t>=1.2){const q=E.out5(P(t,1.2,1.34));s=S0*lerp(1,1.75,q);r=lerp(0,-9,q);x=lerp(28,120,q);y=Y0-512+lerp(0,70,q)}
    V.head.style.transform=`translate(${x}px,${y}px) scale(${s}) rotate(${r}deg)`;V.head.style.transformOrigin='460px 505px'}
  if(fin){const k=spring(t-2.98,2.4,.46);const bob=[3.6,4.2,4.8,5.4,6.0,6.6].reduce((a,b)=>a+pulse(t,b,7),0);
    const y=HY-512+(1-k)*900-26*bob;const r=(1-k)*26+4*Math.sin((t-3)*2.6)*P(t,3.5,4);const rr=zk>0?r*(1-E.out3(P(t,5.2,5.4))):r;
    V.head.style.transformOrigin='512px 512px';V.head.style.transform=`translate(${HX-512}px,${y}px) scale(${HS*(1+.05*bob)},${HS*(1-.015*bob+.05*bob)}) rotate(${rr}deg)`}
  // ----- grade pop-art
  const gridOn=t>=1.5&&t<2.1&&outro!==true;show(V.grid,gridOn);
  if(gridOn){const big=t>=1.8;const cols=big?3:2,rows=big?4:2;const W=1080/cols,H=1920/rows;const cs=['#FFD21F','#19DDF2','#FF8A1E','#1C6BFF','#FF4D5E','#8CF0D0'];
    V.tiles.forEach(([d,im],i)=>{const v=i<cols*rows;show(d,v);if(!v)return;const q=i%cols,r=Math.floor(i/cols);d.style.left=q*W+'px';d.style.top=r*H+'px';d.style.width=W+'px';d.style.height=H+'px';d.style.background=cs[(i*2+r+(big?1:0))%6];
      const dl=(q+r)*.018;const k=spring(t-(big?1.8:1.5)-dl,3.4,.5);const s=(big?.40:.62)*(.62+.38*k);const fl=(q+r)%2?-1:1;im.style.transform=`translate(${W/2-512}px,${H/2-512}px) scale(${s*fl},${s}) rotate(${(q+r)%2?8:-6}deg)`})
  }
  // ----- logo
  const lo=t>=1.98;show(V.logo,lo);
  if(lo){const LS=.93,LY=lerp(960,1240,spring(t-2.86,2.3,.6));const bt=[3.0,3.6,4.2,4.8,5.4,6.0,6.6].reduce((a,b)=>a+pulse(t,b,7),0);
    V.logo.style.transform=`translate(${540-672}px,${LY-378}px) scale(${LS*(1+.022*bt)}) rotate(${.8*Math.sin((t-2.1)*2.1)}deg)`;
    const T0={0:2.1,1:2.4,2:2.7};const full=t>=3.12;show(V.full,full);show(V.sh,t>2.75);V.sh.style.opacity=.42*P(t,2.75,3.1);V.sh.style.transform='translate(10px,22px)';
    V.L.forEach((q,i)=>{const w=i<8?0:i<11?1:2;const j=w==0?i:w==1?i-8:i-11;const n=w==0?8:w==1?3:6;
      const hit=T0[w]+(j-(n-1)/2)*.016+ (w==1?0:.0);const k=P(t,hit-.13,hit);const v=t>hit-.13;show(q.i,v&&!full);show(q.o,v&&!full);if(!v||full)return;
      const e=E.in2(k);const s=k<1?lerp(5.2,1,E.out3(k)):1-.16*Math.sin(Math.PI*Math.min(1,(t-hit)/.13))*Math.exp(-(t-hit)*6)+.06*pulse(t,hit,10);
      const dx=(q.cx-672)*(k<1?(1-E.out3(k))*1.2:0),dy=(k<1?(1-E.out3(k))*-240:0);const r=(1-E.out3(k))*(rnd(i,3)-.5)*70+(k>=1?pulse(t,hit,9)*(rnd(i,5)-.5)*16*Math.cos((t-hit)*40):0);
      const tr=`translate(${dx}px,${dy}px) scale(${s}) rotate(${r}deg)`;q.i.style.transform=tr;q.o.style.transform=tr;q.i.style.opacity=q.o.style.opacity=P(k,0,.35)});
    const sw=P(t,3.55,4.25);V.sweep.style.background=`linear-gradient(105deg,transparent ${sw*150-45}%,rgba(255,255,255,1) ${sw*150-28}%,rgba(255,255,255,1) ${sw*150-22}%,transparent ${sw*150-5}%)`;show(V.sweep,sw>0&&sw<1);
    V.bits.forEach(({p,o},i)=>{const v=t>=3.12;show(o,v);if(!v)return;const k=[3.12,3.6,4.2,4.8].reduce((a,b)=>a+pulse(t,b,6)*(b>3.2?1:0),0);const isS=p.w<72&&p.h>44&&p.w>40;o.style.transform=`scale(${1+.22*k}) rotate(0deg)`})
  }
  // ----- fx: anéis, linhas de velocidade, confete
  const f=V.f;f.clearRect(0,0,1080,1920);
  const ring=(t0,x,y,R,col,w0)=>{const k=P(t,t0,t0+.5);if(k<=0||k>=1)return;f.strokeStyle=col;f.lineWidth=w0*(1-E.out3(k));f.beginPath();f.arc(x,y,R*E.out5(k),0,7);f.stroke()};
  ring(.6,488,922,900,'#fff',70);ring(.6,488,922,640,NAVY,34);ring(2.1,540,900,1500,'#fff',150);ring(2.1,540,900,1100,'#FFD21F',90);ring(2.7,540,1020,1300,'#19DDF2',90);ring(3.0,HX,HY,1000,'#fff',80);
  if(t>=2.1&&t<7){const pc=['#FFD21F','#FF8A1E','#19DDF2','#ffffff','#FF4D5E','#8CF0D0'];
    for(let i=0;i<150;i++){const b=i<80?2.1:3.0;const dt=t-b;if(dt<0)continue;const a=rnd(i,1)*Math.PI*2,sp=700+1700*rnd(i,2),dr=2.6;const m=(1-Math.exp(-dr*dt))/dr;const x=540+Math.cos(a)*sp*m*.8,y=(b==2.1?920:700)+Math.sin(a)*sp*m-260*m+330*dt*dt*.55;if(y>2000||x<-60||x>1140)continue;const s=16+22*rnd(i,4);f.save();f.translate(x,y);f.rotate(rnd(i,5)*6+dt*(rnd(i,6)-.5)*12);f.scale(1,Math.cos(dt*(5+7*rnd(i,7))+i));f.fillStyle=pc[i%6];if(i%5==0){star(f,0,0,s,0,pc[i%6],5,.45)}else if(i%5==1){f.beginPath();f.arc(0,0,s*.5,0,7);f.fill()}else f.fillRect(-s/2,-s*.3,s,s*.6);f.restore()}}
  // ----- brilho na lente
  const gg=V.gg;gg.clearRect(0,0,1080,1920);
  const gl=(t0,x,y,R)=>{const k=P(t,t0,t0+(t0<2?.27:.55));if(k<=0||k>=1)return;const r=R*Math.sin(Math.PI*Math.pow(k,.5));star(gg,x,y,r,k*1.1,'#fff',4,.11);star(gg,x,y,r*.55,k*1.1+Math.PI/4,'rgba(255,255,255,.9)',4,.13);const rg=gg.createRadialGradient(x,y,0,x,y,r*.6);rg.addColorStop(0,'rgba(255,255,255,.85)');rg.addColorStop(1,'rgba(255,255,255,0)');gg.fillStyle=rg;gg.fillRect(x-r,y-r,2*r,2*r)};
  gl(.62,770,880,300);gl(1.24,905,860,460);gl(3.62,HX+70*HS,HY-22,330);gl(4.82,HX-300*HS,HY-40,300);
  // ----- flash
  const fl=Math.max(.9*pulse(t,2.1,14),.35*pulse(t,2.7,16),.3*pulse(t,1.2,18),.5*E.in5(P(t,1.94,2.1))*(t<2.1?1:0));V.flash.style.opacity=fl;show(V.flash,fl>.01);
  // ----- dissolve em pixels revelando o vídeo
  const pk=outro?0:P(t,5.80,6.30);const pg=V.pg;show(V.pix,pk>0||zk>=1);show(V.cam,!(pk>0));show(V.bg,!(pk>0));
  if(pk>0||zk>=1){pg.clearRect(0,0,1080,1920);pg.fillStyle='#000';const s=90;for(let y=0;y<1920;y+=s)for(let x=0;x<1080;x+=s){const d=Math.hypot(x+45-540,y+45-900)/1150;const th=.18+.55*d+.25*rnd(x/90,y/90);const q=clamp((pk-th*.82)/.12);if(q<1){const m=s*(1-q);pg.fillRect(x+(s-m)/2-.5,y+(s-m)/2-.5,m+1,m+1)}}
    // contorno colorido na frente da dissolução
    for(let y=0;y<1920;y+=s)for(let x=0;x<1080;x+=s){const d=Math.hypot(x+45-540,y+45-900)/1150;const th=.18+.55*d+.25*rnd(x/90,y/90);const u=(pk-th*.82)/.12;if(u>-.55&&u<.6&&rnd(x/90,y/90+7)>.45&&pk>0){pg.fillStyle=['#FFD21F','#19DDF2','#FF8A1E','#fff'][Math.floor(rnd(x/90,y/90+3)*4)];const m=s*clamp(1-Math.abs(u)*1.1)*.9;pg.fillRect(x+(s-m)/2,y+(s-m)/2,m,m)}}
  }
}
