"""Soundtrack of the 20 s "E hoje" cut: E major bed at 98 BPM, the church's own hymn under the montage, voice up front, one sound per gesture."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
src=open('/tmp/claude-0/s/022344465490/scratchpad/eng/audio.py').read().split('# ================================================================ hymns')[0].replace('DUR=105.0','DUR=20.0'); exec(src)
import snd; snd.PROG.update(marimba=12,vibra=11,ep=4,pizz=45,abass=33,warm=89,newage=88,kalimba=108)
from scipy.signal import resample_poly
q=(11.56-2.4)/15; A0=2.4; HY=11.56; K=.8; FN=15.6; ev=[]; O=lambda p,t,d,ns,v: ev.extend((p,t,d,n,int(v)) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
# ---------------------------------------------------------------- harmony
CH={'E':(40,[64,68,71,75]),'C#m':(37,[64,68,71,73]),'A':(33,[64,69,73,76]),'B':(35,[63,66,71,76]),'F#m':(42,[64,69,73,78]),'E/G#':(32,[64,68,71,76]),'Bs':(35,[64,66,71,76])}
BED=[(0,4,'E',1.),(4,3,'C#m',1.),(7,4,'A',1.),(11,2,'F#m',1.),(13,2,'Bs',1.05),((FN-A0)/q,4.2,'E',.95)]
PAT=[0,.75,1.5,2.25,3,3.5]; ARP=[0,2,1,3,2,3]
for b0,n,c,g in BED:
    ba,ns=CH[c]; t0=A0+b0*q; O('warm',t0,n*q*.99,ns[:3],46*g+8); O('slow',t0,n*q*.99,[n_-12 for n_ in ns[1:3]],40*g+6)
    if 1: O('abass',t0,min(n,1.4)*q,ba,74*g+12); [O('abass',t0+k*q,.5*q,ba+(12 if k%2 else 0),62*g+10) for k in (1.5,2.5,3.5) if k<n]
    k=0
    while k<n:                                                              # rolling mallet figure, 16th syncopation
        for i,p in enumerate(PAT):
            if k+p<n and not(b0>16 and k>=4): v=(66 if i%2 else 82)*g+6; O('marimba',t0+(k+p)*q,.3,ns[ARP[i]%len(ns)]+(12 if i in(1,3) else 0),v); O('vibra',t0+(k+p)*q,.9,ns[ARP[i]%len(ns)]+12,v*.55) if i in(0,2,4) else 0
        k+=4
    if g>=.9: O('pizz',t0,.3,[ns[0],ns[2]],70*g); O('pizz',t0+1.5*q,.3,[ns[1],ns[3]],58*g) if n>1.5 else 0
# preaching line: piano and air, suspended until the word becomes the title
for t,d,ns,ba,v in((0.,1.25,[69,73,76],33,52),(1.25,1.15,[66,71,76,78],35,60)):
    O('slow',t,d*1.05,[n-12 for n in ns],50+v*.35); O('piano',t,d,ba+12,v+8); O('contra',t,d,ba,46)
    for i,m in enumerate(ns): O('piano',t+i*.15,d,m,v-2+i*2)
O('choir',.6,1.8,[64,69,73],44); O('strings',1.0,1.4,[59,66,71,76],70)
O('strings',A0,1.5,[52,59,64,68,76],82); O('horn',A0,1.3,[52,59,64],76); O('contra',A0,1.4,[28,40],96); O('timp',A0,1,40,108); O('choir',A0,1.6,[64,68,71,76],70)
for i,m in enumerate([76,80,83,88]): O('celesta',5.9+i*.10,1.2,m,60+i*6)
for i,(ba,ns) in enumerate([(40,[64,68,71]),(40,[64,68,71]),(35,[63,66,71]),(40,[64,68,71])]): O('strings',HY+i*K,K*(.98 if i<3 else 2.),ns+[ns[0]+12],78 if i<3 else 58); O('contra',HY+i*K,K*(.98 if i<3 else 2),[ba-12,ba] if ba>39 else [ba],88 if i<3 else 60); O('horn',HY+i*K,K*.95,[ns[0]-12,ns[2]-12],72 if i<3 else 50)
O('strings',FN,4.2,[52,59,64,68,76],62); O('horn',FN,3.2,[52,59],56); O('contra',FN,4,[28,40],80); O('choir',FN,4.0,[64,68,71,76],56); O('timp',FN,1,40,92); O('piano',FN,4,[40,52,64,68,71,76],76)
for i,m in enumerate([64,68,71,75,76,80,83,88]): O('celesta',FN+.25+i*.12,1.6,m,60)
for i,m in enumerate([76,80,83]): O('vibra',18.2+i*.09,1.6,m,84); O('celesta',18.2+i*.09,1.6,m+12,80)
O('piano',19.0,1.,[40,52,59,64,68],54)
x=orch(ev,DUR,wet=.24,dec=2.0,name='v20'); x=x[:,:N]; x=peq(peq(x,300,-2,.8),6000,2.5,.6); add('orch',x*db(-15-rms(x[:,n_(2.4):n_(18)])),0)
# ---------------------------------------------------------------- drums (soft kick, snap, shaker)
def kick(v=1.): t=t_(.32); return st(np.tanh(np.sin(2*np.pi*np.cumsum(47+110*np.exp(-t*38))/SR)*1.5)*np.exp(-t*11)+bp(noise(.32),2500,6000)*np.exp(-t*190)*.10)*v
def snap(v=1.):
    t=t_(.22); a=sum(np.where(t>o,np.exp(-(t-o)*c),0)*g for o,c,g in((0,240,.7),(.011,220,.8),(.022,46,1.))); y=bp(noise(.22),1100,5200)*a; o=np.zeros((2,n_(1.2))); s=st(y,.12,.0007); o[:,:s.shape[1]]+=s; return (o*.8+rev(o,.7,.008,500,8000,seed=12)[:,:o.shape[1]]*.35)*v
def shk(v=1.): t=t_(.07); return st(bp(noise(.07),6500)*np.minimum(1,t/.012)*np.exp(-t*60),.35)*v
bus['drum']=np.zeros((2,N))
for b_ in np.arange(0,15,.5):
    if b_%1==0: add('drum',kick(.95 if b_%4==0 else .8),A0+b_*q)
    if b_%2==1: add('drum',snap(.42),A0+b_*q)
for b_ in np.arange(0,15,.25): add('drum',shk((.15 if b_%1 else .07)*(1.35 if b_%1==.5 else 1)),A0+b_*q+(.012 if b_%.5 else 0))
for i in range(3): add('drum',kick(1.05),HY+i*K); add('drum',snap(.35),HY+K/2+i*K)
for b_ in(0,2,4): add('drum',kick(.8),FN+b_*q)
for b_ in(1,3): add('drum',snap(.34),FN+b_*q)
# ---------------------------------------------------------------- the hymn sung that night (E major, 70 BPM -> 75)
def stretch(x,r):
    sf.write('/tmp/claude-0/s/022344465490/scratchpad/v2/mus20/h0.wav',x.T,SR); subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/v2/mus20/h0.wav','-af',f'atempo={r}',B+'/v2/mus20/h1.wav'],check=True); return sf.read(B+'/v2/mus20/h1.wav')[0].T
k=.8567; h=stretch(clip('8866',28.80,28.80+7*k),k/K); h=bp(h,55); h=peq(peq(peq(h,260,-2.5,.8),3200,2.,.7),9500,3,.6); h=comp_(h,-22,2.4,.012,.2); m_,s_=(h[0]+h[1])/2,(h[0]-h[1])/2; h=np.stack([m_+s_*1.4,m_-s_*1.4]); h*=db(-11.6-rms(h)); tt=HY-1.6+np.arange(h.shape[1])/SR
h*=np.interp(tt,[10.9,11.35,11.56,13.9,14.2,14.9],[0,.30,1,1,.34,0]); add('hymn',h,HY-1.6); add('hymn',rev(h,2.4,.03,220,7000,seed=21),HY-1.6,.22)
# ---------------------------------------------------------------- voices
def vox(f,a,z,out,lv,wet=.05,fi=.03,fo=.08,pres=3.):
    x=sf.read(B+'/v2/wav/'+f,start=int(a*SR),stop=int(z*SR))[0]; x=ss.sosfiltfilt(ss.butter(3,95,'highpass',fs=SR,output='sos'),x); x=peq(peq(peq(x,280,-3,.9),3200,pres,.8),8500,3,.7)
    s=bp(x,5200,9500); e=np.sqrt(ss.sosfilt(ss.butter(1,40,'lowpass',fs=SR,output='sos'),s**2).clip(0)); x=x-s*(1-np.minimum(1,.035/(e+1e-6)))*.7          # de-ess
    x=comp_(x,-28,3.2,.004,.12); x=comp_(x,-18,2.5,.002,.08); e=np.abs(x); x*=db(lv-20*np.log10(np.sqrt((x[e>np.percentile(e,60)]**2).mean())+1e-9)); k=n_(fi); x[:k]*=np.linspace(0,1,k); k=n_(fo); x[-k:]*=np.linspace(1,0,k); y=np.stack([x,x]); add('voice',y,out); add('voice',rev(y,1.1,.018,300,6500,seed=31),out,wet)
V8='8872_a16.wav'; SEG=[(18.36,20.5,-14.55),(20.92,25.36,-13.8),(25.5,27.0,-11.4)]
lv=-13.2
for a,z,o in SEG: vox(V8,a,z,a+o,lv,fo=.10)
vox('8806_a14.wav',10.02,12.36,10.02-9.89,-11.4,wet=.16,fo=.22,pres=4.)
# ---------------------------------------------------------------- one sound per gesture
F=lambda x,t,g: add('fx',x,t,g); W=lambda t,d=.6,g=.3,lo=250,hi=5200,dr=1,pk=.45: F(whoosh(d,pk,lo,hi,dr,.8,.8),t-d*pk,g)     # t = moment of peak speed
def tone(f,d=.5,g=1.,dec=9): t=t_(d); return st((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*20)+.1*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*40))*np.exp(-t*dec)*np.minimum(1,t/.002))*g
def haptic(g=1.): t=t_(.09); return st(np.sin(2*np.pi*165*t)*np.exp(-t*55)+bp(noise(.09),1800,5000)*np.exp(-t*420)*.5)*g
pops=lambda t,g=.3,f=520: F(pop(f),t,g)
F(boom(2.0,41,45,.4),0.0,.30); W(.10,.5,.20,220,4200); F(revcym(1.5),.90,.11); F(riser(1.25,200,7000,82.4),1.15,.10); F(haptic(.8),1.80,.22); W(2.36,.5,.40,260,6200)
F(boom(3.2,41,60,1.),A0,.66); F(shimmer(2.4,1318.5,5,16),A0+.03,.15); F(haptic(1.),A0,.5)
W(3.42,.7,.50,220,7000,1,.75); W(3.66,.6,.42,260,6200,-1); F(haptic(.9),3.86,.6); pops(3.90,.24,620)
for i in range(26): F(tick(2300+i*22,.05),4.56+i*.021,.10+.003*i)
pops(5.31,.24,660); F(haptic(1.),5.31,.42); F(tone(1318.5,1.2,1,5),5.86,.12); F(tone(1975.5,1.2,1,5),5.94,.09); W(5.82,.55,.28,260,4600); F(haptic(.6),6.00,.4); pops(6.12,.22,784); W(7.02,.55,.24,400,6000); W(7.20,.8,.42,200,4600,-1)
F(boom(1.6,48,45,.5),7.82,.36); [pops(t+.03,.26,f) for t,f in((8.06,523),(8.16,659),(8.26,784),(8.36,988))]
W(9.48,.5,.34,220,4600); F(boom(2.4,41,45,.5),9.98,.36); F(riser(1.3,220,8000,82.4),10.22,.24); W(11.46,.7,.52,200,7200,1,.7); F(boom(2.8,41,60,.8),HY,.50)
pops(11.76,.24,587)
for i,t in enumerate((12.36,13.16)): W(t,.44,.34,350,6800,1 if i%2 else -1); F(haptic(.6),t+.1,.36)
W(14.12,.5,.28,400,5600,-1); F(revcym(1.1),14.48,.18); W(FN,.6,.42,240,5200,-1); F(boom(3.2,41,55,.6),FN+.02,.50); F(haptic(.8),FN+.3,.5); pops(FN+.24,.3,520); F(shimmer(3.0,1318.5,15,16),FN+.3,.15); F(haptic(.8),16.2,.5)
pops(17.16,.26,600); F(haptic(1.),18.16,.9); F(tone(987.8,.7,1,7),18.20,.20); F(tone(1318.5,.7,1,7),18.30,.20); F(tone(1975.5,1.1,1,5),18.40,.18); W(18.24,.4,.12,600,6000)
# ---------------------------------------------------------------- mix
V_=np.abs(bus['voice']).max(0); blk=480; e=np.maximum.reduceat(V_,np.arange(0,N,blk)); y=0.; o=[]
for v in e: y=max(v,y*np.exp(-blk/SR/.28)); o.append(y)
o=ss.filtfilt([.25],[1,-.75],np.array(o)); du=np.interp(np.arange(N),np.arange(len(o))*blk,np.clip(o/.16,0,1)); G=lambda d: db(-d*du)
tl=np.arange(N)/SR; sec=np.interp(tl,[0,1.7,1.85,2.3,2.4,3.6,5.0,5.2,5.9,6.2,9.2,11.4,11.56,13.9,14.3,15.6,20],np.array([1,1,-1.5,-1.5,3.5,1.5,1.5,-.5,-.5,2,2,3,0,0,0,2.5,1.5])); sec=db(sec)
bed=(bus['orch']*.92+bus['drum']*.55); pr=bp(bed,900,4200)*.62; bed=(bed-pr*du)*G(10.0)*sec; mu=bed+bus['hymn']*G(9.)*1.0; w=rev(bus['fx'],1.8,.015,260,8500,seed=41)[:,:N]
mix=mu+bus['voice']*1.0+(bus['fx']+w*.10)*.62*G(3.0)
f=np.ones(N); a=n_(19.1); z=n_(19.98); f[a:z]=np.cos(np.linspace(0,np.pi/2,z-a))**1.2; f[z:]=0; mix*=f
for n,x_ in bus.items(): sf.write(f'{B}/v2/mus20/stem_{n}.wav',x_[:,:n_(DUR)].T.astype(np.float32),SR)
mix=mix[:,:n_(DUR)]; mix=bp(mix,28); mix=comp_(mix,-13,1.6,.02,.2); sf.write(f'{B}/v2/mus20/pre.wav',(mix/np.abs(mix).max()*.7).T,SR,subtype='FLOAT')
p=subprocess.run(['ffmpeg','-v','info','-y','-i',B+'/v2/mus20/pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; import json,re; j=json.loads(p[p.rindex('{'):p.rindex('}')+1]); g=-14-float(j['input_i']); print('antes',j['input_i'],j['input_tp'],'LRA',j['input_lra'],'ganho %.1f'%g)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/v2/mus20/pre.wav','-af',f'volume={g+.4:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=0,aresample=48000','-c:a','pcm_s24le',B+'/v2/mus20/master.wav'],check=True)
