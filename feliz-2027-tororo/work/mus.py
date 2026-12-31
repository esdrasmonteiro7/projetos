# Trilha original: 128 BPM, ré maior, samba + house. Stems por fluidsynth (FluidR3 GM) + bateria sintetizada.
import mido,subprocess,numpy as np,soundfile as sf,os
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000; B=60/128; MID=3*B; DUR=1946/60; N=int(DUR*SR); S16=B/4; BAR=lambda k,b=0:MID+k*4*B+b*B
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; rng=np.random.default_rng(27); db=lambda x:10**(x/20)
ST={}
def note(st,prog,t,d,n,v,drum=False):
    for m in (n if isinstance(n,(list,tuple)) else [n]): ST.setdefault((st,prog,drum),[]).append((t,d,int(m),int(np.clip(v,1,127))))
def render(k):
    st,prog,drum=k; mf=mido.MidiFile(ticks_per_beat=9600); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000,time=0)); ch=9 if drum else 0
    ev=[(0,0,mido.Message('program_change',channel=ch,program=prog,time=0)),(0,0,mido.Message('control_change',channel=ch,control=7,value=112,time=0))]
    for t,d,n,v in ST[k]: ev+=[(round(t*9600),2,mido.Message('note_on',channel=ch,note=n,velocity=v,time=0)),(round((t+d)*9600)-2,1,mido.Message('note_off',channel=ch,note=n,velocity=0,time=0))]
    ev.sort(key=lambda e:(e[0],e[1])); p=0
    for t,_,m in ev: m.time=max(0,t-p); p=max(p,t); tr.append(m)
    f=f'stem_{st}_{prog}_{int(drum)}'; mf.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-F',f+'.wav',SF,f+'.mid'],check=True,capture_output=True); x,_=sf.read(f+'.wav'); os.remove(f+'.mid'); os.remove(f+'.wav'); x=x[:N]; return k,np.pad(x,((0,N-len(x)),(0,0)))
C={'D':(38,[62,66,69,74]),'A':(33,[61,64,69,73]),'Bm':(35,[62,66,71,74]),'G':(31,[62,67,71,74]),'F#':(30,[62,66,69,74]),'Em':(28,[64,67,71,76]),'As':(33,[62,64,69,74])}
CH=[('D','D'),('G','A'),('D','D'),('Bm','Bm'),('G','A'),('D','D'),('Bm','A'),('G','F#'),('Em','A'),('Bm','G'),('G','A'),('D','A'),('Bm','G'),('D','A'),('G','A')]
LV=[3,2.6,1,1,1.4,3,1.6,0,.8,1.6,1.8,3,3,2.6,2.8]               # energia por compasso
MEL=[[(0,69),(3,74),(6,78),(8,76),(10,74),(12,78)],[(0,79),(3,78),(6,76),(8,73),(10,76),(12,81)],None,None,None,[(0,74),(3,78),(6,81),(8,78),(10,76),(12,78)],None,None,None,None,None,
 [(0,69),(3,74),(6,78),(8,76),(10,73),(12,76)],[(0,78),(3,74),(6,71),(8,74),(10,79),(12,78),(14,76)],[(0,74),(3,78),(6,81),(8,76),(10,73),(12,76)],[(0,79),(2,78),(4,76),(6,74),(8,76),(10,78),(12,79),(14,81)]]
STAB=[0,3,6,10,12]
for k,(a,b) in enumerate(CH):
    L=LV[k]
    for h,c in enumerate((a,b)):
        t=BAR(k,2*h); ba,ns=C[c]; d=2*B
        note('strings',48,t,d+.05,ns,(48 if L<1.2 else 62)+L*8); note('strings',48,t,d,[ns[1]+12,ns[2]+12],38+L*9)
        if L==0 or k==8: note('choir',52,t,d+.1,ns[:3],70); note('celesta',8,t,1.2,ns[1]+12,62); note('celesta',8,t+B,1.2,ns[2]+12,56); note('celesta',8,t+1.5*B,1.2,ns[3]+12,60); note('harp',46,t,1.4,ba+12,72); note('harp',46,t+B/2,1.2,ns[0],62); note('harp',46,t+B,1.2,ns[1],64); note('harp',46,t+1.5*B,1.2,ns[2],66)
        if L>=1.4 and k!=8:                                   # piano house sincopado
            for s in (0,3,6): note('piano',0,t+s*S16,S16*(2.2 if s<6 else 1.6),[ba+24]+ns,66+L*13-(6 if s else 0))
        if 0<L:                                               # violão/ukulele dedilhado
            for i,s in enumerate((0,2,3,5,6,7)): note('viol',24 if L<2 else 25,t+s*S16+(.004 if s%2 else 0),S16*2.4,ns[[0,2,1,3,2,1][i]]+(12 if L<2 else 0),56+L*7+(8 if s==0 else 0))
            for i,s in enumerate((0,3,6)): note('marimba',12,t+s*S16,.4,ns[[3,2,1][i]]+12,58+L*8)
        if L>0:                                               # baixo
            pat=(0,3,6) if L<2 else (0,2,3,5,6,7)
            for i,s in enumerate(pat): note('baixo',38 if L>=2 else 33,t+s*S16,S16*1.5,ba+(12 if (L>=2 and s in(2,5)) else 0),84+L*8)
        if L>=2.5:
            for s in ((0,3) if h==0 else (2,4)): note('metais',61,t+s*S16,S16*1.6,[n for n in ns]+[ba+24],80+L*9)
    if MEL[k] and k not in():
        for s,n in MEL[k]: note('trompete',56,BAR(k)+s*S16,S16*2.1,n,104); note('trombone',57,BAR(k)+s*S16,S16*2.1,n-12,96); note('glock',9,BAR(k)+s*S16,.6,n+12,88); note('trompete2',61,BAR(k)+s*S16,S16*2.1,n,88)
