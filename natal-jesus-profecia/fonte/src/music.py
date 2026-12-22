"""Trilha: 'Veni Emmanuel' (dominio publico), arranjo proprio para coro, cordas, harpa e timpanos."""
import mido,numpy as np,subprocess,sys
from scipy.io import wavfile; from scipy.signal import fftconvolve,butter,sosfilt
SR=48000; SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'
N=dict(D4=62,E4=64,Fs4=66,G4=67,A4=69,B4=71,C5=72,D5=74)
def ph(s): 
    out=[]
    for t in s.split(): n,d=t.split(':'); out.append((N[n],float(d)))
    return out
P1=(ph('E4:1 G4:1 B4:1 B4:1 B4:1 A4:.5 C5:.5 B4:.5 A4:.5 G4:3'),[(0,'Em'),(4,'G'),(5,'Am'),(6,'D'),(7,'G')],10)
P2=(ph('A4:1 B4:1 G4:1 E4:1 G4:.5 A4:.5 Fs4:.5 E4:.25 D4:.25 E4:4'),[(0,'D'),(1,'G'),(2,'Em'),(4,'C'),(5,'Bm'),(6,'Em')],10)
P3=(ph('A4:1 A4:1 E4:1 E4:1 Fs4:1 G4:.5 Fs4:.5 E4:1 D4:3'),[(0,'Am'),(2,'C'),(4,'D'),(5,'Em'),(6,'C'),(7,'D')],10)
P4=(ph('G4:1 A4:1 B4:1 B4:1 B4:1 A4:.5 C5:.5 B4:.5 A4:.5 G4:3'),[(0,'G'),(2,'Em'),(4,'G'),(5,'Am'),(6,'D'),(7,'G')],10)
R1=(ph('D5:1 D5:3 B4:1 B4:3'),[(0,'G'),(1,'D'),(4,'Em')],8)
R2=(ph('B4:1 A4:.5 C5:.5 B4:.5 A4:.5 G4:3'),[(0,'Em'),(1,'Am'),(2,'D'),(3,'G')],6)
CH=dict(Em=(40,[52,59,64,67]),G=(43,[55,59,62,67]),Am=(45,[57,60,64,69]),D=(38,[50,57,62,66]),C=(36,[48,55,60,64]),Bm=(47,[47,54,59,62]),E=(40,[52,59,64,68]))
class Song:
    def __init__(s,bpm): s.b=60/bpm; s.ev=[]; s.prog={}
    def note(s,ch,p,t,d,v): s.ev.append((t,1,ch,p,int(max(1,min(127,v))))); s.ev.append((t+d,0,ch,p,0))
    def cc(s,ch,c,t,v): s.ev.append((t,2,ch,c,int(max(0,min(127,v)))))
    def render(s,out,dur):
        m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000)); 
        for ch,p in s.prog.items(): tr.append(mido.Message('program_change',channel=ch,program=p))
        last=0
        for t,k,ch,a,v in sorted(s.ev,key=lambda e:(e[0],e[1]!=2,e[1])):
            tk=int(max(t,0)*960); d=tk-last; last=tk
            tr.append(mido.Message('control_change',channel=ch,control=a,value=v,time=d) if k==2 else mido.Message('note_on' if k else 'note_off',channel=ch,note=a,velocity=v,time=d))
        m.save(out+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','.55','-r',str(SR),'-R','1','-C','1','-F',out+'.wav',SF,out+'.mid'],check=True)
        sr,x=wavfile.read(out+'.wav'); x=x.astype(np.float32)/32768; n=int(dur*SR); x=np.pad(x[:n],((0,max(0,n-len(x))),(0,0))); return x
# canais: 0 harpa 1 cordas lentas 2 coro ah 3 coro uh 4 violoncelo 5 celesta 6 trompa 7 timpano 8 sinos 10 contrabaixo 11 violinos
PR={0:46,1:49,2:52,3:53,4:42,5:8,6:60,7:47,8:14,10:43,11:48}
def section(s,t0,part,lv):
    """lv: dict de volumes por naipe"""
    mel,ch,L=part; b=s.b; t=t0
    for n,d in mel:
        for c,tr,k in ((3,0,'oo'),(2,0,'ah'),(4,-12,'cello'),(5,12,'cel'),(11,0,'vln'),(6,-12,'horn')):
            if lv.get(k): s.note(c,n+tr,t,d*b*1.03,lv[k])
            if k=='vln' and lv.get('oct'): s.note(c,n+12,t,d*b*1.03,lv['oct'])
        t+=d*b
    for i,(o,nm) in enumerate(ch):
        e=ch[i+1][0] if i+1<len(ch) else L; bs,ns=CH[nm]; T=t0+o*b; D=(e-o)*b
        if lv.get('str'): [s.note(1,p,T,D*1.06,lv['str']) for p in ns]
        if lv.get('bass'): s.note(10,bs-(12 if bs>=43 else 0)+0,T,D*1.02,lv['bass'])
        if lv.get('pad'): [s.note(2,p,T,D*1.06,lv['pad']) for p in ns[1:]]
        if lv.get('harp'):
            pat=[ns[0],ns[1],ns[2],ns[3],ns[0]+12+0,ns[3],ns[2],ns[1]]; k=0; q=0.
            while q<(e-o)-1e-6: s.note(0,pat[k%8]+(12 if k%8==4 else 0),T+q*b,b*1.4,lv['harp']*(1 if k%4==0 else .78)); q+=.5; k+=1
        if lv.get('timp') and (e-o)>=2: s.note(7,bs if bs>=40 else bs+12,T,2,lv['timp'])
    return t0+L*b
def verb(x,sec=3.6,wet=.34,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR
    ir=np.stack([r.standard_normal(n)*np.exp(-t*6.9/sec)*(1-np.exp(-t*60)) for _ in (0,1)],1).astype(np.float32)
    so=butter(2,[180,6500],'band',fs=SR,output='sos'); ir=sosfilt(so,ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
    w=np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in (0,1)],1); return x+w*wet
def add(x,y,t,g=1.):
    i=int(t*SR); n=min(len(y),len(x)-i)
    if n>0: x[i:i+n]+=y[:n]*g
def boom(d=3.5,f0=95,f1=34):
    t=np.arange(int(d*SR))/SR; f=f1+(f0-f1)*np.exp(-t*9); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.6)*(1-np.exp(-t*900))
    r=np.random.default_rng(5).standard_normal(len(t)); y=y+sosfilt(butter(2,240,'low',fs=SR,output='sos'),r)*np.exp(-t*5)*1.5; return np.stack([y,y],1).astype(np.float32)
