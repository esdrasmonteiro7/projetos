"""Retrospectiva 2026 soundtrack. D major, grand piano -> full orchestra. Bars are tied to the narration by a tempo map; one discreet sound per gesture."""
import sys,json,os; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng'); R3='/tmp/claude-0/s/022344465490/scratchpad/v3'
WD=json.load(open(R3+'/web/words.json')); C=json.load(open(R3+'/mus/cues.json')); DUR=WD['dur']; LN=WD['lines']; A=lambda l,i=0:LN[l][i][1]; Z=lambda l,i=-1:LN[l][i][2]
src=open('/tmp/claude-0/s/022344465490/scratchpad/eng/audio.py').read().split('# ================================================================ hymns')[0].replace('DUR=105.0','DUR=%f'%DUR); exec(src)
import snd; snd.PROG.update(marimba=12,vibra=11,pizz=45,warm=89,newage=88)
os.makedirs(R3+'/mus',exist_ok=True)
def stage(name,fn):
    f=f'{R3}/mus/{name}.npy'
    if os.path.exists(f) and name not in os.environ.get('REDO','').split(',') and 'all' not in os.environ.get('REDO',''): return np.load(f)
    x=fn().astype(np.float32); np.save(f,x); return x
# ---------------------------------------------------------------- tempo map: (downbeat time, beats until the next one)
T=[0.,C['t26']+.55,A('f1')-.35,C['tB'],C['tCar'],A('f2')-.30,A('n3a')-.25,A('n3b')-.2,A('f3')-.35,C['tW'],C['tL'],C['tNv'],DUR+1.5]; BPM=76.; B0=[]; nb=[]
for i,(a,b) in enumerate(zip(T,T[1:])): nb.append(max(2,2*round((b-a)*BPM/60/2)))
BT=np.r_[0,np.cumsum(nb)]; at=lambda b:float(np.interp(b,BT,T)); print('secoes',[(round(t,2),n,round(n*60/(b-t),1)) for t,b,n in zip(T,T[1:],nb)])
# ---------------------------------------------------------------- harmony (D major)
H={'D':(38,[62,66,69]),'A/C#':(37,[64,69,73]),'Bm':(35,[62,66,71]),'G':(43,[62,67,71]),'D/F#':(42,[62,66,69]),'Em':(40,[64,67,71]),'Asus':(45,[64,69,74]),'A':(45,[64,69,73]),'Gmaj':(43,[62,66,71]),'Bm/A':(45,[62,66,71]),'F#m':(42,[61,66,69])}
PROG8=['D','A/C#','Bm','G','D/F#','G','Em','Asus']; MEL=[[(0,1.5,78),(1.5,.5,76),(2,1,74),(3,1,81)],[(0,3,76),(3,1,73)],[(0,1.5,74),(1.5,.5,73),(2,1,71),(3,1,78)],[(0,3,74),(3,1,76)],[(0,1.5,78),(1.5,.5,79),(2,1,81),(3,1,86)],[(0,3,83),(3,1,81)],[(0,1.5,79),(1.5,.5,78),(2,1,76),(3,1,79)],[(0,2,76),(2,1,74),(3,1,73)]]
SECP=[['Gmaj','D/F#','Em','Asus'],['D','A/C#','Bm','G','Em','Asus'],['Bm','G','D','A/C#'],['D','A/C#','Bm','G'],['Em','D/F#','G','Asus'],['Bm','G','D','A'],['D','A/C#','Bm','G'],['Bm','F#m','G','A'],['G','D/F#','Em','Asus'],['D','A/C#','Bm','G'],['Em','Asus'],['D','G','D']]
bars=[]                                                       # (section, beat start, beats, chord)
for s,n in enumerate(nb):
    k=0; j=0
    while k<n: d=min(4,n-k); bars.append((s,BT[s]+k,d,SECP[s][j%len(SECP[s])])); k+=d; j+=1
