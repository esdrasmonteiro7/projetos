"""Culto da Virada: original score in D major. The bars are tied to the pictures by a tempo map; one discreet sound per gesture; voice always in front."""
import sys,os,re; B4='/tmp/claude-0/s/022344465490/scratchpad/v4'; R3='/tmp/claude-0/s/022344465490/scratchpad/v3'; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng'); DUR=43.9
src=open('/tmp/claude-0/s/022344465490/scratchpad/eng/audio.py').read().split('# ================================================================ hymns')[0].replace('DUR=105.0','DUR=%f'%DUR); exec(src)
import snd; snd.PROG.update(marimba=12,vibra=11,pizz=45,warm=89,newage=88,abass=33)
SEG=[(.55,7.55),(8.02,9.25),(9.55,13.2),(13.42,16.3),(16.64,18.72),(18.92,22.9),(22.86,25.15),(25.3,26.85),(27.14,31.0),(31.26,42.1)]; SM=[]; acc=0
for i,(a,b) in enumerate(SEG): SM.append((a,b,acc)); acc+=b-a
def o(s,k=None):                                                            # source second -> real second of the film
    for i,(a,b,q) in enumerate(SM):
        if s<=(22.6 if i==5 else b)+.1: return q+max(s,a)-a
R=lambda v: v if v<19.95 else v+.3 if v>20.6 else v+.15                     # scene time -> real time
def stage(name,fn):
    f=f'{B4}/mus/{name}.npy'
    if os.path.exists(f) and name not in os.environ.get('REDO','').split(','): return np.load(f)
    x=fn().astype(np.float32); np.save(f,x); return x
