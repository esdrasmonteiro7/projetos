"""python videos.py <nome> [frame i | render]"""
import sys; sys.path.insert(0,'src')
from engine import *
from engine import _s,_c,_e
import math
from functools import lru_cache
FPS=30
E3=lambda t:1-(1-min(max(t,0.),1.))**3
def S5(t): t=min(max(t,0.),1.); return t*t*t*(t*(6*t-15)+10)
def go(name,fn,N,w,h,out=None,audio=None,crf=18,procs=3,**k):
    if len(sys.argv)>2 and sys.argv[2]=='frame':
        for i in map(int,sys.argv[3:]): cv2.imwrite(f'z/v_{name}_{i}.jpg',fn(i),[1,92])
    else: render(fn,range(N),w,h,out or f'inter/{name}.mp4',enc=k.pop('enc',X264(crf)),audio=audio,procs=procs,**k)
def loop(name,crf=15,**k):
    ov=k.pop('ov',None); fmt=k.pop('fmt'); S=Scene(fmt,N=360,**k)
    if ov: S.overlay(ov)
    go(name,lambda i:to8(S.frame(i)),360,S.W,S.H,crf=crf)
def telao(): loop('telao_titulo',fmt='wide',ov='layers/tx_wide-sub.png')
def fundo(): loop('telao_fundo_limpo',fmt='wide',title=False,dark=.30,beam=.8)
def fundo_v(): loop('vertical_fundo_limpo',fmt='vert',title=False,dark=.22,beam=.8,stary=440)
def story(): loop('story_convite',fmt='vert',ov='layers/tx_vert-convite.png',stary=440)
def story_ensaio(): loop('story_ensaio',fmt='vert',ov='layers/tx_vert-ensaio.png')
def feedv(): loop('feed_convite',fmt='feed',ov='layers/tx_feed-convite.png',stary=128)
def fx(fmt,name,sy):
    S=Scene(fmt,N=360,title=False,stary=sy)
    def f(i): u=i/360; return to8(1-(1-np.clip(S.light(u),0,1))*(1-np.clip(S.particles(u,1.15),0,1)))
    go(name,f,360,S.W,S.H)
def fx_h(): fx('wide','fx_estrela_poeira_h',150)
def fx_v(): fx('vert','fx_estrela_poeira_v',330)
# ------- titulo isolado (alpha / verde)
def tit(mode):
    W,H=1920,1080; S=Scene.__new__(Scene); S.W,S.H,S.N=W,H,300; S.res=1; S.s=1; S.spr={}; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); S.xx,S.yy=xx,yy
    sc=1.36; S.load_title(scale=sc,pos=(W/2-523.5*sc,H/2-196*sc-40))
    sub=cv2.imread('layers/ov_titsub.png',-1).astype(np.float32)/255; sa=sub[...,3:]; sc3=sub[...,:3]*sa
    if mode=='verde':  # tracos finos somem no recorte: engrossa e contorna de escuro
        el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
        g=cv2.dilate(sub[...,3],el(3)); col=cv2.dilate(sc3,el(5)); ed=np.clip(cv2.GaussianBlur(cv2.dilate(sub[...,3],el(13)),(0,0),1.0)*1.6-.3,0,1)[...,None]
        g=np.clip(g*1.5,0,1)[...,None]; sc3=col*g+np.float32([.035,.055,.10])*ed*(1-g); sa=np.maximum(ed,g)
    def f(i):
        u=i/300; a=S.tt[...,3:].copy(); c=S.tt[...,:3]*1.08; s=S.sheen(u)
        if s is not None: c=c+s
        c=c*(1-sa)+sc3; a=a*(1-sa)+sa; G=np.zeros_like(c); fl=.62+.24*_s(TAU*2*u)+.14*_s(TAU*5*u+1); px,py=S.tpos
        add_sprite(G,S.jf,px+159*sc,py+50*sc,fl*.85); add_sprite(G,S.jf,px+542*sc,py+156*sc,.12+.5*_e(-(((u-.28+.5)%1-.5)/.045)**2)); add_sprite(G,S.jf,px+1003*sc,py+78*sc,.5*_e(-(((u-.36+.5)%1-.5)/.045)**2))
        if mode=='verde': c=c+G*a; return (np.clip(c+np.array([0,1,0],np.float32)*(1-a),0,1)*255+.5).astype(np.uint8)
        c=c+G; a=np.maximum(a,np.clip(G.max(2,keepdims=True),0,1)); a=np.clip(a,0,1)
        return np.dstack([np.clip(c/np.maximum(a,1e-3),0,1)*255+.5,a*255+.5]).astype(np.uint8)
    if len(sys.argv)>2 and sys.argv[2]=='frame': cv2.imwrite('z/v_tit.png',f(int(sys.argv[3])))
    elif mode=='verde': go('titulo_verde',f,300,W,H,crf=13)
    else: go('titulo_alpha',f,300,W,H,out='inter/titulo_alpha.mkv',enc=['-c:v','ffv1','-pix_fmt','bgra'],vf=[],pix='bgra')
