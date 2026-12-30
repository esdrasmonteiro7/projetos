"""Trilha original (105 BPM, re maior), voz tratada e um som para cada gesto. Tempos em segundos do clipe; OFF leva para o tempo do video."""
from snd import *
import json,re
DUR=25.4; OFF=.55; q=.57; N=n_(DUR+1)
bus={k:np.zeros((2,N)) for k in('voice','keys','synth','pad','sub','drum','fx')}
def add(b,x,t,g=1.,fi=0,fo=0):
    x=np.array(x,float); x=np.stack([x,x]) if x.ndim==1 else x; L=x.shape[1]
    if fi: k=n_(fi); x[:,:k]*=np.sin(np.linspace(0,np.pi/2,k))**1.0
    if fo: k=min(L,n_(fo)); x[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k))
    i=int(round(t*SR)); s=max(0,-i); e=min(L,N-i)
    if e>s: bus[b][:,i+s:i+e]+=x[:,s:e]*g
def peq(x,f,g,q=.9):
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); c=np.cos(w); b=np.array([1+al*A,-2*c,1-al*A]); a=np.array([1+al/A,-2*c,1-al/A]); return ss.lfilter(b/a[0],a/a[0],x,axis=-1)
def comp_(x,th=-20,ratio=3.,att=.008,rel=.16,mk=0.):
    d=np.abs(x).max(0) if x.ndim>1 else np.abs(x); blk=96; e=np.sqrt(np.maximum.reduceat(d,np.arange(0,len(d),blk))**2+1e-12); o=np.empty_like(e); y=0.; A,R_=np.exp(-blk/SR/att),np.exp(-blk/SR/rel)
    for i,v in enumerate(e): y=(A if v>y else R_)*y+(1-(A if v>y else R_))*v; o[i]=y
    l=20*np.log10(o+1e-9); g=np.minimum(0,(th-l)*(1-1/ratio)); g=np.interp(np.arange(len(d)),np.arange(len(e))*blk,g); return x*10**((g+mk)/20)
