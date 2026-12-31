import numpy as np,soundfile as sf,subprocess,re,json
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
SR=48000; OFF=2.83; DUR=1946/60; N=int(DUR*SR); B=60/128; MID=3*B; rng=np.random.default_rng(5); BAR=lambda k,b=0:MID+k*4*B+b*B
subprocess.run("ffmpeg -v error -y -i ../an/fala.wav -af \"highpass=f=80,afftdn=nr=11:nf=-42:tn=0,equalizer=f=240:t=q:w=1.0:g=-2.5,equalizer=f=430:t=q:w=1.2:g=-1.5,equalizer=f=3300:t=q:w=1.1:g=3,equalizer=f=9500:t=h:w=4000:g=2,acompressor=threshold=-28dB:ratio=3:attack=8:release=140:makeup=5,deesser=i=0.25,loudnorm=I=-14.6:TP=-2:LRA=7\" -ar 48000 -ac 1 voz.wav",shell=True,check=True)
v,_=sf.read('voz.wav'); a,b=int(1.20*SR),int(20.05*SR); x=v[a:b].copy(); f=int(.06*SR); x[:f]*=np.linspace(0,1,f)**2; f=int(.5*SR); x[-f:]*=np.linspace(1,0,f); voz=np.zeros(N); o=int((1.20+OFF)*SR); voz[o:o+len(x)]=x
m,_=sf.read('mus.wav'); m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
lp=lambda x,f,o=2:sosfiltfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
T=np.arange(N)/SR; ramp=lambda pts:np.interp(T,[p[0] for p in pts],[p[1] for p in pts]); db=lambda x:10**(np.asarray(x)/20)
duck=ramp([(0,0),(3.75,0),(4.12,1),(21.80,1),(22.02,0),(DUR,0)])
eq=m-.45*bp(m,900,4200); M=m*(1-duck)[:,None]+eq*duck[:,None]
g=ramp([(0,-1.5),(3.7,-1.5),(4.1,-15.5),(4.7,-16),(5.1,-13),(7.5,-9.5),(7.9,-10),(10.2,-9.5),(10.72,-8),(10.80,-11.5),(11.80,-11.5),(11.95,-9.5),(12.10,-13),(12.6,-10),(14.2,-9.5),(14.6,-8.0),(16.3,-8.5),(18.2,-10),(20.1,-11),(21.75,-11),(22.0,-1.5),(DUR,-1.5)])
env=np.sqrt(np.convolve(voz**2,np.ones(2400)/2400,'same')); act=gaussian_filter1d(maximum_filter1d((env>.012).astype(float)[::480],25),6); act=np.interp(T,np.arange(len(act))*480/SR,act)
MUS=M*db(g)[:,None]*(1+.35*(1-act)*duck)[:,None]
FX=np.zeros((N,2)); tt=lambda d:np.arange(int(d*SR))/SR
def add(t,x,g=0,pan=0):
    o=int(t*SR)
    if o<0: x=x[-o:];o=0
    e=min(N,o+len(x)); x=x[:e-o]*db(g); FX[o:e,0]+=x*np.cos((pan+1)*np.pi/4)*1.2; FX[o:e,1]+=x*np.sin((pan+1)*np.pi/4)*1.2
def whoosh(d=.5,f0=300,f1=3800,pk=.62):
    t=tt(d); n=rng.standard_normal(len(t)); out=np.zeros(len(t)); K=10
    for k in range(K): c=f0*(f1/f0)**(k/(K-1)); ctr=pk*(k+.5)/K*1.5; out+=bp(n,c*.8,c*1.25)*np.exp(-((t/d-ctr)/.16)**2)
    out*=np.sin(np.pi*np.clip(t/d,0,1))**1.2; return out/np.abs(out).max()*.5
