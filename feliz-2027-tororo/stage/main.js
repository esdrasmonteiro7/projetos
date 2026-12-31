// ================= FELIZ 2027 · linha do tempo =================
const OFF=2.83,B=60/128,MID=3*B,BAR=k=>MID+k*4*B,TV=1547/60,TEND=(1547+399)/60,SRC_END=20.10;
const src=t=>clamp(t-OFF,0,SRC_END);
let WALL,FACE,GAP;const X={};
// ---------- legendas (tempo da gravação) ----------
const CAPS=[
 [1.31,2.38,[['Olá,',1.31],['meus',1.84],['amigos,',1.97]]],
 [2.38,3.03,[['minhas',2.38],['amigas,',2.57]]],
 [3.03,4.93,[['povo',3.03],['querido',3.30],['de',3.88]]],
 [5.10,6.40,[['Quero,',5.13],['nesse',5.42],['final',5.68],['de',5.98],['ano,',6.13]]],
 [6.40,7.50,[['te',6.41],['desejar',6.51],['aqui',7.01],['um',7.21]]],
 [9.17,10.54,[['com',9.20],['muito',9.36],['amor',9.71,'pk'],['no',9.96],['coração,',10.06]]],
 [10.54,11.42,[['com',10.57],['muitas',10.74],['conquistas,',11.01,'go']]],
 [11.42,12.84,[['que',11.44],['o',11.60],['Menino',11.68,'go'],['Jesus',11.90,'go'],['possa',12.05],['reinar',12.47]]],
 [12.84,13.62,[['em',12.86],['seus',12.95],['lares,',13.12,'go']]],
 [13.66,14.32,[['e',13.68],['você',13.74],['possa',13.92],['ter',14.17]]],
 [14.32,15.40,[['um',14.33],['ano',14.45],['muito',14.62],['próspero.',14.90,'hi']]],
 [15.42,16.44,[['Que',15.44],['2027',15.58,'hi'],['seja',16.36]]],
 [16.44,17.42,[['um',16.46],['ano',16.57],['de',16.70],['bênção',16.82,'go']]],
 [17.42,17.88,[['pra',17.44],['você',17.52]]],
 [17.88,19.06,[['e',17.88],['todos',18.00],['os',18.20],['seus',18.28],['familiares.',18.40,'hi']]]];
