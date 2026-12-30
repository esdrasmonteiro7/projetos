# tl.py : chosen takes -> mus/voz.wav (clean, mastered, dry) + web/words.json (absolute word times)
import json,numpy as np,soundfile as sf,scipy.signal as ss,subprocess,sys,os
SR=48000; ND=os.environ.get('NARR','tts/n'); R=float(os.environ.get('TEMPO','1.13')); T=json.load(open('tts/lines.json'))
TAKE=json.load(open(ND+'/../take.json')) if ND=='tts/n' and os.path.exists('tts/take.json') else {}
SEQ=[('n1a',1.0),('n1b',.60),('f1',.62),('n2a',.60),('n2b',.92),('n2c',.40),('f2',.62),('n3a',.62),('n3b',.50),('f3',.72),('n4a',.70),('n4b',.60)]; TAIL=4.6
def peq(x,f,g,q=.9):
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); c=np.cos(w); b=np.array([1+al*A,-2*c,1-al*A]); a=np.array([1+al/A,-2*c,1-al/A]); return ss.lfilter(b/a[0],a/a[0],x)
def comp(x,th,ratio,att,rel):
    blk=96; e=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),blk))/blk+1e-12); o=np.empty_like(e); y=0; A,B=np.exp(-blk/SR/att),np.exp(-blk/SR/rel)
    for i,v in enumerate(e): y=(A if v>y else B)*y+(1-(A if v>y else B))*v; o[i]=y
    l=20*np.log10(o+1e-9); g=np.minimum(0,(th-l)*(1-1/ratio)); return x*10**(np.interp(np.arange(len(x)),np.arange(len(e))*blk,g)/20)
def act(x): e=np.abs(x); return 20*np.log10(np.sqrt((x[e>np.percentile(e,60)]**2).mean())+1e-9)
def squeeze(x,sr,mx=.36,keep=.14):
    """shorten the breaths between phrases, never the words"""
    b=int(.01*sr); e=np.array([np.sqrt((x[i:i+b]**2).mean()) for i in range(0,len(x)-b,b)]); th=np.percentile(e,90)*10**(-34/20); q=e<th; i=0; K=[(0,0)]; P=[]; p=0; c=0.; f=int(.012*sr)
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            g=(j-i)*.01
            if g>mx and i>0 and j<len(q):
                n=mx+keep*(g-mx); a=i*b+int(n*.55*sr); z=j*b-int(n*.45*sr); s=x[p:a].copy(); s[-f:]*=np.linspace(1,0,f); P.append(s); c+=len(s)/sr; K+=[(a/sr,c),(z/sr,c)]; p=z; x=x.copy(); x[z:z+f]*=np.linspace(0,1,f)
            i=j
        else: i+=1
    P.append(x[p:]); c+=len(P[-1])/sr; K.append((len(x)/sr,c)); K=np.array(K); return np.concatenate(P),lambda t:float(np.interp(t,K[:,0],K[:,1]))
