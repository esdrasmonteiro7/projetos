from comp import *
import edl; from edl import CUTS,TR,PANELS,WALL,ENDC,DUR,F0,M0,J0,P,X
byid={s['id']:s for s in CUTS+P+X}
TITLE=IDN+'/6-elementos-avulsos/titulo_JESUS_dourado.png'; LOCK=IDN+'/6-elementos-avulsos/titulo_completo_JESUS_a-profecia-da-salvacao.png'; LAY=IDN+'/fonte/layers/'
# ------------------------------------------------------------ tracking helpers
def world(s,tr,p,t):
    """follow a point of the scene (source-normalised at local time tr) to its output position at local time t"""
    q=src(s); g=lambda a,x:np.array([np.interp(min(max(sidx(s,x),0),q.n-1),np.arange(q.n),a[:,k]) for k in range(4)]); d=g(q.P,t)-g(q.P,tr); c=np.array([W/2,H/2]); v=np.array([p[0]*W,p[1]*H])-c
    a=d[2]; v=math.exp(d[3])*np.array([math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]])+c+d[:2]*4; M,_=view(s,t); return (M@np.array([v[0],v[1],1]))[:2]
def glue(s,t,t0,k=.75):
    d=smooth_motion(s,t,t0)*k; z=1.15; M1,_=view(s,t); M2,_=view(s,t0); zz=(np.linalg.det(M1[:2,:2])/np.linalg.det(M2[:2,:2]))**.5; zz=1+(zz-1)*k
    return T(W/2+d[0]*4*z,H/2+d[1]*4*z)@R(d[2])@S(math.exp(d[3])*zz)@T(-W/2,-H/2)
def caps(img,t,L,y,size,t1,x=W/2,font='sf',track=-.02,col=CREAM,lead=1.12,mask=None,M0=np.eye(3),din=.50,dout=.30,gold=(),shadow=.55,grow=.03):
    """spoken caption: L = lines of (word, time it is said)"""
    if t<L[0][0][1]-.12 or t>t1: return
    a0=L[0][0][1]
    for li,l in enumerate(L):
        sp=[sprite(w,font,size,track,None) for w,_ in l]; gap=sp[0][3]; X=x-(sum(s[1] for s in sp)+gap*(len(l)-1))/2; Y=y+li*size*lead
        for (w,tw),s in zip(l,sp):
            a=E_OUT((t-tw+.10)/din); o=E_IN((t-(t1-dout))/dout) if t>t1-dout else 0; op=ss(t-tw+.10,0,din*.5)*(1-o); g=1+grow*(t-a0)/(t1-a0)
            if op>.003:
                cx,cy=x,y+(len(L)-1)*size*lead/2; M=M0@T(cx,cy)@S(g)@T(-cx,-cy)@T(X+s[1]/2,Y-size*.35+(1-a)*size*.38-o*size*.15)@S(1+.08*(1-a))@T(-s[2]-s[1]/2,-s[2]-size*.65); put(img,s[0],GOLD if w.strip('.,!') in gold else col,M,op,(1-a)*size*.17+o*size*.14,mask,shadow)
            X+=s[1]+gap
