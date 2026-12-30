"""lock.py: tripod lock for the hand-held tribune clip. Every frame is aligned to one reference frame using only the wall and the desk, never the person."""
import cv2,numpy as np,sys
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1); N=345; REF=150; W,H=1080,1920
def frames(): return [cv2.imread(f'web/o/trib/{k:05d}.jpg',0) for k in range(1,N+1)]
def mask():
    m=np.zeros((H,W),np.uint8); m[40:1880,20:1060]=255; cv2.fillPoly(m,[np.array([[330,470],[700,470],[760,800],[1080,1250],[1080,1640],[20,1680],[20,1180],[240,860]])],0); return m
def one(ks):
    S=cv2.SIFT_create(2500,contrastThreshold=.015); m=mask(); rd=lambda k:cv2.imread(f'web/o/trib/{k+1:05d}.jpg',0); kr,dr=S.detectAndCompute(rd(REF),m); B=cv2.BFMatcher(); O=[]
    for n in ks:
        k,d=S.detectAndCompute(rd(n),m); M=[p for p,q in B.knnMatch(d,dr,k=2) if p.distance<.72*q.distance]; a=np.float32([k[p.queryIdx].pt for p in M]); b=np.float32([kr[p.trainIdx].pt for p in M]); s=np.abs(a-b).max(1)<220; a,b=a[s],b[s]
        T,i=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2.5,maxIters=3000,confidence=.999); i=i.ravel()==1; e=np.linalg.norm(a[i]@T[:,:2].T+T[:,2]-b[i],axis=1); O.append((n,T,[len(a),i.sum(),(b[i][:,1]<1000).sum(),np.median(e)]))
    return O
def est():
    from multiprocessing import Pool
    with Pool(4) as p: O=sorted(sum(p.map(one,[list(range(j,min(N,j+15))) for j in range(0,N,15)],chunksize=1),[]),key=lambda o:o[0])
    return np.array([o[1] for o in O]),np.array([o[2] for o in O])
if __name__=='__main__':
    A,Q=est(); np.savez('nv/lock.npz',A=A,Q=Q)
    c=np.array([540,960]); P=np.array([[*(T[:,:2]@c+T[:,2]-c),np.degrees(np.arctan2(T[1,0],T[0,0])),np.hypot(T[0,0],T[1,0])] for T in A])
    print('pontos',Q[:,0].min(),'bons',Q[:,1].min(),'parede',Q[:,2].min(),'erro px',Q[:,3].max().round(2)); print('min',P.min(0).round(3),'max',P.max(0).round(3))
    for k in range(0,N,15): print(k,P[k].round(3),Q[k].round(2))
