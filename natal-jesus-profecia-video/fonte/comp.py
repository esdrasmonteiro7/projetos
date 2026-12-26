"""Vertical compositor: tracked camera, real motion blur transitions, titles behind people, film finish."""
import sys,os,glob,subprocess,math,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/022344465490/scratchpad'; sys.path.insert(0,B+'/eng')
W,H,FPS=1080,1920,30; cv2.setNumThreads(1); IDN=B+'/id/natal-jesus-profecia'
# ---------------------------------------------------------------- easing
def bez(x1,y1,x2,y2):
    s=np.linspace(0,1,400); X=3*(1-s)**2*s*x1+3*(1-s)*s*s*x2+s**3; Y=3*(1-s)**2*s*y1+3*(1-s)*s*s*y2+s**3
    return lambda u: float(np.interp(min(max(u,0),1),X,Y))
E_OUT=bez(.16,1,.3,1); E_IO=bez(.65,0,.35,1); E_IN=bez(.7,0,.84,0); E_SOFT=bez(.37,0,.63,1); E_WHIP=bez(.80,0,.16,1); LIN=lambda u:min(max(u,0),1)
EZ=dict(out=E_OUT,io=E_IO,inn=E_IN,soft=E_SOFT,lin=LIN)
def ss(x,a,b): u=min(max((x-a)/(b-a),0),1); return u*u*(3-2*u)
lerp=lambda a,b,u:a+(b-a)*u
def T(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def S(s): return np.diag([s,s,1.])
def R(a): c,n=math.cos(a),math.sin(a); return np.array([[c,-n,0],[n,c,0],[0,0,1.]])
# ---------------------------------------------------------------- sources
class Src:
    def __init__(s,d):
        s.d=d; s.F=sorted(glob.glob(d+'/?????.jpg')); s.n=len(s.F); P=np.load(d+'/path.npy'); s.P=P
        from scipy.ndimage import gaussian_filter1d as gf
        s.S=gf(P,20,axis=0,mode='nearest') if s.n>8 else P
        lim=np.array([9,16,.022,.03]); s.D=np.tanh((s.S-P)/lim)*lim; s.sm=P+s.D
    @functools.lru_cache(10)
    def raw(s,i): return cv2.imread(s.F[min(max(i,0),s.n-1)])
    @functools.lru_cache(6)
    def matte(s,i):
        m=cv2.imread(s.F[min(max(i,0),s.n-1)].replace('.jpg','_m.png'),0); return cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
    @functools.lru_cache(3)
    def flow(s,i):
        a,b=[cv2.resize(cv2.cvtColor(s.raw(k),cv2.COLOR_BGR2GRAY),(360,640),interpolation=cv2.INTER_AREA) for k in(i,i+1)]
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=d.calc(a,b,None); g=d.calc(b,a,None)
        return [cv2.resize(cv2.GaussianBlur(x,(0,0),2),(W,H))*3 for x in(f,g)]
    def at(s,x):
        x=min(max(x,0),s.n-1.001) if s.n>1 else 0; i=int(x); u=x-i
        if u<.06: return s.raw(i)
        if u>.94: return s.raw(i+1)
        f,g=s.flow(i); a,b=s.raw(i),s.raw(i+1); gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
        A=cv2.remap(a,gx-u*f[...,0],gy-u*f[...,1],1,borderMode=cv2.BORDER_REPLICATE); Bb=cv2.remap(b,gx-(1-u)*g[...,0],gy-(1-u)*g[...,1],1,borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(A,1-u,Bb,u,0)
SRC={}
def src(s):
    if s['id'] not in SRC:
        if len(SRC)>3: SRC.pop(next(iter(SRC)))
        SRC[s['id']]=Src(f"{B}/shots/{s['id']}")
    return SRC[s['id']]
def sidx(s,t):
    sp=s.get('sp',1); h=min(s.get('h',16/30)*sp,s['t']); r=s.get('ramp')
    q=t*sp if not r else r(t)
    return (h+q)*30
def view(s,t):
    """source px -> output px, stabilised"""
    q=src(s); x=sidx(s,t); i=min(max(x,0),q.n-1); D=np.array([np.interp(i,np.arange(q.n),q.D[:,k]) for k in range(4)])*s.get('stab',1)
    u=EZ[s.get('ez','lin')](t/s['d']) if s['d'] else 0
    if u in(0,1): u=u if 0<=t<=s['d'] else LIN(t/s['d'])
    z=s.get('z',(1.08,1.16)); c=s.get('c',((.5,.5),(.5,.5))); c=(c,c) if np.isscalar(c[0]) else c
    zz=math.exp(lerp(math.log(z[0]),math.log(z[1]),u)); 
    for p,a in s.get('punch',()):
        if t>=p: zz*=1+a*math.exp(-(t-p)*7.5)
    fx,fy=lerp(c[0][0],c[1][0],u)*W,lerp(c[0][1],c[1][1],u)*H; r=lerp(*s.get('r',(0,0)),u)
    St=T(W/2+D[0]*4,H/2+D[1]*4)@R(D[2])@S(math.exp(D[3]))@T(-W/2,-H/2)
    hw,hh=W/2/zz,H/2/zz; fx=min(max(fx,hw),W-hw); fy=min(max(fy,hh),H-hh)
    M=T(W/2,H/2)@R(math.radians(r))@S(zz)@T(-fx,-fy)@St
    I=np.linalg.inv(M); k=(I@np.array([[0,W,0,W],[0,0,H,H],[1,1,1,1]]))[:2]; dx=max(0,-k[0].min())-max(0,k[0].max()-W); dy=max(0,-k[1].min())-max(0,k[1].max()-H)
    return M@T(-dx,-dy),x
def smooth_motion(s,t,t0):
    """camera motion of the (stabilised) scene between t0 and t, in output px: used to glue text to the scene"""
    q=src(s); f=lambda t:np.array([np.interp(min(max(sidx(s,t),0),q.n-1),np.arange(q.n),q.sm[:,k]) for k in range(4)]); return f(t)-f(t0)
def shade(s):
    k=s.get('win'); 
    if not k: return None
    y=np.linspace(0,1,H,dtype=np.float32)[:,None]; a,b,lo=k; return (lo+(1-lo)*np.clip((y-a)/(b-a),0,1)**1.2)
def render(s,t,post=np.eye(3),want_m=False):
    M,x=view(s,t); im=src(s).at(x) if s.get('sp',1)!=1 or s.get('ramp') else src(s).raw(int(round(x))); A=(post@M)[:2]
    o=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    k=shade(s)
    if k is not None: o=(o*cv2.warpAffine(np.repeat(k,W,1),post[:2],(W,H),borderMode=cv2.BORDER_REPLICATE)[...,None]).astype(np.uint8)
    m=cv2.warpAffine(src(s).matte(int(round(x))),A,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255 if want_m else None
    return o,m
# ---------------------------------------------------------------- blur helpers
def dblur(im,vx,vy):
    L=math.hypot(vx,vy)
    if L<2: return im
    f=1 if L<40 else 2 if L<130 else 4; g=cv2.resize(im,(W//f,H//f),interpolation=cv2.INTER_AREA) if f>1 else im; l=L/f; n=int(l)|1; k=np.zeros((n+2,n+2),np.float32); c=(n+1)/2
    dx,dy=vx/L*l/2,vy/L*l/2; cv2.line(k,(int(round((c-dx)*16)),int(round((c-dy)*16))),(int(round((c+dx)*16)),int(round((c+dy)*16))),1.,1,cv2.LINE_AA,4); k/=k.sum()
    g=cv2.filter2D(g,-1,k,borderType=cv2.BORDER_REFLECT_101); return cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR) if f>1 else g
def ablur(im,da,ds,cx=.5,cy=.5,n=11):
    """rotational + radial blur"""
    if abs(da)<.2 and abs(ds)<.004: return im
    g=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA); a=np.zeros(g.shape,np.float32)
    for k in np.linspace(-.5,.5,n):
        M=T(cx*W/2,cy*H/2)@R(math.radians(da*k))@S(math.exp(ds*k))@T(-cx*W/2,-cy*H/2); a+=cv2.warpAffine(g,M[:2],(W//2,H//2),borderMode=cv2.BORDER_REFLECT_101)
    return cv2.resize((a/n).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)
def screen(a,b): return 255-((255-a.astype(np.float32))*(255-b)/255)
# ---------------------------------------------------------------- light streaks for whips / spins
def streaks(seed,ang,da,amt,rgb=(255,236,205),horiz=False):
    if amt<.02: return None
    r=np.random.default_rng(seed); g=np.zeros((H//2,W//2,3),np.float32); n=34
    for k in range(n):
        lum=r.uniform(.35,1)*amt; col=[c*lum for c in ((rgb[2],rgb[1],rgb[0]) if r.random()<.72 else (255,225,170))]; th=int(r.integers(1,5))
        if horiz:
            y=int(r.uniform(.02,.42)*H/2+r.normal(0,14)); x=(r.uniform(-.5,1.5)-ang)*W/2; l=abs(da)*W/2*.9; sl=r.normal(0,.03); cv2.line(g,(int(x-l/2),int(y-l*sl/2)),(int(x+l/2),int(y+l*sl/2)),col,th,cv2.LINE_AA)
        else:
            R0=r.uniform(.25,1.15)*H/4; a0=r.uniform(0,360)+ang; p=cv2.ellipse2Poly((W//4+60,H//4+120),(int(R0),int(R0)),0,int(a0),int(a0+max(4,abs(da)*1.6)),2); cv2.polylines(g,[p],False,col,th,cv2.LINE_AA)
    g=g+cv2.GaussianBlur(g,(0,0),7)*1.6+cv2.GaussianBlur(g,(0,0),26)*1.3; return cv2.resize(np.minimum(g,255),(W,H))
@functools.lru_cache(8)
def leak(seed):
    r=np.random.default_rng(seed); g=np.zeros((192,108,3),np.float32)
    for k in range(5):
        x,y,s=r.uniform(-.1,1.1)*108,r.uniform(0,1)*192,r.uniform(26,60); yy,xx=np.mgrid[0:192,0:108]; e=np.exp(-((xx-x)**2+(yy-y)**2)/(2*s*s))
        g+=e[...,None]*np.array([(70,150,255),(120,205,255),(40,95,235)][k%3],np.float32)*r.uniform(.5,1)
    return cv2.resize(np.minimum(g,255),(W,H),interpolation=cv2.INTER_CUBIC)
# ---------------------------------------------------------------- transitions
def trans(kind,a,b,u,du,ta,tb,seed):
    """a,b: shots; u: progress 0..1; du: progress per frame; ta,tb: local times"""
    k=kind.split('-'); n=k[0]
    if n=='whip':
        dx,dy=dict(L=(-1,0),R=(1,0),U=(0,-1),D=(0,1))[k[1]]; e=E_WHIP(u); v=(E_WHIP(u+du/2)-E_WHIP(u-du/2)); N=float(k[2]) if len(k)>2 else 1.6; ax=W if dx else H
        oa,ob=e*N,(1-e)*N; o=None
        pa=np.array([dx*oa*W,dy*oa*H]); pb=np.array([-dx*ob*W,-dy*ob*H]); zs=1+.10*math.sin(math.pi*e); Z=T(W/2,H/2)@S(zs)@T(-W/2,-H/2)
        q=N/2*1.0; edge=(e*N-(N-1)/2)                                  # seam position inside the frame, 0..1
        if edge<=0: o=render(a,ta,T(*pa)@Z)[0]
        elif edge>=1: o=render(b,tb,T(*pb)@Z)[0]
        else:
            o=render(a,ta,T(*pa)@Z)[0]; p=render(b,tb,T(*pb)@Z)[0]; o=o.copy()
            if dx<0: o[:,int(W*(1-edge)):]=p[:,int(W*(1-edge)):]
            if dx>0: o[:,:int(W*edge)]=p[:,:int(W*edge)]
            if dy<0: o[int(H*(1-edge)):]=p[int(H*(1-edge)):]
            if dy>0: o[:int(H*edge)]=p[:int(H*edge)]
        V=abs(v)*N; o=dblur(o,dx*V*W*.72,dy*V*H*.55)
        if 's' in k[3:] or (len(k)>3 and k[3]=='s'):
            q=streaks(seed,e*N*(1 if dx<0 else -1),V*1.1,min(1,V*4.2),horiz=True)
            if q is not None: o=np.minimum(o.astype(np.float32)+q,255).astype(np.uint8)
        return o
    if n=='spin':
        d=1 if k[1]=='R' else -1; e=E_WHIP(u); v=E_WHIP(u+du/2)-E_WHIP(u-du/2); A=float(k[2]) if len(k)>2 else 95
        if e<.5: rr,z=d*A*e,1+1.1*e; o=render(a,ta,T(W/2,H/2)@R(math.radians(rr))@S(z)@T(-W/2,-H/2))[0]
        else: rr,z=-d*A*(1-e),1+1.1*(1-e); o=render(b,tb,T(W/2,H/2)@R(math.radians(rr))@S(z)@T(-W/2,-H/2))[0]
        o=ablur(o,v*A*.95,abs(v)*.5,n=15); q=streaks(seed,d*A*e*1.3,v*A,min(1.,abs(v)*5.2)); o=(o*(1-.30*math.sin(math.pi*e))).astype(np.uint8)
        return np.minimum(o.astype(np.float32)+q,255).astype(np.uint8) if q is not None else o
    if n=='zoom':
        e=E_WHIP(u); v=E_WHIP(u+du/2)-E_WHIP(u-du/2); cx,cy=(float(k[1])/100,float(k[2])/100) if len(k)>2 else (.5,.45); C=T(cx*W,cy*H); D=T(-cx*W,-cy*H)
        if e<.5: o=render(a,ta,C@S(math.exp(1.5*e))@D)[0]
        else: o=render(b,tb,C@S(math.exp(-.9*(1-e)))@D)[0]
        return ablur(o,0,v*1.7,cx,cy,n=15)
    if n=='mosaic':
        o=render(a,ta)[0].copy(); p=render(b,tb)[0]; r=np.random.default_rng(seed); nx,ny=4,7
        for j in range(ny):
            for i in range(nx):
                q=r.uniform(0,.62); kind_=r.integers(0,4); y0,y1,x0,x1=j*H//ny,(j+1)*H//ny,i*W//nx,(i+1)*W//nx
                if u>=q+.30: o[y0:y1,x0:x1]=p[y0:y1,x0:x1]
                elif u>=q:
                    w=(u-q)/.30
                    if kind_<2:                                         # cream tile that dissolves into B
                        f=np.array([214,232,244],np.float32); al=1 if w<.5 else 1-ss(w,.5,1); o[y0:y1,x0:x1]=(f*al+p[y0:y1,x0:x1]*(1-al)).astype(np.uint8)
                    elif kind_==2: o[y0:y1,x0:x1]=(o[y0:y1,x0:x1]*(1-w)).astype(np.uint8) if w<.6 else p[y0:y1,x0:x1]
                    else: o[y0:y1,x0:x1]=(p[y0:y1,x0:x1]*.55+110).clip(0,255).astype(np.uint8)
        return o
    if n=='flash':
        x=ss(u,.32,.62); A=render(a,ta,T(W/2,H/2)@S(1+.10*E_IN(u))@T(-W/2,-H/2))[0]; Bb=render(b,tb,T(W/2,H/2)@S(1+.12*(1-E_OUT(u)))@T(-W/2,-H/2))[0]
        o=cv2.addWeighted(A,1-x,Bb,x,0).astype(np.float32); g=math.sin(math.pi*min(1,max(0,u)))**1.6
        return np.minimum(screen(o,leak(seed)*g*1.0)+g*g*60,255).astype(np.uint8)
    if n=='dis':
        x=ss(u,0,1); return cv2.addWeighted(render(a,ta)[0],1-x,render(b,tb)[0],x,0)
    if n=='dip':
        f=float(k[1])/100 if len(k)>1 else .5
        return (render(a,ta)[0]*(1-ss(u,0,f))).astype(np.uint8) if u<f else (render(b,tb)[0]*ss(u,f,1)).astype(np.uint8)
    raise ValueError(kind)
# ---------------------------------------------------------------- text
FONT=dict(sf=B+'/id/mono-motion/assets/fonts/InterDisplay-SemiBold.otf',bold=B+'/id/mono-motion/assets/fonts/InterDisplay-Bold.otf',med=B+'/id/mono-motion/assets/fonts/InterDisplay-Medium.otf',corm=IDN+'/fonte/fonts/cormorant-garamond-600.ttf',cormb=IDN+'/fonte/fonts/cormorant-garamond-700.ttf',vibes=IDN+'/fonte/fonts/great-vibes-400.ttf')
CREAM=(247,238,220); GOLD=(236,196,120)
@functools.lru_cache(256)
def sprite(txt,font,size,track,col):
    f=ImageFont.truetype(FONT[font],size); x=0; xs=[]
    for i,c in enumerate(txt):
        xs.append(x); nx=txt[i+1] if i+1<len(txt) else ''; x+=(f.getlength(c+nx)-f.getlength(nx) if nx else f.getlength(c))+track*size
    x-=track*size; P=int(size*.6); a=Image.new('L',(int(x)+2*P,int(size*1.3)+2*P)); d=ImageDraw.Draw(a)
    for c,p in zip(txt,xs): 
        t=Image.new('L',a.size); ImageDraw.Draw(t).text((P+p,P+size),c,font=f,fill=255,anchor='ls'); a=Image.fromarray(np.maximum(np.array(a),np.array(t)))
    return np.array(a).astype(np.float32)/255,x,P,f.getlength(' ')+track*size
def put(img,al,col,M,op=1.,blur=0.,mask=None,shadow=.0,add=False):
    """composite an alpha sprite through matrix M"""
    h,w=al.shape[:2]; c=(M@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1.]]))[:2]; p=int(blur*3+4+(40 if shadow else 0)); x0,y0=max(0,int(c[0].min())-p),max(0,int(c[1].min())-p); x1,y1=min(W,int(c[0].max())+p),min(H,int(c[1].max())+p)
    if x1<=x0 or y1<=y0 or op<=.003: return
    A=cv2.warpAffine(al,(T(-x0,-y0)@M)[:2],(x1-x0,y1-y0),flags=cv2.INTER_CUBIC)
    if blur>.4: A=cv2.GaussianBlur(A,(0,0),blur)
    r=img[y0:y1,x0:x1]
    if A.ndim==3: C,A=A[...,:3],np.clip(A[...,3],0,1)
    else: C=np.array(col[::-1],np.float32); A=np.clip(A,0,1)
    m=1-mask[y0:y1,x0:x1] if mask is not None else 1
    if shadow: r*=(1-np.clip(cv2.GaussianBlur(A,(0,0),16)*shadow*op,0,.85)*m)[...,None]
    A=(A*op*m)[...,None]
    if A.shape[2:]==(1,) and C.ndim==3: r+=C*(op*(m[...,None] if mask is not None else 1))-r*A
    else: r+=(C-r)*A
def words(img,t,d,txt,x,y,size,font='sf',track=-.022,col=CREAM,align='c',st=.055,din=.62,dout=.38,mask=None,M0=np.eye(3),grow=.035,mode='w',shadow=.42,lead=1.08,gold=()):
    """Apple-like: each word rises out of a blur, holds with a slow optical zoom, leaves through a blur"""
    if not -.02<=t<=d: return
    L=txt.split('\n'); idx=0
    for li,l in enumerate(L):
        U=l.split(' ') if mode=='w' else list(l); sp=[sprite(u if u!=' ' else ' ',font,size,track,None) for u in U]; gap=sp[0][3] if mode=='w' else track*size
        wd=sum(s[1] for s in sp)+gap*(len(U)-1); X=x-(wd/2 if align=='c' else 0 if align=='l' else wd); Y=y+li*size*lead; 
        for u,s in zip(U,sp):
            a=E_OUT((t-idx*st)/din); o=E_IN((t-(d-dout))/dout) if t>d-dout else 0; idx+=1; op=ss((t-(idx-1)*st)/din,0,.55)*(1-o)
            if op>.003:
                bl=(1-a)*size*.20+o*size*.16; g=1+grow*(t/d); sc=(1.0+.10*(1-a))*g*(1+.04*o); dy=(1-a)*size*.42-o*size*.18; cx,cy=x,y+(len(L)-1)*size*lead/2-size*.35
                M=M0@T(cx,cy)@S(g)@T(-cx,-cy)@T(X+s[1]/2,Y-size*.35+dy)@S(sc/g)@T(-s[2]-s[1]/2,-s[2]-size*.65)
                put(img,s[0],GOLD if u.strip('.,“”') in gold else col,M,op,bl,mask,shadow)
            X+=s[1]+gap
@functools.lru_cache(8)
def rgba(path,h=None,w=None):
    im=Image.open(path).convert('RGBA'); bb=im.getchannel('A').getbbox(); im=im.crop(bb); k=(h/im.height) if h else (w/im.width); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    a=np.array(im).astype(np.float32); al=a[...,3:]/255; p=8; o=np.zeros((a.shape[0]+2*p,a.shape[1]+2*p,4),np.float32); o[p:-p,p:-p]=np.concatenate([a[...,2::-1]*al,al],-1); return o
def logo(img,t,d,path,x,y,w=None,h=None,din=.8,dout=.4,mask=None,wipe=False,M0=np.eye(3),grow=.03,shadow=.5,glint=False,ein=E_OUT):
    if not 0<=t<=d: return
    s=rgba(path,h=h,w=w); a=ein(t/din); o=E_IN((t-(d-dout))/dout) if t>d-dout else 0; g=1+grow*t/d
    if wipe:                                                            # soft left-to-right reveal, like light travelling over the letters
        s=s.copy(); X=np.linspace(0,1,s.shape[1],dtype=np.float32); e=a*1.25; s*=np.clip((e-X)/.25,0,1)[None,:,None]
    if glint:
        yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]].astype(np.float32); u=(t-glint)/.9
        if 0<u<1: q=np.exp(-((xx/s.shape[1]-.22*yy/s.shape[0]+.1-u*1.3)/.045)**2); s=s.copy(); s[...,:3]=np.minimum(s[...,:3]+(q*s[...,3])[...,None]*np.array([150,215,255]),255*s[...,3:])
    k=g*(1 if wipe else 1+.07*(1-a)); M=M0@T(x,y+(0 if wipe else (1-a)*26))@S(k)@T(-s.shape[1]/2,-s.shape[0]/2)
    put(img,s,None,M,(1 if wipe else ss(t/din,0,.6))*(1-o),(0 if wipe else (1-a)*14)+o*12,mask,shadow)
# ---------------------------------------------------------------- finish
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.46*np.clip((((_xx/W-.5)/.80)**2+((_yy/H-.52)/.78)**2),0,1)**1.25)[...,None]; GR=[None]*6
def finish(o,i,bloom=.20,exp=1.):
    f=o.astype(np.float32)*exp
    s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(s-168,0)*2.0; b=cv2.GaussianBlur(b,(0,0),9)*.6+cv2.GaussianBlur(b,(0,0),30)*.6
    f=screen(np.clip(f,0,255),np.minimum(cv2.resize(b,(W,H))*np.array([.62,.84,1.0],np.float32)*bloom*2,255)); f*=VIG
    if GR[0] is None:
        r=np.random.default_rng(3)
        for k in range(6): g=r.normal(0,1,(H//1,W//1)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.75); GR[k]=(g/g.std())[...,None]
    y=f.mean(2,keepdims=True)/255; f+=GR[(i*5+i//6)%6]*(.8+2.1*np.clip(y*(1-y)*4,0,1))
    return np.clip(f,0,255).astype(np.uint8)
