"""Skinna, fim de ano: original score. Piano alone -> warmth -> a held breath -> strings on "por sua causa" -> up a tone when 2027 lands -> last chord with the mark."""
import sys,os,re,json; K='/tmp/claude-0/s/022344465490/scratchpad/sk'; R3='/tmp/claude-0/s/022344465490/scratchpad/v3'; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng'); DUR=60.0
src=open('/tmp/claude-0/s/022344465490/scratchpad/eng/audio.py').read().split('# ================================================================ hymns')[0].replace('DUR=105.0','DUR=%f'%DUR); exec(src)
import snd; snd.PROG.update(marimba=12,vibra=11,pizz=45,warm=89,newage=88,abass=33)
SEG=json.load(open(K+'/voz.json'))
def stage(name,fn):
    f=f'{K}/mus/{name}.npy'
    if os.path.exists(f) and name not in os.environ.get('REDO','').split(','): return np.load(f)
    x=fn().astype(np.float32); np.save(f,x); return x
#    luz  chapa tempero 13.1 pausa revela sorriso todas  baralho obrig parede nos   2026   2027   saude  voo   VENHA  escuro marca  fim
T=[1.15,4.30,7.10,13.10,16.10,19.20,21.55,25.60,28.85,33.15,36.00,38.60,40.60,41.25,43.80,46.20,50.24,54.10,56.56,61.0]; nb=[4,4,8,6,4,3,6,4,6,4,4,3,1,4,4,6,6,3,4]; BT=np.r_[0,np.cumsum(nb)]; at=lambda b:float(np.interp(b,BT,T))
H={'F':(41,[60,65,69]),'Fadd':(41,[60,67,69]),'Dm':(38,[62,65,69]),'Dm9':(38,[60,64,69]),'Bb':(46,[62,65,70]),'Bbmaj':(46,[60,65,69]),'C':(36,[60,64,67]),'Csus':(36,[60,65,67]),'Gm':(43,[62,65,70]),'F/A':(45,[60,65,69]),'Gm7':(43,[62,65,70]),
   'D':(38,[62,66,69]),'D7s':(38,[62,67,72]),'G':(43,[62,67,71]),'Em':(40,[64,67,71]),'D/F#':(42,[62,66,69]),'Cg':(36,[64,67,72]),'G/B':(47,[62,67,71]),'Am':(45,[64,69,72]),'Gadd':(43,[62,69,71])}
SECP=[[('Fadd',4)],[('Dm9',4)],[('Bbmaj',4),('Csus',4)],[('Gm',2),('Bb',2),('C',2)],[('Dm9',4)],[('F',3)],[('Bb',2),('F/A',2),('Gm',2)],[('Dm',2),('C',2)],[('Bb',2),('C',2),('Dm',2)],[('Gm7',2),('F/A',2)],[('Bb',2),('C',2)],[('F',3)],[('D7s',1)],[('G',4)],[('Em',2),('D/F#',2)],[('Cg',2),('G/B',2),('Am',1),('D',1)],[('G',2),('Cg',2),('D7s',1),('D',1)],[('Em',2),('Cg',1)],[('Gadd',4)]]
bars=[(s,BT[s]+sum(d for _,d in S[:j]),d,c) for s,S in enumerate(SECP) for j,(c,d) in enumerate(S)]
#            0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16  17  18
LEV=dict(piano=[.34,.38,.50,.66,.10,.74,.72,.66,.70,.74,.84,.80,.5,.84,.72,.86,.95,.36,.62],
         pad  =[0,.12,.30,.48,0,.80,.72,.66,.62,.78,.92,.88,.5,.88,.70,.92,1.,.42,.70],
         low  =[0,.10,.32,.55,0,.72,.66,.62,.60,.72,.88,.85,.4,.88,.66,.90,1.,.30,.62],
         puls =[0,0,.34,.62,0,.0,.52,.46,.62,.40,.80,.2,0,.70,.55,.95,.95,0,0],
         mel  =[0,0,0,0,0,.80,.72,.66,.60,.76,.92,.9,0,.85,.72,.92,1.,0,.5])
