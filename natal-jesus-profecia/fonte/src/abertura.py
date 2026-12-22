"""Abertura que se abre para o video: python abertura.py <vert|wide> <solid|soft> <frame i.. | render>
Cena -> titulo -> cortinas com borda dourada abrem para o verde/alpha; titulo e coroa viram o rodape.
O ultimo quadro emenda com o quadro 0 do rodape em loop (variante 'evento')."""
import sys,math,os; VAR=os.environ.get('VAR','evento'); ARG=sys.argv[1:]; fmt,mode=ARG[:2]; wide=fmt=='wide'
sys.path.insert(0,'src'); sys.argv=['overlay','wide' if wide else 'rodape','rodape_'+VAR if wide else VAR,mode,'loop','x']
import overlay as O; import engine; from engine import *; from engine import _s,_e
sys.argv=['videos']; from videos import E3,S5,zoom,flash,Txt
FPS=30; N=312; H1,H2,H3=2.2,5.2,8.2; OUT=276; NX=24        # titulo, abertura, acorde final; saida opcional a partir de OUT
S=Scene(fmt,N=360,stary=None if wide else 440); W,H=S.W,S.H
if not os.path.exists('alt/layers/master2x.png'):      # 2o cenario: igual, mas sem a manjedoura
    os.makedirs('alt/layers',exist_ok=True); [os.symlink(os.path.abspath('layers/'+n),'alt/layers/'+n) for n in os.listdir('layers') if n not in ('master2x.png','a_manger.png')]
    os.symlink(os.path.abspath('layers/master2x_semmanj.png'),'alt/layers/master2x.png'); cv2.imwrite('alt/layers/a_manger.png',cv2.imread('layers/a_manger.png',0)*0)
_R=engine.R; engine.R=os.path.abspath('alt')+'/'; S2=Scene(fmt,N=360,title=False,stary=None if wide else 440); engine.R=_R
sub=Txt(f"layers/tx_{'wide' if wide else 'vert'}-sub{'' if VAR=='evento' else VAR}.png")
xx,yy=S.xx,S.yy; q=np.abs(xx-W/2); sg=np.sign(xx-W/2); Y0=O.Y0
def spr(p):
    a=cv2.imread(p,-1).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a