#    olá  esp  hora  igreja noite relóg orar  coraç casa  vem   2027 fim
T=[0,6.15,8.15,12.05,16.9,20.95,23.1,26.65,28.55,30.45,33.32,39.2,44.4]; nb=[12,4,8,9,8,4,7,4,4,6,12,10]; BT=np.r_[0,np.cumsum(nb)]; at=lambda b:float(np.interp(b,BT,T))
H={'D':(38,[62,66,69]),'A/C#':(37,[64,69,73]),'Bm':(35,[62,66,71]),'G':(43,[62,67,71]),'D/F#':(42,[62,66,69]),'Em':(40,[64,67,71]),'Asus':(45,[64,69,74]),'A':(45,[64,69,73]),'Gmaj':(43,[62,66,71])}
SECP=[[('D',4),('Bm',4),('Gmaj',4)],[('Asus',2),('A',2)],[('Bm',4),('Gmaj',4)],[('D',4),('G',5)],[('Bm',4),('G',2),('A',2)],[('Asus',4)],[('Em',3),('G',4)],[('D/F#',2),('G',2)],[('Bm',2),('A',2)],[('D',4),('A/C#',2)],[('G',4),('D/F#',4),('Em',2),('Asus',2)],[('D',4),('G',2),('D',4)]]
bars=[(s,BT[s]+sum(d for _,d in S[:j]),d,c) for s,S in enumerate(SECP) for j,(c,d) in enumerate(S)]
LEV=dict(piano=[.62,.55,.34,.78,.5,.22,.60,.70,.64,.82,.80,.92],pad=[.30,.5,.32,.8,.72,.35,.5,.72,.58,.85,.95,.95],low=[.22,.45,.5,.8,.78,.2,.4,.55,.55,.85,.95,.95],puls=[.6,.25,.6,.85,0,.35,.4,.1,.7,.95,.9,.35],mel=[0,0,0,.55,0,0,0,.5,0,.65,.95,.8])
MEL={3:[(0,1.5,78),(1.5,.5,79),(2,2,81),(4,1.5,83),(5.5,.5,81),(6,3,79)],7:[(0,1,78),(1,1,81),(2,2,83)],9:[(0,1.5,78),(1.5,.5,79),(2,1,81),(3,1,86),(4,2,85)],10:[(0,1.5,83),(1.5,.5,81),(2,2,79),(4,1.5,81),(5.5,.5,79),(6,2,78),(8,1,79),(9,1,78),(10,2,76)],11:[(0,4,78),(4,1,79),(5,1,81),(6,4,86)]}
NOTE={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; smp={}; PK={}
def psm(m,v):
    ly=[4,7,10,13][0 if v<42 else 1 if v<66 else 2 if v<92 else 3]; k=min(PK[ly],key=lambda q:abs(q-m))
    if (ly,k) not in smp: smp[ly,k]=sf.read(f'{R3}/pn/w/{ly}_{k}.wav',dtype='float64')[0].T
    x=smp[ly,k]; r=2**((m-k)/12); n=int(x.shape[1]/r); q=np.arange(n)*r; i=q.astype(int).clip(0,x.shape[1]-2); f=q-i; return (x[:,i]*(1-f)+x[:,i+1]*f)*{4:1.9,7:1.35,10:1.,13:.8}[ly]*(v/80)**.9
def piano():
    for f in os.listdir(R3+'/pn/w'): l,m=f[:-4].split('_'); PK.setdefault(int(l),[]).append(int(m))
    r=np.random.default_rng(3); y=np.zeros((2,N)); ev=[]; p=lambda b,d,m,v: ev.append((at(b),max(.15,at(b+d)-at(b)),m,v))
    for s,b,d,c in bars:
        ba,ns=H[c]; g=LEV['piano'][s]; v=34+52*g; up=ns+[ns[0]+12,ns[1]+12]
        if s==11 and b==BT[11]: p(b,4,ba-12,v),p(b,4,ba,v-6); [p(b+i*.10,4,m,v-6+i) for i,m in enumerate([ba+12]+up)]; continue
        p(b,d,ba-(12 if ba>40 else 0),v+3); p(b+.02,d,ba,v-9)
        pat={0:[(0,3),(.75,2),(1.5,1),(2,3),(2.75,2),(3.5,4)],2:[(0,0),(1.5,2),(3,1)],4:[(0,2),(2,3)],5:[(0,2),(2,3)],9:[(i*.5,[0,2,3,4,3,2,1,2][i]) for i in range(8)],10:[(i*.5,[0,2,3,4,3,2,1,2][i]) for i in range(8)]}.get(s,[(0,0),(.5,1),(1,2),(1.5,3),(2,4),(2.5,3),(3,2),(3.5,1),(4,2),(4.5,3)])
        for o_,i in pat:
            if o_<d: p(b+o_,min(d-o_,2.2),up[i],v-(10 if o_%1 else 3)+r.uniform(-4,4))
    for s in (0,): [p(BT[s]+o_,dd,m,58) for o_,dd,m in ((0,1,81),(1,1,86),(4,1.5,78),(5.5,.5,81),(6,2,83),(8,1.5,81),(9.5,.5,78),(10,2,79))]
    for t,d,m,v in ev:
        t+=r.normal(0,.004); x=psm(int(m),float(np.clip(v,18,118))); L=min(x.shape[1],n_(d*1.25+.9)); z=x[:,:L].copy(); k=min(L,n_(.7)); z[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k))**1.5; i=n_(max(0,t)); e=min(L,N-i)
        if e>0: y[:,i:i+e]+=z[:,:e]
    y=peq(peq(y,250,-2,.7),5200,1.5,.7); w=rev(y,2.8,lo=200,hi=7000,seed=14)[:,:N]; return y*.8+w*.40