MEL={5:[(0,1.5,81),(1.5,.5,79),(2,1,84)],6:[(0,1.5,86),(1.5,.5,84),(2,1.5,84),(3.5,.5,81),(4,2,82)],7:[(0,1.5,81),(1.5,.5,77),(2,2,79)],8:[(0,2,77),(2,2,79),(4,2,81)],9:[(0,1.5,82),(1.5,.5,81),(2,2,84)],10:[(0,1,82),(1,1,84),(2,1,86),(3,1,88)],11:[(0,3,89)],
     13:[(0,1.5,83),(1.5,.5,81),(2,2,86)],14:[(0,1.5,88),(1.5,.5,86),(2,2,81)],15:[(0,1.5,84),(1.5,.5,86),(2,1.5,86),(3.5,.5,83),(4,1,88),(5,1,90)],16:[(0,2,91),(2,1,88),(3,1,86),(4,1,84),(5,1,81)],18:[(0,4,83)]}
smp={}; PK={}
def psm(m,v):
    ly=[4,7,10,13][0 if v<42 else 1 if v<66 else 2 if v<92 else 3]; k=min(PK[ly],key=lambda q:abs(q-m))
    if (ly,k) not in smp: smp[ly,k]=sf.read(f'{R3}/pn/w/{ly}_{k}.wav',dtype='float64')[0].T
    x=smp[ly,k]; r=2**((m-k)/12); n=int(x.shape[1]/r); q=np.arange(n)*r; i=q.astype(int).clip(0,x.shape[1]-2); f=q-i; return (x[:,i]*(1-f)+x[:,i+1]*f)*{4:1.9,7:1.35,10:1.,13:.8}[ly]*(v/80)**.9
def piano():
    for f in os.listdir(R3+'/pn/w'): l,m=f[:-4].split('_'); PK.setdefault(int(l),[]).append(int(m))
    r=np.random.default_rng(4); y=np.zeros((2,N)); ev=[]; p=lambda b,d,m,v: ev.append((at(b),max(.2,at(b+d)-at(b)),m,v))
    for s,b,d,c in bars:
        ba,ns=H[c]; v=30+56*LEV['piano'][s]; up=ns+[ns[0]+12,ns[1]+12]
        if s==4: ev.append((T[4]+.18,3.2,50,34)); ev.append((T[4]+.22,3.0,57,28)); ev.append((17.45,2.2,69,30)); continue      # one low note, one question
        if s==12: continue
        if s==18: p(b,4,ba-12,v+10),p(b,4,ba,v); [ev.append((T[18]+.02+i*.075,4.4,m,v-4+2*i)) for i,m in enumerate(up)]; continue
        p(b,d,ba-(12 if ba>40 else 0),v+3); p(b+.02,d,ba,v-9)
        pat={0:[(0,2),(1,1),(2,3),(3,2)],1:[(0,2),(.5,1),(1,3),(2,2),(3,1)],5:[(0,2),(.5,3),(1,4),(1.5,3),(2,2),(2.5,3)],11:[(0,2),(.5,3),(1,4),(2,3)],17:[(0,2),(1,3)]}.get(s,[(i*.5,[0,2,3,4,3,2,1,2][i%8]) for i in range(int(d*2))])
        for o_,i in pat:
            if o_<d: p(b+o_,min(d-o_,2.2),up[i],v-(10 if o_%1 else 3)+r.uniform(-4,4))
        if s==3: [p(b,1.2,n+12,v+6) for n in ns]                                                                         # detalhe / pedido / momento
    # the theme, first alone at the piano
    for o_,dd,m,v in((0,1.5,72,56),(1.5,.5,74,50),(2,2,76,58),(4,1.5,77,56),(5.5,.5,76,50),(6,2,72,56),(8,1.5,77,60),(9.5,.5,76,54),(10,2,74,60),(12,1.5,72,60),(13.5,.5,74,56),(14,2,76,64)): p(o_,dd,m,v)
    for o_,dd,m,v in((0,1,83,52),(1,1,81,48),(2,1,79,50)): p(BT[17]+o_,dd,m,v)
    for s,M in MEL.items():
        if s in(9,13,14): [p(BT[s]+o_,dd,n,46+30*LEV['mel'][s]) for o_,dd,n in M]
    for t,d,m,v in ev:
        t+=r.normal(0,.004); x=psm(int(m),float(np.clip(v,18,118))); L=min(x.shape[1],n_(d*1.25+1.)); z=x[:,:L].copy(); k=min(L,n_(.8)); z[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k))**1.5; i=n_(max(0,t)); e=min(L,N-i)
        if e>0: y[:,i:i+e]+=z[:,:e]
    y=peq(peq(y,250,-2,.7),5200,1.2,.7); w=rev(y,3.0,lo=200,hi=7000,seed=14)[:,:N]; return y*.8+w*.44