def riser(d,seed=2):
    n=int(d*SR); t=np.arange(n)/n; r=np.random.default_rng(seed); out=[]
    for c in (0,1):
        w=r.standard_normal(n); y=np.zeros(n); B=48
        for k in range(B):
            a,b_=n*k//B,n*(k+1)//B; pass
        lo=sosfilt(butter(2,[300,1400],'band',fs=SR,output='sos'),w); hi=sosfilt(butter(2,[1800,7500],'band',fs=SR,output='sos'),w); out.append(lo*(1-t)*.8+hi*t)
    y=np.stack(out,1)*(t**2.6)[:,None]; y[-int(.03*SR):]*=np.linspace(1,0,int(.03*SR))[:,None]; return y.astype(np.float32)
def shimmer(d=5,seed=8):
    r=np.random.default_rng(seed); n=int(d*SR); y=np.zeros((n,2),np.float32)
    for _ in range(90):
        t0=r.beta(1.2,3)*d*.8; f=r.choice([1318.5,1568,1975.5,2349.3,2637,3136,3951]); L=int(.9*SR); t=np.arange(L)/SR; g=np.sin(2*np.pi*f*t)*np.exp(-t*6)*r.uniform(.2,1); p=r.uniform(.15,.85); i=int(t0*SR); k=min(L,n-i); y[i:i+k,0]+=g[:k]*(1-p); y[i:i+k,1]+=g[:k]*p
    return y
def master(x,out,fi=0.,fo=0.,lufs=-15):
    n=len(x)
    if fi: k=int(fi*SR); x[:k]*=(np.linspace(0,1,k)**1.5)[:,None]
    if fo: k=int(fo*SR); x[-k:]*=(np.linspace(1,0,k)**1.5)[:,None]
    x=x/np.abs(x).max()*1.0; x=np.tanh(x*1.7)/np.tanh(1.7); tmp=out+'_raw.wav'
    wavfile.write(tmp,SR,(x*.89*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-af',f'loudnorm=I={lufs}:TP=-1.2:LRA=14','-ar',str(SR),out+'.wav'],check=True); subprocess.run(['rm',tmp])
def mk(bpm): s=Song(bpm); s.prog=dict(PR); [s.cc(c,7,0,100) for c in PR]; [s.cc(c,10,0,v) for c,v in ((0,40),(4,80),(5,90),(6,48),(11,44),(1,70))]; return s
def convite():
    s=mk(76); t=.35
    s.note(1,40,0,16,40)
    t=section(s,t,P1,dict(oo=78,harp=62,cel=40)); t=section(s,t,P2,dict(oo=84,harp=70,cello=70,str=58,bass=58)); hit=t
    full=dict(ah=112,vln=96,oct=78,str=92,bass=100,horn=92,harp=80,timp=108,pad=80)
    t=section(s,t,R1,full); t=section(s,t,R2,full); s.note(8,79,hit,4,86); s.note(8,83,hit+4*s.b,4,70)
    for p in (40,52,59,64,71,76): s.note(1,p,t,4,86); s.note(2,p+(12 if p<52 else 0),t,4,92)
    s.note(7,40,t,3,104)
    D=t+4.6; x=s.render('audio/_c',D); x=verb(x); add(x,riser(2.6),hit-2.6,.16); add(x,boom(),hit,.55); add(x,boom(),t,.35); add(x,shimmer(),hit,.05)
    master(x,'audio/convite',.3,2.2); print('convite hit',round(hit,3),'final',round(t,3),'dur',round(D,3))
def vinheta():
    s=mk(80); hit=3.4
    for i,(p,v) in enumerate([(52,50),(59,54),(64,58),(67,62),(71,66),(76,72),(79,80),(83,88)]): s.note(0,p,.3+i*.36,2,v)
    s.note(1,40,0,3.5,50); s.note(1,52,.8,2.7,56); s.note(3,64,.5,2.9,64); s.note(3,71,1.6,1.8,70)
    for r in range(14): s.note(7,40,1.9+r*.107,.2,30+r*6)
    full=dict(ah=116,vln=98,oct=82,str=94,bass=104,horn=98,harp=82,timp=112,pad=84)
    t=section(s,hit,R1,full); s.note(8,79,hit,4,90)
    for p in (43,55,59,62,67,74): s.note(1,p,t,3.4,88); s.note(2,p+(12 if p<50 else 0),t,3.4,94)
    s.note(7,43,t,3,108); D=12.8; x=s.render('audio/_v',D); x=verb(x); add(x,riser(3.0),hit-3,.2); add(x,boom(4),hit,.65); add(x,boom(),t,.35); add(x,shimmer(6),hit,.06)
    master(x,'audio/vinheta',.05,2.0,-14); print('vinheta hit',hit,'t2',t)
def vento(d,pico=.38,seed=4):
    """sopro da cortina abrindo: ruido que varre do grave ao agudo e volta, abrindo no estereo"""
    n=int(d*SR); t=np.arange(n)/n; r=np.random.default_rng(seed); env=np.where(t<pico,(t/pico)**2,np.exp(-(t-pico)*5.2)); out=[]
    for c in (0,1):
        w=r.standard_normal(n); y=0
        for k,(lo,hi) in enumerate(((120,420),(420,1300),(1300,3600),(3600,9000))): y=y+sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),w)*np.exp(-((t-(.14+.085*k))/(.13+.05*k))**2)*(1.5,1.2,1.,.8)[k]
        out.append(y*env)
    return np.stack(out,1).astype(np.float32)