#          intro 26  fala nums areas f2  perto desaf f3  todos fim tela
LEV=dict(piano=[.62,.70,.62,.42,.55,.72,.60,.62,.70,.95,.70,.85],pad=[.28,.50,.55,.35,.60,.55,.62,.60,.50,1.,.85,.8],low=[.0,.45,.5,.4,.62,.5,.66,.6,.45,1.,.8,.85],puls=[0,0,0,.85,.75,0,.72,.25,0,.9,.35,0],mel=[0,0,.45,0,0,.62,0,.0,.30,1.,.7,0])
# ---------------------------------------------------------------- the grand piano (Salamander samples)
NOTE={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; smp={}
def psm(m,v):
    ly=[4,7,10,13][0 if v<42 else 1 if v<66 else 2 if v<92 else 3]; ks=PK[ly]; k=min(ks,key=lambda q:abs(q-m)); 
    if (ly,k) not in smp: x=sf.read(f'{R3}/pn/w/{ly}_{k}.wav',dtype='float64')[0].T; smp[ly,k]=x
    x=smp[ly,k]; r=2**((m-k)/12); n=int(x.shape[1]/r); q=np.arange(n)*r; i=q.astype(int).clip(0,x.shape[1]-2); f=q-i; return (x[:,i]*(1-f)+x[:,i+1]*f)*{4:1.9,7:1.35,10:1.,13:.8}[ly]*(v/80)**.9
PK={}
def prep_piano():
    import glob,re
    os.makedirs(R3+'/pn/w',exist_ok=True)
    for ly in (4,7,10,13):
        PK[ly]=[]
        for f in glob.glob(f'{R3}/pn/v{ly}/package/audio/*.mp3'):
            n,o=re.match(r'([A-G]#?)(\d)v',os.path.basename(f)).groups(); m=12*(int(o)+1)+NOTE[n]; PK[ly].append(m); w=f'{R3}/pn/w/{ly}_{m}.wav'
            if not os.path.exists(w): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-t','9','-af','silenceremove=start_periods=1:start_threshold=-55dB,afade=t=out:st=7:d=2','-ar','48000','-ac','2',w],check=True)
def piano():
    prep_piano(); r=np.random.default_rng(3); y=np.zeros((2,N)); ev=[]
    def p(b,d,m,v): ev.append((at(b),max(.15,at(b+d)-at(b)),m,v))
    for s,b,d,c in bars:
        ba,ns=H[c]; g=LEV['piano'][s]; v=34+52*g; up=ns+[ns[0]+12,ns[1]+12]
        if s==11: p(b,4,ba-12,v),p(b,4,ba,v-6); [p(b+i*.12,4,m,v-8+i) for i,m in enumerate([ba+12]+up)]; continue
        p(b,d,ba-(12 if ba>40 else 0),v+4); p(b+.02,d,ba,v-8)
        if s in(3,4,6): pat=[(0,0),(.75,2),(1.5,1),(2,3),(2.75,2),(3.5,1)]
        elif s==9: pat=[(i*.5,[0,2,3,4,3,2,1,2][i]) for i in range(8)]
        elif s==0: pat=[(0,0),(1,2),(1.5,3),(2.5,4)]
        else: pat=[(0,0),(.5,1),(1,2),(1.5,3),(2,4),(2.5,3),(3,2),(3.5,1)]
        for o,i in pat:
            if o<d: p(b+o,min(d-o,2.2),up[i]-(12 if s in(1,2,5,7,8) and i<2 else 0),v-(10 if o%1 else 3)+r.uniform(-4,4))
        if s==9: [p(b,2,m+12,v-4) for m in ns]
        # the theme, in single notes, only where nobody needs the space
        if s in(0,8): 
            k=[q[1] for q in bars if q[0]==s].index(b); 
            for o,dd,m in MEL[(k+4)%8 if s==0 else k%8][:3]:
                if o<d: p(b+o,dd*1.3,m+(0 if s==0 else 0),v+4 if s==0 else v-6)
    for t,d,m,v in ev:
        t+=r.normal(0,.004); x=psm(int(m),float(np.clip(v,18,118))); L=min(x.shape[1],n_(d*1.25+.9)); z=x[:,:L].copy(); k=min(L,n_(.7)); z[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k))**1.5; i=n_(max(0,t)); e=min(L,N-i)
        if e>0: y[:,i:i+e]+=z[:,:e]
    y=peq(peq(y,250,-2,.7),5200,1.5,.7); w=rev(y,3.0,lo=200,hi=7000,seed=14)[:,:N]; return y*.8+w*.42
