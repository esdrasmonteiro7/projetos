# rastreio do plano da parede: homografia quadro 0..602 -> referência
import cv2,numpy as np,json
N=603; g=lambda i:cv2.cvtColor(cv2.imread(f'stage/f/{i:05d}.jpg'),cv2.COLOR_BGR2GRAY)
fc=np.array(json.load(open('work/face.json'))); fy=np.interp(np.arange(N),fc[:,0],fc[:,2]); fx=np.interp(np.arange(N),fc[:,0],fc[:,1]); fw=np.interp(np.arange(N),fc[:,0],fc[:,3])
cl=cv2.createCLAHE(4,(8,8)); prev=cl.apply(g(0)); 
def msk(i):
    m=np.zeros((1920,1080),'u1'); yb=int(fy[i]-120); m[30:yb]=255; return m      # parede + madeira + borda da TV, acima da cabeça
def feats(im,i,old):
    m=msk(i)
    for p in old: cv2.circle(m,(int(p[0]),int(p[1])),14,0,-1)
    p=cv2.goodFeaturesToTrack(im,260-len(old),.004,14,mask=m,blockSize=9); return np.zeros((0,2),'f4') if p is None else p[:,0]
pts=feats(prev,0,[]); H=[np.eye(3)]; ref=pts.copy()   # ref = posição no quadro 0
R=[]
for i in range(1,N):
    im=cl.apply(g(i)); q,st,_=cv2.calcOpticalFlowPyrLK(prev,im,pts[:,None].astype('f4'),None,winSize=(31,31),maxLevel=4); b,s2,_=cv2.calcOpticalFlowPyrLK(im,prev,q,None,winSize=(31,31),maxLevel=4)
    ok=(st[:,0]==1)&(s2[:,0]==1)&(np.abs(b[:,0]-pts).max(1)<.7)&(q[:,0,1]>5)&(q[:,0,1]<fy[i]-60)&(q[:,0,0]>4)&(q[:,0,0]<1076)
    q=q[ok,0]; r=ref[ok]
    A,inl=cv2.estimateAffine2D(r,q,method=cv2.RANSAC,ransacReprojThreshold=2.2,maxIters=4000,confidence=.999)
    inl=inl[:,0]==1; e=np.abs((r[inl]@A[:,:2].T+A[:,2])-q[inl]).mean(); R.append((inl.sum(),len(q),e)); H.append(np.vstack([A,[0,0,1]]))
    pts=q[inl]; ref=r[inl]
    if len(pts)<170:
        n=feats(im,i,pts); Ai=np.linalg.inv(H[-1]); ref=np.vstack([ref,n@Ai[:2,:2].T+Ai[:2,2]]).astype('f4'); pts=np.vstack([pts,n]).astype('f4')
    prev=im
R=np.array(R); print('inliers min/med',R[:,0].min(),np.median(R[:,0]),'erro max',R[:,2].max().round(2))
H=np.array(H); from scipy.ndimage import gaussian_filter1d
Hs=gaussian_filter1d(H,.8,axis=0); np.save('work/wall.npy',Hs); json.dump([[round(float(v),5) for v in (h[0,0],h[1,0],h[0,1],h[1,1],h[0,2],h[1,2])] for h in Hs],open('stage/a/wall.json','w'))
print(Hs[::100,:2].round(3).tolist())
# conferência: grade colada na parede
S=[]
for i in [0,120,240,360,480,600]:
    im=cv2.imread(f'stage/f/{i:05d}.jpg'); 
    for (x,y) in [(150,150),(850,120),(850,380),(150,430)]:
        p=Hs[i]@[x,y,1]; cv2.circle(im,(int(p[0]),int(p[1])),12,(0,255,255),-1)
    c=[tuple(map(int,(Hs[i]@[x,y,1])[:2])) for x,y in [(150,150),(850,120),(850,380),(150,430)]]
    for a in range(4): cv2.line(im,c[a],c[(a+1)%4],(0,255,0),4)
    S.append(cv2.resize(im[:1000],(420,389)))
cv2.imwrite('work/wall.jpg',np.vstack([np.hstack(S[:3]),np.hstack(S[3:])]))