// ---------- cartão do vídeo ----------
const LY={N:{x:60,y:1270,w:960,h:196,r:58},F:{x:0,y:0,w:1080,h:1920,r:0},C:{x:40,y:850,w:1000,h:890,r:64},Q:{x:190,y:478,w:700,h:700,r:54}};
const MODES=[[-99,'N'],[3.46,'F'],[5.76,'C'],[7.80,'F'],[14.20,'C'],[16.36,'F'],[20.22,'C'],[21.90,'F'],[22.98,'Q']];
const ZP=[[0,1.02],[8.0,1.03],[12.0,1.16],[13.36,1.05],[16.3,1.03],[18.28,1.05],[21.8,1.0]];
function rectAt(t){let r={...LY.N},q=0;for(let i=1;i<MODES.length;i++){const[tm,m]=MODES[i];if(t<tm-.10)break;const k=spring(t-(tm-.10),1.7,.82);for(const p in r)r[p]=lerp(r[p],LY[m][p],k);q=m=='Q'?k:0}return[r,q]}
const lk=(A,x)=>{const f=clamp(x*29.97,0,A.length-1.001),i=Math.floor(f),k=f-i;return A[i].map((v,j)=>lerp(v,A[i+1][j],k))};
// ---------- matrizes 3x3 ----------
const m3=(a,b)=>{const o=[];for(let i=0;i<3;i++)for(let j=0;j<3;j++)o.push(a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j]);return o};
const inv=m=>{const[a,b,c,d,e,f,g,h,i]=m,A=e*i-f*h,Bb=f*g-d*i,C=d*h-e*g,D=a*A+b*Bb+c*C;return[A,c*h-b*i,b*f-c*e,Bb,a*i-c*g,c*d-a*f,C,b*g-a*h,a*e-b*d].map(v=>v/D)};
const wallM=s=>{const w=lk(WALL,s);return[w[0],w[2],w[4],w[1],w[3],w[5],0,0,1]};
function quadM(q,w=1000,h=370){const[[x0,y0],[x1,y1],[x2,y2],[x3,y3]]=q;const dx1=x1-x2,dx2=x3-x2,dy1=y1-y2,dy2=y3-y2,sx=x0-x1+x2-x3,sy=y0-y1+y2-y3,D=dx1*dy2-dx2*dy1,g=(sx*dy2-dx2*sy)/D,k=(dx1*sy-sx*dy1)/D;return m3([x1-x0+g*x1,x3-x0+k*x3,x0,y1-y0+g*y1,y3-y0+k*y3,y0,g,k,1],[1/w,0,0,0,1/h,0,0,0,1])}
const css=m=>`matrix3d(${m[0]},${m[3]},0,${m[6]},${m[1]},${m[4]},0,${m[7]},0,0,1,0,${m[2]},${m[5]},0,${m[8]})`;
const ap=(m,x,y)=>{const w=m[6]*x+m[7]*y+m[8];return[(m[0]*x+m[1]*y+m[2])/w,(m[3]*x+m[4]*y+m[5])/w]};
// ---------- textos colados na parede ----------
const AR=[];function arp(a,b,ref,quad,html,upd){const d=el('div','arp',X.ar,html);AR.push({a,b,ref:ref/29.97,Q:quadM(quad),d,upd})}
const MES=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
const CK='<svg width="66" height="58" viewBox="0 0 66 58" style="position:absolute;left:42px;top:90px;z-index:2"><path d="M10 30 L27 46 L56 12" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>';
function build(){const st=$('st');X.wc=el('canvas','',st);X.wc.width=1080;X.wc.height=1920;X.w=X.wc.getContext('2d');
  X.ui=el('div','full',st);
  X.hr=el('div','',X.ui);X.hr.id='hr';X.hr.innerHTML='<b>23:59</b>';X.dt=el('div','',X.ui,'<span>quinta-feira, 31 de dezembro</span><span>sexta-feira, 1 de janeiro</span>');X.dt.id='dt';
  X.rg=el('canvas','',X.ui);X.rg.width=1080;X.rg.height=1920;X.r=X.rg.getContext('2d');X.n3=el('div','',X.ui,'<span>3</span><span>2</span><span>1</span>');X.n3.id='n3';
  X.tt=el('div','tt',st);X.tt.style.top='196px';X.tt.innerHTML=[...'Manacapuru'].map(c=>`<span style="display:inline-block">${c}</span>`).join('');X.tt.style.textShadow='0 10px 50px rgba(8,9,60,.7)';
  X.bb=el('div','full',st);X.bl=el('canvas','',X.bb);X.bl.width=1080;X.bl.height=1920;X.b=X.bl.getContext('2d');
  X.bub=[['v',540,452,122,20.33],['avo',196,300,98,20.84],['avoh',884,300,98,20.93],['mulher',262,610,106,21.02],['homem',818,610,106,21.11],['menina',400,196,84,21.20],['menino',680,196,84,21.27],['bebe',540,690,78,21.36]].map(([n,x,y,r,t0])=>{const d=el('div','bub',X.bb,n=='v'?'':`<img src="a/${n}.png">`);Object.assign(d.style,{left:x-r+'px',top:y-r+'px',width:2*r+'px',height:2*r+'px'});if(n=='v'){d.style.background='linear-gradient(160deg,#5B5DFF,#2F31D6)';d.innerHTML='<div style="font:800 64px/236px P;text-align:center;letter-spacing:-.04em">você</div>'}return{d,x,y,r,t0}});
  X.card=el('div','',st);X.card.id='card';X.cv=el('canvas','',X.card);X.cv.width=1080;X.cv.height=1920;X.c=X.cv.getContext('2d');X.gd=el('div','full',X.card);X.ar=el('div','',X.card);X.ar.style.cssText='position:absolute;left:0;top:0;width:0;height:0';
  X.nt=el('div','',st,'<div id=ntc><div class=av><img src="a/logo_foto.png"></div><div class=t>Tororó</div><div class=m>Mensagem de Ano Novo pra você</div><div class=n>agora</div></div>');X.nt.id='nt';
  X.pg=el('div','arp',st,'<div class=cal><div class=h>DEZ</div><div class=d>31</div></div>');
  X.tk=el('canvas','',st);X.tk.width=1080;X.tk.height=1920;X.k=X.tk.getContext('2d');
  X.fz=el('div','tt',st);X.fz.style.cssText+='top:150px;font-size:250px;font-style:italic';X.fz.innerHTML=[...'Feliz'].map(c=>`<span style="display:inline-block">${c}</span>`).join('');X.fz.style.textShadow='0 14px 50px rgba(20,20,120,.45)';
  X.lgb=el('div','full',st);X.lgb.style.background='radial-gradient(620px 300px at 540px 1392px,rgba(8,9,60,.78),rgba(8,9,60,.45) 55%,rgba(8,9,60,0) 100%)';X.lg=el('div','',st,'<img src="a/logo_foto.png" style="position:absolute;left:0;top:0;height:100%"><img src="a/logo_txt.png" style="position:absolute;right:0;top:0;height:100%">');X.lg.style.cssText='position:absolute;left:150px;top:1254px;width:780px;height:278px';
  X.ov=el('canvas','',st);X.ov.width=1080;X.ov.height=1920;X.o=X.ov.getContext('2d');
  X.fr=el('div','',st);X.fr.style.cssText='position:absolute;border:12px solid #fff';
  X.cap=el('div','full',st);X.caps=CAPS.map(([a,b,ws])=>{const d=el('div','cap',X.cap);const w=ws.map(([s,t,c])=>{const e=el('span','w '+(c||''),d);e.textContent=s;d.appendChild(document.createTextNode(' '));return{e,t:t+OFF,c}});return{d,a:a+OFF,b:b+OFF,w}});
  X.vn=el('canvas','',st);X.vn.width=1080;X.vn.height=1920;X.v=X.vn.getContext('2d');X.fl=el('div','full',st);X.fl.style.background='#fff';
  // logo na parede
  arp(4.16,5.95,50,[[130,205],[940,62],[945,392],[138,482]],'<img src="a/logo_foto.png" style="position:absolute;left:0;top:7px;height:356px"><img src="a/logo_txt.png" style="position:absolute;left:313px;top:7px;height:356px">',(t,d)=>{const[p,q]=d.children;const k=spring(t-4.20,2.3,.58);p.style.transform=`scale(${Math.max(0,k)}) rotate(${(1-k)*-40}deg)`;const w=E.out5(P(t,4.36,4.92));q.style.clipPath=`inset(0 ${100*(1-w)}% 0 0)`;q.style.transform=`translateX(${(1-w)*-150}px)`});
  // calendário
  arp(8.16,10.75,190,[[150,150],[930,60],[930,420],[155,470]],'<div class=cal style="opacity:0"><div class=h>JAN</div><div class=d>1</div></div><div class=cal><div class=h>DEZ</div><div class=d>31</div></div>',(t,d)=>{const[j,z]=d.children;const k=spring(t-8.20,2.3,.60);j.style.opacity=t>8.9?1:0;show(z,t<TEAR);const pu=1+.10*pulse(t,TEAR,7)*Math.sin((t-TEAR)*22+1.2);const tr=`scale(${Math.max(0,k)*pu}) rotate(${(1-k)*-16-2}deg)`;j.style.transform=z.style.transform=tr});
  // meses
  arp(16.45,18.45,440,[[130,245],[960,95],[955,440],[145,530]],MES.map((m,i)=>`<div class=mm style="left:${8+(i%6)*166}px;top:${14+Math.floor(i/6)*180}px"><i></i><b>${m}</b>${CK}</div>`).join(''),(t,d)=>{[...d.children].forEach((e,i)=>{const c=i%6,r=Math.floor(i/6);const k=spring(t-(16.55+c*.045+r*.05),2.5,.66),x=E.in3(P(t,18.14+c*.012,18.32+c*.012));const f=17.30+i*.058,g=E.out3(P(t,f,f+.22));e.style.transform=`scale(${Math.max(0,k)*(1-x)*(1+.16*pulse(t,f,9)*(t>f?1:0))})`;e.firstChild.style.clipPath=`circle(${g*130}px at 50% 110%)`;e.querySelector('path').setAttribute('stroke-dashoffset',1-E.out3(P(t,f+.06,f+.30)))})});
  // 2027 -> bênção
  arp(18.20,20.45,490,[[140,235],[990,85],[985,435],[150,535]],`<div class="wt" style="overflow:hidden;padding:0">${[...'2027'].map(c=>`<span style="display:inline-block">${c}</span>`).join('')}</div><div class="wt" style="font-size:262px;line-height:350px">${[...'bênção'].map(c=>`<span class=gold style="display:inline-block;padding:20px 12px;margin:-20px -12px">${c}</span>`).join('')}</div>`,(t,d)=>{d.style.opacity=1-P(t,20.10,20.26);const[a,b]=d.children;[...a.children].forEach((e,i)=>{const k=spring(t-(18.24+i*.05),2.3,.68),x=E.in3(P(t,19.44+i*.03,19.66+i*.03));e.style.transform=`translateY(${(1-k)*380-x*400}px)`});[...b.children].forEach((e,i)=>{const k=spring(t-(19.60+i*.045),2.1,.60);e.style.transform=`translateY(${(1-k)*330}px) rotate(${(1-k)*14}deg)`;e.style.opacity=P(t,19.60+i*.045,19.70+i*.045);const s=((t-19.95)/.8);e.style.filter=`brightness(${1+.55*Math.exp(-Math.pow((s*1.3-.15-i/6)*5,2))})`})});
}
const TEAR=8.98;
const FW=[ // cena W0
 {s:0,t:1.41,x:540,y:560,R:430,c:GO,c2:WH,n:130},{s:0,t:1.64,x:210,y:760,R:270,c:GR,c2:WH},{s:0,t:1.88,x:930,y:930,R:300,c:BL,c2:WH},{s:0,t:2.11,x:480,y:900,R:250,c:PK},{s:0,t:2.34,x:800,y:1000,R:260,c:GO,k:'salgueiro',n:60},{s:0,t:2.58,x:170,y:930,R:260,c:CY,c2:WH},{s:0,t:2.81,x:640,y:640,R:320,c:GO,c2:GR},{s:0,t:3.05,x:300,y:560,R:260,c:WH,c2:BL},{s:0,t:3.28,x:850,y:560,R:280,c:GR},
 {s:1,t:5.72,x:180,y:520,R:200,c:GO,c2:WH},{s:1,t:6.09,x:900,y:560,R:230,c:GR,c2:WH},{s:1,t:6.45,x:330,y:640,R:210,c:PK},{s:1,t:6.80,x:560,y:560,R:290,c:GO,c2:WH,n:110},{s:1,t:7.03,x:140,y:420,R:200,c:CY},{s:1,t:7.27,x:930,y:430,R:220,c:BL,c2:WH},{s:1,t:7.50,x:640,y:650,R:220,c:GO,k:'salgueiro',n:56},
 {s:4,t:22.55,x:200,y:900,R:270,c:GO,c2:WH,up:0},{s:4,t:22.78,x:880,y:980,R:290,c:GR,c2:WH,up:0},{s:4,t:23.20,x:110,y:600,R:260,c:BL,c2:WH},{s:4,t:23.44,x:960,y:560,R:270,c:GO,k:'salgueiro',n:64},{s:4,t:23.67,x:540,y:1040,R:330,c:PK,c2:WH},{s:4,t:23.91,x:170,y:930,R:310,c:GO,c2:WH,n:120},{s:4,t:24.14,x:910,y:900,R:310,c:GR,c2:WH},{s:4,t:24.38,x:90,y:480,R:240,c:CY},{s:4,t:24.61,x:1000,y:420,R:240,c:PK},{s:4,t:24.84,x:330,y:1050,R:290,c:GO,k:'salgueiro',n:70},{s:4,t:25.08,x:800,y:1040,R:300,c:BL,c2:WH},{s:4,t:25.31,x:130,y:720,R:270,c:GR},{s:4,t:25.55,x:950,y:700,R:280,c:GO,c2:WH}];
