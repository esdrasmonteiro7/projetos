import cv2,numpy as np
from multiprocessing import Pool
cv2.setNumThreads(1); C=dict(trib=(272,88,80,1.185,120),trib2=(157,112,80,1.12,70)); K=20
Z=dict(camera=(155,225,262,322,1),direita=(830,455,935,640,0),centro=(620,240,800,410,0),mesa=(160,1620,820,1690,1))   # reference coordinates
def one(q):
    i,ks=q; n,x0,y0,zm,r0=C[i]; G=lambda k:cv2.GaussianBlur(cv2.imread(f'web/f/{i}/{k:05d}.jpg',0),(0,0),1.2).astype(np.float32); r=G(r0); o=[]
    for k in ks:
        f=G(k); w=[k]
        for a,b,c,d,dyo in Z.values():
            a,c=(int((v-x0)*zm) for v in (a,c)); b,d=(int((v-y0)*zm) for v in (b,d)); ky=K if dyo else 0; s=f[b-ky:d+ky,a-K:c+K]; m=cv2.matchTemplate(s,r[b:d,a:c],cv2.TM_CCOEFF_NORMED); _,v,_,(x,y)=cv2.minMaxLoc(m); gx=gy=0
            if 0<x<m.shape[1]-1: g=m[y,x-1:x+2]; gx=(g[0]-g[2])/(2*(g[0]-2*g[1]+g[2]))
            if 0<y<m.shape[0]-1: g=m[y-1:y+2,x]; gy=(g[0]-g[2])/(2*(g[0]-2*g[1]+g[2]))
            w+=[x+gx-K,y+gy-ky,v]
        o.append(w)
    return o
if __name__=='__main__':
    for i in C:
        with Pool(4) as P: M=np.array(sorted(sum(P.map(one,[(i,list(range(j,min(C[i][0]+1,j+20)))) for j in range(1,C[i][0]+1,20)]),[])))
        for j,z in enumerate(Z): x,y,v=M[:,1+3*j],M[:,2+3*j],M[:,3+3*j]; d=np.hypot(np.diff(x),np.diff(y)); print(i,z,'pulo med %.2f p99 %.2f max %.2f'%(np.median(d),np.percentile(d,99),d.max()),'| faixa x %.1f y %.1f'%(np.ptp(x),np.ptp(y)),'cc %.2f'%v.min())
