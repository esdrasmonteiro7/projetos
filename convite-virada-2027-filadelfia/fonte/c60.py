"""in-between frames of the cutout (30 -> 60 fps): optical flow, and where the flow cannot be trusted (fast hands) the nearest frame wins"""
import sys,os,cv2,numpy as np
k,n=int(sys.argv[1]),int(sys.argv[2]); cv2.setNumThreads(1); F=[*range(1,301),*range(562,686),*range(930,1269)]; W,H=1080,1920; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
L=[i for i in F if i+1 in set(F)]; c=lambda i:cv2.imread(f'web/c/{i:05d}.webp',-1)
def pre(x): x=x.astype(np.float32); a=x[...,3:]/255; return np.dstack([x[...,:3]*a,x[...,3:]])
prev=(None,None)
for i in L[len(L)*k//n:len(L)*(k+1)//n]:
    o=f'web/c/{i:05d}b.webp'
    if os.path.exists(o): continue
    A=prev[1] if prev[0]==i else pre(c(i)); C=pre(c(i+1)); prev=(i+1,C); g=[cv2.cvtColor(cv2.resize(q[...,:3],(540,960),interpolation=cv2.INTER_AREA).astype(np.uint8),6) for q in (A,C)]
    f,r=D.calc(g[0],g[1],None),D.calc(g[1],g[0],None); x,y=X[:960,:540],Y[:960,:540]; e=np.linalg.norm(f+cv2.remap(r,x+f[...,0],y+f[...,1],1,borderMode=cv2.BORDER_REPLICATE),axis=2)       # forward/backward disagreement
    f,r=[cv2.resize(cv2.GaussianBlur(q,(0,0),1.5),(W,H)) for q in (f,r)]; w=lambda im,q:cv2.remap(im,X-q[...,0],Y-q[...,1],1,borderMode=cv2.BORDER_REPLICATE); a,b=w(A,f),w(C,r); m=(a+b)/2
    bad=cv2.resize(np.clip(cv2.GaussianBlur((e>3).astype(np.float32),(0,0),7)*2.2,0,1),(W,H))[...,None]; m=m*(1-bad)+a*bad; al=m[...,3:]; q=np.where(al>1,m[...,:3]/np.maximum(al,1)*255,0); cv2.imwrite(o,np.dstack([q,al]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