def strings():
    ev=[]; O=lambda p,b,d,ns,v: ev.extend((p,at(b),at(b+d)-at(b)+.12,n,int(np.clip(v,10,122))) for n in(ns if isinstance(ns,(list,tuple)) else [ns]))
    for s,b,d,c in bars:
        ba,ns=H[c]; a=LEV['pad'][s]; lo=LEV['low'][s]; m=LEV['mel'][s]; k=[q[1] for q in bars if q[0]==s].index(b)
        O('slow',b,d,[n-12 for n in ns],22+66*a); O('warm',b,d,ns,14+40*a)
        if s in(1,4,6,7,8,9,10,11): O('slow',b,d,ns if s!=7 else ns[:2],14+72*a)
        if lo: O('contra',b,d,ba-(0 if ba<41 else 12),20+76*lo); O('cello',b,d,ba if ba>=36 else ba+12,14+58*lo)
        if s==9: O('strings',b,d,[n+12 for n in ns[:2]],78); O('choir',b,d,ns+[ns[0]+12],82); O('horn',b,d,[ns[0]-12,ns[2]-12],78); O('brass',b,d,[ns[1]-12],46)
        if s in(10,11): O('choir',b,d,ns,60); O('horn',b,d,[ns[0]-12,ns[2]-12],56)
        if m:
            for o,dd,n in MEL[k%8]:
                if o<d: 
                    if s==9: O('strings',b+o,min(dd,d-o),[n,n-12],72+34*m); O('horn',b+o,min(dd,d-o),n-12,84)
                    elif s==10: O('strings',b+o,min(dd,d-o),n-12,72)
                    else: O('cello',b+o,min(dd,d-o),n-24,30+72*m); O('slow',b+o,min(dd,d-o),n-12,16+40*m)
        if s in(4,6,9):                                        # ostinato
            for i in np.arange(0,d,.5): O('pizz',b+i,.3,[ns[int(i*2)%3]+(12 if s==9 else 0)],(46 if i%1 else 60)*LEV['puls'][s]+16)
        if s==3:
            for i,q in((0,0),(.75,1),(1.5,2),(2.25,1),(3,2),(3.5,0)):
                if i<d: O('marimba',b+i,.3,ns[q]+12,58); O('vibra',b+i,.8,ns[q]+12,30); O('pizz',b+i,.3,ns[q],44)
    # swells into the big arrivals
    for t0,v in((T[4],64),(T[9],104),(T[10],70)):
        for i in range(12): ev.append(('trem',t0-1.8+i*.15,.2,69,int(v*(i+1)/14))); ev.append(('trem',t0-1.8+i*.15,.2,64,int(v*(i+1)/15)))
    for t0,v in((T[1],70),(T[4],72),(T[6],60),(T[9],118),(T[10],88),(T[11],98)): ev.append(('timp',t0,1.4,38,v))
    for i in range(14): ev.append(('timp',T[9]-1.05+i*.075,.12,45,26+i*6))
    for i,m in enumerate([74,78,81,86,90]): ev.append(('celesta',T[9]+i*.09,1.4,m,66)); ev.append(('celesta',T[11]+.3+i*.12,1.8,m,58)); ev.append(('harp',T[1]+i*.07,1.6,m-12,52)); ev.append(('harp',T[10]+i*.07,1.6,m-12,56))
    ev.append(('cym',T[9],2.5,49,86)); ev.append(('cym',T[11],2.5,49,52))
    x=orch(ev,DUR,wet=.34,dec=2.8,name='v26')[:,:N]; x=np.pad(x,((0,0),(0,N-x.shape[1]))); return peq(peq(bp(x,34),320,-2.5,.8),7000,2.,.6)
def drums():
    y=np.zeros((2,N)); 
    def put(x,t,g):
        i=n_(t); e=min(x.shape[1],N-i)
        if e>0 and i>=0: y[:,i:i+e]+=x[:,:e]*g
    kick=lambda: st(np.tanh(np.sin(2*np.pi*np.cumsum(45+90*np.exp(-t_(.4)*34))/SR)*1.4)*np.exp(-t_(.4)*9))
    shk=lambda: st(bp(noise(.08),6200)*np.minimum(1,t_(.08)/.014)*np.exp(-t_(.08)*52),.3)
    def snap():
        t=t_(.22); a=sum(np.where(t>o,np.exp(-(t-o)*c),0)*g for o,c,g in((0,240,.7),(.011,220,.8),(.022,46,1.))); s=st(bp(noise(.22),1100,5200)*a,.1,.0007); o=np.zeros((2,n_(1.4))); o[:,:s.shape[1]]+=s; return o*.7+rev(o,.9,.01,500,8000,seed=12)[:,:o.shape[1]]*.45
    def tom(f=78): t=t_(.9); return st(np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t*22)))/SR)*np.exp(-t*6)+bp(noise(.9),200,1500)*np.exp(-t*50)*.2)
    for s,b,d,c in bars:
        g=LEV['puls'][s]
        if not g: continue
        for i in np.arange(0,d,.5):
            t=at(b+i); put(shk(),t+.008,(.10 if i%1 else .055)*g)
            if i in(0,2): put(kick(),t,.55*g)
            if i in(1,3) and s in(3,4,6,9): put(snap(),t,.16*g)
            if s==9: put(tom(74 if i%2==0 else 98),t,.30 if i in(0,1.5,3) else .10)
        if s==6 and b+d>=BT[s+1]-.1: [put(tom(90-6*j),at(b+d-1+j*.25),.12+.05*j) for j in range(4)]
    return y
