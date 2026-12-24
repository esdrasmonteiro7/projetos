import cv2, numpy as np
from scipy.ndimage import map_coordinates, distance_transform_edt
P={
'agua':(7.2,[(35,70),(682,33)],[(684,92),(670,160),(664,210),(655,245),(663,300),(669,400),(676,500),(682,600),(684,660),(697,730),(715,800),(733,862)],[(734,898),(85,940)],[(85,900),(98,830),(110,760),(112,700),(106,650),(103,560),(97,470),(92,400),(85,300),(88,270),(77,240),(60,190),(45,130),(36,100)]),
'crak':(10.5,[(128,33),(796,73)],[(796,110),(780,155),(765,205),(754,245),(740,300),(741,330),(735,420),(728,510),(722,600),(711,712),(711,740),(722,790),(735,850),(747,905)],[(743,943),(78,900)],[(80,870),(95,810),(120,750),(137,690),(138,600),(141,500),(148,400),(150,300),(160,250),(150,200),(138,130),(126,75)]),
'doce':(13.8,[(16,85),(712,41)],[(711,82),(700,130),(688,185),(668,240),(655,300),(660,330),(668,400),(678,500),(688,590),(687,650),(691,705),(708,745),(725,800),(748,850)],[(770,901),(50,944)],[(50,905),(65,850),(88,780),(102,740),(100,650),(102,610),(95,540),(88,450),(85,400),(92,345),(78,290),(62,240),(55,190),(35,150),(18,115)]),
'aman':(17.1,[(122,43),(808,86)],[(806,125),(785,175),(760,245),(738,300),(728,340),(724,420),(722,530),(716,640),(706,740),(718,780),(728,820),(748,880)],[(764,948),(55,904)],[(60,880),(85,830),(110,765),(122,735),(132,690),(134,620),(138,560),(148,450),(152,400),(158,310),(150,250),(146,190),(130,140),(120,90)]),
'pali':(20.4,[(34,75),(679,37)],[(681,80),(668,150),(655,240),(658,300),(665,400),(672,520),(680,600),(682,655),(690,700),(705,770),(725,850),(733,878)],[(733,906),(84,945)],[(84,905),(97,840),(106,770),(104,690),(100,600),(94,500),(88,400),(80,300),(80,270),(65,200),(45,130),(35,100)]),
'rosq':(23.7,[(141,38),(784,75)],[(783,125),(768,180),(750,230),(735,290),(733,330),(727,430),(720,530),(714,640),(706,715),(712,780),(722,850),(733,905)],[(732,945),(88,906)],[(92,870),(115,790),(140,720),(145,690),(143,640),(145,560),(153,450),(158,370),(163,280),(158,220),(148,150),(140,80)]),
}
def resample(p,step=3):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    n=max(4,int(d[-1]/step)); s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
def refine(lab,p,rng=9,lam=2.2,mu=0.035):
    q=resample(p); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nrm=np.c_[t[:,1],-t[:,0]]   # p/ fora (sentido horário em y p/ baixo)
    offs=np.arange(-rng,rng+.1,.5)
    def s(o):
        x=q[:,0,None]+nrm[:,0,None]*o[None]; y=q[:,1,None]+nrm[:,1,None]*o[None]
        return np.stack([map_coordinates(lab[...,k],[y,x],order=1,mode='nearest') for k in range(3)],-1)
    ins=(s(offs-1.5)+s(offs-3))/2; out=(s(offs+1.5)+s(offs+3))/2
    g=np.linalg.norm(ins-out,axis=-1); g=np.minimum(g,60)/60*10
    c=-g+mu*offs[None]**2; n,m=c.shape; D=c.copy(); B=np.zeros((n,m),int); pen=lam*(offs[:,None]-offs[None])**2
    for i in range(1,n):
        z=D[i-1][None]+pen; B[i]=z.argmin(1); D[i]+=z.min(1)
    k=D[-1].argmin(); path=[k]
    for i in range(n-1,0,-1): k=B[i][k]; path.append(k)
    o=offs[np.array(path[::-1])]; o=np.convolve(np.pad(o,3,'edge'),np.ones(7)/7,'valid')
    return q+nrm*o[:,None]
def isect(a,b,c,d):
    A=np.array([b-a,-(d-c)]).T; s=np.linalg.solve(A,c-a); return a+(b-a)*s[0]
sheet=[]
for n,(t,top,right,bot,left) in P.items():
    im=cv2.imread(f'fr/p_{t}.png')[420:1400,130:950]
    lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB); lab=cv2.GaussianBlur(lab,(0,0),.8)
    sides=[top,[top[-1]]+right+[bot[0]],bot,[bot[-1]]+left+[top[0]]]
    R=[refine(lab,s)[3:-3] for s in sides]
    poly=[]
    for i,r in enumerate(R):
        nx=R[(i+1)%4]; poly+=list(r)
        try:
            c=isect(r[-6],r[-1],nx[0],nx[5])
            if np.linalg.norm(c-r[-1])<26: poly.append(c)
        except np.linalg.LinAlgError: pass
    poly=np.array(poly); S=8
    m=np.zeros((980*4,820*4),np.uint8); cv2.fillPoly(m,[np.round((poly+.5)*4*16).astype(int)],255,cv2.LINE_AA,4)
    m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))          # entra ~1 px
    a=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(820,980),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    core=a>.999; core=cv2.erode(core.astype(np.uint8),np.ones((5,5)))>0             # descontamina borda: cor do miolo mais próximo
    _,(iy,ix)=distance_transform_edt(~core,return_indices=True)
    far=im[iy,ix].astype(np.float32); w=np.clip(distance_transform_edt(a>.02)/3.5,0,1)[...,None]
    rgb=im*w+far*(1-w)
    out=np.dstack([rgb,a*255]).round().astype(np.uint8)
    ys,xs=np.where(a>.01); out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(f'proj/assets/{n}.png',out); print(n,out.shape)
    for bg in((14,16,60),(225,240,250)):
        o=np.zeros((960,800,3),np.float32)+bg; h,w2=out.shape[:2]; al=out[...,3:]/255.; o[10:10+h,10:10+w2]=o[10:10+h,10:10+w2]*(1-al)+out[...,:3]*al; sheet.append(o)
cv2.imwrite('fr/cut.png',np.vstack([np.hstack(sheet[0::2]),np.hstack(sheet[1::2])]).astype(np.uint8))
