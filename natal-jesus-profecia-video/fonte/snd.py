"""Sound kit: cinematic SFX (synthesised), sampled orchestra (FluidSynth), space (convolution)."""
import numpy as np,scipy.signal as ss,soundfile as sf,subprocess,os,struct
B='/tmp/claude-0/s/022344465490/scratchpad'; SR=48000; rng=np.random.default_rng(5)
n_=lambda d:int(d*SR); t_=lambda d:np.arange(n_(d))/SR
def db(x): return 10**(x/20)
def noise(d,p=0.): 
    n=n_(d); F=np.fft.rfft(rng.standard_normal(n)); f=np.maximum(np.fft.rfftfreq(n,1/SR),20); y=np.fft.irfft(F/f**(p/2),n); return y/np.abs(y).max()
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: s=ss.butter(o,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo: s=ss.butter(o,lo,'highpass',fs=SR,output='sos')
    else: s=ss.butter(o,hi,'lowpass',fs=SR,output='sos')
    return ss.sosfilt(s,x,axis=-1)
def sweep(x,f0,q=1.2,blk=256):
    """time-varying band-pass via overlap-add in the STFT domain"""
    f,t,Z=ss.stft(x,SR,nperseg=2048,noverlap=1536); c=np.interp(t,np.arange(len(f0))/SR,f0); g=1/(1+(q*(np.log2(np.maximum(f,10))[:,None]-np.log2(c)[None]))**4); y=ss.istft(Z*g,SR,nperseg=2048,noverlap=1536)[1]; y=np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]; return y
def st(x,p=0.,w=0.):
    """mono -> stereo with (possibly moving) pan and Haas width"""
    p=np.broadcast_to(np.clip(p,-1,1),x.shape); a=(p+1)*np.pi/4; L,R_=x*np.cos(a),x*np.sin(a)
    if w: k=int(w*SR); R_=np.concatenate([np.zeros(k),R_[:-k]])
    return np.stack([L,R_])*1.3
def env(d,a,r,c=3.): 
    t=t_(d); e=np.minimum(1,t/max(a,1e-4))**1.5; return e*np.where(t>a,np.exp(-c*(t-a)/max(r,1e-3)),1)
_ir={}
def rev(x,dec=2.4,pre=.02,lo=180,hi=7500,seed=1):
    k=(dec,pre,lo,hi,seed)
    if k not in _ir:
        r=np.random.default_rng(seed); t=t_(dec*1.3); o=[]
        for c in range(2):
            y=0
            for a,b,m in((lo,700,1.),(700,2500,.86),(2500,hi,.52)): y=y+bp(r.standard_normal(len(t)),a,b)*np.exp(-6.9*t/(dec*m))
            y*=np.minimum(1,t/.012); o.append(np.concatenate([np.zeros(n_(pre)),y]))
        o=np.array(o); _ir[k]=o/np.sqrt((o**2).sum(1,keepdims=True))
    I=_ir[k]; return np.stack([ss.fftconvolve(x[c],I[c]) for c in(0,1)])
# ------------------------------------------------------------------ effects
def whoosh(d=.7,peak=.5,lo=250,hi=5200,dirn=1,body=1.,air=1.):
    t=t_(d); u=t/d; e=np.where(u<peak,np.clip(u/peak,0,9)**2.4,np.exp(-5.2*(u-peak)/(1-peak))*np.clip(1-(u-peak)/(1-peak),0,1)**.6); f=lo*(hi/lo)**(np.where(u<peak,np.clip(u/peak,0,9)**1.7,1-.75*np.clip((u-peak)/(1-peak),0,1)**.6))
    x=sweep(noise(d,.6),f,1.0)*e; x/=np.abs(x).max()+1e-9; a=bp(noise(d,0),4200)*e**1.8; lowb=np.sin(2*np.pi*np.cumsum(70+80*e)/SR)*e**2*.5
    return st(x*.95+a/np.abs(a).max()*.16*air+lowb*body*.55,dirn*np.interp(u,[0,peak,1],[-.85,0,.85]),.0006)