EQ=[(1.6,.8),(-2.2,.9),(2.2,.8),(2.6,.7)] if ND=='tts/n' else [(-.6,.8),(-3.2,.9),(2.8,.8),(6.0,.6)]
PACE={'n3a':([(11,.12),(13,.30),(18,.16)],(13,18,.86))} if ND!='tts/n' else {}   # breaths added before a word, and a stretch of words read a little slower
def pace(y,sr,mp,k,w,a):
    if k not in PACE: return y,mp
    ins,(i0,i1,r)=PACE[k]; mid=lambda i:(mp(w[i-1][2]-a)+mp(w[i][1]-a))/2; cut=sorted({i for i,_ in ins}|{i0,i1}); E=[0]+[mid(i) for i in cut]+[len(y)/sr]; P=[]; K=[]; c=0.; f=int(.008*sr)
    for n,(p,q) in enumerate(zip(E,E[1:])):
        g=dict(ins).get(cut[n-1],0) if n else 0; P.append(np.zeros(int(g*sr))); c+=int(g*sr)/sr; s=y[int(p*sr):int(q*sr)].copy(); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
        if n and cut[n-1]==i0: sf.write('mus/_p.wav',s,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','mus/_p.wav','-af',f'atempo={r}','mus/_q.wav'],check=True); s=sf.read('mus/_q.wav')[0]
        K+=[(p+1e-6,c),(q,c+len(s)/sr)]; c+=len(s)/sr; P.append(s)
    K=np.array(K); return np.concatenate(P),lambda t:float(np.interp(mp(t),K[:,0],K[:,1]))
out=[]; W={}; t=0.
for k,gap in SEQ:
    f=f"{ND}/{k}_{TAKE.get(k,1)}"; J=json.load(open(f+'.json')); x,sr=sf.read(f+'.wav'); x=x.mean(1) if x.ndim>1 else x
    w=[q for q in J['w']]; bk=int(.01*sr); en=np.array([np.sqrt((x[i:i+bk]**2).mean()) for i in range(0,len(x)-bk,bk)]); vv=np.where(en>np.percentile(en,90)*10**(-36/20))[0]; a=max(0,min(w[0][1]-.05,vv[0]*.01)-.06); b=min(len(x)/sr,max(w[-1][2],vv[-1]*.01)+.18); w[0][1]=max(a+.05,min(w[0][1],vv[0]*.01+.02)); w[-1][2]=max(w[-1][2],vv[-1]*.01); y=x[int(a*sr):int(b*sr)]; y,mp=squeeze(y,sr); y,mp=pace(y,sr,mp,k,w,a); sf.write('mus/_a.wav',y,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','mus/_a.wav','-af',f'atempo={R},aresample=48000:resampler=swr:filter_size=64','mus/_b.wav'],check=True); y=sf.read('mus/_b.wav')[0]
    y=ss.sosfiltfilt(ss.butter(2,62,'highpass',fs=SR,output='sos'),y); y=peq(peq(peq(peq(y,120,*EQ[0]),300,*EQ[1]),3400,*EQ[2]),10500,*EQ[3])
    s=ss.sosfilt(ss.butter(2,[5200,10500],'bandpass',fs=SR,output='sos'),y); e=np.sqrt(ss.sosfilt(ss.butter(1,45,'lowpass',fs=SR,output='sos'),s**2).clip(0)); y=y*10**((-20-act(y))/20) if 0 else y
    y=y*10**((-19-act(y))/20); s=s*0+ss.sosfilt(ss.butter(2,[5200,10500],'bandpass',fs=SR,output='sos'),y); e=np.sqrt(ss.sosfilt(ss.butter(1,45,'lowpass',fs=SR,output='sos'),s**2).clip(0)); y=y-s*(1-np.minimum(1,.028/(e+1e-6)))*.6
    y=comp(comp(y,-20,1.7,.010,.18),-12,2.0,.003,.09); y*=10**((-17-act(y))/20); n=int(.02*SR); y[:n]*=np.linspace(0,1,n); n=int(.12*SR); y[-n:]*=np.linspace(1,0,n)
    t+=gap-.10; disp=T[k].replace('Felipe','Fellipe').replace('Manacapurú','Manacapuru').split(' '); assert len(disp)==len(w),(k,len(disp),len(w))
    W[k]=[[d,round(t+mp(q[1]-a)/R,3),round(t+mp(q[2]-a)/R,3)] for d,q in zip(disp,w)]; out.append((t,y)); t=W[k][-1][2]
DUR=round(t+TAIL,2); N=int(DUR*SR); v=np.zeros(N)
for a,y in out: i=int(a*SR); m=min(len(y),N-i); v[i:i+m]+=y[:m]
sf.write('mus/voz.wav',v,SR); json.dump(dict(lines=W,dur=DUR),open('web/words.json','w'),ensure_ascii=False); print('DUR',DUR,{k:(W[k][0][1],W[k][-1][2]) for k in W})
