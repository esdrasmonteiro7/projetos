import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
SR=48000; DUR=62.6; N=int(DUR*SR); rng=np.random.default_rng(5)
EDL=json.load(open('../stage/a/edl.json'))
subprocess.run("ffmpeg -v error -y -i ../an/fala.wav -af \"highpass=f=85,afftdn=nr=9:nf=-38:tn=0,equalizer=f=220:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.1:g=3.2,equalizer=f=9000:t=h:w=4000:g=2,acompressor=threshold=-30dB:ratio=3.2:attack=8:release=140:makeup=6,deesser=i=0.25,loudnorm=I=-14.8:TP=-2:LRA=7\" -ar 48000 -ac 1 voz.wav",shell=True,check=True)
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
normal=bed([(0,35.1,7.2),(35.1,60.0,33.9),(60.0,62.6,94.8)],N)
T=np.arange(N)/SR
def ramp(pts): return np.interp(T,[p[0] for p in pts],[p[1] for p in pts])
db=lambda x:10**(x/20)
# música de fundo: corte suave onde fica a voz
dry=normal.copy(); eq=normal-0.40*bp(normal,900,4200)
duck=ramp([(0,0),(5.7,0),(6.1,1),(57.95,1),(58.35,0),(DUR,0)])
bedN=dry*(1-duck)[:,None]+eq*duck[:,None]
g=ramp([(0,-8.0),(5.7,-8.0),(6.15,-25.5),(19.3,-25.5),(19.5,-23),(21.5,-23),(21.9,-25.5),(29.8,-25.5),(30.1,-25.5),(33.7,-25.5),(34.1,-25),(42.2,-25),(42.5,-23),(43.6,-23),(44,-25.5),(56.0,-25.5),(57.3,-23),(58.1,-19),(58.42,-8.0),(DUR,-8.0)])
# respiro: música cresce um pouco quando ninguém fala
env=np.sqrt(np.convolve(voz**2,np.ones(2400)/2400,'same')); act=gaussian_filter1d(maximum_filter1d((env>.012).astype(float)[::480],25),6); act=np.interp(T,np.arange(len(act))*480/SR,act)
MUS=(bedN*db(g)[:,None]*(1+.25*(1-act)*duck)[:,None])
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
for s in [8.02,10.38,12.72,17.02,21.86,25.92,28.34,34.10,43.86,48.30,55.98]: add(s-.24,whoosh(.52),-19)
for t in [6.45,11.55,13.42,15.22,21.98,23.62,26.52,26.92,27.07,44.98,48.76,49.26,51.68,53.04,54.42,54.64]: add(t,pop(rng.uniform(420,620)),-13)
add(8.15,riser(1.15),-17); add(9.28,bell((1318,1976,2637),.8),-14)                       # gráfico sobe
add(13.82,boom(56,.6),-14); add(16.10,whoosh(.32,500,2400,.7),-14); add(16.40,thud(),-9); add(16.46,bell((1568,1976,2349,3136),1.1),-11,.3)   # eleição
def paper(d=.28): t=tt(d); return hp(rng.standard_normal(len(t)),2200)*np.sin(np.pi*t/d)**.7*(.6+.4*np.sin(2*np.pi*31*t))*.22
add(19.28,whoosh(.45,250,2600),-12); add(19.70,paper(),-9); add(19.92,paper(.4),-9)
t=tt(.58); add(20.34,lp(rng.standard_normal(len(t)),2600)*np.sin(np.pi*t/.58)*.3,-13)
add(20.92,click(),-6); add(20.93,bell((1760,2217,2637,3520),1.2),-8); add(20.94,pop(460,.14),-8)       # aceito
for k in range(7): add(26.35+k*.11,paper(.10),-15,-.4)
for t,g,f in [(30.72,-10,56),(31.84,-11,60),(31.96,-11,52),(33.20,-13,48)]: add(t,boom(f,.6),g)
add(31.18,whoosh(.55,300,3600,.6),-16); add(32.26,whoosh(.55,250,3000,.6),-19); add(29.80,whoosh(.55,250,3000,.6),-12)
def splash(d=.8): t=tt(d); return (bp(rng.standard_normal(len(t)),500,5200)*np.exp(-t*7)*(1-np.exp(-t*90)))*.8
add(33.62,splash(),-18)
for k in range(9): add(33.55+k*.05,pop(rng.uniform(700,1300),.06),-22,rng.uniform(-.6,.6))
for i,t in enumerate([34.20,36.38,37.62,38.34,39.40,41.04]): add(t-.10,whoosh(.26,500,3000,.5),-17); add(t+.06,pop(400+45*i,.12),-10)
add(41.40,pop(520),-14,-.4); add(41.52,pop(580),-14,.4)
for i in range(9): add(42.46+i*.05,pop(440+55*i,.08),-13,-.5+i*.125)
add(48.42,whoosh(.4,300,1800),-15); add(48.70,thud(),-13); add(49.40,bell((1760,2637),.7),-15)
add(52.95,pop(340,.12),-12); add(54.44,whoosh(.85,250,4200,.8),-13); add(55.30,bell((1568,2349,3136),1.0),-13,.3)
for i in range(20): add(56.0+i*.085,pop(rng.uniform(620,1100),.05),-22,.5)
S0=58.5-83.7
add(83.1+S0,riser(.6),-7); add(83.7+S0,boom(48,1.2),-2); add(84.0+S0,thud(),-4); add(84.3+S0,boom(58,.8),-6); add(84.55+S0,whoosh(.4,300,2500),-10); add(84.72+S0,pop(460,.14),-5); add(85.22+S0,bell(),-13,.3)
for k in range(18): add(83.28+S0+k*.02,click(),-14+rng.uniform(-3,2),rng.uniform(-.8,.8))
fade=np.ones(N); L=int(.25*SR); fade[-L:]=np.linspace(1,0,L)
MIX=(voz[:,None]*np.array([1,1])+MUS+FX*(db(-2)*(1-.50*act*duck))[:,None])*fade[:,None]
sf.write('mix_raw.wav',MIX.astype('f4'),SR,subtype='FLOAT'); sf.write('mus.wav',MUS.astype('f4'),SR,subtype='FLOAT')
subprocess.run('ffmpeg -v error -y -i mix_raw.wav -af "alimiter=limit=0.80:attack=4:release=60:level=false" -ar 48000 mix.wav',shell=True,check=True)
# medidas
def lufs(x,a,b):
    sf.write('/tmp/claude-0/s/042335082094/scratchpad/ep2/work/_t.wav',x[int(a*SR):int(b*SR)],SR); o=subprocess.run('ffmpeg -i _t.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True,capture_output=True,text=True).stdout.split(); return o[1],o[-2]
mx,_=sf.read('mix.wav'); print('voz',lufs(np.repeat(voz[:,None],2,1),6,58)); print('musica sob voz',lufs(MUS,8,29),'telas',lufs(MUS,30,34),'vinheta',lufs(MUS,0,5.7)); print('mix total',lufs(mx,0,62.6),'vinheta',lufs(mx,0,5.8),'corpo',lufs(mx,6,58))
e=np.sqrt(np.convolve(voz**2,np.ones(1200)/1200,'same'))[int(6*SR)::800]; json.dump(np.clip(e/np.percentile(e,96),0,1).round(3).tolist(),open('../stage/a/lvl.json','w'))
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
o=spec(MUS.mean(1),int(DUR*60)+1); R=json.load(open('spec_ep1.json')); ix=np.r_[126:340,3510:3688]; O=norm(o,ix); print('spec dif',np.abs(np.array(O[126:340])-np.array(R[126:340])).mean().round(3))
O[:345]=R[:345]; O[3510:]=R[5022:5022+len(O)-3510]; json.dump(O,open('../stage/a/spec.json','w'))
