"""Skinna look: warm, dark and intimate. HLG BT.2020 or SDR Rec.709 -> graded Rec.709 as a 3D LUT (linear light / OKLab)."""
import sys,subprocess,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
from grade import hlg_lin,M2020_709,lab,rgb,smooth
def tolin(sig,hdr): return np.maximum(hlg_lin(sig)@M2020_709.T,0) if hdr else np.where(sig<=.04045,sig/12.92,((np.maximum(sig,0)+.055)/1.055)**2.4)
def look(sig,hdr=True,ev=0.,cast=(0,0),target=(.006,.022),sat=1.08,gold=.6,con=1.42,toe=.030):
    o=lab(tolin(sig,hdr)*2**ev); L,a,b=o[...,0],o[...,1],o[...,2]; w=np.clip(L/.8,0,1.25)
    a=a-(cast[0]-target[0])*w; b=b-(cast[1]-target[1])*w; C=np.hypot(a,b)+1e-9; h=np.arctan2(b,a)
    t=np.exp(-((h-np.deg2rad(101))/np.deg2rad(20))**2)*gold*smooth(C,.05,.12); h=h-t*np.deg2rad(24); L=L*(1-.07*t)      # lemon -> toasted gold (brioche, cheddar)
    r=np.exp(-((h-np.deg2rad(18))/np.deg2rad(22))**2)*smooth(C,.06,.14)*gold; h=h+r*np.deg2rad(9); L=L*(1-.05*r)          # raw pink -> richer red
    g=np.exp(-((h-np.deg2rad(190))/np.deg2rad(45))**2); C=C*(1-.35*g)                                                    # cyan tiles calm down
    C=C*sat; C=.235*np.tanh(C/.235)
    x=np.clip(L,0,1.6); p=.56; s=np.where(x<p,p*(x/p)**con,x); L=toe+np.where(s<p,s,p+(1-p)*(1-np.exp(-(s-p)/(1-p)*1.25)))*(.965-toe)
    a,b=C*np.cos(h),C*np.sin(h); sh=1-smooth(L,.06,.45); hi=smooth(L,.60,.98); a=a+.0015*sh+.003*hi; b=b+.002*sh+.017*hi
    lin=rgb(np.stack([L,a,b],-1)); y=(lin@np.array([.2126,.7152,.0722]))[...,None]; mx=lin.max(-1,keepdims=True); mn=lin.min(-1,keepdims=True)
    k=np.minimum(np.where(mx>1,(1-y)/np.maximum(mx-y,1e-6),1),np.where(mn<0,y/np.maximum(y-mn,1e-6),1)); lin=np.clip(y+(lin-y)*np.clip(k,0,1),0,1)
    return np.where(lin<=.0031308,lin*12.92,1.055*np.maximum(lin,1e-9)**(1/2.4)-.055)
def cube(path,n=41,**kw):
    g=np.linspace(0,1,n); B,G,R=np.meshgrid(g,g,g,indexing='ij'); o=look(np.stack([R,G,B],-1).reshape(-1,3),**kw)
    with open(path,'w') as f: f.write(f'LUT_3D_SIZE {n}\n'); np.savetxt(f,o,fmt='%.5f')
def grab(src,t,w,h,hdr): 
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',src,'-frames:v','1','-vf',f'scale={w}:{h}:in_color_matrix={"bt2020nc" if hdr else "bt709"},format=rgb48le','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint16).reshape(h,w,3)/65535.
def auto(sig,hdr,white=.9,dev=0.,k=.7,**over):
    """light level and light-source cast measured on the shot itself (ungraded samples)"""
    o=lab(tolin(sig.reshape(-1,3),hdr)); L=o[:,0]; p=np.percentile(L,[72,92,98]); m=(L>p[0])&(L<p[2])&(np.hypot(o[:,1],o[:,2])<.07); c=np.median(o[m,1:],0) if m.sum()>200 else np.zeros(2); ev=float(np.clip(np.log2((white/p[1])**3)*.6,-1.4,1.))+dev
    d=dict(hdr=hdr,ev=ev,cast=tuple(c*2**(ev/3)/max(.3,min(1.25,p[1]*2**(ev/3)/.8))*k)); d.update(over); return d
SDR={'0201','0208','0217'}
if __name__=='__main__':
    import cv2; from concurrent.futures import ThreadPoolExecutor as T; from edl_sk import G
    L=[('0514',1),('0514',7),('0483',1),('0482',4.3),('0486',4.6),('0487',5),('0478',1.5),('0217',4),('0201',2),('0208',2),('0301',5),('0005',.6),('0004',1),('0006',1),('0012',2.6),('0012',6),('0497',4),('0497',8.8)]
    def go(q): n,t=q; h=n not in SDR; f=grab(f'raw/IMG_{n}.MOV',t,270,480,h); d=auto(f,h,**G.get(n,{})); i=(look(f.reshape(-1,3),**d).reshape(480,270,3)[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(i,f'{n} {t} ev{d["ev"]:.1f}',(4,16),0,.5,(0,255,255),1); return i
    with T(4) as e: R=list(e.map(go,L))
    cv2.imwrite('ref/cor.jpg',np.vstack([np.hstack(R[k:k+6]) for k in range(0,18,6)]),[1,92])