pop=lambda f=520,d=.09:(lambda t:np.sin(2*np.pi*np.cumsum(f*(1+1.3*np.exp(-t*60)))/SR)*np.exp(-t*42)*.6)(tt(d))
boom=lambda f=52,d=.9,n=.35:(lambda t:np.tanh((np.sin(2*np.pi*np.cumsum(f+95*np.exp(-t*26))/SR)*np.exp(-t*5.2)+lp(rng.standard_normal(len(t)),1800)*np.exp(-t*30)*n*2)*1.4)*.8)(tt(d))
bell=lambda fs=(1568,2349,3136),d=1.0:(lambda t:sum(np.sin(2*np.pi*f*t)*np.exp(-t*(5+i*2))/(i+1) for i,f in enumerate(fs))*.22)(tt(d))
click=lambda:(lambda t:hp(rng.standard_normal(len(t)),1800)*np.exp(-t*240)*.4)(tt(.03))
def fogo(R=300,crk=True,up=True):                       # subida + estouro com eco + estalos
    d=2.4; t=tt(d); pre=.5; y=np.zeros(len(t)); u=t-pre; q=u>=0
    if up: w=(t<pre); y+=w*np.sin(2*np.pi*np.cumsum(1500+900*(t/pre)+60*np.sin(2*np.pi*23*t))/SR)*(t/pre)**1.5*.035+w*bp(rng.standard_normal(len(t)),1500,5000)*(t/pre)**2*.05
    n=rng.standard_normal(len(t)); y+=q*(lp(n,700)*np.exp(-np.maximum(u,0)*7)*2.6+lp(n,160)*np.exp(-np.maximum(u,0)*3)*3.0+hp(n,2500)*np.exp(-np.maximum(u,0)*26)*.35)*np.minimum(1,R/300)
    if crk:
        for _ in range(60): o=pre+.25+rng.uniform(0,1.05)**1.0; L=int(.012*SR); i=int(o*SR); y[i:i+L]+=hp(rng.standard_normal(L),2500)*np.exp(-np.arange(L)/SR*420)*rng.uniform(.08,.45)
    return np.tanh(y*.9)*.6
def paper(d=.28): t=tt(d); return hp(rng.standard_normal(len(t)),2200)*np.sin(np.pi*t/d)**.7*(.6+.4*np.sin(2*np.pi*31*t))*.22
# fogos: tempos lidos da animação
js=open('../stage/main.js').read(); fw=js[js.index('const FW='):js.index('const HB=')]
for s,t,x,R,up in re.findall(r"\{(?:s:(\d),)?t:([\d.]+),x:(\d+),y:\d+,R:(\d+)[^}]*?(,up:0)?\}",fw):
    lv={'0':-9,'1':-25,'4':-13,'':-12}[s]; add(float(t)-.5,fogo(int(R),True,not up),lv,(int(x)-540)/760)