def strings():
    ev=[]; O=lambda p,b,d,ns,v: ev.extend((p,at(b),at(b+d)-at(b)+.10,n,int(np.clip(v,10,122))) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
    for s,b,d,c in bars:
        ba,ns=H[c]; a=LEV['pad'][s]; lo=LEV['low'][s]; pu=LEV['puls'][s]
        O('slow',b,d,[n-12 for n in ns],22+64*a); O('warm',b,d,ns,14+42*a)
        if a>=.5: O('slow',b,d,ns,14+70*a)
        O('contra',b,d,ba-(0 if ba<41 else 12),20+78*lo); O('cello',b,d,ba if ba>=36 else ba+12,14+56*lo)
        if s in(3,9,10,11): O('strings',b,d,[n+12 for n in ns[:2]],48+30*a); O('horn',b,d,[ns[0]-12,ns[2]-12],44+34*a)
        if s in(4,7,10,11): O('choir',b,d,ns+([ns[0]+12] if s>8 else []),{4:84,7:62,10:78,11:76}[s])
        if s in(10,): O('brass',b,d,[ns[1]-12],44)
        for i in np.arange(0,d,.5):                                          # mallets and pizzicato: the pulse of the film
            if pu and s!=5: O('marimba',b+i,.3,ns[int(i*2)%3]+(12 if i%1 else 0),(44 if i%1 else 60)*pu+14); O('pizz',b+i,.3,ns[int(i*2+1)%3]+(12 if s>8 else 0),(38 if i%1 else 54)*pu+10)
            if s in(3,9,10): O('vibra',b+i,.8,ns[int(i*2)%3]+12,34)
        if s in(3,8,9,10):
            for i in np.arange(0,d,1): O('abass',b+i,.8,ba-(0 if ba<41 else 12)+(12 if i%2 else 0),52+34*lo)
    for s,M in MEL.items():
        g=LEV['mel'][s]
        for o_,dd,n in M: O('strings',BT[s]+o_,dd,[n,n-12] if s>8 else n-12,48+50*g); O('horn',BT[s]+o_,dd,n-12,40+44*g) if s>8 else O('cello',BT[s]+o_,dd,n-24,60); O('celesta',BT[s]+o_,dd,n+(0 if s<9 else 12),50)
    for t0,v,n in((T[1],62,69),(T[3],92,69),(T[4],70,66),(20.0,84,69),(T[9],96,69),(T[10],88,67),(T[11],108,69)): ev+= [('trem',t0-1.3+i*.13,.17,n,int(v*(i+1)/12)) for i in range(10)]
    for t0,v,n in((T[1],70,45),(T[3],104,38),(18.10,92,35),(20.02,88,45),(T[9],100,38),(T[10]+.15,108,43),(T[11],118,38)): ev.append(('timp',t0,1.4,n,v))
    for i in range(12): ev.append(('timp',T[11]-.9+i*.075,.12,45,26+i*6))
    for t0,ns in((T[1],[74,78,81,86]),(T[3],[74,78,81,86,90]),(T[9],[74,78,81,86,90]),(T[11],[74,78,81,86,90,93])):
        for i,m in enumerate(ns): ev.append(('celesta',t0+i*.085,1.4,m,64)); ev.append(('harp',t0+i*.06,1.6,m-12,60))
    for t0,v in((T[3],72),(T[9],70),(T[11],92)): ev.append(('cym',t0,2.5,49,v))
    x=orch(ev,DUR,wet=.30,dec=2.6,name='v27')[:,:N]; x=np.pad(x,((0,0),(0,N-x.shape[1]))); return peq(peq(bp(x,34),320,-2.5,.8),7000,2.,.6)
def drums():
    y=np.zeros((2,N))
    def put(x,t,g):
        i=n_(t); e=min(x.shape[1],N-i)
        if e>0 and i>=0: y[:,i:i+e]+=x[:,:e]*g
    kick=lambda: st(np.tanh(np.sin(2*np.pi*np.cumsum(45+100*np.exp(-t_(.36)*36))/SR)*1.5)*np.exp(-t_(.36)*10))
    shk=lambda: st(bp(noise(.08),6200)*np.minimum(1,t_(.08)/.014)*np.exp(-t_(.08)*52),.3)
    def snap(): t=t_(.22); a=sum(np.where(t>o_,np.exp(-(t-o_)*c),0)*g for o_,c,g in((0,240,.7),(.011,220,.8),(.022,46,1.))); s=st(bp(noise(.22),1100,5200)*a,.1,.0007); q=np.zeros((2,n_(1.3))); q[:,:s.shape[1]]+=s; return q*.75+rev(q,.8,.01,500,8000,seed=12)[:,:q.shape[1]]*.4
    def tom(f=78): t=t_(.9); return st(np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t*22)))/SR)*np.exp(-t*6)+bp(noise(.9),200,1500)*np.exp(-t*50)*.2)
    for s,b,d,c in bars:
        g=LEV['puls'][s]; k0=int(round(b-BT[s]))
        for i in np.arange(0,d,.5):
            t=at(b+i); k=k0+i
            if t<2.0 or (s==11 and k>=1): continue
            if s in(0,2,3,6,8,9,10): put(shk(),t+.008,(.13 if i%1 else .07)*g)
            if s in(0,3,8,9,10) and k%1==0: put(kick(),t,(.62 if k%2==0 else .34 if s>7 or s==3 else 0)*g)
            if s in(0,3,8,9,10) and k%2==1: put(snap(),t,.24*g)
            if s==2 and k%2==0: put(kick(),t,.34)
            if s==4 and k in(0,1.5,4,5.5): put(tom(62),t,.34)
            if s==10: put(tom(74 if k%2==0 else 98),t,.26 if k%4 in(0,1.5,3) else .07)
    for j in range(6): put(tom(110-7*j),T[9]-.62+j*.1,.10+.05*j); put(tom(110-7*j),T[11]-.62+j*.1,.12+.05*j)
    return y
