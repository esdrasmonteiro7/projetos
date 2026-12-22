"""Rodapes animados: python overlay.py <rodape|wide> <variante> <soft|solid> <loop|inout> <frame|render>"""
import sys; sys.path.insert(0,'src')
from engine import *
page,var,mode,kind,act=sys.argv[1:6]
W,H=(1080,1920) if page=='rodape' else (1920,1080); Y0=1130 if page=='rodape' else 690
FPS=30; NL=300; N=NL if kind=='loop' else 360
def rd(l):
    p=f'layers/ov/{page}_{var}_{mode}_{l}.png'
    if not os.path.exists(p): return None
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a[Y0:]
L={k:rd(k) for k in ('panel','nest','title','text','live')}; h=H-Y0
yy,xx=np.mgrid[0:h,0:W].astype(np.float32)
T=L['title']; ta=(sm(T[...,:3].max(2),.12,.35)*T[...,3]); lum=T[...,:3].max(2)
ys,xs=np.where(ta>.6); tx0,tx1,ty0,ty1=xs.min(),xs.max(),ys.min(),ys.max(); sc=(tx1-tx0)/1000.
rel=np.clip((lum-cv2.GaussianBlur(lum,(0,0),6*sc))*2.4+.5,0,1.3)*ta
# mascara da faixa para estrelas/poeira
pan=L['panel']; svgA=sm(pan[...,3],.9,1.0); r=np.random.default_rng(4)
tw=[]
while len(tw)<(70 if page=='rodape' else 60):
    x,y=r.uniform(0,W),r.uniform(0,h)
    if svgA[int(y),int(x)]>.9: tw.append((x,y,r.choice([.9,1.2,1.8]),r.integers(1,6),r.uniform(),r.uniform(.25,.8)))
dust=[(r.uniform(0,W),r.uniform(h*.35,h*1.05),r.choice([1.2,1.8,2.6]),r.integers(1,3),r.uniform(),r.uniform(-30,30),-r.uniform(40,140),r.uniform(.3,.9)) for _ in range(54)]
def dot(s):
    n=int(s*9)//2*2+6; return ((glow(n,s*.62)+.25*glow(n,s*1.8))[...,None]*np.array([.42,.74,1.],np.float32)).astype(np.float32)
