import cv2,numpy as np,sys
from multiprocessing import Pool
cv2.setNumThreads(1); A=np.load('nv/lock.npz')['A']; N=len(A); REF=150; X=lambda k:cv2.GaussianBlur(cv2.imread(f'web/o/trib/{k+1:05d}.jpg',0),(0,0),1.2)
Z=dict(wall=(150,60,930,480),desk=(100,1690,960,1850))   # x0,y0,x1,y1 in the reference frame
def go(ks):
    r=X(REF).astype(np.float32); O=[]
    for k in ks:
        f=cv2.warpAffine(X(k),A[k],(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32); o=[k]
        for n,(a,b,c,d) in Z.items():
            m=40; R=r[b:d,a:c]; best=None
            G=f[max(0,b-m):d+m,max(0,a-m):c+m]; q=cv2.matchTemplate(G,R,cv2.TM_CCOEFF_NORMED); _,v,_,(px,py)=cv2.minMaxLoc(q); dx,dy=px-(a-max(0,a-m)),py-(b-max(0,b-m)); W=np.float32([[1,0,dx],[0,1,dy]])
            try: cc,W=cv2.findTransformECC(R,f[b:d,a:c],W,cv2.MOTION_EUCLIDEAN,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-5),None,5)
            except cv2.error: cc=-1
            cx,cy=(c-a)/2,(d-b)/2; o+=[W[0,0]*cx+W[0,1]*cy+W[0,2]-cx,W[1,0]*cx+W[1,1]*cy+W[1,2]-cy,np.degrees(np.arctan2(W[1,0],W[0,0])),cc,v]
        O.append(o)
    return O
with Pool(4) as p: O=np.array(sorted(sum(p.map(go,[list(range(j,min(N,j+12))) for j in range(0,N,12)],chunksize=1),[])))
np.save('nv/wall.npy',O); print('parede dx',O[:,1].min().round(1),O[:,1].max().round(1),'dy',O[:,2].min().round(1),O[:,2].max().round(1),'cc',O[:,4].min().round(2)); print('mesa dx',O[:,6].min().round(1),O[:,6].max().round(1),'dy',O[:,7].min().round(1),O[:,7].max().round(1),'cc',O[:,9].min().round(2))
for k in range(0,N,15): print(k,O[k,1:].round(2))