def fx():
    y=np.zeros((2,N))
    def F(x,t,g):
        i=n_(max(0,t)); x=x[:,n_(max(0,-t)):]; e=min(x.shape[1],N-i)
        if e>0: y[:,i:i+e]+=x[:,:e]*g
    W=lambda t,d=.6,g=.3,lo=250,hi=5200,dr=1,pk=.45: F(whoosh(d,pk,lo,hi,dr,.8,.8),t-d*pk,g)
    def tone(f,d=.6,dec=8): t=t_(d); return st((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*20)+.1*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*40))*np.exp(-t*dec)*np.minimum(1,t/.002))
    hap=lambda: st(np.sin(2*np.pi*165*t_(.09))*np.exp(-t_(.09)*55)+bp(noise(.09),1800,5000)*np.exp(-t_(.09)*420)*.5)
    def spr(t,r,z): w=2*np.pi/r; d=w*np.sqrt(1-z*z); t=np.maximum(t,0); return 1-np.exp(-z*w*t)*(np.cos(d*t)+z*w/d*np.sin(d*t))
    def steps(v,t0,t1,k=1.,g=.1,f=2300,hp=0):                                # one click each time a wheel passes a mark
        tt=np.arange(t0,t1,.001); q=np.floor(v(tt)*k+.5)
        for i in np.where(np.diff(q)>0)[0]: F(tick(f+rng.uniform(-120,120),.05),tt[i],g); F(hap(),tt[i],hp) if hp else 0
    # 1 notification -> pastor -> reminders
    F(tone(1174.7,.7,7),.04,.15); F(tone(1760,.9,6),.13,.13); F(hap(),.04,.5); W(.52,.7,.26,220,3800); W(2.16,.8,.30,180,4600); W(2.40,.5,.12,400,5200,-1)
    for t,f in((o(3.28)+.22,880),(o(4.16)+.22,1174.7)): F(pop(f/1.5),t,.26); F(tone(f,.7,8),t+.02,.08); F(hap(),t,.5)
    W(4.55,.5,.10,300,3600,-1); F(revcym(1.4),4.78,.13); F(riser(1.3,200,6000,73.4),4.88,.10); F(boom(2.8,41,55,.6),6.18,.46); F(shimmer(2.6,1174.7,5,16),6.16,.14)
    # 3 wheel, 4 hour
    W(7.05,.6,.28,240,5000,-1); steps(lambda t:-.6+5.6*spr(t-6.98,.92,.93),6.98,7.95,1,.17,2300,.16); F(pop(660),7.62,.26); F(hap(),7.62,.8); F(tone(1174.7,.9,6),7.63,.07)
    W(8.16,.6,.36,160,4200); F(boom(1.8,44,40,.3),8.2,.30); steps(lambda t:6+5*spr(t-8.12,.88,.9),8.12,9.0,2,.10,1700); steps(lambda t:3+7*spr(t-8.16,.95,.92),8.16,9.1,1,.09,2500); F(hap(),8.62,.8); F(pop(440),8.62,.16)
    steps(lambda t:3*spr(t-o(10.95),.7,.88),9.5,10.3,2,.13,1900,.10); F(hap(),10.0,.7); F(pop(523),10.0,.18); steps(lambda t:3+7*spr(t-o(12.24),.62,.9),10.8,11.5,1,.10,2100); F(hap(),11.0,.6); F(pop(587),11.0,.16); F(pop(784),10.84,.10)
    F(riser(1.0,200,7600,73.4),11.05,.22); W(11.88,1.0,.52,180,6800,1,.62); F(boom(3.4,41,60,1.),12.06,.66); F(shimmer(2.8,1174.7,7,16),12.08,.12)
    a=o(14.99); W(a,.35,.18,600,6000,-1); F(pop(392),a+.14,.42); F(hap(),a+.14,1.); F(boom(1.4,60,40,.5),a+.14,.22); F(tone(1174.7,1.2,5),a+.16,.09); F(shimmer(1.8,880,11,9),a+.3,.06)
    # 6 seat, family
    W(14.66,.6,.40,240,5600,-1); a=o(16.8); F(pop(587),a+.05,.32); F(tone(1480,.9,6),a+.07,.08); F(hap(),a+.05,.6); W(15.72,.7,.30,180,4200,-1); W(16.16,.6,.22,260,4800,1); F(hap(),16.28,.4); F(tone(1760,.8,7),o(18.1),.05)
    # 7 night
    F(revcym(1.0),15.98,.12); W(17.02,.8,.36,160,3800); F(revcym(1.1),17.0,.14); F(boom(3.2,37,46,.5),18.10,.58); F(shimmer(3.,1174.7,9,20),18.12,.13); W(19.38,.5,.14,300,4200,-1); F(riser(1.0,200,6800,73.4),18.95,.12)
    for i in range(6): t=19.86+i*.05; F(tick(1500+190*i,.06),t,.20); F(hap(),t,.28); F(tone([587.3,740,880,1174.7,1480,1760][i],1.0,5),t+.10,.05)
    W(19.98,.7,.34,220,6000); F(boom(2.6,41,55,.7),20.06,.46); F(shimmer(2.4,1174.7,21,16),20.2,.10); F(pop(620),o(22.4)+.05,.14)
    # 8 clock
    W(20.92,.7,.36,200,4600,-1); f=lambda t:1290+150*spr(t-21.02,.95,.94); steps(f,21.02,22.2,.2,.13,2600); tt=np.arange(21.02,22.2,.001); mid=tt[np.argmax(f(tt)>=1438)]
    def bell(fr,d=2.6): t=t_(d); return st(sum(g*np.sin(2*np.pi*fr*m*t)*np.exp(-t*c) for m,g,c in((.5,.5,1.4),(1,1.,1.8),(1.19,.45,2.6),(1.5,.35,3.),(2,.5,3.4),(2.74,.25,5),(3.76,.14,7)))*np.minimum(1,t/.002)/2.4,0,.0006)
    F(bell(587.3),mid,.26); F(hap(),mid,.8); steps(lambda t:10*spr(t-o(24.3),.55,.78),22.0,22.6,1,.12,2900); F(pop(784),o(24.3)+.2,.26); F(tone(1480,1.1,5),o(24.3)+.22,.09); F(hap(),o(24.3)+.2,.7)
    # 9 cards, 10 wall, heart, house
    q=o(25.42)-.22; W(q+.12,.7,.32,220,5000,1); F(hap(),q+.34,.4); q=o(26.2)-.22; W(q+.12,.7,.32,220,5000,-1); F(hap(),q+.34,.4); W(R(24.44),.7,.26,260,5200)
    for i in range(18): F(pop([587,740,880,988,1174,1480][i*5%6]*.75),R(24.4)+i*.032,.055+.002*i)
    W(R(o(29.1)-.0-.3)+.35,1.1,.40,180,5200,1); 
    for i in range(22): F(tick(1500+70*i,.05),o(29.1)-.02+i*.021,.05+.002*i)
    F(shimmer(2.6,1174.7,13,16),o(29.1)+.28,.12); F(boom(2.,41,40,.2),o(29.1)+.30,.30); hb=heart()[:,:n_(1.2)]; F(hb,o(29.78),.30); F(hb,o(30.48),.26)
    W(28.72,.9,.36,220,5600,-1)
    for i in range(20): F(tick(1300+60*i,.05),28.74+i*.022,.06+.002*i)
    F(pop(440),29.18,.26); F(hap(),29.18,.7); F(tone(1174.7,.8,7),29.2,.05); t=t_(.5); F(st(bp(noise(.5,.4),300,1800)*np.sin(np.pi*t/.5)**2),29.95,.06)
    F(riser(.7,240,7600,73.4),29.72,.20); W(30.44,.9,.52,180,6800,1,.55); F(boom(3.,41,60,.9),30.52,.60); F(shimmer(2.4,1174.7,15,14),30.54,.11); F(pop(523),o(34.5)+.05,.18)
    # 13 2027
    W(32.72,.8,.30,160,3800,-1); F(revcym(1.1),32.2,.15); steps(lambda t:6+4*spr(t-o(36.02),.8,.88),33.2,34.1,3,.13,1900); F(boom(3.2,41,60,.9),33.42,.60); F(hap(),33.95,.9); F(pop(587),33.95,.26); F(shimmer(2.6,1174.7,17,16),33.5,.12)
    a=o(37.68); d=1.9; t=t_(d); u=t/d; liq=sweep(noise(d,.8),300*(9**u),1.2)*np.sin(np.pi*np.clip(u,0,1))**.6; bub=sum(np.where(t>s_,np.sin(2*np.pi*(f_*(1+.6*(t-s_)*6))*(t-s_))*np.exp(-np.maximum(t-s_,0)*34),0) for s_,f_ in zip(np.linspace(.05,1.7,17),np.linspace(330,880,17))); F(st(liq/np.abs(liq).max()*.5+bub*.22),a,.20); F(riser(1.8,180,6800,73.4),a-.02,.13)
    [F(tone(f_,1.3,4),a+.25+i*.2,.045) for i,f_ in enumerate((587.3,740,880,1174.7,1480,1760,2349))]; F(boom(2.6,41,50,.5),o(39.36),.44); F(shimmer(3.,1174.7,19,20),o(39.36),.15); W(o(40.92)-.05,.5,.12,300,4000,-1)
    # 15 end card
    W(39.06,.9,.36,160,4200,-1); F(revcym(1.1),38.1,.14); F(boom(3.6,40,60,.9),39.26,.60); F(shimmer(3.2,1174.7,23,20),39.4,.14); W(39.72,.6,.18,300,5000); F(pop(440),39.86,.16); F(pop(523),40.0,.12); F(pop(587),40.18,.22); F(hap(),40.2,.4)
    a=39.16+2.12; F(hap(),a,1.); F(pop(700),a,.30); [F(tone(f_,1.5,4),a+.16+i*.085,.12) for i,f_ in enumerate((1174.7,1480,1760,2349))]; F(shimmer(2.2,1174.7,25,14),a+.25,.10)
    return y+rev(y,1.6,.015,220,8000,seed=33)[:,:N]*.18