def strings():
    ev=[]; O=lambda p,b,d,ns,v: ev.extend((p,at(b),at(b+d)-at(b)+.12,n,int(np.clip(v,10,122))) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
    for s,b,d,c in bars:
        ba,ns=H[c]; a=LEV['pad'][s]; lo=LEV['low'][s]; pu=LEV['puls'][s]
        if a<=0: continue
        O('slow',b,d,[n-12 for n in ns],22+64*a); O('warm',b,d,ns,14+42*a)
        if a>=.45: O('slow',b,d,ns,14+70*a)
        O('contra',b,d,ba-(0 if ba<41 else 12),20+78*lo); O('cello',b,d,ba if ba>=36 else ba+12,14+56*lo)
        if s in(5,6,10,11,13,15,16): O('strings',b,d,[n+12 for n in ns[:2]],44+34*a); O('horn',b,d,[ns[0]-12,ns[2]-12],38+38*a)
        if s in(5,10,11,15,16,18): O('choir',b,d,ns+([ns[0]+12] if s>10 else []),{5:52,10:66,11:74,15:72,16:88,18:58}[s])
        if s==16: O('brass',b,d,[ns[1]-12,ns[0]-12],50)
        for i in np.arange(0,d,.5):
            if pu: O('pizz',b+i,.3,ns[int(i*2+1)%3]+(12 if s>9 else 0),(38 if i%1 else 54)*pu+10)
            if pu and s in(3,6,8,10,13,15,16): O('marimba',b+i,.3,ns[int(i*2)%3]+(12 if i%1 else 0),(40 if i%1 else 54)*pu+10)
            if s in(10,15,16): O('vibra',b+i,.8,ns[int(i*2)%3]+12,34)
        if s in(6,8,10,13,14,15,16):
            for i in np.arange(0,d,1): O('abass',b+i,.8,ba-(0 if ba<41 else 12)+(12 if i%2 else 0),48+36*lo)
    for s,M in MEL.items():
        g=LEV['mel'][s]
        for o_,dd,n in M:
            O('strings',BT[s]+o_,dd,[n,n-12] if s in(5,10,11,13,15,16) else n-12,46+52*g); O('cello',BT[s]+o_,dd,n-24,46+26*g); O('celesta',BT[s]+o_,dd,n+(12 if s>12 and n<84 else 0),46)
            if s in(10,11,15,16): O('horn',BT[s]+o_,dd,n-12,40+44*g)
    for t0,v,n in((T[5],70,72),(T[10],56,70),(T[11],78,72),(T[13],92,74),(T[15],70,72),(T[16],104,74)): ev+= [('trem',t0-1.2+i*.12,.17,n,int(v*(i+1)/12)) for i in range(10)]
    for t0,v,n in((T[3],52,43),(T[5],98,41),(T[8],58,46),(T[10],78,46),(T[11],96,41),(T[13],112,43),(T[15],80,48),(T[16],118,43),(T[18],86,43)): ev.append(('timp',t0,1.5,n,v))
    for i in range(12): ev.append(('timp',T[13]-.62+i*.05,.1,50,24+i*6)); ev.append(('timp',T[16]-.9+i*.075,.12,50,24+i*7))
    for t0,ns,v in((T[0],[77,81,84],40),(T[5],[77,81,84,89,93],64),(T[11],[77,81,84,89],54),(T[13],[79,83,86,91,95],68),(T[16],[79,83,86,91,95,98],72)):
        for i,m in enumerate(ns): ev.append(('celesta',t0+i*.085,1.5,m,v)); ev.append(('harp',t0+i*.06,1.8,m-12,v))
    for i,m in enumerate([55,62,67,71,74,79,83,86,91]): ev.append(('harp',T[18]-.12+i*.045,2.4,m,44+3*i))
    for i,m in enumerate((86,91,95)): ev.append(('celesta',56.85+i*.12,2.5,m,72))                                       # the three stars
    for t0,v in((T[5],62),(T[11],50),(T[13],80),(T[16],98)): ev.append(('cym',t0,2.8,49,v))
    x=orch(ev,DUR,wet=.32,dec=2.8,name='sk')[:,:N]; x=np.pad(x,((0,0),(0,N-x.shape[1]))); return peq(peq(bp(x,34),320,-2.5,.8),7000,2.,.6)
def drums():
    y=np.zeros((2,N))
    def put(x,t,g):
        i=n_(t); e=min(x.shape[1],N-i)
        if e>0 and i>=0: y[:,i:i+e]+=x[:,:e]*g
    kick=lambda: st(np.tanh(np.sin(2*np.pi*np.cumsum(45+100*np.exp(-t_(.36)*36))/SR)*1.5)*np.exp(-t_(.36)*10))
    shk=lambda: st(bp(noise(.08),6200)*np.minimum(1,t_(.08)/.014)*np.exp(-t_(.08)*52),.3)
    def clap(): t=t_(.22); a=sum(np.where(t>o_,np.exp(-(t-o_)*c),0)*g for o_,c,g in((0,240,.7),(.011,220,.8),(.022,46,1.))); s=st(bp(noise(.22),1100,5200)*a,.1,.0007); q=np.zeros((2,n_(1.3))); q[:,:s.shape[1]]+=s; return q*.75+rev(q,.8,.01,500,8000,seed=12)[:,:q.shape[1]]*.4
    def tom(f=78): t=t_(.9); return st(np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t*22)))/SR)*np.exp(-t*6)+bp(noise(.9),200,1500)*np.exp(-t*50)*.2)
    for s,b,d,c in bars:
        g=LEV['puls'][s]; k0=int(round(b-BT[s]))
        for i in np.arange(0,d,.5):
            t=at(b+i); k=k0+i
            if not g: continue
            if s in(3,6,8,10,13,14,15,16): put(shk(),t+.008,(.12 if i%1 else .06)*g)
            if s in(6,8,10,13,14,15,16) and k%1==0: put(kick(),t,(.60 if k%2==0 else .30 if s>9 else 0)*g)
            if s in(8,10,13,15,16) and k%2==1: put(clap(),t,.22*g)
            if s==3 and k%2==0: put(kick(),t,.36)
            if s in(10,15,16): put(tom(74 if k%2==0 else 98),t,.22 if k%4 in(0,1.5,3) else .06)
    for j in range(6): [put(tom(110-7*j),T[q]-.62+j*.1,.09+.045*j) for q in(5,16)]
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
    # the grill itself, recorded in their kitchen
    g1=bp(sf.read(K+'/wav/IMG_0482.wav')[0],420,13000); g2=bp(sf.read(K+'/wav/IMG_0486.wav')[0],420,13000); k=n_(.5); r=np.sin(np.linspace(0,np.pi/2,k)); L=len(g1); z=np.concatenate([g1[:-k],g1[-k:]*r[::-1]+g1[:k]*r,g1[k:]]); z=z/np.sqrt((z**2).mean())*.06; g2=g2/np.sqrt((g2**2).mean())*.06; tt=np.arange(N)/SR
    y0=np.zeros(N); y0[:min(N,len(z))]=z[:N]; e=np.interp(tt,[0,.12,.9,1.3,3.9,4.35,5.0,6.9,7.2,99],[0,.9,1.35,.42,.34,1.25,.55,.5,0,0]); y+=st(y0*e,0,.0009)
    y1=np.zeros(N); i=n_(6.85); y1[i:i+len(g2)]=g2[:N-i]; e=np.interp(tt,[0,6.85,7.05,7.6,9.7,10.0,99],[0,0,1.1,.5,.42,0,0]); y+=st(y1*e,0,.0009)
    # lights: starter clicks and hum
    for t,g in((.99,.5),(1.2,.9)): F(tick(2600,.05),t,.30*g); F(st(np.sign(np.sin(2*np.pi*120*t_(.10)))*np.exp(-t_(.10)*30)),t,.05*g); F(hap(),t,.5*g)
    t=t_(2.4); F(st((np.sin(2*np.pi*120*t)+.4*np.sin(2*np.pi*240*t))*np.exp(-t*1.6)),1.2,.020); F(boom(2.4,41,45,.4),1.29,.26); F(shimmer(2.4,1396.9,5,14),1.32,.08)
    W(4.18,.8,.34,180,4600); W(7.0,.7,.32,220,5000,1); F(hap(),7.14,.5); W(8.62,.5,.20,300,5200); W(9.92,.55,.38,260,6200,-1); W(11.55,.7,.30,200,5200); F(pop(440),11.45,.20)
    for t,f in((13.08,523.3),(14.1,587.3),(15.05,698.5)): W(t-.02,.5,.30,260,5600,1 if f<560 else -1); F(hap(),t+.12,.7); F(pop(f),t+.12,.18); F(tone(f*2,.9,6),t+.14,.05)
    # a held breath, a heart, and the turn
    W(16.24,1.1,.20,140,2400,-1); hb=heart()[:,:n_(1.2)]; F(hb,17.05,.30); F(hb,18.0,.38); F(revcym(1.3),17.92,.20); F(riser(1.1,200,6400,87.3),18.1,.10); W(19.14,.8,.44,160,6400,1); F(boom(3.6,41,60,1.),19.24,.62); F(shimmer(3.2,1396.9,7,20),19.26,.15); F(pop(620),20.02,.16); F(hb,20.58,.34); F(hb,21.08,.26)
    W(21.54,.6,.36,240,6000,-1); W(22.92,.6,.34,240,6000,1); W(24.16,.6,.36,240,6000,-1)
    def cannon(): t=t_(.5); return st(bp(noise(.5),300,7000)*np.exp(-t*16)+np.sin(2*np.pi*90*np.exp(-t*8)*t)*np.exp(-t*14)*.8)
    F(cannon(),24.42,.20); [F(tick(3200+rng.uniform(-900,1500),.04),24.6+rng.uniform(0,1.4),.025) for _ in range(40)]
    W(25.62,.7,.28,200,4600); W(28.86,.8,.30,200,4800,-1); F(hap(),29.12,.4)
    for t,f in((31.04,523.3),(31.66,587.3),(32.2,698.5)): W(t-.02,.42,.24,300,5600,-1); F(hap(),t+.06,.6); F(pop(f),t+.06,.16)
    W(33.24,.8,.36,180,4800,1); F(shimmer(2.2,1174.7,9,14),33.4,.08)
    W(36.42,1.4,.34,160,4600,-1,.35); [F(pop([523.3,587.3,698.5,784,880,1046.5][i*5%6]),36.3+i*.045,.045+.0012*i) for i in range(26)]; F(revcym(1.),37.7,.14); W(38.72,.9,.42,180,6400,-1,.5); F(boom(2.8,41,55,.7),38.9,.46); F(shimmer(2.6,1396.9,11,16),39.0,.11)
    # 2026 -> 2027
    f=lambda t:2+8*spr(t-40.52,.8,.92); q=np.arange(40.5,41.3,.001); q0=np.floor(f(q)*2); [F(tick(1900+rng.uniform(-150,150),.05),q[i],.14) for i in np.where(np.diff(q0)>0)[0]]; F(riser(.75,240,7600,98),40.5,.20); F(hap(),41.26,1.); F(boom(3.4,49,60,1.),41.28,.66); F(cannon(),41.18,.24); F(shimmer(3.,1568,13,20),41.32,.16); [F(tick(3400+rng.uniform(-900,1500),.04),41.4+rng.uniform(0,1.2),.022) for _ in range(40)]
    F(riser(.6,240,7000,98),42.02,.14); W(42.42,.8,.46,160,6400,1,.55); W(43.94,.7,.28,200,4800); F(pop(587),44.12,.12); F(pop(740),45.02,.14)
    W(46.2,.9,.34,180,5200,-1); [W(47.0+i*.40,.5,.13,300,4600,1 if i%2 else -1) for i in range(7)]; F(riser(1.5,200,7600,98),48.75,.20); F(revcym(1.3),48.95,.18)
    # fireworks: whistle, thump, crackle
    def bang(t,g,seed):
        r=np.random.default_rng(seed); u=t_(.68); F(st(np.sin(2*np.pi*np.cumsum(900+1500*(u/.68)**1.4)/SR)*np.sin(np.pi*u/.68)**2*.5+bp(r.standard_normal(len(u)),1800,5200)*np.sin(np.pi*u/.68)**2*.14,r.uniform(-.6,.6)),t-.7,.030*g); F(boom(2.4,46,55,.9),t,.42*g); u=t_(1.8); c=np.zeros(len(u)); 
        for i in r.uniform(.12,1.5,120): j=n_(i); m=min(260,len(c)-j); c[j:j+m]+=r.standard_normal(m)*np.exp(-np.arange(m)/55)*(1-i/1.7)
        F(st(bp(c,1800,9000),r.uniform(-.5,.5),.0008),t,.055*g)
    for i,(t,g) in enumerate(((50.24,1.),(50.42,.8),(50.84,.8),(51.0,.5),(51.16,.55),(51.42,.7))): bang(t,g,40+i)
    F(cannon(),50.26,.24); F(shimmer(3.2,1568,17,22),50.3,.17); W(51.76,.8,.36,180,5200,1); F(pop(587),52.2,.14)
    W(54.1,1.4,.20,120,2600,-1); F(revcym(1.2),55.3,.16); W(56.3,.7,.24,240,5200); F(boom(4.2,49,60,.9),56.6,.60); F(shimmer(3.4,1568,23,20),56.64,.16)
    for i in range(3): F(tone([1174.7,1568,1975.5][i],1.5,4),56.86+i*.12,.10); F(hap(),56.86+i*.12,.35)
    for i,(t,g) in enumerate(((57.15,.26),(57.95,.22),(58.35,.22),(58.8,.24))): bang(t,g,60+i)
    F(pop(523),57.48,.08); F(pop(587),58.1,.08); return y+rev(y,1.8,.015,220,8000,seed=33)[:,:N]*.18