D={s:dot(s) for s in (.9,1.2,1.8,2.6)}
fl=star4(int(380*max(sc,.55))//2*2,5*sc+1,40*sc+3,GOLD*np.array([.8,1,1],np.float32),1.4*sc+.35); q=fl.shape[0]; fl=fl+(glow(q,30*sc)*.4)[...,None]*GOLD; fl=fl.astype(np.float32)
gls=star4(110,2.4,12,WARM,.9)
# topo dourado da faixa: linha p/ reflexo correndo
edge=np.argmax(pan[...,3]>.9,axis=0).astype(np.float32); edge=np.where(edge==0,1e4,edge); line=np.exp(-((yy-edge[None]-1)/2.6)**2)
# pontos da coroa em coord. do ninho (px src): ninho recorte x 60.., y 735.. escala
nx,ny,ns=((175,1306-34-(28 if mode=='solid' else 0)-Y0,730/1180) if page=='rodape' else (65,762-Y0,470/1180))
GL=[(635,757,.05),(484,790,.42),(776,790,.71),(422,805,.23),(839,808,.88),(634,893,.55),(562,897,.15),(707,897,.33)]
E3=lambda t:1-(1-min(max(t,0),1))**3
def back(t): t=min(max(t,0),1); c=1.35; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def mv(im,dx=0,dy=0,s=1.,cx=0,cy=0):
    if not dx and not dy and s==1.: return im
    return cv2.warpAffine(im,np.float32([[s,0,cx*(1-s)+dx],[0,s,cy*(1-s)+dy]]),(W,h),flags=cv2.INTER_LINEAR,borderValue=0)
def frame(i):
    t=i/FPS; u=(i%NL)/NL if kind=='loop' else (t/10)%1
    if kind=='loop': pi=ni=ti=xi=li=1.; so=0.
    else:
        pi,ni,ti,xi,li=E3(t/.85),(t-.35)/.8,(t-.75)/.7,E3((t-1.15)/.7),(t-1.6)/.45; so=max(0,(t-11.05)/.75); so=min(so,1)**2.4
    C=np.zeros((h,W,3),np.float32); A=np.zeros((h,W,1),np.float32)
    def over(l,o=1.):
        nonlocal C,A
        a=l[...,3:]*o; C=C*(1-a)+l[...,:3]*o; A=A*(1-a)+a
    pdy=(1-pi)*(h*.62)
    over(mv(L['panel'],0,pdy))
    # estrelas, poeira e reflexo na linha: so dentro da faixa
    X=np.zeros((h,W,3),np.float32)
    for x,y,s,n,p,b in tw: add_sprite(X,D[s],x,y,b*(.25+.75*(.5+.5*_sn(n*u+p))**2))
    for x,y,s,n,p,vx,vy,b in dust:
        k=(u*n+p)%1; add_sprite(X,D[s],x+vx*k,y+vy*k,b*math.sin(math.pi*k)*.8)
    X*=svgA[...,None]
    for off,am in ((0,1.),(.5,.6)):
        px=((u+off)%1)*(W+700)-350; X+=(line*np.exp(-((xx-px)/90)**2)*am*svgA)[...,None]*np.array([.7,.92,1.],np.float32)
    C+=mv(X,0,pdy)*pi*A
    if ni>=1: over(L['nest'])
    elif ni>0: # nasce opaca por tras da faixa (sem semitransparencia fora dela -> chroma limpo)
        fd=float(sm(ni,.5,1.)); mk=mv(svgA[...,None].repeat(4,2),0,pdy)[...,:1]; ly=mv(L['nest'],0,(1-E3(ni))*(300 if page=='rodape' else 200)); over(ly*(1-mk*(1-fd)))
    if ti>0:
        e=E3(ti); s=1+.16*(1-e); cx,cy=(tx0+tx1)/2,(ty0+ty1)/2; o=min(1,ti*1.6)
        over(mv(T,0,0,s,cx,cy),o)
        us=(u-.12)/.30 if kind=='loop' else ((t-1.35)/1.5 if t<5 else (t-6.4)/1.5)
        if 0<us<1:
            x=tx0+(-180+us*1400)*sc; d=(xx-x)+(yy-ty0)*.42; b=np.exp(-(d/(62*sc))**2)+.55*np.exp(-((d+120*sc)/(20*sc))**2)
            C+=(rel*b)[...,None]*np.array([.72,.92,1.],np.float32)
    if xi>0: over(mv(L['text'],0,(1-xi)*26),xi)
    if L['live'] is not None and li>0:
        k=back(li); ys_,xs_=np.where(L['live'][...,3]>.5); cx,cy=xs_.mean(),ys_.mean()
        over(mv(L['live'],0,0,.6+.4*k,cx,cy),min(1,li*2))
        if li>=1: # ponto pulsando
            fs=27; dxp=xs_.min()+fs*(.75+.28); a=.5+.5*_sn(5*u if kind=='loop' else t*.5*1.0)
            dd=np.hypot(xx-dxp,yy-cy); C-=C*(sm(-dd,-fs*.33,-fs*.27)*.55*a)[...,None]*np.array([.75,.75,.1],np.float32)
    # brilhos (na versao soft podem sair da silhueta)
    G=np.zeros((h,W,3),np.float32)
    if ti>=1:
        g0=.55+.25*_sn(2*u)+.12*_sn(5*u+.2); add_sprite(G,fl,tx0+(159-47)*sc,ty0+4*sc,g0*.8)
        add_sprite(G,fl,tx0+(542-47)*sc,ty0+110*sc,.12+.5*math.exp(-(((u-.27+.5)%1-.5)/.045)**2))
    if ni>=1:
        for x,y,p in GL:
            g=math.exp(-(((u-p+.5)%1-.5)/.032)**2)
            if g>.02: add_sprite(G,gls,nx+(x-60)*ns,ny+(y-735)*ns,g*.95)
    if mode=='solid': C+=G*A
    else: C+=G; A=np.maximum(A,np.clip(G.max(2,keepdims=True),0,1))
    if so>0: k=np.float32([[1,0,0],[0,1,so*h*1.08]]); C=cv2.warpAffine(C,k,(W,h)); A=cv2.warpAffine(A,k,(W,h))[...,None]
    return np.clip(C,0,1),np.clip(A,0,1)
def _sn(x): return math.sin(TAU*float(x))
def green(i):
    C,A=frame(i); o=np.empty((H,W,3),np.uint8); o[:]=(0,255,0); o[Y0:]=(np.clip(C+np.array([0,1,0],np.float32)*(1-A),0,1)*255+.5).astype(np.uint8); return o
def rgba(i):
    C,A=frame(i); o=np.zeros((H,W,4),np.uint8); o[Y0:,:,:3]=(np.clip(C/np.maximum(A,1e-3),0,1)*255+.5).astype(np.uint8); o[Y0:,:,3]=(A[...,0]*255+.5).astype(np.uint8); return o
if __name__=='__main__':
    nm=f"{'story' if page=='rodape' else 'horizontal'}_{var.replace('rodape_','')}_{'loop' if kind=='loop' else 'entrada-saida'}"
    if act.startswith('frame'):
        i=int(act[5:] or 60); o=green(i) if mode=='solid' else rgba(i); cv2.imwrite(f'z/ov_{nm}_{mode}_{i}.png',o)
    elif mode=='solid': render(green,range(N),W,H,f'inter/{nm}_verde.mp4',enc=X264(13),procs=1)
    else: render(rgba,range(N),W,H,f'inter/{nm}_alpha.mkv',enc=['-c:v','ffv1','-pix_fmt','bgra'],vf=[],pix='bgra',procs=1)
