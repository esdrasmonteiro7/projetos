# smooth.py id ... : rebuild clips whose source has repeated frames. Unique frames only, evenly re-timed with optical flow
import cv2,numpy as np,os,sys,shutil; cv2.setNumThreads(1); W,H=1080,1920
from shots import small,B
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
CAP=dict(d_flam=120,d_bai=94)
for i in sys.argv[1:]:
    D=f'{B}/web/f/{i}'; O=f'{B}/web/o/{i}'
    if not os.path.isdir(O): shutil.copytree(D,O)
    n=min(len(os.listdir(O)),CAP.get(i,9999)); src=[cv2.imread(f'{O}/{k+1:05d}.jpg') for k in range(0,n,2)]
    g=[cv2.cvtColor(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for f in src]
    d=np.array([0]+[np.abs(cv2.resize(g[k],(135,240),interpolation=cv2.INTER_AREA).astype(float)-cv2.resize(g[k-1],(135,240),interpolation=cv2.INTER_AREA)).mean() for k in range(1,len(g))])
    keep=[0]+[k for k in range(1,len(g)) if d[k]>.3*np.median(d[1:])]
    # how far each unique frame really moved, from the flow, so that uneven steps are evened out
    FF,BB,st=[],[],[0.]
    for a,b in zip(keep,keep[1:]): f=dis.calc(g[a],g[b],None); r=dis.calc(g[b],g[a],None); FF.append(cv2.GaussianBlur(f,(0,0),2)); BB.append(cv2.GaussianBlur(r,(0,0),2)); st.append(float(np.median(np.hypot(f[...,0],f[...,1])))+.15)
    c=np.cumsum(st); t=np.interp(np.arange(0,n)/2,keep,c); k=np.ones(13)/13; p=np.pad(t,6,mode='reflect',reflect_type='odd'); s=np.maximum.accumulate(np.clip(np.convolve(np.convolve(p,k,'valid'),[1],'same'),0,c[-1]))
    for j in range(n):
        q=min(int(np.searchsorted(c,s[j],'right'))-1,len(c)-2); q=max(q,0); al=float(np.clip((s[j]-c[q])/(c[q+1]-c[q]),0,1)); A,Z=src[keep[q]],src[keep[q+1]]
        if al<.04: o=A
        elif al>.96: o=Z
        else:
            f=cv2.resize(FF[q],(W,H))*2; r=cv2.resize(BB[q],(W,H))*2; o=cv2.addWeighted(cv2.remap(A,X-f[...,0]*al,Y-f[...,1]*al,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),1-al,cv2.remap(Z,X-r[...,0]*(1-al),Y-r[...,1]*(1-al),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),al,0)
        cv2.imwrite(f'{D}/{j+1:05d}.jpg',o,[1,94])
    for j in range(n,len(os.listdir(O))): 
        if os.path.exists(f'{D}/{j+1:05d}.jpg'): os.remove(f'{D}/{j+1:05d}.jpg')
    small(i,D); print(i,n,'unicos',len(keep),'passos',np.round(st[1:9],1),flush=True)