def abertura():
    s=mk(80); hit=2.2; ab=hit+4*s.b      # titulo no 1o "Alegrai-vos", cortina no 2o, rodape pousado no acorde final
    for i,(p,v) in enumerate([(52,52),(59,58),(64,64),(71,72),(76,80),(83,90)]): s.note(0,p,.2+i*.33,2,v)
    s.note(1,40,0,2.3,56); s.note(1,52,.5,1.8,60); s.note(3,64,.3,2.,68); s.note(3,71,1.0,1.3,74)
    for r in range(11): s.note(7,40,1.0+r*.107,.2,34+r*7)
    full=dict(ah=116,vln=98,oct=82,str=94,bass=104,horn=98,harp=82,timp=112,pad=84)
    t=section(s,hit,R1,full); s.note(8,79,hit,4,90); s.note(8,83,ab,4,96); s.note(7,40,ab,2,112)
    for r in range(6): s.note(7,40,ab-.62+r*.103,.2,50+r*9)
    for p in (43,55,59,62,67,74): s.note(1,p,t,2.6,88); s.note(2,p+(12 if p<50 else 0),t,2.6,94)
    s.note(7,43,t,3,104); s.note(8,79,t,4,80); D=11.4; x=s.render('audio/_a',D); x=verb(x)
    add(x,riser(2.1),hit-2.1,.2); add(x,boom(3),hit,.6); add(x,riser(.75),ab-.75,.16); add(x,boom(4),ab,.7); add(x,vento(2.4),ab-.55,.30); add(x,shimmer(5),ab,.08); add(x,boom(),t,.3)
    master(x,'audio/abertura',.04,1.5,-14); print('abertura titulo',hit,'cortina',ab,'final',t)
def contagem():
    s=mk(66); t=8.2; [s.note(1,p,0,8.6,46) for p in (40,52,59,64)]; [s.note(0,p,1+i*.9,3,44) for i,p in enumerate((52,59,64,67,71,76,71,67))]
    V=[dict(oo=66,harp=52),dict(cel=56,harp=54,str=44,cello=58),dict(vln=66,harp=54,str=56,bass=54,oo=58),dict(horn=66,str=62,harp=56,bass=62,pad=48,cel=44),dict(ah=88,vln=84,oct=64,str=78,bass=80,harp=66,horn=76,timp=80,pad=62)]
    for i,v in enumerate(V):
        for P in (P1,P2,P3,P4): t=section(s,t,P,v)
        r=dict(v); 
        if i==2: r.update(ah=70,pad=50)
        if i==4: r.update(ah=108,timp=104,str=90,horn=92)
        for P in (R1,R2,P2): t=section(s,t,P,r)
    print('contagem fim musica',round(t,2)); 
    for p in (40,52,59,64,68,76): s.note(1,p,t,5,84); s.note(2,p+(12 if p<52 else 0),t,5,88)
    x=s.render('audio/_k',306); x=verb(x); add(x,boom(),t,.3); add(x,shimmer(),t,.05); master(x,'audio/contagem',1.5,2.5,-17)
if __name__=='__main__': [globals()[a]() for a in sys.argv[1:]]