_pyr={}
def put(name,k,x,y,gain=1.):
    """sprite premultiplicado (fonte 2x) em escala k com canto em x,y; reduz com area p/ nao serrilhar"""
    if name not in _pyr: _pyr[name]=[spr(f'layers/{name}.png')]
    P=_pyr[name]; j=0
    while k*2**(j+1)<=1.0:
        j+=1
        if len(P)<=j: P.append(cv2.resize(P[j-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    f=k*2**j; o=cv2.warpAffine(P[j],np.float32([[f,0,x+(f-1)/2],[0,f,y+(f-1)/2]]),(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
    if gain!=1.: o[...,:3]=np.minimum(o[...,:3]*gain,o[...,3:])
    return o
# poses (escala da fonte 2x, x, y): cena -> rodape
dy=0 if wide else (-62 if mode=='solid' else -34)
TF=(470/2120,65,869) if wide else (726/2120,177,1474+dy); a=(470 if wide else 730)/2360; MF=(a,65,762-30*a) if wide else (a,175,1306+dy-30*a)
TS=(S.tsc/2,S.tpos[0],S.tpos[1])
def MS(t):
    u=(t/12)%1; cx,cy=S.camera(u); z=1.018-.006*math.cos(TAU*u); X,Y=S.px(60,720); X=(X+cx*.65-W/2)*z+W/2; Y=(Y+cy*.65-H*.55)*z+H*.55; return (S.s/2*z,X,Y)
def mix(A,B,p,arc=0.):
    k=A[0]*(B[0]/A[0])**p; e=(k-A[0])/(B[0]-A[0]); return (k,A[1]+(B[1]-A[1])*e,A[2]+(B[2]-A[2])*p+arc*math.sin(math.pi*p))
# material das cortinas de tras: o mesmo azul-noite do rodape
ceu=cv2.imread('layers/ceu.png').astype(np.float32)/255; f=max(W/ceu.shape[1],H/ceu.shape[0])*1.02; ceu=cv2.resize(ceu,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)[:H,:W]
gy=(yy/H)[...,None]; NAVY=ceu*.62+(np.float32([.243,.11,.04])*(1-gy)+np.float32([.115,.05,.02])*gy)*.62
FITA=np.float32([.30,.135,.045])*(1-.45*gy)
B=470. if wide else 400.; EX=1.55; yc=H*(.47 if wide else .46); yn=(yy-yc)/(H/2); DM=W/2+B*1.04+90
VV=np.clip((H*1.03-yy)/H,0,None); CURVA=B*VV**EX; INCL=B*EX*VV**(EX-1)/H        # cortina: abre primeiro embaixo e sobe ate a estrela
cG=[np.float32(c)/255 for c in ((28,90,138),(104,189,233),(207,243,255))]
def ouro(t):
    """ouro metalico ao longo da borda, com reflexo correndo"""
    v=.5+.5*np.sin(yn*3.1+t*2.2); v=v[...,None]; c=cG[0]*(1-v)+cG[1]*v; h=np.exp(-((yn-(-1.5+((t*.9)%1)*3))/.22)**2)[...,None]; return c*(1-h)+cG[2]*h
class Comp:
    def __init__(s): s.C=np.zeros((H,W,3),np.float32); s.A=np.zeros((H,W,1),np.float32)
    def over(s,l,o=1.,y0=0):
        a=l[...,3:]*o; s.C[y0:]=s.C[y0:]*(1-a)+l[...,:3]*o; s.A[y0:]=s.A[y0:]*(1-a)+a
def cortina(K,tex,D,t,w=5.,glow=0.,shade=.6,last=False,trim=True):
    d=D-CURVA; sd=(q-d)/np.sqrt(1+INCL*INCL); op=np.clip(d/26,0,1)
    if D>0:
        sh=np.exp(-np.clip(-sd,0,None)/(46 if wide else 38))*shade*op      # sombra sobre o que esta atras
        if last:
            if mode=='soft': K.over(np.dstack([np.zeros((H,W,3),np.float32),sh*.55]).astype(np.float32))
        else: K.C*=1-sh[...,None]
    a=np.clip(sd+.5,0,1)
    if callable(tex): c=tex(np.maximum(d,0)*.52)
    else: c=cv2.remap(tex,(xx-sg*np.maximum(d,0)*.62).astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if glow>.003: g=np.clip(sd,0,None); g1=np.exp(-g/(150*S.s))*glow; g2=np.exp(-g/(30*S.s))*glow; c=1-(1-np.clip(c,0,1))*(1-np.clip(g1[...,None]*np.float32([.07,.53,.80])+g2[...,None]*np.float32([.34,.62,.80]),0,.99))
    if trim:
        G=ouro(t); b=np.clip(sd+.5,0,1)*np.clip(w-sd+.5,0,1)*op; b=b[...,None]; m=(1-.34*np.abs(sd/w*2-1))[...,None]; c=c*(1-b)+G*m*b
        b2=(np.exp(-((sd-w-11)/1.05)**2)*.62*op)[...,None]; c=c*(1-b2)+G*b2
    K.over(np.dstack([c*a[...,None],a]).astype(np.float32))
_d=np.hypot((xx-W/2)*1.25,(yy-H*.62)*.8)/math.hypot(W,H); LUZ=((np.exp(-(_d/.24)**2)*.9+np.exp(-_d/.17)*.35)[...,None]*np.float32([.20,.62,1.])+np.exp(-(_d/.10)**2)[...,None]*np.float32([.5,.3,.0])).astype(np.float32)
r=np.random.default_rng(12); FL=[(r.uniform(-.75,.9),r.choice([-1,1])*r.uniform(260,1500)*(1. if wide else .72),r.uniform(-330,240),r.uniform(2.6,7.2),r.uniform(0,.35),r.uniform(1.,1.9),r.uniform(0,TAU),r.uniform(3,11)) for _ in range(96)]
def flocos(K,t):
    """lascas de ouro opacas (recortam limpo no chroma)"""
    for y0,vx,vy,rd,dl,lf,ph,om in FL:
        k=t-H2-.12-dl
        if not 0<k<lf: continue
        e=(1-math.exp(-2.1*k))/2.1; x=W/2+np.sign(vx)*6+vx*e; y=yc+y0*H/2+vy*e+170*k*k; R=rd*S.s*min(1,(lf-k)/.45)*min(1,k/.08)
        if R<.5 or not(-9<x<W+9 and -9<y<H+9): continue
        n=int(R)+3; ix,iy=int(x),int(y); x0,x1,y0_,y1=max(ix-n,0),min(ix+n+1,W),max(iy-n,0),min(iy+n+1,H)
        if x1<=x0 or y1<=y0_: continue
        X,Y=xx[y0_:y1,x0:x1]-x,yy[y0_:y1,x0:x1]-y; c,s=math.cos(ph+k*om*.6),math.sin(ph+k*om*.6); sq=.22+.78*abs(math.cos(ph+k*om)); a=np.clip(R-np.hypot(X*c+Y*s,(Y*c-X*s)/sq)+.5,0,1)[...,None]
        v=.35+.65*abs(math.cos(ph+k*om)); col=(cG[0]*(1-v)+cG[1]*v)*1.0 if v<.8 else cG[1]*.55+cG[2]*.45
        K.C[y0_:y1,x0:x1]=K.C[y0_:y1,x0:x1]*(1-a)+col*a; K.A[y0_:y1,x0:x1]=K.A[y0_:y1,x0:x1]*(1-a)+a
def rodape(K,t,i,parte):
    u=((i-N)/300)%1; h=O.h; pi=E3((t-H2-.42)/.95); no=S5((t-H2-1.5)/.3); xi=E3((t-H2-1.62)/.75); T=O.T; sc=O.sc
    if parte==0:
        if pi<=0: return
        pdy=(1-pi)*(h*.98); C0=O.mv(O.L['panel'],0,pdy); K.over(C0,1.,Y0); X=np.zeros((h,W,3),np.float32)
        for x,y,s,n,p,b in O.tw: add_sprite(X,O.D[s],x,y,b*(.25+.75*(.5+.5*O._sn(n*u+p))**2))
        for x,y,s,n,p,vx,vy,b in O.dust: k=(u*n+p)%1; add_sprite(X,O.D[s],x+vx*k,y+vy*k,b*math.sin(math.pi*k)*.8)
        X*=O.svgA[...,None]
        for off,am in ((0,1.),(.5,.6)): px=((u+off)%1)*(W+700)-350; X+=(O.line*np.exp(-((O.xx-px)/90)**2)*am*O.svgA)[...,None]*np.array([.7,.92,1.],np.float32)
        K.C[Y0:]+=O.mv(X,0,pdy)*pi*C0[...,3:]
        if no>0: K.over(O.L['nest'],no,Y0)
    else:
        if no>0: K.over(T,no,Y0)
        C=K.C[Y0:]; A=K.A[Y0:]; G=np.zeros((h,W,3),np.float32)
        us=(t-H3+.12)/1.35
        if 0<us<1:
            x=O.tx0+(-180+us*1400)*sc; d=(O.xx-x)+(O.yy-O.ty0)*.42; b=np.exp(-(d/(62*sc))**2)+.55*np.exp(-((d+120*sc)/(20*sc))**2); C+=(O.rel*b)[...,None]*np.array([.72,.92,1.],np.float32)
        if xi>0: K.over(O.mv(O.L['text'],0,(1-xi)*26),xi,Y0)
        k=S5((t-H2-1.8)/.6)
        if k>0:
            g0=.55+.25*O._sn(2*u)+.12*O._sn(5*u+.2); add_sprite(G,O.fl,O.tx0+(159-47)*sc,O.ty0+4*sc,g0*.8*k); add_sprite(G,O.fl,O.tx0+(542-47)*sc,O.ty0+110*sc,(.12+.5*math.exp(-(((u-.27+.5)%1-.5)/.045)**2))*k)
            for x,y,p in O.GL:
                g=math.exp(-(((u-p+.5)%1-.5)/.032)**2)
                if g>.02: add_sprite(G,O.gls,O.nx+(x-60)*O.ns,O.ny+(y-735)*O.ns,g*.95*k)
            if mode=='solid': C+=G*A
            else: C+=G; np.maximum(A,np.clip(G.max(2,keepdims=True),0,1),out=A)
def feixe(t):
    k=S5((t-4.42)/.74)
    if k<=0: return 0.
    yb=S.sy+(H*1.1-S.sy)*k; m=sm(yb-yy,0,150*S.s)*np.where(yy<S.sy,sm(yy,S.sy-(40+500*k)*S.s,S.sy),1.); return ((np.exp(-(q/((1.6+5*k*k)*S.s))**2)+.42*np.exp(-q/((14+46*k)*S.s)))*m*k)[...,None]*np.float32([.55,.84,1.])
def cena(t):
    u=(t/12)%1; post=t>=H1; ig=S5((t-.05)/2.05); ch=S5((t-4.3)/.9)
    sgn=ig*.85+(0 if not post else .15+1.3*_e(-(t-H1)*2.2))+.8*ch; bg=0. if not post else E3((t-H1)/1.)*(1+.5*_e(-(t-H1)*1.6))*(1+.5*ch)
    o=S.background(u,starg=sgn,beamg=bg,dustg=.35+.65*min(1,t/2)); ex=.10+.30*S5(t/2.15) if not post else 1+.35*_e(-(t-H1)*3)
    if not post: o=o*ex+S.light(u,sgn,0)*(1-ex)
    else: o=o*ex*(1-.30*ch)
    z=1.18-.08*S5(t/H1) if not post else 1.10-.10*E3((t-H1)/2.7); o=zoom(o,z,W/2,S.sy)
    fx=feixe(t)
    if t>4.42: o=1-(1-np.clip(o,0,1))*(1-np.clip(fx*(1-.86*S.manger[...,None]),0,.99))
    if post:
        k=(t-H1)/.7; e=E3(k); s=1+.22*(1-e)
        if s>1.001:
            bk=S.tt,S.tsh,S.tgl,S.trel; px,py=S.tpos; cx,cy=px+523*S.tsc,py+180*S.tsc; S.tt,S.tsh,S.tgl=[zoom(m,s,cx,cy) for m in bk[:3]]; o=S.draw_title(o,.99,alpha=min(1,k*2.2)); S.tt,S.tsh,S.tgl,S.trel=bk
        else: o=S.draw_title(o,min((t-H1-.7)/4.4*.35+.08,.6),glowg=1+3*ch)
        o=sub.draw(o,(t-H1-.7)/.7,(t-4.4)/.45)
    g=(1.0*_e(-(t-H1)*5.2) if post else 0.)+.5*max(0,(t-4.75)/.45)**2.2
    return np.clip(flash(o,g,S.sx,S.sy),0,1)
def quadro(i):
    t=i/FPS; K=Comp()
    if t<H2: K.C[:]=cena(t); K.A[:]=1; return K.C,K.A
    k=t-H2; D1,D2,D3=[DM*S5((k-d)/1.55) for d in (0.,.17,.29)]; u=(t/12)%1; hot=_e(-max(0,k-.25)*1.7)
    if D3<DM: cortina(K,FITA,D3,t,w=7.*max(S.s,.8),glow=1.5*hot,last=True)
    if D2<DM: cortina(K,NAVY,D2,t,w=5.*max(S.s,.8),glow=1.35*hot,shade=.75)
    if D1<DM:
        bg=S2.background(u,starg=max(0,1-k/.35)*1.6,beamg=max(0,1-k/.4)*1.2)*(1-.30*_e(-k*3)); f=feixe(t)*max(0,1-k/.22); bg=1-(1-np.clip(bg,0,1))*(1-np.clip(f,0,.99)); bg=bg.astype(np.float32)
        cortina(K,bg,D1,t,w=5.*max(S.s,.8),glow=.8*hot,shade=.75)
    flocos(K,t)
    p=S5((k-.04)/1.42); m=mix(MS(H2+min(k,.0)),MF,p); lt=1+.10*(1-p)+.06*p; pousou=k>1.85
    mo=1-S5((k-1.82)/.5)      # some por baixo do ninho do rodape ja opaco
    if mo>0: K.over(put('manjedoura',*m,gain=lt),mo)
    rodape(K,t,i,0)
    if not pousou:
        p2=S5((k-.0)/1.46); tm=mix(TS,TF,p2,arc=-26*S.s); K.over(put('jesus_2x',*tm,gain=1.06+.04*p2))
    rodape(K,t,i,1)
    g=.95*_e(-k*3.6)
    if g>.004: Z=np.clip(LUZ*g,0,.99); K.C=K.C+(K.A-K.C)*Z
    return np.clip(K.C,0,1),np.clip(K.A,0,1)
def saida(j):
    C,A=quadro(OUT+j); so=min((j+1)/(NX-1),1)**2.4; k=np.float32([[1,0,0],[0,1,so*(H-Y0)*1.08]]); return cv2.warpAffine(C,k,(W,H)),cv2.warpAffine(A,k,(W,H))[...,None]
def fim(CA,i):
    C,A=CA; n=(np.random.default_rng(i).random((H,W,1),np.float32)-.5)/255*(A>.99)
    if mode=='solid': return (np.clip(C+n+np.float32([0,1,0])*(1-A),0,1)*255+.5).astype(np.uint8)
    o=np.empty((H,W,4),np.uint8); o[...,:3]=(np.clip(C/np.maximum(A,1e-3)+n,0,1)*255+.5).astype(np.uint8); o[...,3]=(A[...,0]*255+.5).astype(np.uint8); return o
F=lambda i: fim(quadro(i),i) if i<N else fim(saida(i-N),i)       # N.. = saida
if __name__=='__main__':
    nm=f"{'' if VAR=='evento' else VAR+'_'}abertura_{'horizontal' if wide else 'story'}_{mode}"
    if ARG[2]=='frame':
        for i in map(int,ARG[3:]): cv2.imwrite(f'z/{nm}_{i:03d}.png',F(i))
    else:
        px='bgr24' if mode=='solid' else 'bgra'; enc=['-c:v','ffv1','-level','3','-slices','9','-pix_fmt','gbrp' if mode=='solid' else 'bgra']
        a,b=(0,N+NX) if len(ARG)<5 else map(int,ARG[3:5]); render(F,range(a,b),W,H,f'inter/{nm}.mkv',enc=enc,pix=px,vf=[],procs=4)