# ---------------------------------------------------------------- effects
def fx():
    y=np.zeros((2,N))
    def F(x,t,g):
        i=n_(max(0,t)); x=x[:,n_(max(0,-t)):]; e=min(x.shape[1],N-i)
        if e>0: y[:,i:i+e]+=x[:,:e]*g
    W=lambda t,d=.6,g=.3,lo=250,hi=5200,dr=1,pk=.45: F(whoosh(d,pk,lo,hi,dr,.8,.8),t-d*pk,g)
    def tone(f,d=.6,dec=8): t=t_(d); return st((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*20)+.1*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*40))*np.exp(-t*dec)*np.minimum(1,t/.002))
    hap=lambda: st(np.sin(2*np.pi*165*t_(.09))*np.exp(-t_(.09)*55)+bp(noise(.09),1800,5000)*np.exp(-t_(.09)*420)*.5)
    def shutter():
        t=t_(.5); a=sum(np.where(t>o,np.exp(-(t-o)*c),0)*g for o,c,g in((0,150,1.),(.035,210,.5),(.085,120,.9),(.11,60,.35))); return st(bp(noise(.5),900,8500)*a+np.sin(2*np.pi*210*t)*np.exp(-t*60)*.4,.05,.0005)
    F(bp(noise(DUR*.0+7),120,900)[None].repeat(2,0)*np.interp(t_(7),[0,1.2,4,7],[0,1,.7,0]),0,.035)
    for i,k in enumerate(('tM','tD','tE')): W(C[k]-.02,.62,.26,240,5200,1); F(hap(),C[k]+.02,.22)
    W(C['tMas']+.35,1.1,.20,160,2600,-1,.5); F(revcym(1.4),C['tP']-1.35,.10); F(boom(3.,42,46,.4),C['tP']+.02,.42); F(shimmer(2.6,1174.7,3,14),C['tP'],.10)
    W(C['t26']+.55,1.2,.26,140,3400,-1,.42); F(boom(2.4,46,40,.3),C['t26']+1.0,.30); W(C['tMan']-.05,1.1,.30,180,5600,1,.55); F(pop(480),C['tMan']+.36,.24); F(hap(),C['tMan']+.36,.3); F(tone(1174.7,1.1,5),C['tMan']+.44,.05)
    on=lambda t: not(t<C['tMan'] or C['tB']+.1<t<C['tS2']-.3 or C['tT']+.5<t<C['t11']-.1)
    for i,(id,t,tr) in enumerate(C['reel']):
        if not on(t) or tr=='cut': continue
        if tr[0] in'xy': W(t,.6,.24,230,5000,1 if tr[1]=='+' else -1); F(hap(),t+.1,.12)
        elif tr=='zoom': W(t+.02,.85,.17,200,3600,-1 if i%2 else 1,.5)
        elif tr=='flash': F(shutter(),t+.0,.34)
    # month dial
    io=lambda x:x*x*x*(x*(6*x-15)+10); tt=np.arange(C['t12'],C['t12b']+.2,.002); mp=11*io(np.clip((tt-C['t12']-.1)/(C['t12b']-C['t12']-.1),0,1))**.92; hv=np.floor(mp*2+.5); 
    for i in np.where(np.diff(hv)>0)[0]: m=hv[i+1]; F(tick(2500 if m%2 else 1850,.06),tt[i],.05 if m%2 else .13); F(hap(),tt[i],0 if m%2 else .10)
    F(tone(1174.7,1.,5),C['t12b']-.05,.06)
    # numbers
    W(C['tB']+.12,.8,.24,220,4200,-1); u=np.linspace(0,1,34); ct=C['t338']+(C['t338b']-C['t338']+.1)*(1-(1-u)**.62); [F(tick(1700+18*i,.05),t,.035+.0016*i) for i,t in enumerate(ct)]; F(pop(587),C['t338b']+.12,.18); F(tone(880,1.2,5),C['t338b']+.12,.07); F(hap(),C['t338b']+.12,.3)
    F(shimmer(1.8,1174.7,8,12),C['t91'],.09); [F(tick(2100+90*i,.06),C['t91']+i*.04,.08) for i in range(7)]; W(C['t8']-.2,.8,.20,200,4200,1); F(pop(659),C['t8'],.24); [F(tick(1900+70*i,.06),C['t8']+.1+i*.055,.10) for i in range(8)]; [F(tone(f,.5,10),A('n2a',26)+i*.05,.030) for i,f in enumerate([1175,1319,1480,1760]*2)]
    W(C['t12i']-.18,.7,.20,220,4600,1); F(pop(784),C['t12i'],.24); [F(tick(2000+50*i,.06),C['t12i']+.1+i*.04,.09) for i in range(12)]; W(C['tAll']+.42,1.0,.22,160,3000,-1)
    # areas
    W(C['tCar']+.12,.8,.28,180,3800,1); 
    for i,(t,f) in enumerate(zip(C['car'],(587.3,740,880,1174.7))): F(tone(f,1.2,5),t,.07); F(pop(f/1.2),t,.13); (W(t-.06,.55,.20,240,4800,1) if i else None)
    W(C['tG']+.3,.9,.18,180,3000,-1); W(C['tC1']+.12,.7,.26,200,4400,-1); F(boom(1.6,50,40,.3),C['tC1']+.3,.22); W(C['tR1']+.12,.7,.26,200,4400,1); F(boom(1.6,46,40,.3),C['tR1']+.3,.22); W(C['tS2']+.24,.8,.22,200,4200,1)
    # near
    W(C['tN']+.2,.8,.22,180,3400,1); F(pop(520),C['tN']+.36,.14); W(C['tZ']+.12,1.1,.30,150,5600,1,.42); F(boom(2.4,44,46,.4),C['tZ']+.35,.34)
    [F(pop(f),A('n3a',i)+.04,.10) for i,f in((9,587),(11,659),(13,740),(16,880))]
    for i,h in enumerate((440.,493.88,587.33,739.99)): e=t_(1.1); F(st((np.sin(2*np.pi*h*e)+.22*np.sin(4*np.pi*h*e)*np.exp(-e*7))*np.exp(-e*4.6)*np.minimum(1,e/.006)),A('n3b',6+i)+.02,.055)      # four soft notes going up, one per step
    F(shimmer(2.4,1174.7,11,12),A('n3b',11),.08)
    # thank you: the pen follows the writing
    W(C['tT']+.15,.8,.24,180,3600,-1); t0,t1=A('f3',0)-.05,A('f3',5)+.1; d=t1-t0; tq=t_(d); sp=np.clip(np.gradient(io(np.clip(tq/d,0,1))**.95)*SR*d/1.9,0,1.3); F(st(bp(noise(d,.2),1500,6800)*sp*(.55+.45*np.abs(np.sin(2*np.pi*3.1*tq)+.4*np.sin(2*np.pi*5.7*tq))),np.linspace(-.5,.5,len(tq))),t0,.050)
    for i,t in enumerate(C['pol']): W(t+.1,.45,.15,300,4200,[-1,1,1][i]); F(hap(),t+.22,.30); F(tone([587.3,740,880][i],.9,6),t+.22,.05)
    W(C['tU']+.15,.8,.22,180,3600,1); F(riser(2.0,180,6200,73.4),C['tW']-1.95,.11); F(revcym(1.8),C['tW']-1.75,.14); F(boom(3.6,40,60,.9),C['tW']+.05,.60); F(shimmer(3.,1174.7,5,18),C['tW']+.05,.13)
    # ending: the stethoscope hears a heart
    W(C['tL']+.12,.8,.24,180,3600,1); W(C['tL']+.55,.9,.15,260,5200,1); hb=heart(); hb=hb[:,:n_(1.2)]; F(hb,A('n4b',1)+.55,.40); F(hb,A('n4b',1)+1.55,.30)
    for i in(2,3,5): F(pop([0,0,587,740,0,880][i]),A('n4b',i),.10)
    F(hb,C['tNv']-.05,.5); W(C['tNv']+.3,1.2,.26,140,3600,1,.5); F(boom(3.4,40,50,.4),C['tNv']+.42,.42); F(shimmer(3.2,1174.7,9,18),C['tNv']+.5,.11); [F(tone(f,1.4,4),C['tNv']+.45+i*.13,.04) for i,f in enumerate((587.3,740,880,1174.7,1480))]
    return y+rev(y,1.6,.015,220,8000,seed=33)[:,:N]*.18