# contagem 3-2-1, virada e final
for i in range(3): note('sino',14,i*B,1.2,81,96); note('glock',9,i*B,.5,93,90); note('tim',47,i*B,.5,45,86+8*i); note('strings',48,i*B,B+.02,[57+0,64,69][:i+1],60+16*i)
for i in range(12): note('tim',47,MID-12*S16/2+i*S16/2,.1,45,50+5*i)
FT=BAR(15)
for n in C['D'][1]+[50,38,81,86]: note('strings',48,FT,2.2,n,96); note('metais',61,FT,.9,n if n<80 else n-12,112)
note('piano',0,FT,2.6,[38,50,62,66,69,74],108); note('sino',14,FT,2.6,[74,81],96); note('trompete',56,FT,.95,[74,78,81],112); note('trombone',57,FT,.95,[50,57,62],108); note('tim',47,FT,1.5,38,118)
for i,n in enumerate([74,78,81,86,90,93]): note('glock',9,FT+i*S16/2,1.8,n,94); note('celesta',8,FT+B+i*S16,1.6,n,70)
for k in(5,11): note('sino',14,BAR(k),2.,[74,81],92); note('tim',47,BAR(k),1.,38,116)
for i,n in enumerate([81,86,90,93,98]): note('glock',9,BAR(9,2.8)+i*.045,1.2,n,80); note('celesta',8,BAR(9,2.8)+i*.045,1.4,n,84)   # bênção
# percussão brasileira
D=lambda t,n,v,d=.1: note('perc',0,t,d,n,v,True)
for k in range(15):
    L=LV[k]
    if L<=0: continue
    if k==8 and L<1: rg=range(8,16)
    else: rg=range(16)
    for s in rg:
        t=BAR(k)+s*S16+(.006 if s%2 else 0)+rng.normal(0,.0015)
        D(t,82 if s%4 else 70,(66 if s%4==2 else 44)+L*6); 
        if L>=1.4: D(t,54,(82 if s%4==2 else 46)+L*5+(6 if s%8==6 else 0))
        if L>=2 and 'x.x.xx.x.x.xx.x.'[s]=='x': D(t,76,86+L*5); 
        if L>=2.5 and 'H..H.L.L.H.HL.L.'[s]!='.': D(t,67 if 'H..H.L.L.H.HL.L.'[s]=='H' else 68,72+L*4)
        if L>=2.5 and s in(3,6,7,11,14,15): D(t,65 if s%2 else 66,66+L*5)
        if L>=2 and s in(4,12): D(t,41,104)
        if L>=2 and s in(0,8): D(t,43,76)
def roll(t0,t1,v0,v1):
    n=int(round((t1-t0)/(S16/2)))
    for i in range(n): u=i/n; note('caixa',0,t0+i*S16/2,.05,38,v0+(v1-v0)*u**1.3,True)
roll(0,MID,40,112); roll(BAR(4,1),BAR(5)-S16*1.2,34,112); roll(BAR(10,2),BAR(11),44,116); roll(BAR(14,2),FT-S16,60,120)
for t in[MID,BAR(5),BAR(11),BAR(13),BAR(14),FT]: note('prato',0,t,2.2,49,112,True); note('prato',0,t,2.,57,92,True)
for k in(1,12): 
    for s in(0,3,6): D(BAR(k,2)+s*S16,72 if s==6 else 71,58,.14)       # apito