const FV=[{t:22.03,x:150,y:1640,R:270,c:GO,c2:WH,up:0},{t:22.03,x:930,y:1660,R:290,c:GR,c2:WH,up:0},{t:22.30,x:540,y:1740,R:240,c:WH,c2:BL,up:0},{t:22.52,x:960,y:1420,R:220,c:PK,up:0},{t:22.62,x:110,y:1400,R:220,c:CY,up:0}];
const HB=[[112,360,12.05,-6,0],[968,300,12.16,8,0],[230,150,12.34,5,0],[880,180,12.44,-8,0],[20,560,12.62,10,16],[1040,250,12.72,-4,0],[150,230,12.86,-8,0],[930,430,13.00,6,0],[60,170,13.14,4,0],[1010,150,13.3,4,0]];
const heart=(g,x,y,s)=>{g.beginPath();for(let i=0;i<=60;i++){const a=i/60*6.2832,X_=16*Math.sin(a)**3,Y=-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))-2.4;i?g.lineTo(x+X_*s/16,y+Y*s/16):g.moveTo(x+X_*s/16,y+Y*s/16)}g.closePath()};
function frame(t){
  // tremor
  let sx=0,sy=0;for(const[b,a]of[[MID,9],[10.78,14],[22.03,10]]){const s=pulse(t,b,8)*a;if(s>.3){sx+=s*Math.sin((t-b)*88);sy+=s*Math.cos((t-b)*73)}}$('st').style.transform=(sx||sy)?`translate(${sx}px,${sy}px) scale(1.018)`:'none';
  // ===== cenário =====
  const cd=P(t,0,4);let w=null,push=1;
  if(t<4.3){const m=E.out3(P(t,MID,MID+1.6));w={id:0,hy:1262,strip:{x:lerp(-180,-215,cd),w:1500,on:1},far:1.1,boats:[{x:lerp(820,905,cd),w:330,dy:16},{x:lerp(110,250,cd),w:640,dy:62}]};push=1.02+.05*E.io3(P(t,0,4))+.03*pulse(t,MID,4)}
  else if(t>5.55&&t<8.35){const u=P(t,5.6,8.3);w={id:1,hy:770,strip:{x:lerp(-330,-420,u),w:1640,on:1},far:1,boats:[{x:lerp(430,640,E.out3(P(t,5.6,8.4))),w:800,dy:56}]};push=1.05-.03*u}
  else if(t>14.0&&t<16.95){const u=P(t,14.1,16.8);w={id:2,hy:770,star:{x:540,y:205,k:E.out3(P(t,14.25,15.0))*(1+.10*pulse(t,15.30,3)),beam:E.out3(P(t,14.75,15.5))},strip:{x:lerp(-150,-430,E.io3(u)*.6+u*.4),w:1720,on:[0,1,2,3,4,5].map(i=>{const o=15.28+[2,1,3,4,0,5].indexOf(i)*.13;return E.out3(P(t,o,o+.22))})}};push=1.02+.02*u}
  else if(t>20.0&&t<22.45){const u=P(t,20.1,22.3);w={id:3,hy:795,dawn:1,sun:lerp(-60,250,E.out3(P(t,20.1,21.8))),strip:{x:lerp(-50,-90,u),w:1260,on:1},boats:[]};push=1.03}
  else if(t>22.86&&t<TV+1.0){const u=P(t,22.9,26.7);w={id:4,hy:1222,dawn:0,strip:{x:lerp(-190,-240,u),w:1520,on:1},far:1.1,boats:[]};push=1.06-.03*E.out3(u)}
  show(X.wc,!!w);if(w){world(X.w,t,w);X.wc.style.transform=`scale(${push})`;X.wc.style.transformOrigin=`540px ${w.hy}px`}
  // ===== abertura =====
  const ui=t<4.1;show(X.ui,ui);if(ui){const o=1-P(t,3.36,3.62);X.ui.style.opacity=o;const p=spring(t-MID,2.4,.45);const b=X.hr.firstChild;const nv=t>=MID;const tx=nv?'00:00':'23:59';if(b.textContent!=tx)b.textContent=tx;const beat=t<MID?pulse(t%B,0,11)*.018:0;b.style.transform=`scale(${nv?lerp(1.32,1,p):1+beat})`;b.style.textShadow=nv?`0 0 ${lerp(120,46,E.out3(P(t,MID,MID+1)))}px rgba(255,214,120,${lerp(.95,.40,E.out3(P(t,MID,MID+1.2)))})`:'0 6px 40px rgba(8,9,60,.45)';
    const dk=E.io3(P(t,MID-.02,MID+.34));X.dt.children[0].style.transform=`translateY(${-60*dk}px)`;X.dt.children[1].style.transform=`translateY(${60*(1-dk)}px)`;
    // anel da contagem
    const g=X.r;g.clearRect(0,0,1080,1920);const k=t/B;if(t<MID+.7){const q=E.out3(P(t,MID,MID+.6)),R=212+q*640,al=1-q;g.lineCap='round';g.lineWidth=lerp(20,3,q);g.strokeStyle=`rgba(255,255,255,${.20*al})`;g.beginPath();g.arc(540,900,R,0,7);g.stroke();const f=t<MID?1-t/MID:1;g.strokeStyle=nv?`rgba(255,208,87,${al})`:'#3DF08F';if(f>.004){g.beginPath();g.arc(540,900,R,-Math.PI/2,-Math.PI/2+f*6.2832);g.stroke()}
      if(!nv)for(let i=0;i<60;i++){const a=i/60*6.2832-1.5708,on=i/60<f;g.strokeStyle=`rgba(255,255,255,${on?.55:.14})`;g.lineWidth=i%5?3:6;g.beginPath();g.moveTo(540+Math.cos(a)*246,900+Math.sin(a)*246);g.lineTo(540+Math.cos(a)*(i%5?262:270),900+Math.sin(a)*(i%5?262:270));g.stroke()}}
    [...X.n3.children].forEach((e,i)=>{const u=t-i*B+(i==0?.10:0);const v=u>0&&u<B+(i==0?.10:0)+.10;show(e,v);if(!v)return;const inn=E.out5(P(u,0,.20)),ou=E.in2(P(u,B+(i==0?.1:0)-.07,B+(i==0?.1:0)+.07));e.style.opacity=Math.min(P(u,0,.07),1-ou);e.style.transform=`scale(${lerp(1.7,1,inn)*lerp(1,.6,ou)})`;e.style.filter=`blur(${(1-inn)*18+ou*14}px)`})}
  // ===== título Manacapuru =====
  {const v=t>6.6&&t<8.1;show(X.tt,v);if(v)[...X.tt.children].forEach((e,i)=>{const k=spring(t-(6.76+i*.036),2.3,.58),x=E.in3(P(t,7.70+i*.008,7.90+i*.008));e.style.transform=`translateY(${(1-k)*190-x*120}px) rotate(${(1-k)*18}deg)`;e.style.opacity=P(t,6.76+i*.036,6.86+i*.036)*(1-x)})}
  // ===== família =====
  {const v=t>20.1&&t<22.4;show(X.bb,v);if(v){const g=X.b;g.clearRect(0,0,1080,1920);const c=X.bub[0];g.lineCap='round';X.bub.forEach((q,i)=>{const k=spring(t-q.t0,2.4,.55),fl=Math.sin(t*2.2+i*1.7)*7;q.k=k;q.yy=q.y+fl;q.d.style.transform=`translateY(${fl}px) scale(${Math.max(0,k)})`;show(q.d,t>q.t0);if(i&&t>q.t0-.06){const m=E.out3(P(t,q.t0-.06,q.t0+.20));g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=7;g.setLineDash([2,17]);g.beginPath();g.moveTo(c.x,c.yy);g.lineTo(lerp(c.x,q.x,m),lerp(c.yy,q.yy,m));g.stroke();g.setLineDash([])}})}}
  // ===== notificação e cartão =====
  const[r,kq]=rectAt(t);const s=src(t);const inn=spring(t-2.11,1.9,.70);
  {const v=t>2.10&&t<4.0;show(X.nt,v);if(v){const op=P(t,3.38,3.60);const tap=.045*(P(t,3.20,3.27)-P(t,3.30,3.44));Object.assign(X.nt.style,{left:r.x+'px',top:r.y+(1-inn)*330+'px',width:r.w+'px',height:r.h+'px',borderRadius:Math.max(0,r.r)+'px',opacity:Math.min(P(t,2.11,2.23),1-op),transform:`scale(${(1-tap)*lerp(.88,1,inn)})`,background:'rgba(98,102,236,.72)',boxShadow:'0 26px 70px rgba(6,7,50,.5), inset 0 0 0 2px rgba(255,255,255,.22)'});$('ntc').style.opacity=1-P(t,3.36,3.46);$('ntc').style.transform=`translate(${(r.w-960)/2}px,${(r.h-196)/2}px)`}}
  const cv=t>3.38&&t<TV+1.0&&!(t>10.70&&t<11.90);show(X.card,cv);
  if(cv){const W=Math.max(4,Math.round(r.w)),H=Math.max(4,Math.round(r.h));Object.assign(X.card.style,{left:r.x+'px',top:r.y+'px',width:r.w+'px',height:r.h+'px',borderRadius:Math.max(0,r.r)+'px',opacity:P(t,3.38,3.56)});const kF=clamp((r.h-890)/1030);
    X.card.style.boxShadow=`0 36px 90px rgba(6,7,50,${.55*(1-kF)})`;X.card.style.transform=kq>0?`rotate(${-2.2*kq}deg)`:'none';
    if(X.cv.width!=W||X.cv.height!=H){X.cv.width=W;X.cv.height=H}
    let z=ZP[0][1];ZP.forEach(([a,v],i)=>{if(i&&t>=a)z=lerp(z,v,i==2?1:E.io3(P(t,a,a+.55)))});z+=.010*Math.max(0,t-4)%.06*0;z*=1+.10*(1-E.out3(P(t,3.4,4.3)))+.012*pulse(t,22.03,5);
    const S0=Math.max(W/1080,H/1920)*lerp(1.12,z,kF),S=lerp(S0,W/960*(1+.02*P(t,22.9,26.5)),clamp(kq));const[fx,fy]=lk(FACE,s);
    let ax=W/2-fx*S,ay=H*lerp(.40,.41,kF)-fy*S;ax=lerp(ax,W/2-588*S,clamp(kq));ay=lerp(ay,H/2-1015*S,clamp(kq));ax=clamp(ax,W-1080*S,0);ay=clamp(ay,H-1920*S,0);
    if(X.img){X.c.imageSmoothingQuality='high';X.c.drawImage(X.img,ax,ay,1080*S,1920*S)}
    const cg=clamp(P(t,4.0,4.3))*(1-P(t,21.8,22.1));X.gd.style.background=`linear-gradient(180deg,rgba(7,9,58,0) ${lerp(40,60,kF)}%,rgba(7,9,58,${lerp(.62,.60,kF)}) ${lerp(72,78,kF)}%,rgba(7,9,58,${lerp(.80,.88,kF)}) 100%)`;X.gd.style.height=r.h+'px';X.gd.style.width=r.w+'px';X.gd.style.opacity=cg*.92;
    X.M=m3([S,0,ax,0,S,ay,0,0,1],wallM(s))}
  // colados na parede
  for(const q of AR){const v=cv&&t>=q.a&&t<q.b;show(q.d,v);if(!v)continue;const m=m3(X.M,m3(inv(wallM(q.ref)),q.Q));q.m=m;q.d.style.transform=css(m);q.upd(t,q.d)}
  // folha do calendário caindo
  {const u=t-TEAR,v=u>=0&&u<1.0;show(X.pg,v);if(v){const q=AR[1],m=q.m;const[cx,cy]=ap(m,500,185);const e=E.in2(P(u,0,.95));const sc=1+1.5*e;X.pg.style.transform=`translate(${cx+(-190*u-260*e)}px,${cy-150*Math.sin(Math.min(1,u*2.6)*3.14)*.5+1750*e}px) perspective(1400px) rotateZ(${-38*u-60*e}deg) rotateX(${55*Math.sin(u*7)}deg) rotateY(${40*Math.sin(u*5+.4)*P(u,0,.2)}deg) scale(${sc}) translate(${-cx}px,${-cy}px) ${css(m)}`}}
  // ===== FELIZ 2027 =====
  {const a=10.14,v=t>a&&t<12.75;show(X.tk,v);show(X.fz,t>10.30&&t<12.5);if(v){const g=X.k;g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.clearRect(0,0,1080,1920);const q=AR[1];let[cx,cy]=q.m?ap(q.m,500,185):[540,250];X.cc=X.cc||null;
      const cir=(t0,c)=>{const k=E.in2(P(t,t0,t0+.40))*.55+E.io3(P(t,t0,t0+.44))*.45;if(k<=0)return;g.fillStyle=c;g.beginPath();g.arc(cx,cy,k*2050,0,7);g.fill()};
      if(t<10.75){cir(a,'#2CE08A');cir(a+.07,'#FFFFFF');g.save();const k=E.in2(P(t,a+.13,a+.53))*.55+E.io3(P(t,a+.13,a+.57))*.45;g.beginPath();g.arc(cx,cy,k*2050,0,7);g.clip()}
      const G=g.createRadialGradient(540,900,80,540,900,1250);G.addColorStop(0,'#6E70FF');G.addColorStop(.55,'#4042ED');G.addColorStop(1,'#2A2CC0');g.fillStyle=G;g.fillRect(0,0,1080,1920);
      g.save();g.translate(540,900);g.rotate(t*.22);g.fillStyle='rgba(255,255,255,.07)';for(let i=0;i<14;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,1500,i*Math.PI/7,i*Math.PI/7+Math.PI/14);g.fill()}g.restore();
      const wv=P(t,10.78,11.5);if(wv>0&&wv<1){g.strokeStyle=`rgba(255,255,255,${.8*(1-wv)})`;g.lineWidth=50*(1-wv);g.beginPath();g.arc(540,900,E.out3(wv)*1150,0,7);g.stroke()}
      confete(g,t,10.80,{k:'estouro',x:540,y:900,v:3000,n:110,s:3,life:2.4});
      [['2',296,690,0,-1],['0',778,690,1,1],['2',300,1262,2,-1],['7',776,1262,3,1]].forEach(([n,x,y,i,sg])=>{const t0=10.78+i*B/4,u=t-t0;if(u<0)return;const k=spring(u,2.5,.42);const ex=E.in3(P(t,11.93+i*.03,12.6+i*.03));bal(g,n,x+Math.sin(t*1.9+i)*6,y+Math.sin(t*2.4+i*1.3)*10-ex*1500,590*Math.max(.02,k),sg*lerp(38,9,E.out3(P(u,0,.7)))+Math.sin(u*3.4+i)*12,{r:sg*(1-k)*.35+Math.sin(t*2+i)*.02,sh:'rgba(16,18,110,.50)',sb:50,so:34})});
      if(t<10.75)g.restore();
      const hk=P(t,11.92,12.42);if(hk>0){g.fillStyle='#FF2F5F';heart(g,540,960,E.in2(hk)*2600+Math.sin(hk*3.14)*150);g.fill();const h2=P(t,12.04,12.56);if(h2>0){g.globalCompositeOperation='destination-out';heart(g,540,960,E.in2(h2)*2700+Math.sin(h2*3.14)*60);g.fill();g.globalCompositeOperation='source-over'}}
    }
    if(t>10.30&&t<12.5){const hx=P(t,11.92,12.2);X.fz.style.opacity=1-hx;[...X.fz.children].forEach((e,i)=>{const k=spring(t-(10.40+i*.045),2.4,.55);e.style.transform=`translateY(${(1-k)*260-hx*200}px) rotate(${(1-k)*-16}deg)`;e.style.opacity=P(t,10.40+i*.045,10.48+i*.045)})}}
  // ===== frente: corações, estrelas, confete, fogos, final =====
  const g=X.o;g.clearRect(0,0,1080,1920);
  if(t>12&&t<15.4)HB.forEach(([x,h,t0,a,bl],i)=>{const u=t-t0;if(u<0)return;const y=2050+h/2-u*(1150+130*rnd(i,5))-90*u*u;if(y<-h)return;const xx=x+Math.sin(u*2.6+i)*22;const n=E.out3(P(t,14.0,14.3));g.save();g.globalAlpha=1-n;g.strokeStyle='rgba(255,255,255,.6)';g.lineWidth=2.5;g.beginPath();g.moveTo(xx,y+h*.40);g.bezierCurveTo(xx+18*Math.sin(u*4),y+h*.7,xx-18*Math.sin(u*4+1),y+h*1.0,xx+6,y+h*1.35);if(!bl)g.stroke();g.restore();bal(g,'heart',xx,y,h,Math.sin(u*2.3+i*2)*26,{r:a*.0174+Math.sin(u*2+i)*.06,blur:bl,a:1-n,sh:bl?null:'rgba(60,0,30,.35)',sb:34,so:22})});
  if(t>13.3&&t<14.6&&X.M){const m=m3(X.M,m3(inv(wallM(440/29.97)),quadM([[130,245],[960,95],[955,440],[145,530]])));[[110,250,190],[300,150,230],[520,105,290],[735,150,230],[910,240,190]].forEach(([x,y,h],i)=>{const o=[2,1,3,0,4].indexOf(i);const t0=13.40+o*.10,u=t-t0;if(u<0)return;const k=spring(u,2.5,.45)*(1-E.in3(P(t,14.12+o*.02,14.30+o*.02)));if(k<=.01)return;const[px,py]=ap(m,x,y);bal(g,'star',px,py+Math.sin(t*3+i)*6,h*k,lerp(40,0,E.out3(P(u,0,.6)))*(i%2?1:-1)+Math.sin(u*4+i)*16,{r:(i-2)*.09,sh:'rgba(4,8,60,.45)',sb:30,so:20})})}
  if(t>19.5&&t<20.5){/* luz da bênção */const k=E.out3(P(t,19.60,20.0))*(1-P(t,20.18,20.42));g.save();g.globalCompositeOperation='lighter';for(let i=0;i<9;i++){const a=(i-4)*.17+Math.sin(t*.9+i)*.03;g.save();g.translate(560,-160);g.rotate(a);const q=g.createLinearGradient(0,0,0,1700);q.addColorStop(0,`rgba(255,222,140,${.26*k})`);q.addColorStop(1,'rgba(255,222,140,0)');g.fillStyle=q;g.beginPath();g.moveTo(-14,0);g.lineTo(14,0);g.lineTo(80+20*rnd(i,3),1700);g.lineTo(-80-20*rnd(i,4),1700);g.fill();g.restore()}g.restore()}
  if(t>19.5&&t<20.7){const al=1-P(t,20.2,20.5);for(let i=0;i<70;i++){const u=t-19.55-rnd(i,11)*.5;if(u<0)continue;const x=rnd(i,12)*1080+Math.sin(u*2+i)*26,y=-20+u*(900+900*rnd(i,13)),R=3+8*rnd(i,14),o=al*(.45+.55*Math.sin(t*14+i))*.95;if(o<=0)continue;const q=g.createRadialGradient(x,y,0,x,y,R*2.4);q.addColorStop(0,`rgba(255,247,214,${o})`);q.addColorStop(.35,`rgba(255,208,87,${o*.8})`);q.addColorStop(1,'rgba(255,200,80,0)');g.fillStyle=q;g.fillRect(x-R*3,y-R*3,R*6,R*6)}}
  if(t>21.9&&t<23.5){for(const b of FV)burst(g,b,t,1920);confete(g,t,22.03,{k:'canhao',y:1500,v:4300,n:130,s:5,life:3.0,a:1-P(t,23.0,23.45)})}
  // final
  const fin=t>22.9&&t<TV+1.0;if(fin){[['2',178,0],['0',418,1],['2',660,2],['7',894,3]].forEach(([n,x,i])=>{const t0=23.02+i*B/4,u=t-t0;if(u<0)return;const k=spring(u,2.2,.48);bal(g,n,x+Math.sin(t*1.7+i)*4,302+Math.sin(t*2.1+i*1.2)*9+(1-k)*300,318*Math.max(.02,k),(i%2?1:-1)*lerp(36,6,E.out3(P(u,0,.8)))+Math.sin(u*2.6+i)*13,{r:Math.sin(t*1.8+i)*.025,sh:'rgba(4,5,50,.55)',sb:36,so:22})});if(t>23.9)confete(g,t,23.91,{d:1.6,n:60,s:9,v:560,life:4.2})}
  show(X.lg,fin);show(X.lgb,fin);if(fin){X.lgb.style.opacity=P(t,23.2,23.6);const k=spring(t-23.40,2.0,.66);const[p,q]=X.lg.children;p.style.transform=`scale(${Math.max(0,k)}) rotate(${(1-k)*-30}deg)`;const w_=E.out5(P(t,23.54,24.15));q.style.clipPath=`inset(0 ${100*(1-w_)}% 0 0)`;q.style.transform=`translateX(${(1-w_)*-120}px)`}
  show(X.fr,fin&&cv);if(fin)Object.assign(X.fr.style,{left:r.x-10+'px',top:r.y-10+'px',width:r.w+20+'px',height:r.h+20+'px',borderRadius:r.r+10+'px',transform:X.card.style.transform,opacity:P(kq,.5,.95)});
  X.fl.style.opacity=.85*(t>=22.95?Math.exp(-(t-22.95)*9):0);show(X.fl,t>=22.95&&t<23.5);
  // ===== legendas =====
  for(const p of X.caps){const v=t>=p.a-.05&&t<p.b;show(p.d,v);if(!v)continue;const o=1-P(t,p.b-.08,p.b);p.d.style.opacity=o;p.d.style.transform=`translate(-50%,-50%) translateY(${-12*(1-o)}px)`;for(const w_ of p.w){const u=t-(w_.t-.05),k=E.out3(P(u,0,.22));w_.e.style.opacity=P(u,0,.12);w_.e.style.filter=k<.98?`blur(${(1-k)*12}px)`:'none';const pop=w_.c?1+.09*Math.exp(-Math.max(0,u-.05)*9)*P(u,0,.05):1;w_.e.style.transform=`translateY(${(1-k)*28}px) scale(${pop})`}}
  // ===== vinheta oficial =====
  {const f=Math.floor((t-TV)*60+1e-3);const v=f>=0;show(X.vn,v);if(v&&X.vi){const c=X.v;c.clearRect(0,0,1080,1920);c.drawImage(X.vi,0,0);if(f<GAP.length&&f<57){const[a,b]=f==0?[0,1080]:GAP[f];if(b-a>4)c.clearRect(a,0,b-a,1920)}}}
}
// ---------- quadros ----------
const cache={};const pic=src_=>cache[src_]||(cache[src_]=new Promise(r=>{const i=new Image();i.onload=()=>i.decode().then(()=>r(i),()=>r(i));i.onerror=()=>r(null);i.src=src_}));
window.seek=async t=>{const jobs=[];if(t>3.3&&t<TV+1.0){const n=clamp(Math.floor(src(t)*29.97+.02),0,602);jobs.push(pic(`f/${String(n).padStart(5,'0')}.jpg`).then(i=>X.img=i))}if(t>=TV-1e-3){const n=clamp(Math.floor((t-TV)*60+1e-3)+1,1,399);jobs.push(pic(`v/${String(n).padStart(5,'0')}.jpg`).then(i=>X.vi=i))}await Promise.all(jobs);const ks=Object.keys(cache);if(ks.length>14)ks.slice(0,ks.length-8).forEach(k=>delete cache[k]);frame(t);return 1};
window.ready=(async()=>{const J=async f=>(await fetch(f)).json();[WALL,FACE,GAP]=await Promise.all([J('a/wall.json'),J('a/face.json'),J('a/gap.json')]);
  const L=[];for(const k of['vila_on','vila_off','vila_dawn','boat_on','boat_dawn'])L.push(imgLoad(k,`a/${k}.webp`));for(const n of['2','0','7','heart','star'])for(let i=0;i<33;i++)L.push(imgLoad(`${n}_${i}`,`a/b/${n}_${String(i).padStart(2,'0')}.webp`));await Promise.all(L);build();await document.fonts.load('800 40px P');await Promise.all(['500 40px P','600 40px P','700 40px P','800 40px P','900 40px P','italic 800 40px P','italic 900 40px P','500 40px D','600 40px D','700 40px D'].map(f=>document.fonts.load(f)));await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)));await seek(0)})();