def titulo_verde(): tit('verde')
def titulo_alpha(): tit('alpha')
# ------- cinematografia
def zoom(im,z,cx,cy,dx=0,dy=0):
    h,w=im.shape[:2]; return cv2.warpAffine(im,np.float32([[z,0,cx*(1-z)+dx],[0,z,cy*(1-z)+dy]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
class Txt:
    """png de texto com entrada desfocada (blur-in) e saida suave"""
    def __init__(s,path): t=cv2.imread(path,-1).astype(np.float32)/255; s.a=t[...,3:]; s.c=t[...,:3]*s.a; ys,xs=np.where(s.a[...,0]>.02); s.y0,s.y1=max(ys.min()-70,0),min(ys.max()+70,t.shape[0]); s.a=s.a[s.y0:s.y1]; s.c=s.c[s.y0:s.y1]
    def draw(s,o,ein,eout=0.,rise=18):
        if ein<=0 or eout>=1: return o
        k=E3(ein); op=min(1.,ein*1.5)*(1-S5(eout)); c,a=s.c,s.a; b=(1-k)*16+eout*8; h,w=a.shape[:2]
        if b>.35: c=cv2.GaussianBlur(c,(0,0),b); a=cv2.GaussianBlur(a,(0,0),b)[...,None]
        dy=(1-k)*rise-eout*8
        if abs(dy)>.02: M=np.float32([[1,0,0],[0,1,dy]]); c=cv2.warpAffine(c,M,(w,h)); a=cv2.warpAffine(a,M,(w,h))[...,None]
        sh=cv2.GaussianBlur(a,(0,0),11)[...,None]*.8; p=o[s.y0:s.y1]; o[s.y0:s.y1]=(p*(1-sh*op*.75))*(1-a*op)+c*op; return o
_fw={}
def flash(o,g,cx=None,cy=None):
    """clarao dourado que nasce da estrela (nao um veu chapado)"""
    if g<.004: return o
    h,w=o.shape[:2]; cx=w/2 if cx is None else cx; cy=h*.35 if cy is None else cy; k=(h,w,int(cx),int(cy))
    if k not in _fw:
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot(xx-cx,yy-cy)/math.hypot(h,w)
        _fw[k]=((.16+1.05*np.exp(-(d/.30)**2)+.35*np.exp(-d/.10))[...,None]*np.array([.42,.76,1.],np.float32)).astype(np.float32)
    return 1-(1-np.clip(o,0,1))*(1-np.clip(_fw[k]*g,0,.985))
def vinheta(fmt='wide'):
    N=384; hit,t2=3.4,9.4; wide=fmt=='wide'; S=Scene(fmt,N=360,stary=None if wide else 440); W,H=S.W,S.H
    sub=Txt('layers/tx_wide-sub.png' if wide else 'layers/tx_vert-sub.png'); dt=Txt(f'layers/vin_{fmt}_data.png')
    def f(i):
        t=i/FPS; u=(t/12)%1
        ig=S5((t-.25)/2.9); post=t>=hit
        sg=ig*.85+(0 if not post else .15+1.3*_e(-(t-hit)*2.2)); bg=0. if not post else E3((t-hit)/1.1)*(1+.5*_e(-(t-hit)*1.6))
        o=S.background(u,starg=sg,beamg=bg,dustg=.35+.65*min(1,t/3))
        ex=.10+.30*S5(t/3.3) if not post else 1+.35*_e(-(t-hit)*3)
        L=S.light(u,sg,0) if not post else 0
        if not post: o=o*ex+L*(1-ex)         # cena escura, so a estrela acesa
        else: o=o*ex
        z=1.20-.10*S5(t/hit) if not post else 1.10-.10*E3((t-hit)/3.2); o=zoom(o,z,W/2,S.sy)
        if post:
            k=(t-hit)/.75; e=E3(k); s=1+.22*(1-e)
            tt=S.tt; c=np.zeros((H,W,3),np.float32)
            if s>1.001:
                bk=S.tt,S.tsh,S.tgl,S.trel; px,py=S.tpos; cx,cy=px+523*S.tsc,py+180*S.tsc
                S.tt=zoom(S.tt,s,cx,cy); S.tsh=zoom(S.tsh,s,cx,cy); S.tgl=zoom(S.tgl,s,cx,cy)
                o=S.draw_title(o,.99,alpha=min(1,k*2.2)); S.tt,S.tsh,S.tgl,S.trel=bk
            else: o=S.draw_title(o,min((t-hit-.75)/5.2*.35+.08,.6))
            o=sub.draw(o,(t-hit-1.0)/.9); o=dt.draw(o,(t-hit-2.6)/.9)
        o=flash(o,(1.0*_e(-(t-hit)*5.2) if post else .0)+(.34*_e(-(t-t2)*3.2) if t>=t2 else 0),S.sx,S.sy)
        if t>11.7: o=o*(1-S5((t-11.7)/1.05))
        return to8(o)
    go(f'vinheta_{fmt}',f,N,W,H,audio='audio/vinheta.wav',crf=17)
def vinheta_h(): vinheta('wide')
def vinheta_v(): vinheta('vert')
def convite():
    hit,fim=16.14,27.19; N=int(31.6*FPS)
    A=Scene('vert',title=False,stary=760,crop=(1.0,638,-330),beam=0.,seed=5); W,H=A.W,A.H
    B=Scene('vert',title=False,star=False,beam=0.,crop=(1.62,1120,810),seed=9)
    C=Scene('vert',title=False,star=False,beam=1.0,stary=-420,crop=(1.72,638,838),seed=11)
    D=Scene('vert',stary=440)
    T={k:Txt(f'layers/cv_{k}.png') for k in ('a1','a2','b','c','ref','data','end','logos')}; sub=Txt('layers/tx_vert-sub.png')
    def f(i):
        t=i/FPS; u=(t/12)%1
        if t<8.25:
            ig=.10*S5(t/1.2)+.9*S5((t-3.6)/1.5); o=A.background(u,starg=ig*(1+.5*_e(-abs(t-5.1)*2.2)),dustg=.3+.7*ig); o=o*(.42+.58*S5((t-3.4)/2))*S5(t/.9)
            o=zoom(o,1.0+.10*t/8.25,W/2,760); o=T['a1'].draw(o,(t-.7)/1.0,(t-7.5)/.6); o=T['a2'].draw(o,(t-3.7)/1.0,(t-7.5)/.6)
        elif t<12.2:
            k=(t-8.25)/3.95; o=B.background(u); o=zoom(o,1.02+.07*k,W*.62,H*.55); o=T['b'].draw(o,(t-8.6)/.9,(t-11.75)/.45)
        elif t<hit:
            k=(t-12.2)/3.94; o=C.background(u,beamg=.5+.7*k); o=zoom(o,1.02+.09*k*k,W/2,H*.52); o=T['c'].draw(o,(t-12.5)/.9,(t-15.7)/.4); o=T['ref'].draw(o,(t-13.2)/.8,(t-15.7)/.4)
            o=o*(1+.5*S5((t-15.3)/.84))
        else:
            q=t-hit; o=D.background(u,starg=1+1.1*_e(-q*2),beamg=1+.6*_e(-q*1.6)+(.5*_e(-(t-fim)*1.2) if t>fim else 0)); o=zoom(o,1.09-.09*E3(q/3.4),W/2,D.sy)
            k=q/.75; e=E3(k); s=1+.22*(1-e)
            if s>1.001:
                bk=D.tt,D.tsh,D.tgl; px,py=D.tpos; cx,cy=px+523*D.tsc,py+180*D.tsc; D.tt,D.tsh,D.tgl=[zoom(m,s,cx,cy) for m in bk]
                o=D.draw_title(o,.99,alpha=min(1,k*2.2)); D.tt,D.tsh,D.tgl=bk
            else: o=D.draw_title(o,((q-.75)/5.5*.35+.08)%1)
            o=sub.draw(o,(q-.9)/.9); o=T['data'].draw(o,(q-3.0)/.8); o=T['end'].draw(o,(q-5.2)/.8); o=T['logos'].draw(o,(q-6.4)/.9)
        g=0.
        for c0,a0,d0 in ((8.25,.55,6.),(12.2,.55,6.),(hit,1.1,4.6),(fim,.34,3.)):
            if t>=c0: g+=a0*_e(-(t-c0)*d0)
            elif c0-t<.16 and c0<hit: g+=a0*(1-(c0-t)/.16)
        fx,fy=(W/2,760) if t<8.25 else (W/2,300) if t<hit else (D.sx,D.sy)
        return to8(flash(o,g,fx,fy))
    go('convite',f,N,W,H,audio='audio/convite.wav',crf=18)
def contagem_base(): loop('contagem_base',crf=12,fmt='wide',ov='layers/tx_wide-contagem.png')
if __name__=='__main__': cv2.setNumThreads(1); globals()[sys.argv[1]]()
