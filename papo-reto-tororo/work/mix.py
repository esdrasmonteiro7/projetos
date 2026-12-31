import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
SR=48000; DUR=87.8; N=int(DUR*SR); rng=np.random.default_rng(5)
EDL=json.load(open('../stage/a/edl.json'))
subprocess.run("ffmpeg -v error -y -i ../an/fala.wav -af \"highpass=f=85,afftdn=nr=5:nf=-42:tn=0,equalizer=f=220:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.1:g=3.2,equalizer=f=9000:t=h:w=4000:g=2,acompressor=threshold=-30dB:ratio=3.2:attack=8:release=140:makeup=6,deesser=i=0.25,loudnorm=I=-15.5:TP=-2:LRA=7\" -ar 48000 -ac 1 voz.wav",shell=True,check=True)
v,_=sf.read('voz.wav'); voz=np.zeros(N)
for s in EDL['segs']:
    a,b=int(s['a']*SR),int(s['b']*SR); x=v[a:min(b,len(v))].copy(); f=int(.010*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); o=int((s['t']+6)*SR); voz[o:o+len(x)]+=x
m,_=sf.read('../an/musica.wav'); m=m[:int(97.6*SR)]          # corta o som do logo do TikTok no fim
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfiltfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def bed(plan,n):
    B=np.zeros((n,2)); f=int(.012*SR)
    for (t0,t1,s0) in plan:
        L=min(int(round((t1-t0)*SR))+f,len(m)-int(round(s0*SR))); a=int(round(s0*SR)); x=m[a:a+L].copy(); w=np.ones(L); w[:f]=np.sin(np.linspace(0,np.pi/2,f)) if t0>0 else 1; w[-f:]=np.cos(np.linspace(0,np.pi/2,f)); o=int(round(t0*SR)); e=min(n,o+L); B[o:e]+=(x*w[:,None])[:e-o]
    return B
normal=bed([(0,50.4,7.2),(78.6,85.2,52.2),(85.2,87.8,94.8)],N)
tens=bed([(50.4+4.8*k,min(78.6,50.4+4.8*(k+1)),0.0) for k in range(6)],N)
tens=lp(tens,520)*1.25
T=np.arange(N)/SR
def ramp(pts): return np.interp(T,[p[0] for p in pts],[p[1] for p in pts])
db=lambda x:10**(x/20)
# música de fundo: corte suave onde fica a voz
dry=normal.copy(); eq=normal-0.40*bp(normal,900,4200)
duck=ramp([(0,0),(5.7,0),(6.1,1),(83.15,1),(83.55,0),(DUR,0)])
bedN=dry*(1-duck)[:,None]+eq*duck[:,None]
g=ramp([(0,-8.0),(5.7,-8.0),(6.15,-25.5),(30.8,-25.5),(31.0,-21),(32.6,-21),(33.0,-25.5),(47.5,-25),(48.0,-22),(50.3,-22),(50.4,-25),(81.4,-25.5),(82.6,-23),(83.3,-19),(83.62,-8.0),(DUR,-8.0)])
bedT=tens*ramp([(0,0),(50.4,0),(51.2,1),(72.95,1),(73.12,0),(74.4,0),(76.2,.75),(78.3,.8),(78.7,0),(DUR,0)])[:,None]*db(-23)
# respiro: música cresce um pouco quando ninguém fala
env=np.sqrt(np.convolve(voz**2,np.ones(2400)/2400,'same')); act=gaussian_filter1d(maximum_filter1d((env>.012).astype(float)[::480],25),6); act=np.interp(T,np.arange(len(act))*480/SR,act)
MUS=(bedN*db(g)[:,None]*(1+.25*(1-act)*duck)[:,None])+bedT
# ---------- efeitos sintetizados ----------
FX=np.zeros((N,2))
def add(t,x,g=0,pan=0):
    o=int(t*SR); 
    if o<0: x=x[-o:];o=0
    e=min(N,o+len(x)); x=x[:e-o]*db(g); FX[o:e,0]+=x*np.cos((pan+1)*np.pi/4)*1.2; FX[o:e,1]+=x*np.sin((pan+1)*np.pi/4)*1.2
