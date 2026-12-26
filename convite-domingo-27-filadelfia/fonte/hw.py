"""Centre line of a monoline script, ordered as a pen would draw it -> polylines (JSON)."""
import numpy as np,cv2,json,sys
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
f=TTFont('v2/fonts/sacramento/package/files/sacramento-latin-400-normal.woff2'); f.flavor=None; f.save('v2/fonts/sac.ttf'); g=ImageFont.truetype('v2/fonts/sac.ttf',620)
def thin(b):
    b=b.astype(np.uint8)
    while 1:
        n0=b.sum()
        for s in (0,1):
            p=np.pad(b,1); P=[p[:-2,1:-1],p[:-2,2:],p[1:-1,2:],p[2:,2:],p[2:,1:-1],p[2:,:-2],p[1:-1,:-2],p[:-2,:-2]]
            N=sum(P); A=sum((P[i]==0)&(P[(i+1)%8]==1) for i in range(8)); c=(P[0]*P[2]*P[4]==0)&(P[2]*P[4]*P[6]==0) if s==0 else (P[0]*P[2]*P[6]==0)&(P[0]*P[4]*P[6]==0)
            b=b&~((b==1)&(N>=2)&(N<=6)&(A==1)&c).astype(np.uint8)&1
        if b.sum()==n0: return b
def word(t):
    im=Image.new('L',(1900,1100),0); ImageDraw.Draw(im).text((160,120),t,255,font=g); a=np.array(im)>127; return a,thin(a)
if __name__=='__main__':
    O=[]
    for t in ('Feliz','Natal'):
        a,k=word(t); n,l,s,_=cv2.connectedComponentsWithStats(k,connectivity=8); nb=cv2.filter2D(k,-1,np.ones((3,3)))*k-k; print(t,'comp',n-1,s[1:,:].tolist()); e=np.argwhere((nb==1)); j=np.argwhere(nb>=3)
        v=np.dstack([a*90]*3).astype(np.uint8); v[k>0]=(255,255,255)
        for y,x in e: cv2.circle(v,(x,y),9,(0,255,255),2); cv2.putText(v,f'{x},{y}',(x+8,y-8),0,.6,(0,255,255),1)
        for y,x in j: cv2.circle(v,(x,y),3,(0,0,255),-1)
        O.append(v[60:980])
    cv2.imwrite('v2/ref/sk.png',np.hstack(O))
