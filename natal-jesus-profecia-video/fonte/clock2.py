import sys,glob,numpy as np,cv2
B='/tmp/claude-0/s/022344465490/scratchpad'; SEED=dict(c1=(30,808,953),c3=(30,908,1012),e2=(20,416,931),c4=(60,990,1113))
for id in sys.argv[1:]:
    d=f'{B}/shots/{id}'; k0,x0,y0=SEED[id]; F=sorted(glob.glob(d+'/?????.jpg')); P=np.load(d+'/path.npy')[:,:2]*4; hit=0
    for rng in(range(k0-1,len(F)),range(k0-2,-1,-1)):
        p=np.array([x0,y0],float); last=k0-1; miss=0
        for i in rng:
            p=p+P[i]-P[last]; last=i; im=cv2.imread(F[i]); w=48+min(miss*4,40); X0,Y0=int(max(0,p[0]-w)),int(max(0,p[1]-34)); X1,Y1=int(min(1080,p[0]+w)),int(min(1920,p[1]+34))
            if X1-X0<10 or Y1-Y0<10: miss+=1; continue
            r=im[Y0:Y1,X0:X1].astype(np.float32); g=np.maximum(r[...,1],r[...,0]); m=(((r[...,2]-g>45)&(r[...,2]>1.6*g)) if id!='c4' else ((r[...,2]>185)&(r[...,2]>(1.8 if i<81 else 2.9)*g))).astype(np.uint8)
            if m.sum()<18: miss+=1; continue
            if id=='c4' and i>=81: m=cv2.dilate(m,np.ones((3,3),np.uint8)); im[Y0:Y1,X0:X1][m>0]=(24,24,26); cv2.imwrite(F[i],im,[1,97]); hit+=1; continue
            miss=0; hit+=1; ys,xs=np.nonzero(m); q=np.array([(xs.min()+xs.max())/2+X0,(ys.min()+ys.max())/2+Y0]); p=p*.35+q*.65
            box=np.zeros_like(m); cv2.fillConvexPoly(box,cv2.convexHull(np.column_stack([xs,ys])),1); a=cv2.GaussianBlur(cv2.dilate(box,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2)[...,None]
            L=r.mean(2,keepdims=True); red=np.clip(np.maximum((r[...,2:3]-g[...,None])/16,(L-34)/20),0,1); dark=np.array([20,23,24],np.float32)+np.minimum(L,40)*.12
            im[Y0:Y1,X0:X1]=np.clip(r*(1-a*red)+dark*a*red,0,255); cv2.imwrite(F[i],im,[1,97])
    open(d+'/noclock','w').write('1'); print(id,len(F),hit)
