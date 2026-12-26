"""Full soundtrack: the hymns sung that night, the actors' real lines, orchestra in the same keys, sound design on every move."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
from snd import *
DUR=105.0; N=n_(DUR+1)
bus={k:np.zeros((2,N)) for k in('hymn','voice','orch','fx','wet')}
def add(b,x,t,g=1.,fi=0,fo=0):
    x=np.array(x,float); x=np.stack([x,x]) if x.ndim==1 else x; L=x.shape[1]
    if fi: k=n_(fi); x[:,:k]*=np.sin(np.linspace(0,np.pi/2,k))**1.0
    if fo: k=min(L,n_(fo)); x[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k))
    i=int(round(t*SR)); s=max(0,-i); e=min(L,N-i)
    if e>s: bus[b][:,i+s:i+e]+=x[:,s:e]*g
def clip(b,a,z): return sf.read(f'{B}/wav/{b}.wav',dtype='float64',start=max(0,int(a*SR)),stop=int(z*SR))[0].T
def peq(x,f,g,q=.9):
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); c=np.cos(w); b=np.array([1+al*A,-2*c,1-al*A]); a=np.array([1+al/A,-2*c,1-al/A]); return ss.lfilter(b/a[0],a/a[0],x,axis=-1)
def comp_(x,th=-20,ratio=3.,att=.008,rel=.16,mk=0.):
    d=np.abs(x).max(0) if x.ndim>1 else np.abs(x); blk=96; e=np.sqrt(np.maximum.reduceat(d,np.arange(0,len(d),blk))**2+1e-12); o=np.empty_like(e); y=0.; A,R_=np.exp(-blk/SR/att),np.exp(-blk/SR/rel)
    for i,v in enumerate(e): y=(A if v>y else R_)*y+(1-(A if v>y else R_))*v; o[i]=y
    l=20*np.log10(o+1e-9); g=np.minimum(0,(th-l)*(1-1/ratio)); g=np.interp(np.arange(len(d)),np.arange(len(e))*blk,g); return x*10**((g+mk)/20)
def rms(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def hymn(c,a,z,out,lv=-15.5,fi=.03,fo=.03,g=1.,bright=2.0,width=1.35,wet=.16,rel=0):
    """a slice of the real singing, cleaned, widened and put in a bigger room"""
    x=clip(c,a,z); x=bp(x,55); x=peq(peq(peq(x,260,-2.5,.8),3200,bright,.7),9500,bright+1,.6); x=comp_(x,-22,2.4,.012,.2); m,s=(x[0]+x[1])/2,(x[0]-x[1])/2; x=np.stack([m+s*width,m-s*width]); x*=db(lv-rms(x)); 
    k=n_(max(fi,.004)); x[:,:k]*=np.sin(np.linspace(0,np.pi/2,k)); k=n_(max(fo,.004)); x[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k)); w=rev(x,2.6,.028,220,7000,seed=21); add('hymn',x,out,g); add('hymn',w,out,g*wet*1.0)
    return x
def dereverb(x,k=.55,fl=.25):
    """late-reverb suppression: each band is gated by its own decaying past"""
    f,t,Z=ss.stft(x,SR,nperseg=1024,noverlap=768); M=np.abs(Z)**2; L=np.zeros_like(M); r=np.zeros(M.shape[0])
    for i in range(M.shape[1]):
        if i>=9: r=.90*r+.10*M[:,i-9]
        L[:,i]=r
    G=np.sqrt(np.clip(1-k*2.2*L/(M+1e-14),fl**2,1)); G=ss.convolve2d(G,np.ones((3,2))/6,'same'); y=ss.istft(Z*G,SR,nperseg=1024,noverlap=768)[1]; return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
def voice(c,a,z,out,lv=-17.,fi=.03,fo=.07,wet=.10,g=1.,dr=.4):
    wet=wet*.45; x=clip(c,a,z).mean(0); x=ss.sosfiltfilt(ss.butter(3,125,'highpass',fs=SR,output='sos'),x); x=peq(peq(peq(x,330,-3.5,.9),3000,4.0,.8),7500,2.5,.7)
    if dr: x=x*(1-dr)+dereverb(x)*dr
    x=comp_(x,-26,3.6,.004,.12); e=np.abs(x); x=x*db(lv-20*np.log10(np.sqrt((x[e>np.percentile(e,60)]**2).mean())+1e-9)-0); k=n_(fi); x[:k]*=np.linspace(0,1,k); k=n_(fo); x[-k:]*=np.linspace(1,0,k)
    y=np.stack([x,x]); add('voice',y,out,g); add('voice',rev(y,2.2,.035,300,6000,seed=31),out,g*wet)
# ================================================================ hymns
b=.8525; f=.9045; m=.851; k=.8567; J0=84.2; F0=43.0; M0=68.66
hymn('8858',4.10,14.45,0.,-15.0,fi=.004,fo=.12)
hymn('8787',4.05,9.75,10.20,-15.5,fi=.05,fo=.5,bright=2.5)
hymn('8841',26.60,37.95,42.97,-16.0,fi=.35,fo=1.1)
hymn('8844',3.30,9.25,54.05,-16.5,fi=.7,fo=.10)
hymn('8847',2.18,7.95,59.88,-14.5,fi=.06,fo=.45)
hymn('8859',15.19,23.85,68.64,-14.6,fi=.03,fo=.7)
hymn('8866',28.80,39.30,84.18,-13.8,fi=.004,fo=.7)
hymn('8866',39.17,40.75,94.50,-24,fi=.2,fo=1.2)
# ================================================================ spoken lines
voice('8814',1.50,8.25,16.15,-15.5,wet=.12,dr=.9)
voice('8817',0.0,2.35,25.0,-15.5); voice('8817',13.2,14.62,27.5,-15.5)
for a,z,o in((14.95,16.1,29.0),(17.2,18.5,30.2),(19.98,21.2,31.4),(22.5,23.9,32.6),(25.3,27.2,33.8),(29.1,31.35,35.6)): voice('8817',a,z,o,-14.0 if o<33 else -12.8,fi=.02,fo=.10,wet=.14)
voice('8829',23.0,25.2,38.15,-16.5,wet=.24); voice('8829',34.4,37.05,40.35,-16.0,wet=.24)
voice('8862',34.2,37.45,77.3,-15.0,wet=.2,dr=.15); voice('8862',37.78,39.6,80.33,-14.0,wet=.22,dr=.15); voice('8862',40.0,41.95,82.15,-12.6,wet=.25,dr=.15)
voice('8806',10.1,12.65,94.95,-14.8,wet=.10,dr=0)
# ================================================================ orchestra (keys follow the hymns: Em E | Am F C G Dm E | Am | Eb G | Em | B | E)
ev=[]; O=lambda p,t,d,ns,v: ev.extend((p,t,d,n,v) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
def taiko(t0,beat,pat,v=112):
    for q,x in pat: O('taiko',t0+q*beat,.8,[36,43] if x>.85 else 40,v*x)
# 1 opening, Em
for bar in range(3):
    t0=bar*4*b; O('contra',t0,4*b*.97,[28,40],96); O('trem',t0,4*b*.97,[52,59],50+bar*8); taiko(t0,b,[(0,1),(.75,.55),(1.5,.7),(2,.92),(2.75,.55),(3,.7),(3.5,.8),(3.75,.6)],108)
O('timp',0,1,40,118); O('timp',4*b,1,40,122); O('timp',8*b,1,40,116); O('brass',4*b,3.2,[40,47,52],88); O('horn',4*b,3.2,[52,59],92); O('choir',4*b,6.6,[52,59,64],74); O('cym',4*b,3,49,104); O('cym',8*b,3,57,84)
# 2 E major hymn: only air under the voices
O('slow',10.23,5.3,[52,59],44); O('contra',10.23,5.3,28,60)
# 3 prophets
O('contra',15.9,7.0,[28,40],72); O('slow',16.6,6.4,[52,59],40); O('trem',18.6,4.4,[64,71],34); O('choir',20.0,3.0,[64,67,71],40)
g=.6
for i,(t,ns,ba) in enumerate([(23.0,[57,60,64],33),(25.0,[57,60,64],33),(26.8,[53,57,60],29),(29.0,[57,60,64],33),(30.2,[53,57,60],29),(31.4,[55,60,64],36),(32.6,[55,59,62],31),(33.8,[57,62,65],38),(35.6,[56,59,64],40)]):
    d=[2,1.8,2.2,1.2,1.2,1.2,1.2,1.8,2.2][i]; v=54+i*5; O('strings',t,d*.98,ns,v); O('contra',t,d*.98,[ba,ba+12 if ba<36 else ba],78+i*3); 
    if i>=3: O('horn',t,d*.95,[ns[0],ns[2]],62+i*5)
    if i>=5: O('choir',t,d,[n+12 for n in ns],44+i*6)
    n=int(round(d/(g/2)))
    for q in range(n): O('cello',t+q*g/2,g/2*.8,ns[(0,2,1,2)[q%4]]-(12 if q%2==0 else 0),(56 if q%2 else 74)+i*3)
    O('timp',t,1,ba+12 if ba<36 else ba,92+i*3); O('taiko',t,.8,[36,43],96+i*3)
for t in np.arange(29.0,37.7,g): O('taiko',t+g*.75,.5,45,58+(t-29)*2.5)
O('timp',37.0,.2,40,60); [O('timp',37.0+q*.075,.2,40,54+q*5) for q in range(11)]; O('brass',35.6,2.1,[40,52,56,59],92); O('cym',35.6,3,49,100)
# 4 Gabriel: harp + celesta over a held Am(add9)
O('slow',37.9,5.4,[57,64,71],46); O('voice',38.2,4.8,[69,76],40)
for q,n in enumerate((57,64,69,71,76,81,83,88)): O('harp',37.95+q*.11,2,n,62)
for q,n in enumerate((53,60,65,69,72,77,81,84)): O('harp',42.05+q*.09,2,n,66)
for q,n in enumerate((76,83,81,88)): O('celesta',38.5+q*1.0,1.6,n,50)
O('contra',42.0,1.1,[29,41],64); O('slow',42.0,1.1,[53,60,65],52)
# 5 no room: heartbeat of low strings under the Am hymn
for q in range(6): O('contra',F0+q*2*f,2*f*.95,[33,45],70); O('timp',F0+q*2*f,1,45 if q%2==0 else 40,56+q*5); O('taiko',F0+(q*2+1.5)*f,.6,38,38+q*4)
O('cello',F0,5*f,[57],58); O('cello',F0+5*f,4*f,[60],62); O('cello',F0+9*f,3*f,[57],62)
# 6 birth: E flat blooms, then G
O('slow',54.6,3.2,[63,70],38); O('voice',55.2,2.6,[75],34); 
for q,n in enumerate((51,58,63,67,70,75,79,82)): O('harp',57.0+q*.10,2.4,n,58+q*3)
O('strings',57.79,2.1,[51,58,63,67],84); O('choir',57.79,2.1,[63,67,70,75],92); O('horn',57.79,2.1,[51,58],84); O('contra',57.79,2.1,[27,39],98); O('timp',57.79,1,39,120); O('cym',57.79,3,49,108); O('celesta',57.9,2,[87,91],52)
[O('timp',59.35+q*.07,.2,43,50+q*7) for q in range(8)]
O('strings',59.92,5.2,[55,62],70); O('choir',59.92,5.2,[62,67,74],70); O('contra',59.92,5.2,[31,43],88); O('timp',59.92,1,43,116); O('cym',59.92,3,57,96)
for q in range(5): taiko(59.92+q*1.065,1.065,[(0,.8),(.5,.5),(.75,.6)],92)
# 7 Herod: B/E pedal, trembling
O('contra',65.24,3.4,[28,35],92); O('trem',65.24,3.4,[52,53],56); O('trem',66.9,1.76,[59,60],64); O('tuba',65.24,1.6,28,96); O('tuba',66.95,1.6,29,98)
for q in range(4): taiko(65.24+q*.855,.855,[(0,.9),(.5,.55)],100+q*4)
[O('timp',67.8+q*.072,.2,35 if q%2 else 40,52+q*6) for q in range(12)]
for bar in range(3):
    t0=M0+bar*4*m; L=min(4,10-bar*4); O('contra',t0,L*m*.97,[28,40],98); O('horn',t0,L*m*.97,[52,59],70); O('choir',t0,L*m*.97,[52,59,64],62); taiko(t0,m,[(q,v) for q,v in[(0,1),(.75,.55),(1.5,.7),(2,.92),(2.75,.55),(3,.7),(3.5,.8)] if q<L],112); O('timp',t0,1,40,112)
O('cym',M0,3,49,104)
# 8 build on B, lights on: E major
O('contra',77.2,6.8,[35,47],70); O('slow',77.2,3.2,[59,66],50); O('strings',80.3,1.8,[59,63,66],64); O('strings',82.1,2.05,[59,63,66,71],84); O('choir',82.1,2.0,[71,75,78],76); O('horn',82.1,2.0,[59,66],82)
[O('timp',82.1+q*.0725,.2,35,40+q*3) for q in range(28)]
for q in range(8): O('taiko',80.35+q*.4685,.5,40,56+q*7)
O('timp',J0,1.5,40,125); O('cym',J0,4,49,118); O('cym',J0,4,57,108); O('contra',J0,10.2,[28,40],100); O('brass',J0,1.6,[40,52,56,59],96); O('trumpet',J0,1.6,[64,68,71],70); O('choir',J0,10.2,[64,71],66)
for bar in range(3): taiko(J0+bar*4*k,k,[(0,1),(.75,.55),(1.5,.7),(2,.92),(2.75,.55),(3,.7),(3.5,.8)],112); O('timp',J0+bar*4*k,1,40,112)
[O('timp',93.55+q*.072,.2,40,54+q*5) for q in range(13)]
# 9 the invitation, and the last chord
O('slow',94.48,3.3,[52,59,64,68],50); O('contra',94.48,3.3,[28,40],64); O('voice',94.6,3.0,[71,76],34)
for q,n in enumerate((52,59,64,68,71,76,80,83)): O('harp',97.70+q*.085,3,n,60+q*3)
O('slow',97.9,2.3,[57,61,64],58); O('contra',97.9,2.3,[33,45],72); O('slow',98.35,1.8,[69,73],44)
O('strings',100.05,4.2,[52,59,64,68,71],78); O('choir',100.05,4.2,[64,68,71,76],80); O('contra',100.05,4.2,[28,40],100); O('horn',100.05,3.8,[52,59,64],78); O('timp',100.05,2,40,112); O('cym',100.05,4,49,92); O('bells',100.05,4,76,70); O('celesta',100.2,2,[88,92],46)
o=orch(ev,DUR+1,wet=.55,dec=3.0,name='score'); add('orch',o,0,1.)
# ================================================================ sound design (peaks land on the cuts)
def W(t,d=.6,g=.5,peak=.5,dirn=1,**kw): add('fx',whoosh(d,peak,dirn=dirn,**kw),t-d*peak,g)
add('fx',boom(3.2,42),0,.85); add('fx',braam(3.0,41.2),0,.30)
W(b,.55,.55,dirn=-1); W(2*b,.32,.28,hi=8000); W(2.5*b,.30,.28,hi=8000,dirn=-1); W(3*b,.42,.45)
add('fx',riser(1.7,220,7000,82.4),4*b-1.7,.38); W(4*b,.95,.85,.5,lo=160,hi=6500); add('fx',boom(3.6,41,80),4*b,.95); add('fx',braam(3.4,41.2),4*b,.34)
add('fx',shimmer(2.6,1318.5,3),4.15,.20); W(4.75,1.1,.22,.45,lo=900,hi=9000,body=.1)
W(9*b,.55,.55); W(10*b,.5,.5,dirn=-1); add('fx',blocks(14,.46),11*b-.26,.30); W(11*b,.5,.32,hi=9000)
add('fx',revcym(1.1),10.23-1.1,.26); W(10.35,.7,.16,lo=700,hi=8000,body=0); W(12.24,.5,.45,dirn=-1); W(13.58,.5,.45); W(14.25,.45,.40,dirn=-1)
# lights out: the hall powers down
t=t_(1.1); pd=np.tanh(sum(np.sin(2*np.pi*np.cumsum(f0*np.exp(-t*2.6))/SR) for f0 in(330,247,165))*.6)*np.exp(-t*2.1); add('fx',st(pd,0,.006),15.62,.24); add('fx',boom(2.8,38,40,.3),15.72,.62)
add('fx',shimmer(3.2,1318.5,7),18.72,.40); W(18.6,.8,.35,.55,lo=500,hi=9500,body=.2); add('fx',revcym(1.0),17.66,.20); W(20.15,.5,.26); W(20.8,.45,.40,dirn=-1); add('fx',boom(2.2,44),20.83,.40)
add('fx',riser(1.2,300,6000,110),21.8,.22)
for i in range(6): W(23.0+.09*i+.12,.36,.30,.45,dirn=(-1)**i,lo=500,hi=6500); add('fx',pop(420+45*i),23.0+.09*i+.16,.10)
add('fx',boom(2.4,45),23.0,.55); W(25.0,.6,.60); W(27.4,.45,.42)
for i,t0 in enumerate((29.0,30.2,31.4,32.6,33.8,35.6)): W(t0,.42,.48,.55,dirn=(-1)**i); add('fx',boom(2.2,44+i,70),t0,.50+.06*i)
add('fx',riser(1.5,260,7500,110),34.1,.26); add('fx',braam(2.6,41.2),35.6,.30)
add('fx',revcym(1.3),36.6,.30); add('fx',shimmer(3.4,1760,9),37.95,.30); W(37.9,1.2,.30,.45,lo=300,hi=9000,body=.3); add('fx',shimmer(2.6,1396.9,12),42.05,.34); add('fx',boom(2.6,43.6,30,.2),42.05,.45)
W(43.0,1.2,.30,.5,lo=140,hi=2200); W(47.52,.6,.42,dirn=-1); W(50.24,.8,.16,lo=200,hi=2500); W(52.05,.8,.16,lo=200,hi=2500)
for q in(53.95,54.95,55.95,56.85): add('fx',heart(),q,.42)
add('fx',riser(2.3,200,8000,77.8),57.79-2.3,.34); add('fx',revcym(1.6),57.79-1.6,.42); add('fx',boom(4.0,38.9,80),57.79,1.0); add('fx',shimmer(4.0,1244.5,15,22),57.82,.50)
W(59.92,.55,.50); W(60.985,.45,.42,dirn=-1); W(62.05,.45,.40); W(63.115,.45,.42,dirn=-1); add('fx',boom(2.6,49),59.92,.55)
W(65.24,.9,.35,.5,lo=120,hi=2200); add('fx',braam(2.6,41.2),65.24,.42); add('fx',boom(2.6,41),65.24,.62); add('fx',braam(2.4,43.65),66.95,.40); add('fx',riser(1.7,180,6500,82.4),M0-1.7,.36)
W(M0,.6,.62); add('fx',boom(3.2,41,80),M0,.88); W(M0+2*m,.42,.42,dirn=-1); W(M0+3*m,.45,.42); add('fx',shimmer(2.2,1318.5,18),M0+3.3*m,.22); W(M0+5*m,.8,.18,lo=200,hi=3000); W(M0+8*m,.8,.18,lo=200,hi=3000)
W(77.17,.9,.30,.5,lo=140,hi=2400); add('fx',boom(2.4,41,40,.3),77.2,.40); add('fx',boom(2.2,46),80.41,.45); add('fx',boom(2.2,46),82.2,.5)
add('fx',riser(2.1,200,9000,123.5),J0-2.1,.46); add('fx',revcym(1.7),J0-1.7,.45); add('fx',boom(4.2,41.2,95),J0,1.15); add('fx',braam(3.2,41.2),J0,.26); add('fx',shimmer(3.6,1318.5,20,20),J0+.03,.36)
W(J0+k,.6,.60,lo=160); 
for i,q in enumerate((3,4,5,6)): W(J0+q*k,.42,.44,dirn=(-1)**i)
W(J0+7*k+.75,1.9,.62,.42,lo=110,hi=4200); add('fx',riser(1.5,260,8000,82.4),94.48-1.5,.26); add('fx',shimmer(2.6,1318.5,23),92.1,.22)
add('fx',boom(3.0,41.2,50,.4),94.48,.38); W(94.48,1.0,.25,.4,lo=200,hi=5000)
add('fx',riser(2.1,240,7000,82.4),100.05-2.1,.24); W(98.9,1.7,.24,.5,lo=700,hi=9500,body=.1); add('fx',revcym(1.5),100.05-1.5,.32); add('fx',boom(4.4,41.2,70,.6),100.05,.92); add('fx',shimmer(4.2,1318.5,26,24),100.1,.40); W(100.1,.7,.12,lo=900,hi=8000,body=0)
# ================================================================ mix
def ducker(src,depth,att=.05,rel=.38):
    e=np.abs(src).max(0); blk=480; e=np.maximum.reduceat(e,np.arange(0,len(e),blk)); y=0.; o=np.empty(len(e)); A,R_=np.exp(-blk/SR/att),np.exp(-blk/SR/rel)
    for i,v in enumerate(e): v=min(1,v/.06); y=(A if v>y else R_)*y+(1-(A if v>y else R_))*v; o[i]=y
    return db(-depth*np.interp(np.arange(src.shape[1]),np.arange(len(o))*blk,o))
orc=bus['orch']; print('orch peak',np.abs(orc).max(),'rms',rms(orc)); orc=orc*db(-19.5-rms(orc)); orc=peq(orc,300,-2,.8); orc=peq(orc,60,2.0,.8)
fx=bus['fx']; hy=bus['hymn']; vo=bus['voice']; du=ducker(vo,7.5); dh=ducker(vo,9)
for q in(du,dh): q[n_(J0-.03):n_(94.3)]=1.                                # lights on: nothing holds the hymn back
at=lambda P:np.interp(np.arange(N)/SR,*zip(*P))                             # automation in dB
orA=db(at([(0,0),(10.1,0),(10.3,-3),(15.6,-3),(15.9,1),(28.9,1),(29.1,-3),(33.7,-3.5),(35.5,-5),(37.8,-5),(37.95,2),(42.9,2),(43.1,-1.5),(53.8,-1),(54.3,1),(57.7,2),(57.8,1),(65.2,0),(65.3,3),(68.6,3),(68.7,0),(77,0),(77.3,2),(84.1,3),(84.3,0),(94.4,0),(94.6,2),(105,2)]))
mix=hy*dh*1.0+vo*1.12+orc*orA*du+fx*db(-9.5)*ducker(vo,5.5)
mix=mix[:,:n_(DUR)]; mix=bp(mix,28); mix=peq(peq(peq(mix,11000,4.0,.55),4300,1.3,.7),90,-1.2,.8); mid,sd=(mix[0]+mix[1])/2,(mix[0]-mix[1])/2; sd=bp(sd,120); mix=np.stack([mid+sd*1.08,mid-sd*1.08])
# dynamics of the story: (start, target loudness) per section
def kw(x): return ss.lfilter([1.0,-1.99004745483398,0.99007225036621]and[1.,-2.,1.],[1.,-1.99004745483398,0.99007225036621],ss.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1.,-1.69065929318241,0.73248077421585],x,axis=-1),axis=-1)
SEC=[(0,-12.6),(10.22,-15.2),(15.7,-19.0),(23.0,-15.2),(25.0,-15.6),(29.0,-14.0),(32.6,-13.0),(35.6,-12.4),(37.9,-20.0),(43.0,-16.6),(47.5,-14.8),(53.6,-21.5),(56.4,-19.0),(57.78,-11.8),(60.0,-12.6),(65.2,-17.0),(66.9,-15.6),(68.65,-12.2),(77.1,-17.0),(80.3,-16.2),(82.1,-14.6),(84.18,-10.8),(90.2,-11.0),(94.46,-19.5),(97.7,-18.0),(100.04,-13.0),(103.0,-20.0),(105.01,-30)]
K_=(kw(mix)**2).sum(0); pts=[]
for (a,L),(z,_) in zip(SEC,SEC[1:]):
    q=K_[n_(a):n_(z)]; blk=n_(.1); e=np.add.reduceat(q,np.arange(0,len(q),blk))/blk; e=e[e>np.percentile(e,35)]; cur=-.691+10*np.log10(e.mean()+1e-12); g=float(np.clip(L-cur,-11,9)); print(f'{a:6.2f} {cur:6.1f} -> {L} ({g:+.1f})'); hard=L-pts[-1][1]>3 if pts else False
    pts+=[(a-(.012 if hard else .22) if pts else a,g),(z-.23,g)] if False else [(a,g)]
T0=np.arange(mix.shape[1])/SR; G=np.zeros(mix.shape[1]); 
for (a,g),(z,_) in zip(pts,pts[1:]+[(DUR,0)]): G[n_(a):n_(z)]=g
L_=[l for _,l in SEC]; up=np.zeros_like(G); w_=n_(.30); cs=np.cumsum(np.pad(G,(w_,0),mode='edge')); sm=(cs[w_:]-cs[:-w_])/w_; w2=n_(.02); cs=np.cumsum(np.pad(G,(w2,0),mode='edge')); fast=(cs[w2:]-cs[:-w2])/w2
use=np.zeros_like(G,bool)
for (a,_),i in zip(SEC,range(len(SEC))):
    if i and L_[i]-L_[i-1]>3: use[n_(a-.02):n_(a+.32)]=True
G=np.where(use,fast,sm); mix=mix*db(G)
mix=comp_(mix,-9,1.6,.02,.2); k_=n_(1.6); mix[:,-k_:]*=np.cos(np.linspace(0,np.pi/2,k_))**1.2
v_=vo[:,:n_(DUR)]*1.12; bd=(hy*dh+orc*orA*du+fx*db(-9.5))[:,:n_(DUR)]
for a,z in((16.2,18.4),(18.7,20.0),(20.9,22.9),(25.0,27.2),(27.5,28.7),(29.0,30.1),(31.4,32.5),(33.8,35.5),(35.6,37.8),(38.2,40.2),(40.5,42.7),(77.4,80.2),(80.4,82),(82.2,84),(95,97.3)): print(f'voz {a}: {rms(v_[:,n_(a):n_(z)])-rms(bd[:,n_(a):n_(z)]):+.1f} dB sobre a trilha',end=' | ')
print()
sf.write(B+'/mus/premix.wav',(mix/np.abs(mix).max()*.7).T,SR,subtype='FLOAT')
for n_a,x in dict(hymn=hy*dh,voice=vo*1.12,orch=orc*orA*du,fx=fx*db(-9.5)).items(): sf.write(f'{B}/mus/stem_{n_a}.wav',x[:,:n_(DUR)].T,SR,subtype='FLOAT')
r=subprocess.run(['ffmpeg','-v','info','-y','-i',B+'/mus/premix.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11:print_format=summary','-f','null','-'],capture_output=True,text=True).stderr; I=float([l for l in r.splitlines() if 'Input Integrated' in l][0].split()[2]); print('pre LUFS',I)
gain=-14.0-I; subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/mus/premix.wav','-af',f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=4:release=70:level=disabled,aresample=48000','-c:a','pcm_s24le',B+'/mus/master.wav'],check=True)
print(subprocess.run(['ffmpeg','-hide_banner','-i',B+'/mus/master.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1])
