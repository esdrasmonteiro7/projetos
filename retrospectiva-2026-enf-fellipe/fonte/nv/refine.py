"""second pass: residual shifts of fixed details -> exact similarity for the wall and for the desk, iterated"""
import cv2,numpy as np,sys; sys.argv=['x']; sys.path.insert(0,'nv')
import apply as a
from multiprocessing import Pool
cv2.setNumThreads(1); K=14; R0=150; NF=320
# zones in reference coordinates: x0,y0,x1,y1, use dy?
ZW=[(560,96,800,185,1),(150,215,270,330,1),(560,60,800,175,1),(800,60,960,190,1),(110,520,215,760,0),(900,430,1000,640,0),(600,190,800,400,0),(330,190,520,400,0)]; ZD=[(100,1690,330,1850,1),(330,1690,560,1850,1),(560,1690,790,1850,1),(790,1690,960,1850,1)]
X=lambda k:cv2.imread(f'web/o/trib/{k+1:05d}.jpg',0).astype(np.float32)
def crop(f,M,z): x0,y0,x1,y1=z[0]-K,z[1]-K,z[2]+K,z[3]+K; T=M.copy(); T[:,2]=M@np.array([x0,y0,1.]); return cv2.GaussianBlur(cv2.warpAffine(f,T[:2],(x1-x0,y1-y0),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101),(0,0),1.1)
def sub(m):
    _,v,_,(x,y)=cv2.minMaxLoc(m); gx=gy=0.
    if 0<x<m.shape[1]-1 and 0<y<m.shape[0]-1: g=m[y-1:y+2,x-1:x+2]; gx=(g[1,0]-g[1,2])/(2*(g[1,0]-2*g[1,1]+g[1,2])); gy=(g[0,1]-g[2,1])/(2*(g[0,1]-2*g[1,1]+g[2,1]))
    return x+gx-K,y+gy-K,v
REF={n:[crop(X(R0),a.mp(R0,n,True),z)[K:-K,K:-K] for z in Z] for n,Z in (('wall',ZW),('desk',ZD))}
def fit(f,M,n,M0=None):
    Z=ZW if n=='wall' else ZD; tr=[]
    for it in range(7):
        S=[sub(cv2.matchTemplate(crop(f,M,z),r,cv2.TM_CCOEFF_NORMED)) for z,r in zip(Z,REF[n])]; rows=[];rhs=[];w=[]; c0=np.array([[(z[0]+z[2])/2,(z[1]+z[3])/2] for z in Z]); o=c0.mean(0)
        for (dx,dy,v),(cx,cy),z in zip(S,c0-o,Z):
            q=max(0,v-.9)*4; q*=float(all(2<=(M@np.array([X_,Y_,1.]))[0]<=1078 and 2<=(M@np.array([X_,Y_,1.]))[1]<=1918 for X_ in(z[0]-K,z[2]+K) for Y_ in(z[1]-K,z[3]+K))) ; rows.append([1,0,-cy,cx]); rhs.append(dx); w.append(q)
            if z[4]: rows.append([0,1,cx,cy]); rhs.append(dy); w.append(q)
        G,b,w=np.array(rows),np.array(rhs),np.array(w); tr.append(np.abs(b).max()); p=np.zeros(4)
        for _ in range(4): r=np.abs(G@p-b); ww=w/(1+(r/.5)**2); p=np.linalg.solve(G.T@(G*ww[:,None])+np.diag([1e-6,1e-6,30,30]),G.T@(ww*b))
        C=np.array([[1+p[3],-p[2],0],[p[2],1+p[3],0],[0,0,1.]]); C[:2,2]=o+p[:2]-C[:2,:2]@o; M=M@C
        if np.abs(p[:2]).max()<.02 and np.abs(p[2:]).max()*400<.03: break
    return M,[x for s in S for x in s],tr[0],np.median(np.abs(G@p*0+b))
def one(ks): 
    o=[]
    for k in ks: f=X(k); W=fit(f,a.mp(k,'wall',True),'wall'); D=fit(f,a.mp(k,'desk',True),'desk'); o.append((k,W[0],D[0],W[1],D[1],W[2],D[2],W[3],D[3]))
    return o
if __name__=='__main__':
    with Pool(4) as P: O=sorted(sum(P.map(one,[list(range(j,min(NF,j+16))) for j in range(0,NF,16)],chunksize=1),[]),key=lambda q:q[0])
    np.savez('nv/ref.npz',SW=np.array([q[3] for q in O]).reshape(NF,-1,3),SD=np.array([q[4] for q in O]).reshape(NF,-1,3),W=np.array([q[1] for q in O]),D=np.array([q[2] for q in O])); SW=np.array([q[3] for q in O]).reshape(NF,-1,3); SD=np.array([q[4] for q in O]).reshape(NF,-1,3)
    print('antes: parede max',max(q[5] for q in O),'mesa',max(q[6] for q in O))
    for n,S,Z in (('parede',SW,ZW),('mesa',SD,ZD)):
        for i,z in enumerate(Z): print(n,z[:2],'|dx| med %.2f max %.2f'%(np.median(abs(S[:,i,0])),abs(S[:,i,0]).max()),'|dy| med %.2f max %.2f'%(np.median(abs(S[:,i,1])),abs(S[:,i,1]).max()),'cc %.2f'%S[:,i,2].min())
    print('REFINADO')
