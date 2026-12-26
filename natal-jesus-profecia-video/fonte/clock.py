"""Remove the red LED wall clock: seed point is carried by the camera path, LED pixels are painted down to the speaker-box black."""
import sys,glob,os,numpy as np,cv2,math
B='/tmp/claude-0/s/022344465490/scratchpad'
SEED=dict(c1=(30,800,952,230),c3=(30,987,1008,230),e1=(20,339,965,120),e2=(20,416,931,80))
for id in sys.argv[1:] or SEED:
    d=f'{B}/shots/{id}'
    if os.path.exists(d+'/noclock') and os.path.getmtime(d+'/noclock')>os.path.getmtime(d+'/sig'): print(id,'done'); continue
    k0,x0,y0,w=SEED[id]; F=sorted(glob.glob(d+'/?????.jpg')); P=np.load(d+'/path.npy'); hit=0; c=np.array([540,960.])
    def pos(i,xy,k):
        e=P[i]-P[k]; v=np.array(xy)-c; a=e[2]; return math.exp(e[3])*np.array([math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]])+c+e[:2]*4
    for rng in(range(k0-1,len(F)),range(k0-2,-1,-1)):
        ref=(k0-1,(x0,y0))
        for i in rng:
            p=pos(i,ref[1],ref[0]); im=cv2.imread(F[i]); X0,Y0=int(max(0,p[0]-w)),int(max(0,p[1]-w*.75)); X1,Y1=int(min(1080,p[0]+w)),int(min(1920,p[1]+w*.75))
            if X1-X0<8 or Y1-Y0<8: continue
            r=im[Y0:Y1,X0:X1].astype(np.float32); m=((r[...,2]>2.1*np.maximum(r[...,1],r[...,0]))&(r[...,2]>85)).astype(np.uint8); pk=r[...,2]*m
            m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); n,l,st,ce=cv2.connectedComponentsWithStats(m)
            if n<2: continue
            keep=np.zeros_like(m); 
            ok=[j for j in range(1,n) if st[j,4]>10 and st[j,3]<75 and pk[l==j].max()>150 and np.hypot(ce[j][0]+X0-p[0],ce[j][1]+Y0-p[1])<w*.80]
            if not ok: continue
            j0=min(ok,key=lambda j:np.hypot(ce[j][0]+X0-p[0],ce[j][1]+Y0-p[1])-min(st[j,4],400)*.1)
            for j in ok:
                if np.hypot(*(ce[j]-ce[j0]))<(95 if id=='e1' else 62): keep[l==j]=1
            if keep.sum()<30: continue
            ys,xs=np.nonzero(keep); q=(xs.mean()+X0,ys.mean()+Y0); ref=(i,(ref[1][0]*0+p[0]*.6+q[0]*.4,p[1]*.6+q[1]*.4)); hit+=1
            hull=cv2.convexHull(np.column_stack([xs,ys])); box=np.zeros_like(m); cv2.fillConvexPoly(box,hull,1); a=cv2.GaussianBlur(cv2.dilate(box,np.ones((11,11),np.uint8)).astype(np.float32),(0,0),3)[...,None]
            L=r.mean(2,keepdims=True); dark=np.array([20,23,24],np.float32)+np.minimum(L,40)*.12; red=np.clip(np.maximum((r[...,2:3]-r[...,1:2])/18,(L-34)/20),0,1); r=r*(1-a*red)+dark*a*red
            im[Y0:Y1,X0:X1]=np.clip(r,0,255); cv2.imwrite(F[i],im,[1,97])
    open(d+'/noclock','w').write('1'); print(id,len(F),hit)