def dust(img,t,amt=1.,seed=1,n=70):
    r=np.random.default_rng(seed); g=np.zeros((H//3,W//3),np.float32); k=r.uniform(0,1,(n,6))
    for a,b_,c,d,e,f in k:
        x=((a+.02*math.sin(t*(.4+c)+d*9)+.015*t*(d-.5))%1)*W/3; y=((b_-t*(.010+.030*c))%1)*H/3; tw=.45+.55*math.sin(t*(1.2+3*e)+f*7)**2; R0=.7+2.6*c**3; cv2.circle(g,(int(x*8),int(y*8)),int(R0*8),float(tw*(.9 if R0<1.4 else .38)),-1,cv2.LINE_AA,3)
    g=cv2.GaussianBlur(g,(0,0),.8)+cv2.GaussianBlur(g,(0,0),4)*.9; g=cv2.resize(g,(W,H))[...,None]*np.array([95,180,255],np.float32)*amt; return screen(img,np.minimum(g,255))
def star(img,t,xy,amt,sc=1.):
    im=cv2.imread(f"{B}/ov/st_{int(t*30)%355+1:04d}.jpg").astype(np.float32); M=T(*xy)@S(sc)@T(-540,-437); return screen(img,cv2.warpAffine(im,M[:2],(W,H))*amt)
_gy,_gx=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4
def rays(img,t,O,amt,halo=None,mask=None,seed=3,col=(150,205,250),reach=2300.,wd=.95,dirn=math.pi/2):
    """volumetric light falling from O (output px), optional halo behind a person"""
    dx,dy=_gx-O[0],_gy-O[1]; r=np.sqrt(dx*dx+dy*dy)+1; a=np.arctan2(dy,dx)-dirn; g=np.zeros_like(r); q=np.random.default_rng(seed)
    for k in range(7): f=q.uniform(5,26); g+=(.5+.5*np.sin(a*f*2+q.uniform(0,6.3)+t*q.uniform(-.55,.55)))**3*q.uniform(.5,1)
    g=g/3.2*np.exp(-(a/wd)**2*2)*np.clip(1-r/reach,0,1)**1.3
    if halo is not None: h=((_gx-halo[0])**2+(_gy-halo[1])**2)**.5; g=g+.62*np.exp(-(h/300)**2)+.30*np.exp(-(h/620)**2)
    g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.6),(W,H))*amt
    if mask is not None: g=g*(1-.90*np.asarray(mask,np.float32).reshape(H,W))
    return screen(img,np.clip(g[...,None]*np.array(col,np.float32),0,255))
def rr(w,h,r):
    m=np.zeros((h,w),np.float32); cv2.rectangle(m,(r,0),(w-r-1,h-1),1.,-1); cv2.rectangle(m,(0,r),(w-1,h-r-1),1.,-1); [cv2.circle(m,c,r,1.,-1,cv2.LINE_AA) for c in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1))]; return m