# ---------------------------------------------------------------- mix
if __name__=='__main__':
    P=stage('piano',piano); ST=stage('strings',strings); D=stage('drums',drums); X=stage('fx',fx); v=sf.read(R3+'/mus/voz.wav')[0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]
    fit=lambda x:np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]; P,ST,D,X=map(fit,(P,ST,D,X)); lvl=lambda x,a,b:rms(x[:,n_(a):n_(b)])
    P=P*db(-20-lvl(P,0,T[3])); ST=ST*db(-17.5-lvl(ST,T[9],T[10])); mu=P+ST+D*.62
    m_,s_=(mu[0]+mu[1])/2,(mu[0]-mu[1])/2; s_=bp(s_,140); mu=np.stack([m_+s_*1.25,m_-s_*1.25])
    e=np.abs(v); k=n_(.01); q=np.sqrt(np.convolve(e**2,np.ones(k)/k,'same')); on=(q>db(-38)).astype(float); on=ss.fftconvolve(on,np.hanning(n_(.7))/np.hanning(n_(.7)).sum(),'same').clip(0,1); on=np.minimum(1,on*1.7); f,t,Zs=ss.stft(mu,SR,nperseg=4096,noverlap=3072); g=np.interp(t,np.arange(N)/SR,on); bell=np.exp(-(np.log2(np.maximum(f,20)/1700)/1.35)**2); Zs*=10**(-(2.4+4.6*bell[:,None])*g[None]/20); mu=ss.istft(Zs,SR,nperseg=4096,noverlap=3072)[1][:,:N]
    ag=[-6.5,-6.5,-6.5,-6.5,-6,-5.5,-5.5,-6,-5.5,-6.6,-5.5,-.8]; au=np.interp(np.arange(N)/SR,sum([[a+.05,b-.35] for a,b in zip(T,T[1:])],[]),sum([[g_,g_] for g_ in ag],[])); up=np.interp(np.arange(N)/SR,[T[9]-2.2,T[9],T[9]+.1],[0,1.5,0]); mu=mu*10**((au+up)/20)
    vv=np.stack([v,v]); w=rev(vv,1.3,.024,300,6500,seed=31)[:,:N]; vo=vv*db(float(os.environ.get('VG','1.5')))+w*.055; mg=float(os.environ.get('MG','0'))
    y=mu*db(mg)+vo+X*(1-.35*on)*.95; y=bp(y,28); y[:,-n_(1.4):]*=np.cos(np.linspace(0,np.pi/2,n_(1.4)))**1.3; sf.write(R3+'/mus/pre.wav',y[:,:n_(DUR)].T,SR,subtype='FLOAT'); sf.write(R3+'/mus/musica.wav',(mu*db(mg)).T,SR,subtype='FLOAT')
    for a,b in zip(T,T[1:]): print('%.1f-%.1f musica %.1f voz %.1f efeitos %.1f'%(a,b,lvl(mu,a,min(b,DUR)),lvl(vo,a,min(b,DUR)),lvl(X,a,min(b,DUR))), 'voz-musica com fala %.1f dB'%(20*np.log10(np.sqrt((vo[0][n_(a):n_(min(b,DUR))][on[n_(a):n_(min(b,DUR))]>.9]**2).mean()/((mu[0][n_(a):n_(min(b,DUR))][on[n_(a):n_(min(b,DUR))]>.9]**2).mean()+1e-12)+1e-12)) if (on[n_(a):n_(min(b,DUR))]>.9).any() else 0))
    ff=lambda a:subprocess.run(a,shell=True,capture_output=True,text=True)
    import re; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(f"ffmpeg -hide_banner -i {R3}/mus/pre.wav -af ebur128 -f null -").stderr)[-1]); G=-14.0-I
    for _ in range(2):
        ff(f"cd {R3}/mus && ffmpeg -v error -y -i pre.wav -af 'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.86:attack=4:release=60:level=disabled,aresample=48000' -c:a pcm_s24le master.wav"); r=ff(f"ffmpeg -hide_banner -i {R3}/mus/master.wav -af ebur128=peak=true -f null -").stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); G+=-14.0-I
    print('ganho %.1f'%G,re.findall(r'(?:I|LRA|Peak):\s+-?[\d.]+ \w+',r)[-3:])