def voice():
    x=sf.read(B4+'/nv/voz_dfn.wav')[0]; x=ss.sosfiltfilt(ss.butter(3,85,'highpass',fs=SR,output='sos'),x); x=peq(peq(peq(x,280,-2.5,.9),3200,2.6,.8),9000,2.5,.7)
    s=bp(x,5200,9500); e=np.sqrt(ss.sosfilt(ss.butter(1,40,'lowpass',fs=SR,output='sos'),s**2).clip(0)); x=x-s*(1-np.minimum(1,.035/(e+1e-6)))*.65
    k=n_(1.2); e=np.sqrt(ss.fftconvolve(x**2,np.hanning(k)/np.hanning(k).sum(),'same').clip(1e-9)); g=np.clip((np.percentile(e,70)/e)**.45,.7,1.9); x=x*g         # rides the level between phrases
    x=comp_(x,-28,3.,.004,.12); x=comp_(x,-18,2.4,.002,.08); y=np.zeros(N); f=n_(.012)
    for a,b,q in SM: z=x[n_(a):n_(b)].copy(); z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f); i=n_(q); y[i:i+len(z)]+=z[:N-i]
    e=np.abs(y); return (y*db(-13.4-20*np.log10(np.sqrt((y[e>np.percentile(e,70)]**2).mean()))))[None]