# ------------------------------------------------------------ scenes
def panels(t,post):
    u=t-PANELS[0]; bg,_=render(byid['c4'],2.2+u); bg=cv2.GaussianBlur(cv2.resize(bg,(W//4,H//4)),(0,0),1+9*E_OUT(u/.5)); o=cv2.resize(bg,(W,H)).astype(np.float32)*(1-.72*E_OUT(u/.5)); g=18; pw,ph=(W-3*g)//2,(H-4*g)//3; F={'p1':(.47,.52),'p2':(.52,.47),'p3':(.52,.45),'p4':(.5,.42),'p5':(.45,.50),'p6':(.52,.50)}
    al=rr(pw,ph,34)[...,None]; dim=1-.50*ss(u,.62,1.0)
    for i,p in enumerate(('p1','p2','p3','p4','p5','p6')):
        a=E_OUT((u-.09*i)/.62); 
        if a<=0: continue
        s=byid[p]; q=src(s); im=q.raw(int(16+u*30)); z=1.0+.05*u; cw,ch=W*.94/z,W*.94/z*ph/pw; x0,y0=F[p][0]*W-cw/2,F[p][1]*H-ch/2; x0=min(max(x0,0),W-cw); y0=min(max(y0,0),H-ch)
        dx=(-1 if i%2==0 else 1)*(1-a)*W*.42; dy=(1-a)*130; tx,ty=g+(i%2)*(pw+g)+dx,g+(i//2)*(ph+g)+dy
        M=T(tx,ty)@S(pw/cw)@T(-x0,-y0); X0,Y0=max(0,int(tx)),max(0,int(ty)); X1,Y1=min(W,int(tx)+pw),min(H,int(ty)+ph)
        if X1<=X0 or Y1<=Y0: continue
        c=cv2.warpAffine(im,(T(-X0,-Y0)@M)[:2],(X1-X0,Y1-Y0),flags=1); m=al[Y0-int(ty):Y1-int(ty),X0-int(tx):X1-int(tx)]*ss(a,0,.4); o[Y0:Y1,X0:X1]=o[Y0:Y1,X0:X1]*(1-m)+c*m*dim
    return cv2.warpAffine(o.astype(np.uint8),post[:2],(W,H),borderMode=cv2.BORDER_REFLECT_101)
WT=['p1','w1','a5','p4','j2', 'j3','n2','f1','w6','c4', 'w2','g4','g2','m3','j4', 'w4','h1','j1','j5','p6', 'k1','a4','w3','f3','p2', 'g7','p5','a8','m5','w7', 'w8','p3','a1','w9','e1']
@functools.lru_cache(64)
def tile(id,i):
    q=src_n(id); im=cv2.imread(q[min(i%len(q),len(q)-1)],cv2.IMREAD_REDUCED_COLOR_4); return im
@functools.lru_cache(64)
def src_n(id): return sorted(glob.glob(f"{B}/shots/{id}/?????.jpg"))
def wall(t,post):
    u=t-WALL[0]; D=WALL[1]-WALL[0]; tw,th,g=270,480,20; C,Rw=5,7; cw,ch=C*(tw+g),Rw*(th+g); cv=np.zeros((ch,cw,3),np.uint8); cv[:]=(14,12,11); al=(rr(tw,th,22)[...,None]); fr=int(u*30)
    for n,id in enumerate(WT):
        c,r=n%C,n//C; off=(1 if c%2 else -1)*(26*u) if c!=2 else 0; y=int(r*(th+g)+g/2+off); x=c*(tw+g)+g//2; im=tile(id,8+fr if id!='j1' else fr+16); y0,y1=max(0,y),min(ch,y+th)
        cv[y0:y1,x:x+tw]=(cv[y0:y1,x:x+tw]*(1-al[y0-y:y1-y])+im[y0-y:y1-y]*al[y0-y:y1-y]).astype(np.uint8)
    e=lambda u:E_WHIP(min(1,u/1.5))*.90+.10*min(1,u/D); a=e(u); v=e(u+1/60)-e(u-1/60); z=math.exp(lerp(math.log(4.02),math.log(.86),a)); rx,ry,rz=math.radians(17*a),math.radians(-13*a+5*u/D*a),math.radians(-5.5*a)
    K=np.array([[1700,0,W/2],[0,1700,H/2],[0,0,1.]]); Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]); Ry=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]); Q=Ry@Rx@R(rz)
    HM=K@np.column_stack([Q[:,0]*z,Q[:,1]*z,np.array([0,0,1700.])])@T(-cw/2,-ch/2); o=cv2.warpPerspective(cv,post@HM,(W,H),flags=cv2.INTER_LINEAR,borderValue=(14,12,11)); o=ablur(o,0,v*1.4,n=13)
    if u<.30:                                                           # start from the sharp full-frame shot
        f=render(byid['j1'],u,post)[0]; x=ss(u,.10,.28); o=cv2.addWeighted(f,1-x,o,x,0)
    return (o*(1-.52*ss(u,1.5,2.2))).astype(np.uint8)