for i in range(3): add(i*B,click(),-4); add(i*B,pop(300,.12),-8)
add(MID,boom(46,1.3),-3); add(2.11,bell((1174.7,1760,2349),.9),-7,.1); add(2.22,bell((1760,2349,3520),1.1),-9,.15); add(2.05,whoosh(.35,500,3000),-15); add(3.27,click(),-2); add(3.28,pop(420,.12),-8)
for t,g_ in[(3.32,-9),(5.62,-17),(7.66,-18),(14.04,-17),(16.22,-18),(20.08,-17),(21.74,-13),(22.84,-10)]: add(t,whoosh(.52),g_)
add(4.22,pop(460,.13),-13); add(4.36,whoosh(.45,500,3500),-19,.2); 
for i in range(10): add(6.78+i*.036,pop(440+45*i,.07),-20,-.6+i*.13)
add(8.22,pop(480,.13),-13); add(8.95,paper(.34),-8); add(9.05,whoosh(.6,250,2200,.7),-15); add(9.0,bell((1318,1976,2637),.8),-17)
add(10.12,whoosh(.55,200,5000,.8),-10)
for i in range(4): add(10.78+i*B/4,pop(260+60*i,.16),-6,(-.4,.4)[i%2]); add(10.78+i*B/4,whoosh(.16,600,3000,.4),-15)
add(11.90,whoosh(.6,250,3500),-13); add(12.02,pop(300,.2),-12)
for i in range(5): add(13.42+i*.10,pop(520+70*i,.12),-14,(0,-.3,.3,-.6,.6)[i]); add(13.44+i*.10,bell((1568+130*i,2349,3136),.6),-22)
for i in range(4): add(15.30+i*.14,pop(620+60*i,.08),-19,(-.2,.2,-.5,.5)[i]); add(15.30+i*.14,bell((1174.7*(1,1.122,1.26,1.498)[i],2349),.9),-20)
for i in range(12): add(16.58+i*.03,pop(560+20*i,.06),-23,-.6+i*.1); add(17.32+i*.058,pop(440+42*i,.08),-17,-.6+(i%6)*.24)
add(18.12,whoosh(.35,300,3000),-19)
for i in range(4): add(18.26+i*.05,pop(400+50*i,.1),-17)
add(19.46,whoosh(.45,400,5000),-16); add(19.68,bell((1174.7,1480,1760,2349),1.6),-11); add(19.74,bell((2349,2960,3520),1.6),-15,.3)
for i in range(16): add(19.75+i*.05,bell((rng.choice([2349,2637,2960,3520,3951,4699]),),.4),-19+rng.uniform(-4,0),rng.uniform(-.8,.8))
for i,t in enumerate([20.33,20.84,20.93,21.02,21.11,21.20,21.27,21.36]): add(t,pop(420+45*i,.11),-13,(0,-.5,.5,-.4,.4,-.2,.2,0)[i])
add(22.03,boom(48,1.2),-3); add(22.94,click(),0); add(22.955,click(),-3); add(22.95,hp(paper(.12),3000),-6)
for i in range(4): add(23.02+i*B/4,pop(280+50*i,.15),-9,(-.6,-.2,.2,.6)[i])
add(23.40,pop(420,.14),-10); add(23.54,whoosh(.4,400,3500),-14)
TV=1547/60; add(TV-.02,whoosh(.95,250,1800,.55),-9); add(TV+1.10,pop(380,.13),-8); add(TV+1.30,whoosh(.5,300,4500,.75),-8); add(TV+2.35,pop(460,.14),-9); add(TV+2.85,whoosh(.35,500,3000),-14); add(TV+4.0,pop(620,.1),-13); add(TV+4.05,bell((1760,2637,3520),.9),-15,.2)
fade=np.ones(N); L=int(.45*SR); fade[-L:]=np.cos(np.linspace(0,np.pi/2,L))
MIX=(voz[:,None]*np.ones(2)+MUS+FX*(db(-1.5)*(1-.45*act*duck))[:,None])*fade[:,None]
sf.write('mix_raw.wav',MIX.astype('f4'),SR,subtype='FLOAT')
subprocess.run('ffmpeg -v error -y -i mix_raw.wav -af "alimiter=limit=0.80:attack=4:release=70:level=false" -ar 48000 mix.wav',shell=True,check=True)
def lufs(x,a,b):
    sf.write('_t.wav',x[int(a*SR):int(b*SR)],SR); o=subprocess.run('ffmpeg -i _t.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True,capture_output=True,text=True).stdout.split(); return o[1],o[-2]
mx,_=sf.read('mix.wav'); V=np.repeat(voz[:,None],2,1)
print('voz',lufs(V,4.1,21.9),'| musica sob voz',lufs(MUS,4.2,10.7),lufs(MUS,12.1,14.2),lufs(MUS,14.5,16.4),lufs(MUS,16.4,21.7),'| 2027',lufs(MUS,10.78,11.9)); print('fx sob voz',lufs(FX*db(-1.5)*.6,4.2,21.7)); print('abertura',lufs(mx,0,4),'corpo',lufs(mx,4.1,21.9),'final',lufs(mx,22,DUR),'total',lufs(mx,0,DUR))
subprocess.run('ffmpeg -v error -y -i mix.wav -ac 1 -ar 16000 ../an/mix16.wav',shell=True,check=True)