def boom(d=3.,f=44,drop=70,click=1.):
    t=t_(d); fr=f+drop*np.exp(-t*26); x=np.tanh(np.sin(2*np.pi*np.cumsum(fr)/SR)*1.9)*np.exp(-t*2.0); th=bp(noise(d,.8),45,420)*np.exp(-t*13)*1.2; c=bp(noise(d),1500,7000)*np.exp(-t*85)*.35*click
    s=st(x*.95); s=s+np.stack([th,np.roll(th,200)])*.8+st(c); tail=rev(np.stack([bp(noise(.5,.5),60,1400)*np.exp(-t_(.5)*14)]*2),2.8,seed=4)*.55
    o=np.zeros((2,max(s.shape[1],tail.shape[1]))); o[:,:s.shape[1]]+=s; o[:,:tail.shape[1]]+=tail; return o/np.abs(o).max()
def riser(d=2.5,f0=180,f1=6500,ton=110.):
    t=t_(d); u=t/d; x=sweep(noise(d,.3),f0*(f1/f0)**u,1.1)*u**2.2; x/=np.abs(x).max(); s=sum(ss.sawtooth(2*np.pi*np.cumsum(ton*m*2**(u*1.0))/SR+m) for m in(1,1.006,1.5,2.01))*u**2.6*.14; s=bp(s,120,3200); trem=.72+.28*np.sin(2*np.pi*np.cumsum(4+13*u**2)/SR)
    return st((x*.8+s)*trem,.3*np.sin(2*np.pi*.6*t),.011)*np.minimum(1,(d-t)/.012)
def revcym(d=1.6): 
    t=t_(d); x=bp(noise(d),2600)*np.exp(-(d-t)*3.6)+.3*bp(noise(d),900,2600)*np.exp(-(d-t)*5); return st(x/np.abs(x).max()*np.minimum(1,(d-t)/.006),0,.013)
def shimmer(d=3.,root=1318.5,seed=2,n=16,up=True):
    r=np.random.default_rng(seed); o=np.zeros((2,n_(d))); sc=[0,4,7,11,12,14,16,19,24]
    for k in range(n):
        t0=(k/n)**1.1*d*.55+r.uniform(0,.03); f=root*2**(sc[int(r.integers(len(sc))) if not up else min(k*len(sc)//n,len(sc)-1)]/12); L=n_(d)-n_(t0); t=np.arange(L)/SR; y=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9)+.12*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*18))*np.exp(-t*3.1)*r.uniform(.4,1)
        o[:,n_(t0):]+=st(y,r.uniform(-.8,.8))[:,:L]
    w=rev(o,3.2,lo=500,hi=12000,seed=6); o=np.pad(o,((0,0),(0,w.shape[1]-o.shape[1])))*.6+w*.5; return o/np.abs(o).max()
def tick(f=2600,d=.09): 
    t=t_(d); return st((np.sin(2*np.pi*f*t)*np.exp(-t*90)+bp(noise(d),3000)*np.exp(-t*260)*.8)*.8,rng.uniform(-.6,.6))
def blocks(n=12,d=.5):
    o=np.zeros((2,n_(d+.3)))
    for k in range(n): x=tick(rng.uniform(900,3400),.07)*rng.uniform(.4,1); i=n_(k/n*d); o[:,i:i+x.shape[1]]+=x
    return o/np.abs(o).max()
def pop(f=520,d=.35):
    t=t_(d); x=np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*60)))/SR)*np.exp(-t*24)+bp(noise(d),2000,9000)*np.exp(-t*140)*.22; return st(x,0,.0004)