def endcard(t,post):
    u=t-ENDC[0]; im=cv2.imread(f"{B}/ov/bg_{min(int(u*30)+1,239):04d}.jpg"); z=1.02+.10*(1-E_OUT(u/6)); M=T(W/2,H*.52)@S(z)@T(-W/2,-H*.52); return cv2.warpAffine(im,(post@M)[:2],(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101)
import comp; from comp import _yy; _r=comp.render
def render(s,t,post=np.eye(3),want_m=False):
    if s.get('scene'): return s['scene'](t+s['o'],post),None
    return _r(s,t,post,want_m)
comp.render=render
SC=[dict(id='PAN',o=PANELS[0],d=PANELS[1]-PANELS[0],scene=panels),dict(id='WALL',o=WALL[0],d=WALL[1]-WALL[0],scene=wall),dict(id='END',o=ENDC[0],d=DUR-ENDC[0],scene=endcard),dict(id='BLK',o=15.75,d=.25,scene=lambda t,p:np.zeros((H,W,3),np.uint8))]
LINE=sorted(CUTS+SC,key=lambda s:s['o']); TR=dict(TR); TR.update(PAN=('cut',0,0),d1=('whip-U-1.5',.36,.5),BLK=('dip-90',.55,.80),c1=('dip-10',.9,.10),WALL=('cut',0,0),END=('dip-45',1.0,.45))
def base(t):
    i=max(k for k,s in enumerate(LINE) if s['o']<=t+1e-6); s=LINE[i]
    for j,a,b_ in((i,i-1,i),(i+1,i,i+1)):
        if 0<j<len(LINE):
            q=LINE[b_]; kd=TR.get(q['id'])
            if kd and kd[1]:
                w0=q['o']-kd[1]*kd[2]
                if w0<=t<w0+kd[1]: p=LINE[a]; return trans(kd[0],p,q,(t-w0)/kd[1],1/(30*kd[1]),t-p['o'],t-q['o'],j*7+3),s,True
    return render(s,t-s['o'])[0],s,False
def _pl(k=1.31,p=.465,g=1.06,b=.034,r=-.013):
    x=np.linspace(0,1,256); y=np.where(x<p,p*(x/p)**k,1-(1-p)*((1-x)/(1-p))**(k*.98)); y=np.clip(y*g,0,1); y=np.where(y>.9,.9+.1*np.tanh((y-.9)*10)/np.tanh(1.5),y); s=np.sin(np.pi*x)
    return np.clip(np.stack([y+b*s,y+.004*s,y+r*s],-1)*255,0,255).astype(np.uint8)[:,None,:]
PL=_pl()
def primary(o,amt=1.):
    """finishing grade under the titles: filmic contrast, cooler mids, lemon cloth back to warm white"""
    a=cv2.LUT(np.clip(o,0,255).astype(np.uint8),PL).astype(np.float32); B_,G,R=a[...,0],a[...,1],a[...,2]
    m=np.minimum(R,G); t=np.clip((m-B_-22)/60,0,1)*np.clip((G-.86*R)/(.10*R+1),0,1)*np.clip((R-90)/60,0,1); a[...,0]=B_+(m-B_)*.50*t; a[...,1]=G*(1-.035*t)
    y=a.mean(2,keepdims=True); a=y+(a-y)*1.05; return np.clip(a if amt>=1 else o*(1-amt)+a*amt,0,255)
def mt(id,t): 
    s=byid[id]; return comp.render(s,t-s['o'],want_m=True)[1]
IS=[('n1',29.0,30.2,['Emanuel'],224),('n2',30.2,31.4,['Maravilhoso'],172),('n3',31.4,32.6,['Conselheiro'],172),('n4',32.6,33.8,['Deus','Forte'],220),('n5',33.8,35.6,['Pai da','Eternidade'],184),('n6',35.6,37.85,['Príncipe','da Paz'],214)]
def frame(t):
    o,s,tr=base(t); o=o.astype(np.float32); o=primary(o,(1-.42*ss(t,84.15,84.6)-.25*ss(t,9.2,9.6)*(1-ss(t,15.6,16)))*(1-ss(t,97.1,97.7))) if t<97.7 else o; sid=s['id']; exp=1.
    # --- light, dust, star
    if 18.45<t<20.3:
        q=byid['c2']; p=world(q,.2,(.236,.336),t-q['o']); a=ss(t,18.55,19.0)*(1-ss(t,20.0,20.25)); o=star(o,t,p,.95*a,1.25); o=dust(o,t,.7*a)
    if 54.6<t<59.95:
        id='g1' if t<57.79 else 'g2'; q=byid[id]; a=ss(t,54.9,56.6)*(.50 if t<57.79 else .80)*(1-ss(t,59.6,59.9))
        o=dust(o,t,.8*a+.1); 
        if id=='g2': o=star(o,t,world(q,.3,(.236,.336),t-q['o']),a,1.35)
        if 57.70<t<59.2: o=np.minimum(o+np.array([40,90,130])*math.exp(-max(0,t-57.79)*4.2)*(1 if t>57.79 else (t-57.70)/.09),255)
    if 38.0<t<43.1:
        A=ss(t,38.1,39.2)*(1-ss(t,42.55,43.0)); q1,q2=byid['e1'],byid['e2']; w=ss(t,40.05,40.55)
        if w<1: p=world(q1,.13,(.91,.14),t-q1['o']); o=rays(o,t,(p[0]+140,p[1]-420),.62*A*(1-w),dirn=math.radians(118),wd=.8)
        if w>0: p=world(q2,2.47,(.69,.33),t-q2['o']); o=rays(o,t,(p[0]+90,p[1]-900),.80*A*w,halo=(p[0]+10,p[1]+40),mask=mt('e2',t) if t>=q2['o'] else None,wd=.75)
    if 37.6<t<43.2: o=dust(o,t,.55*ss(t,37.8,38.6)*(1-ss(t,42.6,43.1)),seed=4)
    if 80.0<t<82.1: o=dust(o,t,.6,seed=6)
    if 97.6<t: o=dust(o,t,.35*ss(t,98,99.5),seed=8,n=40)
    # --- words
    TT=3.95
    if TT<=t<8.62:
        id='a6' if t<7.6725 else 'a7'; q=byid[id]; msk=mt(id,t); G=glue(q,t,q['o'] if id=='a7' else TT,.55 if id=='a6' else .3); tw=1 if not tr or t<5 else 1-abs(1-2*min(1,max(0,(t-7.49)/.36)))
        if id=='a6': msk=msk*np.clip((_yy[:,:1]/H-.40)/.05,0,1)          # the ceiling is never "in front"
        msk=msk*tw
        logo(o,t-TT,4.67,TITLE,W/2,815,w=925,wipe=True,mask=msk,M0=G,din=1.25,glint=1.55,grow=.05,shadow=.6,dout=.30,ein=bez(.3,.0,.2,1))
        words(o,t-TT-.75,3.92,'A PROFECIA DA SALVAÇÃO',W/2,628,46,'sf',track=.13,st=.10,din=.8,dout=.30,M0=G,shadow=.6)
    words(o,t-10.35,1.82,'Uma noite.',W/2,600,158,'bold',st=.10); words(o,t-12.24,1.30,'Uma igreja.',W/2,600,158,'bold',st=.10); words(o,t-13.62,1.95,'Uma promessa.',W/2,600,132,'bold',st=.10,dout=.5)
    caps(o,t,[[('Eu',16.26),('olho',16.73)],[('para',17.03),('o',17.31),('futuro',17.45)]],262,118,18.42,font='bold')
    caps(o,t,[[('e',18.42),('vejo',18.55)],[('uma',18.72),('estrela.',18.86)]],262,140,20.02,gold=('estrela',),font='bold')
    caps(o,t,[[('E',20.83),('um',20.93),('cetro',21.08)],[('se',21.24),('levantará',21.42)],[('de',22.03),('Israel.',22.28)]],196,118,23.0,gold=('Israel',),font='bold',lead=1.06)
    words(o,t-23.62,1.36,'Os profetas\nanunciaram.',W/2,935,150,'bold',st=.12,dout=.24,shadow=.7)
    if 24.9<t<27.4: caps(o,t,[[('Porque',25.02),('um',25.72),('menino',25.98)],[('nos',26.34),('nasceu.',26.64)]],392,112,27.35,font='bold',mask=mt('d1',t),M0=glue(byid['d1'],t,25.1,.6),shadow=.3,lead=1.08)
    caps(o,t,[[('Ele',27.6),('se',27.82),('chamará',28.12)]],1330,104,28.98)
    for id,a,b_,L,z in IS:
        if a-.05<=t<b_:
            q=byid[id]; n=len(L); sz=z; y=(505 if n==1 else 540-int(z*.98)); last=id=='n6'
            words(o,t-a,b_-a,'\n'.join(L),W/2,y,sz,'bold',track=-.035,st=.09,din=.42,dout=.16 if not last else .35,mask=mt(id,t),M0=glue(q,t,a,.6),shadow=.28,lead=.98,grow=.06,gold=('Paz','Príncipe','da') if last else ())
    caps(o,t,[[('Maria,',38.27)],[('não',39.19),('temas.',39.59)]],1290,140,40.42,font='bold')
    caps(o,t,[[('E',40.45),('lhe',40.62),('porás',40.8)],[('o',41.17),('nome',41.41)]],1230,104,42.02)
    if 41.98<t<43.1: words(o,t-42.02,1.08,'Jesus.',W/2,1290,230,'bold',track=-.04,din=.6,dout=.35,col=GOLD)
    words(o,t-47.62,4.3,'Não havia lugar\npara eles.',W/2,1370,122,'bold',st=.16,din=.8,dout=.6); words(o,t-48.5,3.42,'LUCAS 2:7',W/2,1592,38,'sf',track=.14,din=.8,dout=.6,col=(244,226,188))
    if 57.74<t<59.95: words(o,t-57.79,2.13,'Nasceu.',W/2,1395,236,'bold',track=-.045,din=.9,dout=.25,shadow=.5,grow=.06)
    words(o,t-60.02,2.95,'Glória a Deus\nnas alturas.',W/2,1330,134,'bold',st=.13,dout=.3,shadow=.6); 
    words(o,t-68.9,3.2,'Viemos\nadorá-lo.',W/2,1330,166,'bold',st=.16,din=.8,dout=.4); words(o,t-69.6,2.5,'MATEUS 2:2',W/2,1592,38,'sf',track=.14,din=.8,dout=.4,col=(244,226,188))
    caps(o,t,[[('Este',77.44),('é',78.0),('o',78.3),('dia',78.48)],[('da',78.76),('salvação!',79.2)]],1330,130,80.36,font='bold',shadow=.8)
    caps(o,t,[[('Jesus',80.41)],[('nasceu!',80.93)]],1440,186,82.1,font='bold',track=-.035)
    caps(o,t,[[('Feliz',82.27)],[('Natal!',82.95)]],452,236,85.0,font='bold',track=-.04,gold=('Natal',),lead=1.0,grow=.10)
    logo(o,t-92.0,2.6,LAY+'logo_filadelfia.png',W/2,H/2-10,w=880,din=1.0,dout=.4,shadow=.8,glint=.9)
    caps(o,t,[[('Deixa',95.05),('Jesus',95.21)],[('nascer',95.65),('na',96.05),('tua',96.21)],[('vida',96.35),('hoje.',96.59)]],1225,134,97.72,font='bold',gold=('hoje',),dout=.4)
    if t>97.9:
        logo(o,t-98.35,9,LOCK,W/2,880,w=980,wipe=True,din=1.7,glint=1.9,shadow=.6,grow=.05,ein=bez(.3,0,.2,1))
        logo(o,t-99.7,9,LAY+'logo_filadelfia.png',W/2,236,w=440,din=1.0,shadow=.4)
        logo(o,t-100.0,9,LAY+'logo_confradtam.png',118,244,h=100,din=1.0,shadow=.3); logo(o,t-100.0,9,LAY+'logo_ieadtem.png',W-104,244,h=112,din=1.0,shadow=.3)
        words(o,t-100.3,9,'A alegria do Senhor é a nossa força!',W/2,1590,66,'vibes',track=0,st=.05,din=.9,shadow=.8)
        words(o,t-100.9,9,'25 DE DEZEMBRO DE 2026',W/2,1690,32,'sf',track=.12,st=.05,din=.9,shadow=.8,col=(230,210,170))
    if 84.13<t<85.4: o=np.minimum(o+np.array([235,225,215])*(.75*math.exp(-max(0,t-84.17)*6.5)),255)
    o=np.clip(o,0,255)
    if t<.10: exp=.4+6*t
    if t>DUR-.9: exp=max(0,(DUR-.05-t)/.85)
    return finish(o,int(round(t*30)),exp=1.0)*1.0*exp if exp!=1 else finish(o,int(round(t*30)))
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for x in sys.argv[2:]: cv2.imwrite(f'{B}/test/f_{float(x):07.3f}.jpg',np.clip(frame(float(x)),0,255).astype(np.uint8),[1,90])
    else:                                                               # render a frame range
        a,b_,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; sc=sys.argv[5] if len(sys.argv)>5 else ''
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-']+(['-vf','scale=540:-2','-preset','veryfast','-crf','21'] if sc else ['-preset','veryfast','-crf','10'])+['-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out]
        if not sc: cmd[cmd.index('-c:v'):cmd.index('-c:v')]=['-vf','scale=out_color_matrix=bt709:out_range=tv']
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(a,b_): p.stdin.write(np.clip(frame(i/30),0,255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