note('palmas',126,MID,2.6,60,88); note('palmas',126,BAR(11),3.6,60,92); note('palmas',126,FT,2.6,60,84)
with ThreadPoolExecutor(4) as e: R=dict(e.map(render,list(ST)))
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
stem={}
for (st,p,d),x in R.items(): stem[st]=stem.get(st,0)+x
lev=lambda x:20*np.log10(np.sqrt((x[np.abs(x).max(1)>1e-3]**2).mean())+1e-9) if (np.abs(x)>1e-3).any() else -99
T=dict(strings=-27,choir=-27,celesta=-29,harp=-27,piano=-23.5,viol=-28,marimba=-29,baixo=-21,metais=-25,trompete=-24,trompete2=-28,trombone=-27,glock=-30,sino=-28,tim=-22,perc=-23.5,caixa=-24,prato=-29,palmas=-33)
for s in stem:
    g=T[s]-lev(stem[s]); x=stem[s]*db(g)
    if s in('strings','choir','palmas'): x=hp(x,220)
    if s in('piano','metais','viol'): x=hp(x,160)
    if s=='perc': x=hp(x,70)
    stem[s]=x
# bateria sintetizada
tt=lambda d:np.arange(int(d*SR))/SR; DR=np.zeros((N,2)); KT=[]
def add(b,x,t,g=1,pan=0):
    o=int(round(t*SR)); x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414 if x.ndim==1 else x; e=min(N,o+len(x)); b[o:e]+=x[:e-o]*g
def kick(): t=tt(.34); return np.tanh((np.sin(2*np.pi*np.cumsum(49+150*np.exp(-t*42))/SR)*np.exp(-t*9.5)+hp(rng.standard_normal(len(t)),2500)*np.exp(-t*260)*.18)*1.7)*.8
def clap():
    t=tt(.30); e=sum(np.where(t>o,np.exp(-np.maximum(0,t-o)*c),0)*g for o,c,g in((0,230,.7),(.011,210,.8),(.022,24,1.))); return bp(rng.standard_normal(len(t)),900,7500)*e*.5
def hat(d=70): t=tt(.09); return hp(rng.standard_normal(len(t)),8000)*np.exp(-t*d)*.25
K=kick(); 
for k in range(15):
    L=LV[k]
    if L<=0: continue
    for b in range(4):
        if k==4 and b==3: continue
        if k==8 and b<2: continue
        if L>=1: add(DR,K,BAR(k,b),.55 if L<2 else .82); KT.append(BAR(k,b))
        if b%2 and L>=1.4: add(DR,clap(),BAR(k,b),.30 if L<2 else .55)
        if L>=2: add(DR,hat(40),BAR(k,b+.5),.55,.2)
add(DR,K,FT,1.0); KT.append(FT)
tl=np.arange(N)/SR; sc=np.ones(N)
for b in KT: u=tl-b; sc=np.minimum(sc,np.where((u>=0)&(u<.42),.38+.62*np.clip(u/.30,0,1)**.8,1))
# pratos reversos / subidas
def riser(d): t=tt(d); n=rng.standard_normal(len(t)); o=np.zeros(len(t)); 
def riser(d,a=400,b=7000):
    t=tt(d); n=rng.standard_normal(len(t)); o=np.zeros(len(t))
    for i in range(12): c=a*(b/a)**(i/11); o+=bp(n,c*.8,c*1.25)*np.exp(-((t/d-(i+.5)/12)/.13)**2)
    return o/np.abs(o).max()*(t/d)**2.2
RS=np.zeros((N,2)); add(RS,riser(1.38),0.02,.20); add(RS,riser(2.6),BAR(5)-2.62,.17); add(RS,riser(1.8),BAR(11)-1.82,.17); add(RS,riser(1.2),BAR(14)-1.2,.10); add(RS,riser(.9),FT-.92,.14)
for t in(MID,BAR(5),BAR(11),BAR(14),FT):                       # impacto grave
    u=tt(1.4); add(RS,np.tanh(np.sin(2*np.pi*np.cumsum(38+70*np.exp(-u*14))/SR)*np.exp(-u*3.2)*1.5)*.42+hp(rng.standard_normal(len(u)),5000)*np.exp(-u*3.4)*.035,t)
PUMP=('strings','choir','piano','baixo','metais')
MX=sum(stem[s]*(sc[:,None] if s in PUMP else 1) for s in stem)+DR*.62+RS
wet=sum(stem[s] for s in stem if s in('strings','choir','celesta','harp','glock','sino','trompete','trompete2','trombone','metais','piano','palmas','marimba'))
ir=np.zeros((int(1.7*SR),2)); u=tt(1.7); 
for c in(0,1): ir[:,c]=lp(hp(np.random.default_rng(c+5).standard_normal(len(u)),350),7500)*np.exp(-u*3.6)
ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1); MX=MX+rv*.24
MX=hp(MX,28); MX=np.tanh(MX/np.percentile(np.abs(MX),99.95)*.85)
sf.write('mus.wav',MX.astype('f4'),SR,subtype='FLOAT')
print({s:round(lev(stem[s]),1) for s in stem}); 
for k in range(-1,15):
    a,b=(0,MID) if k<0 else (BAR(k),BAR(k+1)); x=MX[int(a*SR):int(b*SR)]; print(k,round(a,2),'rms %.1f'%(20*np.log10(np.sqrt((x**2).mean()))),'pico %.2f'%np.abs(x).max())
