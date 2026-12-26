"""Soundtrack of the Sunday invite: original bed in E major (100 BPM), the church's own hymn in the middle, voice up front, one sound per gesture."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
src=open('/tmp/claude-0/s/022344465490/scratchpad/eng/audio.py').read().split('# ================================================================ hymns')[0].replace('DUR=105.0','DUR=42.0'); exec(src)
import snd; snd.PROG.update(marimba=12,vibra=11,ep=4,pizz=45,abass=33,warm=89,newage=88,kalimba=108)
from scipy.signal import resample_poly
q=.6; ev=[]; O=lambda p,t,d,ns,v: ev.extend((p,t,d,n,int(v)) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
# ---------------------------------------------------------------- harmony
CH={'E':(40,[64,68,71,75]),'C#m':(37,[64,68,71,73]),'A':(33,[64,69,73,76]),'B':(35,[63,66,71,76]),'F#m':(42,[64,69,73,78]),'E/G#':(32,[64,68,71,76]),'Bs':(35,[64,66,71,76])}
BED=[(0,4,'E',.35),(4,2,'C#m',.75),(6,3,'A',1.),(9,2,'A',.7),(11,2,'B',.75),(13,3,'C#m',.85),(16,4,'E',.9),(20,1,'A',.9),(21,3,'Bs',1.),
     (44,2.67,'E',1.),(46.67,1.33,'C#m',1.),(48,2,'A',1.),(50,2,'B',1.),(52,2,'C#m',1.),(54,2,'A',.9),(56,2,'F#m',1.),(58,2,'Bs',1.05),(60,8,'E',1.)]
PAT=[0,.75,1.5,2.25,3,3.5]; ARP=[0,2,1,3,2,3]
for b0,n,c,g in BED:
    ba,ns=CH[c]; t0=b0*q; O('warm',t0,n*q*.99,ns[:3],46*g+8); O('slow',t0,n*q*.99,[n_-12 for n_ in ns[1:3]],40*g+6)
    if b0>=4: O('abass',t0,min(n,1.4)*q,ba,74*g+12); [O('abass',t0+k*q,.5*q,ba+(12 if k%2 else 0),62*g+10) for k in (1.5,2.5,3.5) if k<n]
    k=0
    while k<n:                                                              # rolling mallet figure, 16th syncopation
        for i,p in enumerate(PAT):
            if k+p<n and not(b0==60 and k>=4): v=(66 if i%2 else 82)*g+6; O('marimba',t0+(k+p)*q,.3,ns[ARP[i]%len(ns)]+(12 if b0>=44 and i in(1,3) else 0),v); O('vibra',t0+(k+p)*q,.9,ns[ARP[i]%len(ns)]+12,v*.55) if i in(0,2,4) else 0
        k+=4
    if g>=.9: O('pizz',t0,.3,[ns[0],ns[2]],70*g); O('pizz',t0+1.5*q,.3,[ns[1],ns[3]],58*g) if n>1.5 else 0
# "gloriosa": the synthetic choir opens under the cards; opening motif; finale
O('choir',11*q,2*q,[63,66,71],58); O('choir',13*q,3*q,[64,68,73,76],70); O('strings',13*q,3*q,[52,61,68,76],62); O('harp',16*q,2,[64,68,71,76,80],60)
for i,m in enumerate([76,80,83,88]): O('celesta',(5.8+i*.17)*q,1.2,m,60+i*6); O('celesta',(18.0+i*.2)*q,1.2,m,58+i*6)
O('strings',14.4,1.7,[64,68,71,76],80); O('horn',14.4,1.6,[52,59,64],74); O('contra',14.4,1.7,[28,40],92); O('timp',14.4,1,40,100); O('choir',14.4,1.7,[64,71,76],70)
K=.8                                                                        # hymn grid, 16.0 -> 19.2
for i,(ba,ns) in enumerate([(40,[64,68,71]),(40,[64,68,71]),(35,[63,66,71]),(40,[64,68,71])]): O('strings',16+i*K,K*.98,ns+[ns[0]+12],78); O('contra',16+i*K,K*.98,[ba-12,ba] if ba>39 else [ba],88); O('horn',16+i*K,K*.95,[ns[0]-12,ns[2]-12],72)
# preaching: piano and air
for t,d,ns,ba,v in((19.2,2.4,[68,71,75,80],37,46),(21.6,1.2,[69,73,76],33,44),(22.8,1.6,[68,71,76],32,46),(24.4,1.0,[69,73,76,81],33,54),(25.4,1.0,[66,71,76,78],35,60)):
    O('slow',t,d*1.05,[n-12 for n in ns],40+v*.35); O('piano',t,d,ba+12,v+6); O('contra',t,d,ba if ba>=33 else ba+12,40)
    for i,m in enumerate(ns): O('piano',t+i*.15,d,m,v-4+i*2)
O('choir',24.4,2.0,[64,69,73],44); O('strings',25.2,1.2,[59,66,71,76],64)
O('strings',36.0,4.6,[52,59,64,68,76],60); O('horn',36.0,3.2,[52,59],54); O('contra',36.0,4,[28,40],76); O('choir',36.0,4.4,[64,68,71,76],54); O('timp',36,1,40,84); O('piano',36.0,4,[40,52,64,68,71,76],74)
for i,m in enumerate([64,68,71,75,76,80,83,88]): O('celesta',36.3+i*.15,1.6,m,60)
for i,m in enumerate([76,80,83]): O('vibra',39.02+i*.09,1.6,m,84); O('celesta',39.02+i*.09,1.6,m+12,80)
O('piano',40.8,1.2,[40,52,59,64,68],56)
x=orch(ev,DUR,wet=.24,dec=2.0,name='v2o'); x=x[:,:N]; x=peq(peq(x,300,-2,.8),6000,2.5,.6); add('orch',x*db(-15-rms(x[:,n_(3):n_(36)])),0)
# ---------------------------------------------------------------- drums (soft kick, snap, shaker)
def kick(v=1.): t=t_(.32); return st(np.tanh(np.sin(2*np.pi*np.cumsum(47+110*np.exp(-t*38))/SR)*1.5)*np.exp(-t*11)+bp(noise(.32),2500,6000)*np.exp(-t*190)*.10)*v
def snap(v=1.):
    t=t_(.22); a=sum(np.where(t>o,np.exp(-(t-o)*c),0)*g for o,c,g in((0,240,.7),(.011,220,.8),(.022,46,1.))); y=bp(noise(.22),1100,5200)*a; o=np.zeros((2,n_(1.2))); s=st(y,.12,.0007); o[:,:s.shape[1]]+=s; return (o*.8+rev(o,.7,.008,500,8000,seed=12)[:,:o.shape[1]]*.35)*v
def shk(v=1.): t=t_(.07); return st(bp(noise(.07),6500)*np.minimum(1,t/.012)*np.exp(-t*60),.35)*v
bus['drum']=np.zeros((2,N)); BE=[(6,24,0),(47,60,1)]
for a,z,m in BE:
    for b_ in np.arange(a,z,.5):
        if b_%1==0 and not(20<=b_<21 and 0): add('drum',kick(.95 if b_%4==0 else .8),b_*q)
        if b_%2==1: add('drum',snap(.42),b_*q)
    for b_ in np.arange(a,z,.25): add('drum',shk((.15 if b_%1 else .07)*(1.35 if b_%1==.5 else 1)),b_*q+(.012 if b_%.5 else 0))
for i in range(4): add('drum',kick(1.05),16+i*K); add('drum',snap(.35),16.4+i*K)
for b_ in(60,61.5,62,63,64): add('drum',kick(.8),b_*q)
for b_ in(61,63): add('drum',snap(.36),b_*q)
# ---------------------------------------------------------------- the hymn sung that night (E major, 70 BPM -> 75)
def stretch(x,r):
    sf.write('/tmp/claude-0/s/022344465490/scratchpad/v2/mus/h0.wav',x.T,SR); subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/v2/mus/h0.wav','-af',f'atempo={r}',B+'/v2/mus/h1.wav'],check=True); return sf.read(B+'/v2/mus/h1.wav')[0].T
k=.8567; h=stretch(clip('8866',28.80,28.80+7*k),k/K); h=bp(h,55); h=peq(peq(peq(h,260,-2.5,.8),3200,2.,.7),9500,3,.6); h=comp_(h,-22,2.4,.012,.2); m_,s_=(h[0]+h[1])/2,(h[0]-h[1])/2; h=np.stack([m_+s_*1.4,m_-s_*1.4]); h*=db(-11.6-rms(h)); tt=14.4+np.arange(h.shape[1])/SR
h*=np.interp(tt,[14.4,14.9,15.75,16.0,19.15,19.6,20.2],[0,.16,.30,1,1,.30,0]); add('hymn',h,14.4); add('hymn',rev(h,2.8,.03,220,7000,seed=21),14.4,.22)
# ---------------------------------------------------------------- voices
def vox(f,a,z,out,lv,wet=.05,fi=.03,fo=.08,pres=3.):
    x=sf.read(B+'/v2/wav/'+f,start=int(a*SR),stop=int(z*SR))[0]; x=ss.sosfiltfilt(ss.butter(3,95,'highpass',fs=SR,output='sos'),x); x=peq(peq(peq(x,280,-3,.9),3200,pres,.8),8500,3,.7)
    s=bp(x,5200,9500); e=np.sqrt(ss.sosfilt(ss.butter(1,40,'lowpass',fs=SR,output='sos'),s**2).clip(0)); x=x-s*(1-np.minimum(1,.035/(e+1e-6)))*.7          # de-ess
    x=comp_(x,-28,3.2,.004,.12); x=comp_(x,-18,2.5,.002,.08); e=np.abs(x); x*=db(lv-20*np.log10(np.sqrt((x[e>np.percentile(e,60)]**2).mean())+1e-9)); k=n_(fi); x[:k]*=np.linspace(0,1,k); k=n_(fo); x[-k:]*=np.linspace(1,0,k); y=np.stack([x,x]); add('voice',y,out); add('voice',rev(y,1.1,.018,300,6500,seed=31),out,wet)
V8='8872_a16.wav'; SEG=[(6.25,12.05,-4.91),(12.2,14.34,-2.63),(14.34,15.98,-2.03),(16.38,18.05,-1.95),(18.36,20.5,8.25),(20.92,27.0,9.0)]
lv=-13.2
for a,z,o in SEG: vox(V8,a,z,a+o,lv,fo=.10)
vox('8806_a14.wav',3.52,5.45,3.52+16.5,-12.6,wet=.16,fo=.15,pres=4.); vox('8806_a14.wav',10.02,12.5,10.02+12.6,-12.4,wet=.16,fo=.2,pres=4.)
# ---------------------------------------------------------------- one sound per gesture
F=lambda x,t,g: add('fx',x,t,g); W=lambda t,d=.6,g=.3,lo=250,hi=5200,dr=1,pk=.45: F(whoosh(d,pk,lo,hi,dr,.8,.8),t-d*pk,g)     # t = moment of peak speed
def tone(f,d=.5,g=1.,dec=9): t=t_(d); return st((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*20)+.1*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*40))*np.exp(-t*dec)*np.minimum(1,t/.002))*g
def haptic(g=1.): t=t_(.09); return st(np.sin(2*np.pi*165*t)*np.exp(-t*55)+bp(noise(.09),1800,5000)*np.exp(-t*420)*.5)*g
pops=lambda t,g=.3,f=520: F(pop(f),t,g)
F(shimmer(2.2,1318.5,3,9),0.0,.10); pops(.02,.34,430); W(.80,.6,.26,200,3200); F(haptic(.5),.74,.5)
F(revcym(1.1),1.92+.0,.12); W(3.02,.75,.42,180,4600); F(boom(2.2,41,45,.4),3.6,.34); F(shimmer(2.4,1318.5,7,14),3.55,.17)
W(5.44,.6,.36,300,5200,-1); 
for i,t in enumerate((6.04,6.64,7.24,7.84,8.38)): F(haptic(.6),t,.42); W(t+.03,.36,.13,700,6000,1 if i%2 else -1)
pops(7.34,.16,700); W(8.56,.8,.40,180,4800); F(shimmer(2.0,987.8,9,10),8.5,.10); W(9.56,.7,.40,220,4200,-1); F(haptic(.7),9.72,.5)
pen=bp(noise(1.1,.4),1800,6500); u=t_(1.1); pen*=(.35+.65*np.abs(np.sin(2*np.pi*5.2*u+.6*np.sin(9*u))))*np.minimum(1,u/.04)*np.minimum(1,(1.1-u)/.1); F(st(pen/np.abs(pen).max(),np.linspace(-.5,.5,len(pen))),10.70,.10); F(shimmer(2.2,1318.5,11,16),11.36,.22)
W(12.28,.9,.42,200,4600,-1,.35)
for i in range(16): pops(12.2+i*.035,.10+.004*i,[523,587,659,784,880,988][i%6])
F(boom(1.2,60,40,.6),13.40,.22); pops(13.30,.34,360); F(tone(1318.5,.9,1,6),13.42,.09)
F(riser(1.5,200,7000,82.4),12.92,.20); W(14.34,.7,.5,220,6500,1,.75); F(boom(3.2,41,60,1.),14.42,.62); F(shimmer(2.6,1318.5,5,16),14.46,.14)
for i,t in enumerate((16.0,16.8,17.6,18.4)): W(t,.44,.32,350,6800,1 if i%2 else -1); F(haptic(.6),t+.1,.34)
W(19.18,.9,.46,160,3600,-1,.4); F(boom(2.8,38,30,.1),19.24,.34); [F(heart(),t,.22) for t in(20.05,21.25,22.45,23.65)]
W(21.92,.45,.12,500,4200); F(haptic(.5),22.26,.3); W(22.78,.45,.14,500,4200,-1); F(revcym(1.6),23.45,.16); W(25.10,.8,.36,180,4200); F(boom(2.4,41,35,.2),25.05,.30)
F(revcym(1.0),25.42,.16); W(26.42,.6,.44,260,6200,-1); F(haptic(.9),26.66,.6); pops(26.70,.24,620)
for i in range(26): F(tick(2300+i*22,.05),27.36+i*.021,.10+.003*i)                                                                     # picker wheel
pops(28.14,.5,660); F(haptic(1.),28.16,.9); F(tone(1318.5,1.2,1,5),28.16,.16); F(tone(1975.5,1.2,1,5),28.24,.12); W(28.62,.55,.28,260,4600); F(haptic(.6),28.80,.4); W(29.82,.55,.24,400,6000); W(30.00,.8,.42,200,4600,-1); 
F(boom(1.6,48,45,.5),30.62,.36); [pops(t+.03,.26,f) for t,f in((30.86,523),(30.96,659),(31.06,784),(31.16,988))]
W(32.28,.5,.34,220,4600); F(boom(2.4,41,45,.5),32.78,.36); F(riser(1.3,220,8000,82.4),33.02,.24); W(34.26,.7,.52,200,7200,1,.7); F(boom(2.6,41,55,.7),34.36,.42)
W(34.52,.5,.24,400,5600,-1); F(revcym(1.1),34.88,.18); W(36.0,.6,.42,240,5200,-1); F(boom(3.2,41,50,.5),36.02,.46); F(haptic(.8),36.3,.5); pops(36.24,.3,520); F(shimmer(3.0,1318.5,15,16),36.3,.15)
pops(37.98,.26,600); F(haptic(1.),38.98,.9); F(tone(987.8,.7,1,7),39.02,.20); F(tone(1318.5,.7,1,7),39.12,.20); F(tone(1975.5,1.1,1,5),39.22,.18); W(39.06,.4,.12,600,6000)
# ---------------------------------------------------------------- mix
V_=np.abs(bus['voice']).max(0); blk=480; e=np.maximum.reduceat(V_,np.arange(0,N,blk)); y=0.; o=[]
for v in e: y=max(v,y*np.exp(-blk/SR/.28)); o.append(y)
o=ss.filtfilt([.25],[1,-.75],np.array(o)); du=np.interp(np.arange(N),np.arange(len(o))*blk,np.clip(o/.16,0,1)); G=lambda d: db(-d*du)
tl=np.arange(N)/SR; sec=np.interp(tl,[0,2.8,3.6,14.3,14.4,19.1,19.4,24.2,25.6,26.3,26.45,36,42],np.array([2,0,0,.5,0,.5,0,0,2.5,3,2,0,1.5])); sec=db(sec)
bed=(bus['orch']*.92+bus['drum']*.55); pr=bp(bed,900,4200)*.62; bed=(bed-pr*du)*G(10.0)*sec; mu=bed+bus['hymn']*G(9.)*1.0; w=rev(bus['fx'],1.8,.015,260,8500,seed=41)[:,:N]
mix=mu+bus['voice']*1.0+(bus['fx']+w*.10)*.62*G(3.0)
f=np.ones(N); a=n_(41.2); z=n_(42.0); f[a:z]=np.cos(np.linspace(0,np.pi/2,z-a))**1.2; f[z:]=0; mix*=f
for n,x_ in bus.items(): sf.write(f'{B}/v2/mus/stem_{n}.wav',x_[:,:n_(DUR)].T.astype(np.float32),SR)
mix=mix[:,:n_(DUR)]; mix=bp(mix,28); mix=comp_(mix,-13,1.6,.02,.2); sf.write(f'{B}/v2/mus/pre.wav',(mix/np.abs(mix).max()*.7).T,SR,subtype='FLOAT')
p=subprocess.run(['ffmpeg','-v','info','-y','-i',B+'/v2/mus/pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; import json,re; j=json.loads(p[p.rindex('{'):p.rindex('}')+1]); g=-14-float(j['input_i']); print('antes',j['input_i'],j['input_tp'],'LRA',j['input_lra'],'ganho %.1f'%g)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/v2/mus/pre.wav','-af',f'volume={g+.4:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=0,aresample=48000','-c:a','pcm_s24le',B+'/v2/mus/master.wav'],check=True)