tt=lambda d:np.arange(int(d*SR))/SR
def whoosh(d=.5,f0=300,f1=3800,pk=.62):
    t=tt(d); n=rng.standard_normal(len(t)); out=np.zeros(len(t)); K=10
    for k in range(K):
        c=f0*(f1/f0)**(k/(K-1)); ctr=pk*(k+.5)/K*1.5; out+=bp(n,c*.8,c*1.25)*np.exp(-((t/d-ctr)/.16)**2)
    out*=np.sin(np.pi*np.clip(t/d,0,1))**1.2; return out/np.abs(out).max()*.5
def pop(f=520,d=.09): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*(1+1.3*np.exp(-t*60)))/SR)*np.exp(-t*42)*.6
def boom(f=52,d=.9,n=.35): t=tt(d); s=np.sin(2*np.pi*np.cumsum(f+95*np.exp(-t*26))/SR)*np.exp(-t*5.2); c=lp(rng.standard_normal(len(t)),1800)*np.exp(-t*30)*n*2; return np.tanh((s+c)*1.4)*.8
def glass(d=1.1):
    t=tt(d); x=hp(rng.standard_normal(len(t)),2600)*np.exp(-t*24)*.7
    for _ in range(46):
        o=rng.uniform(0,.35)**1.4; f=rng.uniform(2300,9800); u=np.clip(t-o,0,None); x+=np.sin(2*np.pi*f*u)*np.exp(-u*rng.uniform(16,46))*(t>=o)*rng.uniform(.04,.17)
    return x/np.abs(x).max()*.7
def thud(): t=tt(.35); return (np.sin(2*np.pi*np.cumsum(70+120*np.exp(-t*40))/SR)*np.exp(-t*14)+lp(rng.standard_normal(len(t)),900)*np.exp(-t*34)*1.4)*.6
def bell(fs=(1568,2349,3136),d=1.0): t=tt(d); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*(5+i*2))/(i+1) for i,f in enumerate(fs))*.22
def click(): t=tt(.03); return hp(rng.standard_normal(len(t)),1800)*np.exp(-t*240)*.4
def riser(d=.6): t=tt(d); return whoosh(d,200,6500,.95)*(t/d)**1.5*1.6
# vinheta
add(.05,whoosh(.55,900,250),-9); add(.6,thud(),-3); add(.62,bell(),-9,.3); add(.86,whoosh(.3),-9); add(.9,pop(380,.14),-3); add(1.2,whoosh(.25,500,5000,.4),-9); add(1.24,bell((2093,3136,4186)),-9,.4)
for k in range(4): add(1.5+k*.03,pop(420+60*k),-9,(-.5,.5)[k%2])
for k in range(8): add(1.8+k*.02,pop(520+50*k),-12,(-.6,.6)[k%2])
add(1.55,riser(.55),-7); add(2.1,boom(48,1.2),-1); add(2.4,thud(),-3); add(2.7,boom(58,.8),-5); add(2.95,whoosh(.4,300,2500),-9); add(3.12,pop(460,.14),-4); add(3.62,bell(),-12,.3); add(5.2,riser(.65),-5); add(5.84,boom(44,.7),-7)
for k in range(22): add(5.86+k*.02,click(),-14+rng.uniform(-3,2),rng.uniform(-.8,.8))
# corpo
def M(x):
    for s in EDL['segs']:
        if x<s['a']: return s['t']+6
        if x<=s['b']: return s['t']+x-s['a']+6