def voice():
    y=np.zeros(N); f=n_(.02)
    for p,a,b,q in SEG:
        x=sf.read(f'{K}/nv/d{p[1]}.wav')[0]; z=x[n_(a):n_(b)].copy(); z[:f]*=np.linspace(0,1,f); g=n_(.06); z[-g:]*=np.linspace(1,0,g); i=n_(q); y[i:i+len(z)]+=z[:N-i]
    x=ss.sosfiltfilt(ss.butter(3,80,'highpass',fs=SR,output='sos'),y); x=peq(peq(peq(x,260,-2.0,.9),3200,2.2,.8),9500,2.5,.7)
    s=bp(x,5200,9500); e=np.sqrt(ss.sosfilt(ss.butter(1,40,'lowpass',fs=SR,output='sos'),s**2).clip(0)); x=x-s*(1-np.minimum(1,.035/(e+1e-6)))*.6
    k=n_(1.2); w=np.hanning(k)/np.hanning(k).sum(); on=(np.abs(x)>db(-46)).astype(float); num=ss.fftconvolve(x**2,w,'same').clip(1e-9); den=ss.fftconvolve((np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'))>db(-42)).astype(float),w,'same').clip(.05); e=np.sqrt(num/den); g=np.clip((np.percentile(e[on>0],60)/e)**.45,.7,1.7); x=x*g
    x=comp_(x,-28,2.6,.005,.14); x=comp_(x,-18,2.2,.002,.08); e=np.abs(x); return (x*db(-13.4-20*np.log10(np.sqrt((x[e>np.percentile(e[e>1e-4],70)]**2).mean()))))[None]
if __name__=='__main__':
    fns=dict(piano=piano,strings=strings,drums=drums,fx=fx,voice=voice)
    if len(sys.argv)>1: [stage(k,fns[k]) for k in sys.argv[1:]]; sys.exit()
    fit=lambda x:np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]; P,S_,D,X=[fit(stage(k,fns[k])).astype(float) for k in('piano','strings','drums','fx')]; v=fit(stage('voice',voice))[0].astype(float); lvl=lambda x,a,b:rms(x[:,n_(a):n_(b)])
    P=P*db(-21-lvl(P,T[0],T[3])); S_=S_*db(-17.5-lvl(S_,T[15],T[17])); D=D*db(-23-lvl(D,T[15],T[17])); mu=P+S_+D
    m_,s_=(mu[0]+mu[1])/2,(mu[0]-mu[1])/2; s_=bp(s_,140); mu=np.stack([m_+s_*1.25,m_-s_*1.25])
    e=np.abs(v); k=n_(.01); q=np.sqrt(np.convolve(e**2,np.ones(k)/k,'same')); on=(q>db(-38)).astype(float); on=ss.fftconvolve(on,np.hanning(n_(.6))/np.hanning(n_(.6)).sum(),'same').clip(0,1); on=np.minimum(1,on*1.7)
    f,t,Zs=ss.stft(mu,SR,nperseg=4096,noverlap=3072); g=np.interp(t,np.arange(N)/SR,on); bell_=np.exp(-(np.log2(np.maximum(f,20)/1700)/1.35)**2); Zs*=10**(-(2.6+4.8*bell_[:,None])*g[None]/20); mu=ss.istft(Zs,SR,nperseg=4096,noverlap=3072)[1][:,:N]
    AG=json.loads(os.environ.get('AG','null')) or [0,0,-.5,-3.,0,0,-2.6,-1.4,-2.,-2.4,-3.8,-1.,0,-3.4,-2.4,-5.2,-.4,0,-2.8]; TT=T[:-1]+[DUR]; au=np.interp(np.arange(N)/SR,sum([[a+.03,b-.25] for a,b in zip(TT,TT[1:])],[]),sum([[g_,g_] for g_ in AG],[])); mu=mu*10**(au/20)
    dip=np.interp(np.arange(N)/SR,[0,19.05,19.2,20.1,20.45,99],[0,0,-6.,-6.,0,0]); mu=mu*10**(dip/20); X=X*10**(dip*.6/20)                          # the strings open as the phrase ends
    vv=np.stack([v,v]); w=rev(vv,1.3,.02,300,6500,seed=31)[:,:N]; vo=vv*db(float(os.environ.get('VG','1.5')))+w*.055
    y=mu+vo+X*(1-.35*on)*.9; y=bp(y,28); z=n_(1.5); E_=n_(DUR); y=y[:,:E_]; y[:,-z:]*=np.cos(np.linspace(0,np.pi/2,z))**1.3; sf.write(K+'/mus/pre.wav',y.T,SR,subtype='FLOAT')
    for i,(a,b) in enumerate(zip(TT,TT[1:])):
        M=on[n_(a):n_(b)]>.9; c=lambda x:20*np.log10(np.sqrt((x[0][n_(a):n_(b)][M[:len(x[0][n_(a):n_(b)])]]**2).mean())+1e-9) if M.any() else 0; print('%2d %5.1f-%5.1f musica %.1f efeitos %.1f | fala: voz %.1f, +%.1f dB'%(i,a,b,lvl(mu,a,b),lvl(X,a,b),c(vo),c(vo)-c(mu) if M.any() else 0))
    ff=lambda a:subprocess.run(a,shell=True,capture_output=True,text=True); I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(f"ffmpeg -hide_banner -i {K}/mus/pre.wav -af ebur128 -f null -").stderr)[-1]); G=-14.0-I
    for _ in range(2):
        ff(f"cd {K}/mus && ffmpeg -v error -y -i pre.wav -af 'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.86:attack=4:release=60:level=disabled,aresample=48000' -c:a pcm_s24le master.wav"); r=ff(f"ffmpeg -hide_banner -i {K}/mus/master.wav -af ebur128=peak=true -f null -").stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); G+=-14.0-I
    print('ganho %.1f'%G,re.findall(r'(?:I|LRA|Peak):\s+-?[\d.]+ \w+',r)[-3:])