def swish(d=.34): return whoosh(d,.42,900,8200,rng.choice([-1,1]),0.,1.4)*.8
def heart(): 
    a=boom(.9,48,40,.1)[:,:n_(.9)]; o=np.zeros((2,n_(1.3))); o[:,:a.shape[1]]+=a; i=n_(.24); o[:,i:i+a.shape[1]]+=a*.62; return bp(o,None,260)
def braam(d=3.,f=41.2):
    t=t_(d); e=np.minimum(1,t/.05)*np.exp(-t*1.05); x=sum(ss.sawtooth(2*np.pi*f*m*(1+dt)*t+p)*g for m,g in((1,1),(2,.7),(3,.35),(4,.25)) for dt,p in((-.004,0),(.0035,1.),(.001,2.))); fc=180+2600*np.exp(-t*2.2)*np.minimum(1,t/.06)
    f_,tt,Z=ss.stft(np.tanh(x*.5),SR,nperseg=2048,noverlap=1536); c=np.interp(tt,t,fc); Z*=1/(1+(f_[:,None]/c[None])**4); y=ss.istft(Z,SR,nperseg=2048,noverlap=1536)[1][:len(t)]; y=np.pad(y,(0,len(t)-len(y)))*e; o=st(y,0,.012); w=rev(o,2.6,seed=9); o=np.pad(o,((0,0),(0,w.shape[1]-o.shape[1])))+w*.35; return o/np.abs(o).max()
# ------------------------------------------------------------------ orchestra: events (t,dur,midi,vel,program,channel,pan)
PROG=dict(strings=48,slow=49,trem=44,choir=52,voice=53,brass=61,horn=60,tuba=58,timp=47,harp=46,cello=42,bass=43,celesta=8,taiko=116,revcy=119,bells=14,piano=0,pad=89,flute=73,trumpet=56,contra=43,oboe=68)
def orch(ev,dur,wet=.45,dec=3.2,name='o'):
    """render [(prog,t,d,midi,vel)] through FluidR3 and put it in a hall"""
    ps=sorted({e[0] for e in ev if e[0]!='cym'})
    if len(ps)>15: a=set(ps[:15]); return orch([e for e in ev if e[0] in a],dur,wet,dec,name+'a')+orch([e for e in ev if e[0] not in a],dur,wet,dec,name+'b')
    TPQ=960; chans={}; E=[]
    for p,t,d,m,v in ev:
        if p=='cym': ch=9
        else:
            if p not in chans: chans[p]=[c for c in range(16) if c!=9][len(chans)]
            ch=chans[p]
        a=int(t*TPQ*2); E+=[(a,1,bytes([0x90|ch,int(m),int(min(127,v))])),(int((t+d)*TPQ*2),0,bytes([0x80|ch,int(m),0]))]
    for p,ch in chans.items(): E+=[(0,-1,bytes([0xC0|ch,PROG[p]])),(0,-1,bytes([0xB0|ch,10,{'cello':84,'bass':90,'horn':44,'brass':76,'harp':36,'celesta':50,'choir':64,'timp':58,'trem':40}.get(p,64)])),(0,-1,bytes([0xB0|ch,91,0]))]
    E.sort(key=lambda e:(e[0],e[1])); vl=lambda n:(lambda b:bytes([x|0x80 for x in b[:-1]]+[b[-1]]))([ (n>>s)&0x7f for s in(21,14,7,0) if n>>s or s==0]); o=b''; l=0
    for a,_,b in E: o+=vl(a-l)+b; l=a
    o+=b'\0\xff\x2f\0'; os.makedirs(B+'/mus',exist_ok=True); f=f'{B}/mus/{name}'; open(f+'.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(o))+o)
    subprocess.run(['fluidsynth','-ni','-g','.6','-R','0','-C','0','-r','48000','-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],capture_output=True,check=True)
    x=sf.read(f+'.wav',dtype='float64')[0].T; N=n_(dur); x=np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]; w=rev(x,dec,lo=140,hi=6500,seed=12)[:,:N]; return x*(1-wet*.5)+w*wet