for s in [9.38,18.9,25.82,29.30,31.34,33.7,37.45,41.99,48.42,52.66,64.46,69.87,77.35,82.73]: add(M(s)-.24,whoosh(.52),-15.5)
for t in [6.45,8.3,12.5,16.1,17.72,20.4,25.86,26.9,28.5,33.15,34.86,35.04,38.52,46.3,47.02,49.5,52.3,58.82,67.05,80.72]: add(t,pop(rng.uniform(420,620)),-13)
for t in [29.62,30.12,59.46,62.5]: add(t,pop(340,.12),-12)
add(33.80,bell((1318,1976,2637),.8),-15)
for t,g in [(17.80,-10),(31.12,-7),(31.38,-6),(36.36,-9),(61.46,-9)]: add(t,boom(56,.6),g)
add(30.95,whoosh(.7,200,3000,.5),-11); add(32.3,whoosh(.55,300,4200,.6),-11); add(47.7,whoosh(.55,300,3000,.6),-15); add(48.45,whoosh(.7,300,3000,.45),-15)
o=[int(np.floor((np.sin((i*127.1+2*311.7+17.3))*43758.5453)%1*28)) for i in range(28)]
for i in range(28): add(41.86+.35+o[i]*.085,pop(480+rng.uniform(-60,160),.06),-20,rng.uniform(-.6,.6))
for k in range(24): add(67.40+k*.0375,click(),-15)
# sirene distante
t=tt(2.6); sw=np.sin(2*np.pi*np.cumsum(620+190*np.sin(2*np.pi*.95*t))/SR); add(52.0,lp(sw,1500)*np.sin(np.pi*t/2.6)**.8*.25,-21,-.3)
for t,p in [(56.92,.5),(57.44,-.6)]: add(t-.42,whoosh(.45,250,2600,.8),-9,p); add(t,thud(),-3,p*.5); add(t,glass(),-7,p); add(t,boom(46,.8),-7)
for i,t in enumerate([69.30,70.62,71.55,72.20,73.02]): add(t+.10,thud(),-6 if i<4 else -3); add(t+.10,boom(50-2*i,.7 if i<4 else 1.8),-9 if i<4 else -3)
add(70.72,glass(),-13,-.3); add(71.65,glass(.8),-12,.4); add(73.08,glass(1.2),-8,.3)
add(83.1,riser(.6),-7); add(83.7,boom(48,1.2),-2); add(84.0,thud(),-4); add(84.3,boom(58,.8),-6); add(84.55,whoosh(.4,300,2500),-10); add(84.72,pop(460,.14),-5); add(85.22,bell(),-13,.3)
for k in range(18): add(83.28+k*.02,click(),-14+rng.uniform(-3,2),rng.uniform(-.8,.8))
fade=np.ones(N); L=int(.25*SR); fade[-L:]=np.linspace(1,0,L)
MIX=(voz[:,None]*np.array([1,1])+MUS+FX*db(-2))*fade[:,None]
sf.write('mix_raw.wav',MIX.astype('f4'),SR,subtype='FLOAT'); sf.write('mus.wav',MUS.astype('f4'),SR,subtype='FLOAT')
subprocess.run('ffmpeg -v error -y -i mix_raw.wav -af "alimiter=limit=0.80:attack=4:release=60:level=false" -ar 48000 mix.wav',shell=True,check=True)
# medidas
def lufs(x,a,b):
    sf.write('_t.wav',x[int(a*SR):int(b*SR)],SR); o=subprocess.run('ffmpeg -i _t.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True,capture_output=True,text=True).stdout.split(); return o[1],o[-2]
mx,_=sf.read('mix.wav'); print('voz',lufs(np.repeat(voz[:,None],2,1),6,83)); print('musica sob voz',lufs(MUS,8,46),'tensao',lufs(MUS,52,72),'vinheta',lufs(MUS,0,5.7)); print('mix total',lufs(mx,0,87.8),'vinheta',lufs(mx,0,5.8),'corpo',lufs(mx,6,83))
# espectro por quadro p/ equalizador
def spec(mono,n_fr,t0=0):
    n=4096;w=np.hanning(n);f=np.fft.rfftfreq(n,1/SR);ed=np.geomspace(45,9000,13);p=np.pad(mono,(n,n)); O=[]
    for i in range(n_fr):
        c=int(i/60*SR)+n; s=np.abs(np.fft.rfft(p[c-n//2:c+n//2]*w)); O.append([20*np.log10(s[(f>=a)&(f<b)].mean()*(1+k*.55)+1e-6) for k,(a,b) in enumerate(zip(ed[:-1],ed[1:]))])
    return np.array(O)
def norm(o,ix):
    lo=np.percentile(o[ix],25,axis=0);hi=np.percentile(o[ix],98,axis=0);o=np.clip((o-lo)/(hi-lo),0,1)*np.linspace(1,.62,12)+.06
    for i in range(1,len(o)): o[i]=np.maximum(o[i],o[i-1]*.88)
    return o.round(3).tolist()
o=spec(MUS.mean(1),int(DUR*60)+1); ix=np.r_[126:340,5022:5200]; json.dump(norm(o,ix),open('../stage/a/spec.json','w'))
