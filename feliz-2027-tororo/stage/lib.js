// ---------- utilidades determinísticas ----------
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,k)=>a+(b-a)*k;
const P=(t,a,b)=>clamp((t-a)/(b-a));
const E={out3:x=>1-Math.pow(1-x,3),out5:x=>1-Math.pow(1-x,5),in3:x=>x*x*x,in2:x=>x*x,in5:x=>x**5,io3:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,io5:x=>x<.5?16*x**5:1-Math.pow(-2*x+2,5)/2,expo:x=>x>=1?1:1-Math.pow(2,-10*x),inexpo:x=>x<=0?0:Math.pow(2,10*x-10)};
// mola: 0 -> 1 (f = Hz, d = amortecimento 0..1)
function spring(t,f=2.2,d=.55){if(t<=0)return 0;const w=2*Math.PI*f;if(d>=1){return 1-Math.exp(-w*t)*(1+w*t)}const wd=w*Math.sqrt(1-d*d);return 1-Math.exp(-d*w*t)*(Math.cos(wd*t)+d*w/wd*Math.sin(wd*t))}
const rnd=(i,s=0)=>{let x=Math.sin(i*127.1+s*311.7+17.3)*43758.5453;return x-Math.floor(x)};
const pulse=(t,t0,dec=6)=>t<t0?0:Math.exp(-(t-t0)*dec);
const $=id=>document.getElementById(id);
function el(tag,cls,parent,html){const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;(parent||document.body).appendChild(e);return e}
const show=(e,v)=>{const d=v?'':'none';if(e.style.display!==d)e.style.display=d};