def rms(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
B_=lambda b:OFF+b*q                                                         # beat -> output seconds
CH={'D':(38,[62,66,69,76]),'Bm':(35,[62,66,69,73]),'G':(31,[62,67,71,74]),'A':(33,[61,64,69,76]),'As':(33,[62,64,69,76]),'D/F#':(30,[62,66,69,74]),'Em':(40,[62,64,67,71])}
BED=[(-.9,.9,'As',.35),(0,4,'D',.8),(4,3,'Bm',.85),(7,3.5,'G',.55),(10.5,2,'D/F#',1),(12.5,2,'G',1),(14.5,2,'A',1),(16.5,3.5,'D',1),(20,2,'Bm',.95),(22,1.25,'Em',.7),(23.25,2.75,'G',.8),(26,2,'As',.95),(28,2,'D',1.1),(30,2,'A',1.),(32,2,'G',1.),(34,2,'A',1.05),(36,2,'D',1.1),(38,2,'G',.9),(40,4,'D',.8)]
ev=[]; O=lambda p,b,d,ns,v: ev.extend((p,B_(b),d*q,n,int(v)) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
PROG.update(marimba=12,vibra=11,ep=4,warm=89,kalimba=108)
def saw(f,d,cut,det=.006):
    t=t_(d); return bp(np.stack([sum(ss.sawtooth(2*np.pi*f*(1+e)*t+p) for e,p in((-det*(1+.3*c),c),(0,1.+c),(det,2.1*c)))/3 for c in(0,1)]),None,cut)
def pluck(m,d=.5,br=1.,p=0.):
    t=t_(d); f=440*2**((m-69)/12); x=np.sin(2*np.pi*f*t+br*2.2*np.exp(-t*22)*np.sin(2*np.pi*f*2*t))*np.exp(-t*7.5)+.25*np.sin(2*np.pi*f*3.99*t)*np.exp(-t*30)*br; return st(x*np.minimum(1,t/.0015),p,.0004)
def subb(m,d): t=t_(d); f=440*2**((m-69)/12); f=f*2 if f<44 else f; return st(np.tanh(1.5*np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03))
PAT=[0,.75,1.5,2,2.75,3.5]; ORD=[0,2,1,3,2,1]
for b0,n,c,g in BED:
    ba,ns=CH[c]; d=n*q
    for m in ns: x=saw(440*2**((m-12-69)/12),d+.12,900+1500*g); k=n_(.06); x[:,:k]*=np.linspace(0,1,k); x[:,-n_(.12):]*=np.linspace(1,0,n_(.12)); add('pad',x,B_(b0),.10*g)
    O('warm',b0,n,ns[:3],40*g+10); O('piano',b0,min(n,3),[ba+12]+ns,60*g+8)
    if g>=.7:
        for o_ in(0,1.5,2.5) if n>2.6 else (0,1.5): add('sub',subb(ba,min(.42,(n-o_)*q)),B_(b0+o_),.62*g)
    k=0
    while k<n:
        for i,p in enumerate(PAT):
            if k+p<n-.01 and b0+k+p<41 and b0>=0: m=ns[ORD[i]]+(12 if g>=1 and i in(1,3) else 0); add('synth',pluck(m,.6,.6+.6*g,.5*(-1)**i),B_(b0+k+p),(.20 if i%2 else .27)*g); O('marimba',b0+k+p,.4,m,(58 if i%2 else 74)*g+6)
        k+=4
    if g>=1: O('vibra',b0,1.5,[ns[1]+12,ns[3]+12],50)
O('strings',26,2,[62,69,74,76],64); O('strings',28,2,[62,69,74,78],78); O('strings',36,4,[57,62,66,74],62); O('horn',36,3,[50,57],50)
for i,m in enumerate([74,78,81,86]): O('celesta',36+i*.25,2,m,66); O('celesta',40+i*.25,2.4,m,50)
x=orch(ev,DUR,wet=.22,dec=1.9,name='tor')[:,:N]; x=peq(peq(np.pad(x,((0,0),(0,max(0,N-x.shape[1])))),300,-2,.8),6000,2.5,.6); add('keys',x*db(-17-rms(x[:,n_(2):n_(22)])),0)
# ---------------------------------------------------------------- drums
def kick(v=1.): t=t_(.30); return st(np.tanh(np.sin(2*np.pi*np.cumsum(48+120*np.exp(-t*40))/SR)*1.6)*np.exp(-t*12)+bp(noise(.30),2500,6500)*np.exp(-t*190)*.12)*v
def clap(v=1.):
    t=t_(.24); a=sum(np.where(t>o,np.exp(-(t-o)*c),0)*g for o,c,g in((0,240,.7),(.011,220,.8),(.023,40,1.))); y=bp(noise(.24),1000,6200)*a; o=np.zeros((2,n_(1.))); s_=st(y,.1,.0008); o[:,:s_.shape[1]]+=s_; return (o*.8+rev(o,.7,.008,500,8000,seed=12)[:,:o.shape[1]]*.35)*v
def shk(v=1.): t=t_(.06); return st(bp(noise(.06),7000)*np.minimum(1,t/.010)*np.exp(-t*65),.3)*v
KT=[]
for a,z,cl_ in((0,7,1),(10.5,22,2),(28,32,2),(32,40,2)):
    for b in np.arange(a,z,.5):
        r=b-a if a==10.5 else b
        if r%1==0 and not(32<=b<33): KT.append(b); add('drum',kick(.95),B_(b))
        if r%2==1 and cl_: add('drum',clap(.40 if cl_==2 else .26),B_(b))
    for b in np.arange(a,z,.25): add('drum',shk((.17 if b%1 else .07)*(1.4 if b%1==.5 else 1)),B_(b)+(.010 if b%.5 else 0))
for i,b in enumerate(np.r_[np.arange(25,27,.5),np.arange(27,28,.25)]): add('drum',clap(.12+.028*i),B_(b)); 
KT+=[36.]; tl=np.arange(N)/SR; sc=np.ones(N)                                 # side-chain breathing
for b in KT: u=tl-B_(b); sc=np.minimum(sc,np.where((u>=0)&(u<.4),.30+.70*np.clip(u/.30,0,1)**.8,1))
for k in('pad','synth','sub'): bus[k]*=(sc if k!='synth' else .5+.5*sc)
# ---------------------------------------------------------------- voice
x=sf.read(B+'/v48c.wav')[0]; r=sf.read(B+'/v48.wav')[0]; x=x*.92+r[:len(x)]*.08; x=ss.sosfiltfilt(ss.butter(3,90,'highpass',fs=SR,output='sos'),x); x=peq(peq(peq(peq(x,260,-3,.9),520,-1.5,1),3300,3.4,.8),9000,3.2,.7)
s_=bp(x,5200,9500); e=np.sqrt(ss.sosfilt(ss.butter(1,40,'lowpass',fs=SR,output='sos'),s_**2).clip(0)); x=x-s_*(1-np.minimum(1,.030/(e+1e-6)))*.65
x=comp_(x,-28,3.,.004,.12); x=comp_(x,-19,2.6,.002,.08); e=np.abs(x); x*=db(-13-20*np.log10(np.sqrt((x[e>np.percentile(e,60)]**2).mean())+1e-9)); x=x[:n_(18.3)]; x[:n_(.006)]*=np.linspace(0,1,n_(.006)); x[-n_(.2):]*=np.linspace(1,0,n_(.2)); add('voice',x,OFF); add('voice',rev(np.stack([x,x]),.9,.014,350,6500,seed=31),OFF,.035)
# ---------------------------------------------------------------- gestures (clip seconds)
F=lambda x,s,g: add('fx',x,s+OFF,g); W=lambda s,d=.6,g=.3,lo=250,hi=5200,dr=1,pk=.45: F(whoosh(d,pk,lo,hi,dr,.8,.8),s-d*pk,g)
def tone(f,d=.5,g=1.,dec=9): t=t_(d); return st((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*20)+.1*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*40))*np.exp(-t*dec)*np.minimum(1,t/.002))*g
def hap(g=1.): t=t_(.09); return st(np.sin(2*np.pi*165*t)*np.exp(-t*55)+bp(noise(.09),1800,5000)*np.exp(-t*420)*.5)*g
def send(d=.32): t=t_(d); u=t/d; return st(sweep(noise(d,.2),500*(9**u),1.6)*np.sin(np.pi*u)**1.2*6,np.linspace(-.2,.5,len(t)))+st(np.sin(2*np.pi*np.cumsum(480*2**(1.2*u))/SR)*np.exp(-t*20)*.35)
P_=lambda s,g=.3,f=520: F(pop(f),s,g)
P_(-.54,.40,420); F(shimmer(1.6,1174.7,3,8),-.5,.10); W(.02,.75,.42,220,5600,1,.6); F(boom(1.4,52,45,.4),.06,.26)
W(1.44,.6,.34,200,4600,-1); P_(2.06,.24,587); F(shimmer(1.5,1174.7,5,10),1.95,.09); F(tone(1174.7,.8,1,6),2.64,.07); F(tone(1760,.9,1,6),3.34,.07)
W(4.00,.6,.36,240,5200,1); F(hap(.8),4.10,.45)
for i in range(20): F(tick(2500+i*30,.05),4.04+i*.017,.07)
for i in range(30): u=(i+.5)/30; lo_,hi_=0.,1.
io_=lambda x:x*x*x*(x*(6*x-15)+10); g_=np.linspace(0,1,2000); inv=np.interp((np.arange(30)+1)/30.02,io_(g_),g_)
for i,u in enumerate(inv): F(tick(1900+i*28,.05),4.40+u*1.18,.09+.004*i)
F(tone(1174.7,1.1,1,5),5.60,.17); F(tone(1760,1.2,1,5),5.68,.13); F(hap(1.),5.60,.7)
W(5.92,.75,.42,170,4200,-1); P_(6.44,.34,494); P_(6.60,.34,659); F(hap(.9),7.36,.7); P_(7.40,.30,784); F(shimmer(1.6,1174.7,9,10),8.42,.10); P_(8.48,.16,880)
W(9.42,.7,.44,200,5600,1); F(boom(1.6,48,45,.5),9.86,.34)
P_(10.80,.40,392); F(hap(1.1),11.12,.9); F(send(),11.34,.20); P_(11.70,.30,740); F(send(),11.93,.18); P_(11.97,.22,587)
W(12.36,.55,.30,260,5000,-1); F(revcym(.6),12.24,.10)
W(13.18,.8,.40,150,3600,1); F(boom(2.2,41,45,.4),13.26,.42)
for i in range(4): F(hap(.8),13.96+i*.07,.55); P_(13.96+i*.07,.14,300+40*i)
F(riser(1.36,220,8000,73.4),14.58,.26); F(revcym(1.0),14.94,.15); F(boom(2.6,37,60,1.),15.95,.66); F(shimmer(2.4,1174.7,5,18),15.96,.20); W(16.0,.5,.36,400,7600,1,.2)
r_=np.random.default_rng(4); [F(tick(r_.uniform(2600,5200),.04),16.0+r_.uniform(0,.55)**1.3,r_.uniform(.02,.07)) for _ in range(46)]
W(17.02,.55,.32,240,5200,-1); F(tone(1480,.7,1,6),17.12,.22); F(tone(1975.5,1.,1,5),17.24,.20); F(hap(1.),17.12,.7); P_(17.48,.22,587)
Z=18.24; W(Z+.10,.6,.50,220,6800,1,.35); W(Z+.55,.8,.16,1200,8000,-1,.8); F(hap(.8),Z+.97,.5); P_(Z+1.27,.34,880); W(Z+1.80,.8,.52,180,5600,1,.7); F(boom(2.4,41,50,.5),Z+1.9,.40)
P_(Z+2.36,.40,440); F(shimmer(2.4,1174.7,15,14),Z+2.4,.13); W(Z+2.95,.5,.26,400,6400,1); P_(Z+4.22,.26,784); F(tone(1760,1.,1,5),Z+4.36,.13); F(tone(2349,1.1,1,5),Z+4.44,.09); W(Z+6.0,.6,.24,200,3800,-1)
# ---------------------------------------------------------------- mix
V_=np.abs(bus['voice']).max(0); blk=480; e=np.maximum.reduceat(V_,np.arange(0,N,blk)); y=0.; o=[]
for v in e: y=max(v,y*np.exp(-blk/SR/.28)); o.append(y)
o=ss.filtfilt([.25],[1,-.75],np.array(o)); du=np.interp(np.arange(N),np.arange(len(o))*blk,np.clip(o/.16,0,1)); G=lambda d:db(-d*du)
sec=db(np.interp(tl,np.array([-.5,0,3.8,4.0,5.8,6.0,12.2,12.5,13.2,15.7,15.95,18.2,18.3,24.8])+OFF,[0,0,0,-2,-2,0,0,-3,-1.5,-1,1.5,.5,1.5,1.5]))
bed=bus['keys']*1.0+bus['pad']*.55+bus['synth']*.55+bus['sub']*.42+bus['drum']*.50; pr=bp(bed,900,4200)*.60; bed=(bed-pr*du)*G(8.5)*sec
w=rev(bus['fx'],1.7,.015,260,8500,seed=41)[:,:N]; mix=bed*.80+bus['voice']+(bus['fx']+w*.10)*.60*G(3.)
f=np.ones(N); a=n_(24.3); z=n_(DUR); f[a:z]=np.cos(np.linspace(0,np.pi/2,z-a))**1.3; f[z:]=0; mix=(mix*f)[:,:n_(DUR)]; mix=comp_(bp(mix,28),-13,1.6,.02,.2)
sf.write(B+'/mus/pre.wav',(mix/np.abs(mix).max()*.7).T,SR,subtype='FLOAT'); [sf.write(f'{B}/mus/s_{k}.wav',v.T[:n_(DUR)].astype(np.float32),SR) for k,v in dict(voz=bus['voice'],base=bed*.8).items()]
p=subprocess.run(['ffmpeg','-v','info','-y','-i',B+'/mus/pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(p[p.rindex('{'):p.rindex('}')+1]); g=-14-float(j['input_i']); print('antes',j['input_i'],j['input_tp'],'LRA',j['input_lra'],'ganho %.1f'%g)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/mus/pre.wav','-af',f'volume={g+.4:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=0,aresample=48000','-c:a','pcm_s24le',B+'/mus/master.wav'],check=True)
vz=n_(OFF+1.4),n_(OFF+17.9); print('voz x base (dB)',round(rms(bus['voice'][:,vz[0]:vz[1]])-rms((bed*.8)[:,vz[0]:vz[1]]),1))