if __name__=='__main__':
    fns=dict(piano=piano,strings=strings,drums=drums,fx=fx,voice=voice)
    if len(sys.argv)>1: [stage(k,fns[k]) for k in sys.argv[1:]]; sys.exit()
    fit=lambda x:np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]; P,S_,D,X=[fit(stage(k,fns[k])) for k in('piano','strings','drums','fx')]; v=stage('voice',voice)[0].astype(float); lvl=lambda x,a,b:rms(x[:,n_(a):n_(b)])
    P=P*db(-20.5-lvl(P,0,T[3])); S_=S_*db(-17.5-lvl(S_,T[10],T[11])); D=D*db(-23-lvl(D,T[9],T[11])); mu=P+S_+D
    m_,s_=(mu[0]+mu[1])/2,(mu[0]-mu[1])/2; s_=bp(s_,140); mu=np.stack([m_+s_*1.25,m_-s_*1.25])
    e=np.abs(v); k=n_(.01); q=np.sqrt(np.convolve(e**2,np.ones(k)/k,'same')); on=(q>db(-38)).astype(float); on=ss.fftconvolve(on,np.hanning(n_(.6))/np.hanning(n_(.6)).sum(),'same').clip(0,1); on=np.minimum(1,on*1.7)
    f,t,Zs=ss.stft(mu,SR,nperseg=4096,noverlap=3072); g=np.interp(t,np.arange(N)/SR,on); bell_=np.exp(-(np.log2(np.maximum(f,20)/1700)/1.35)**2); Zs*=10**(-(2.8+4.8*bell_[:,None])*g[None]/20); mu=ss.istft(Zs,SR,nperseg=4096,noverlap=3072)[1][:,:N]
    ag=[-1.0,-3.0,-.5,-4.2,-3.0,.5,-1.0,-4.4,-4.2,-4.6,-6.0,-1.2]; au=np.interp(np.arange(N)/SR,sum([[a+.05,b-.3] for a,b in zip(T,T[1:])],[]),sum([[g_,g_] for g_ in ag],[])); mu=mu*10**(au/20)
    vv=np.stack([v,v]); w=rev(vv,1.1,.02,300,6500,seed=31)[:,:N]; vo=vv*db(float(os.environ.get('VG','1.5')))+w*.045; mg=float(os.environ.get('MG','0'))
    y=mu*db(mg)+vo+X*(1-.35*on)*.9; y=bp(y,28); z=n_(1.3); y[:,-z:]*=np.cos(np.linspace(0,np.pi/2,z))**1.3; sf.write(B4+'/mus/pre.wav',y[:,:n_(DUR)].T,SR,subtype='FLOAT')
    for a,b in zip(T,T[1:]):
        b=min(b,DUR); M=on[n_(a):n_(b)]>.9; c=lambda x:20*np.log10(np.sqrt((x[0][n_(a):n_(b)][M]**2).mean())+1e-9) if M.any() else 0; print('%5.1f-%5.1f musica %.1f efeitos %.1f | na fala: voz %.1f acima da musica %.1f dB'%(a,b,lvl(mu,a,b),lvl(X,a,b),c(vo),c(vo)-c(mu)))
    ff=lambda a:subprocess.run(a,shell=True,capture_output=True,text=True); I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(f"ffmpeg -hide_banner -i {B4}/mus/pre.wav -af ebur128 -f null -").stderr)[-1]); G=-14.0-I
    for _ in range(2):
        ff(f"cd {B4}/mus && ffmpeg -v error -y -i pre.wav -af 'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.86:attack=4:release=60:level=disabled,aresample=48000' -c:a pcm_s24le master.wav"); r=ff(f"ffmpeg -hide_banner -i {B4}/mus/master.wav -af ebur128=peak=true -f null -").stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); G+=-14.0-I
    print('ganho %.1f'%G,re.findall(r'(?:I|LRA|Peak):\s+-?[\d.]+ \w+',r)[-3:])
