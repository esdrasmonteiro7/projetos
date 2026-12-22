"""video ficticio (plateia/palco desfocado) so para demonstrar a abertura"""
import sys; sys.path.insert(0,'src')
from engine import *
W,H=map(int,sys.argv[1:3]); N=312; w,h=W//2,H//2; r=np.random.default_rng(5); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); m=min(w,h)
base=np.exp(-((yy/h-.30)/.34)**2)[...,None]*np.float32([.34,.13,.20])+np.exp(-((yy/h-.75)/.3)**2)[...,None]*np.float32([.05,.08,.16])
BK=[(r.uniform(0,w),r.beta(2,3)*h,r.uniform(.02,.075)*m,r.choice(4),r.uniform(0,TAU),r.uniform(.12,.5),r.uniform(-14,14)) for _ in range(70)]
COR=[np.float32(c) for c in ((.25,.62,1.),(.75,.35,.62),(.30,.45,.95),(.9,.6,.35))]
gente=np.zeros((h,w),np.float32)
for i in range(int(w/m*16)): x=r.uniform(0,w); R=m*r.uniform(.045,.065); y=h*.93-r.uniform(0,.07)*h; cv2.circle(gente,(int(x),int(y)),int(R),1,-1); cv2.ellipse(gente,(int(x),int(y+R*3.0)),(int(R*2.1),int(R*2.2)),0,0,360,1,-1)
gente=cv2.GaussianBlur(gente,(0,0),m*.008)[...,None]
def f(i):
    t=i/30; o=base.copy()
    for k in range(5): a=.5*math.sin(t*.5+k*1.3)+(k-2)*.32; d=np.abs((xx-w*(.5+(k-2)*.2))-(yy)*a)/(m*.03+yy*.10); o+=(np.exp(-d*d)*np.exp(-yy/h*1.7)*.24)[...,None]*COR[k%4]
    for x,y,R,c,p,b,v in BK:
        X=x+v*t; n=int(R)+3; x0,x1,y0,y1=max(int(X)-n,0),min(int(X)+n,w),max(int(y)-n,0),min(int(y)+n,h)
        if x1>x0 and y1>y0: o[y0:y1,x0:x1]+=(np.clip((R-np.hypot(xx[y0:y1,x0:x1]-X,yy[y0:y1,x0:x1]-y))/2+.5,0,1)*b*(.6+.4*math.sin(t*1.7+p))*.5)[...,None]*COR[c]
    o=o*(1-gente*.93)+gente*np.float32([.035,.018,.022]); return to8(cv2.resize(o.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),i)
render(f,range(N),W,H,sys.argv[3],enc=X264(18),procs=1)
