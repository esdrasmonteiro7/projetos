"""60 little windows on the congregation: one atlas per frame; grid -> heart -> house, shortest total travel"""
import cv2,json,os,glob,sys,numpy as np
from scipy.optimize import linear_sum_assignment as lsa
from concurrent.futures import ProcessPoolExecutor
B='/tmp/claude-0/s/022344465490/scratchpad/v4/web/'; T=200; FR=135
# clip, start (30 fps), centre x,y and side of the crop (fractions of the width)
P=[('rost',20,.42,.72,.42),('rost',0,.72,.62,.40),('rost',40,.55,.60,.36),('sent',0,.62,.74,.46),('sent',30,.30,.64,.36),('sent',10,.55,.55,.34),('sent',50,.80,.60,.34),('cad',0,.30,.57,.36),('cad',20,.60,.60,.42),('cad',10,.80,.50,.32),('cad',0,.45,.47,.30),
   ('ora',20,.45,.72,.50),('ora',0,.66,.64,.32),('ora',40,.30,.58,.36),('ora',10,.55,.53,.30),('ora',60,.80,.60,.36),('pulp',0,.45,.55,.34),('pulp',0,.72,.60,.36),('pulp',0,.25,.55,.30),('pulp',0,.60,.48,.28),('lou',30,.35,.60,.40),('lou',0,.60,.62,.40),('lou',70,.60,.58,.40),('lou2',30,.40,.56,.40),('lou2',70,.30,.60,.40),('lou2',50,.75,.58,.40),
   ('frente',0,.35,.72,.44),('frente',20,.62,.76,.46),('frente',40,.45,.66,.34),('plat',0,.62,.78,.46),('plat',0,.30,.80,.40),('ig',40,.35,.50,.30),('ig',80,.80,.50,.30),('ig2',0,.75,.52,.30),('ig2',50,.20,.52,.30),('amp',60,.45,.52,.34),('amp',100,.30,.50,.30),('amp',0,.40,.50,.30),('larga',0,.55,.54,.30),('larga',50,.40,.54,.30),('larga',90,.60,.54,.30),('corr',60,.30,.49,.28),('corr',50,.72,.49,.28),('preg',0,.22,.53,.26),('preg',30,.80,.53,.26)]
R=np.random.default_rng(4)
def order():
    L=list(range(len(P))); L+= [int(x) for x in R.permutation(len(P))[:60-len(P)]]; best=None
    G=[(c,r) for r in range(10) for c in range(6)]
    for _ in range(400):                                                         # neighbours should not come from the same clip
        q=R.permutation(60); m=[P[L[i]][0] for i in q]; s=sum(m[r*6+c]==m[r*6+c+1] for r in range(10) for c in range(5))*2+sum(m[r*6+c]==m[(r+1)*6+c] for r in range(9) for c in range(6))*2
        if best is None or s<best[0]: best=(s,[L[i] for i in q])
    return best
def frame(j):
    cv2.setNumThreads(1); A=np.zeros((6*T,10*T,3),np.uint8); C={}
    for k,i in enumerate(json.load(open(B+'tiles.json'))['id']):
        c,s,x,y,w=P[i]; n=len(glob.glob(B+f's/{c}/*.jpg')) if c not in C else C[c]; C[c]=n; f=(s+j+(k*7%23))%(2*n-2); f=f if f<n else 2*n-2-f
        q=(c,f)
        if q not in C: C[q]=cv2.imread(B+f'f/{c}/{2*f+1:05d}.jpg',cv2.IMREAD_REDUCED_COLOR_2)
        im=C[q]; H,W=im.shape[:2]; w=int(w*W); a=int(np.clip(x*W-w/2,0,W-w)); b=int(np.clip(y*H-w/2,0,H-w)); t=cv2.resize(im[b:b+w,a:a+w],(T,T),interpolation=cv2.INTER_CUBIC); A[(k//10)*T:(k//10+1)*T,(k%10)*T:(k%10+1)*T]=t
    cv2.imwrite(B+f't/{j+1:04d}.jpg',A,[1,90])
if __name__=='__main__':
    s,ids=order(); print('vizinhos iguais',s)
    g=np.array([((c-2.5)*196,(r-4.5)*196) for r in range(10) for c in range(6)],float)
    rows=[(1,2,3,6,7,8),range(10),range(10),range(10),range(1,9),range(2,8),range(3,7),range(4,6)]; h=[((c-4.5)*100,(r-3.5)*100) for r,q in enumerate(rows) for c in q]; ex=[(0,60),(0,-60),(100,0),(-100,0)]; h=np.array(h+ex,float)
    o=[]; [o.extend(((c-r)*100,r*100) for c in range(2*r+1)) for r in range(5)]; o+=[((c-3)*100,(5+r)*100) for r in range(5) for c in range(7) if not(c==3 and r>=3)]; o+=[(300,100),(300,200)]; o=np.array(o,float)-[0,450]
    # grid -> heart
    c=((g[:,None]-h[None])**2).sum(2); a=lsa(c)[1]; H=h[a]; vis=[int(k<56) for k in a]; c=((H[:,None]-o[None])**2).sum(2); O=o[lsa(c)[1]]
    json.dump(dict(id=ids,g=g.tolist(),h=H.tolist(),v=vis,o=O.tolist()),open(B+'tiles.json','w')); os.makedirs(B+'t',exist_ok=True)
    with ProcessPoolExecutor(2) as e: list(e.map(frame,range(FR),chunksize=6))
    print(len(os.listdir(B+'t')))
