import sys, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFilter
import pessoa
f,S,o=sys.argv[1],int(sys.argv[2]),sys.argv[3]; PX=sys.argv[4] if len(sys.argv)>4 else 't'
H=pessoa.LAY[f][0]; k,cx,top=pessoa.LAY[f][1:]; W2,H2=1080*S,H*S
MED={'feed':[(-3.90,-.98,1.42),(3.92,-.98,1.42)],'story':[(-3.93,-.02,1.48),(3.95,-.02,1.48)]}[f]
ROD={'feed':(1040,1150),'story':(1270,1420)}[f]            # rampa do rodape
def op(n):
    a=np.asarray(Image.open(n).convert('RGBA').resize((W2,H2),Image.LANCZOS)).astype(np.float32)/255; return a[...,:3].copy(),a[...,3:].copy()
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s*S)
def over(b,c,a): return b*(1-a)+c*a
scr=lambda b,c: 1-(1-b)*(1-np.clip(c,0,1))
yy,xx=np.mgrid[0:H2,0:W2].astype(np.float32)/S
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def sat(c,s): l=(c@np.array([.3,.59,.11],np.float32))[...,None]; return np.clip(l+(c-l)*s,0,1)
def ouro(c):   # satura so o metal (tons quentes)
    w=np.clip((c[...,0]-c[...,2]-.05)/.25,0,1)[...,None]; g=sat(c,1.28)*np.array([1.02,.985,.86],np.float32); return over(c,np.clip(g,0,1),w)

bg,_=op(f'{PX}_{f}_f.png'); bg=ouro(bg)
azul=np.clip((bg[...,2]-bg[...,0]-.05)/.3,0,1)[...,None]
gy=top+300*k
d=np.sqrt(((xx-540)/620)**2+((yy-gy)/ (H*.52))**2)
bg=over(bg, np.clip(sat(bg,1.25)*np.array([.55,.90,1.22],np.float32),0,1)*(1.06-.66*ss(d,.35,1.3))[...,None], azul*.97)   # azul fecha nas bordas
bg=scr(bg,(np.exp(-(((xx-540)/330)**2+((yy-gy)/330)**2))*.50)[...,None]*np.array([.10,.42,1.0],np.float32)*azul)
bg=scr(bg,(np.exp(-(((xx-540)/(250*k))**2+((yy-gy+20)/(235*k))**2)**1.5)*.55)[...,None]*np.array([1,.66,.22],np.float32))  # sol atras dele
# medalhoes
ra,rm=op(f'{PX}_{f}_a.png'); ra=ouro(ra)
for i,(x,z,R) in enumerate(MED):
    X,Y,r=540+x*100,H/2-z*100,R*100; dd=np.hypot(xx-X,yy-Y)
    sh=np.exp(-np.clip(np.hypot(xx-X,yy-Y-12)-r+6,0,None)**2/(2*17**2))*.72; bg=over(bg,np.array([.003,.02,.11],np.float32),sh[...,None])
    q=r*.80; im=Image.open(f'med{i+1}.png').resize((round(2*q*S),)*2,Image.LANCZOS); im=np.asarray(im).astype(np.float32)/255
    c=np.zeros_like(bg); x0,y0=round((X-q)*S),round((Y-q)*S); h,w=im.shape[:2]; xa,ya=max(x0,0),max(y0,0); xb,yb=min(x0+w,W2),min(y0+h,H2); c[ya:yb,xa:xb]=im[ya-y0:yb-y0,xa-x0:xb-x0]
    m=np.clip((q-1-dd)*S+.5,0,1)[...,None]
    c=c*(1-.55*ss(dd,q*.80,q*1.0))[...,None]                       # sombra interna do aro
    bg=over(bg,c,m)
bg=over(bg,ra,rm)
# pessoa
P=pessoa.monta(f,S)
p=np.asarray(P).astype(np.float32)/255; pc,pa=p[...,:3].copy(),p[...,3:].copy()
sh=G(np.roll(pa[...,0],int(10*S),0),26)[...,None]; bg=over(bg,bg*np.array([.10,.13,.26],np.float32),sh*.62)
al=pa[...,0]; inn=lambda s: np.clip(1-G(al,s),0,1)*al
fade=1-ss(yy,ROD[0]-120,ROD[0]+10)
corpo=.12+.88*ss(yy,top+215*k,top+290*k)                # no cabelo e no rosto, so um fio de luz
rim=(np.clip(inn(3.2)*1.9,0,1)**1.5*.85*(.45+.55*corpo)+np.clip(inn(12)*1.5,0,1)**1.6*.42*corpo)*fade
pc=np.clip(pc+.45*(pc-G(pc,.9)),0,1); pc=np.clip(pc*1.04,0,1)      # nitidez leve apos ampliar
pc=scr(pc,rim[...,None]*np.array([1,.70,.33],np.float32)*.80)
pa=pa*(1-ss(yy,ROD[0]+5,ROD[0]+65))[...,None]           # o tronco some atras da faixa
img=over(bg,pc,pa)
# rodape escurece antes da faixa da frente: ela flutua por cima
img=over(img,np.array([.008,.040,.175],np.float32),ss(yy,*ROD)[...,None]*.985)
fb,fm=op(f'{PX}_{f}_b.png'); fb=ouro(fb)
img=over(img,img*.25,(G(np.roll(fm[...,0],int(-6*S),0),12)[...,None])*.6*(1-fm))
img=over(img,fb,fm)
# brilho do metal
lum=(img@np.array([.35,.5,.15],np.float32)); q=np.clip((img[...,0]-img[...,2]-.10)/.25,0,1)
hi=np.clip((lum-.70)/.3,0,1)*q*(1-al*(1-fm[...,0]))
b=(G(hi,5)*.30+G(hi,20)*.42+G(hi,60)*.40)[...,None]*np.array([1,.74,.36],np.float32); img=scr(img,b*.85)
# centelhas
def cent(x,y,t):
    global img
    dx,dy=np.abs(xx-x),np.abs(yy-y); g=np.exp(-dx/(t*.34))*np.exp(-(dy/(t*.022))**2)+np.exp(-dy/(t*.34))*np.exp(-(dx/(t*.022))**2)+.55*np.exp(-(dx**2+dy**2)/(2*(t*.11)**2))
    img=scr(img,np.clip(g,0,1)[...,None]*np.array([1,.93,.74],np.float32))
for c in {'feed':[(266,128,56),(1013,62,70),(330,300,34),(752,164,40),(68,508,40)],'story':[(266,262,60),(1013,190,76),(330,470,38),(752,300,44),(68,742,44)]}[f]: cent(*c)
rng=np.random.default_rng(3); n=cv2.resize(rng.normal(0,1,(H,1080)).astype(np.float32),(W2,H2),interpolation=cv2.INTER_CUBIC); img=np.clip(img+n[...,None]*.008,0,1)
Image.fromarray((img*255+.5).astype(np.uint8)).save(o)
