"""last trace of the tree: dark, not blue, squeezed between sleeve and jacket (or hanging from the wrist) -> transparent"""
import cv2,numpy as np,sys,os,glob
cv2.setNumThreads(1); K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); os.makedirs('web/c2',exist_ok=True)
def fix(f):
    im=cv2.imread(f,-1); y0,y1,x1=1180,1800,440; r=im[y0:y1,:x1]; s=cv2.resize(r,(x1//2,(y1-y0)//2),interpolation=cv2.INTER_AREA).astype(np.int16); b,g,rd,a=[s[...,i] for i in range(4)]; lum=(b+g+rd)/3
    m=((b-rd<15)&(lum<72)&(np.maximum(rd,g)-b>-15)&(a>40)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,K(3)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,K(1)); skin=(rd-b>22)&(lum>62)&(a>40); n,l,q,_=cv2.connectedComponentsWithStats(m); o=np.zeros_like(m)
    for k in range(1,n):
        if q[k,4]<46 or q[k,2]>44 or q[k,3]>130 or q[k,3]<q[k,2]*1.05: continue
        c=(l==k).astype(np.uint8); ring=(cv2.dilate(c,K(6))-c)>0
        if skin[ring].mean()<.03: o[l==k]=1                                        # never touch a hand
    if not o.any(): return im,0
    o=cv2.dilate(o,K(3)); w=cv2.GaussianBlur(o.astype(np.float32),(0,0),1.3); w=cv2.resize(w,(x1,y1-y0))[...,None]; im[y0:y1,:x1,3:]=(r[...,3:]*(1-np.clip(w*1.15,0,1))).astype(np.uint8); return im,int(o.sum())
if sys.argv[1]=='t':
    R=[]
    for i in ('00030','00046','00150','00200','00285','00568','00600','00600b','00630','00650','00670','00685','00685' ,'00960','01010','01030','01060','01150','01200','01230','01230b','01260','00100','00020'):
        im,n=fix(f'web/c/{i}.webp'); c=im.astype(float); a=c[...,3:]/255; m=(c[...,:3]*a+np.array([200,120,255])*(1-a)).astype(np.uint8)[1150:1850,:480]; t=cv2.resize(m,(240,350),interpolation=cv2.INTER_AREA); cv2.putText(t,f'{i} {n}',(4,20),0,.55,(0,0,255),2); R.append(t)
    cv2.imwrite('ref/gap.jpg',np.vstack([np.hstack(R[k:k+8]) for k in range(0,24,8)]),[1,90])
else:
    k,n=int(sys.argv[1]),int(sys.argv[2])
    for f in sorted(glob.glob('web/c/*.webp'))[k::n]:
        o=f.replace('web/c/','web/c2/')
        if os.path.exists(o): continue
        im,m=fix(f); cv2.imwrite(o,im,[cv2.IMWRITE_WEBP_QUALITY,93]) if m else os.link(f,o)
