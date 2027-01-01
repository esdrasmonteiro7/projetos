import numpy as np, cv2
from PIL import Image
from pymatting import estimate_foreground_ml
S=3
a=np.asarray(Image.open('c1_m.png').convert('RGBA'))[...,3].astype(np.float32)/255
b=(a>.5).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b); b=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
near=cv2.dilate(b,np.ones((9,9),np.uint8)); a=a*near
np.save('a_net.npy',a)
img=cv2.imread('c1.png').astype(np.float64)/255
# sdf-ish suave: contorno sub-pixel em 3x
A=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
g=cv2.GaussianBlur(A,(0,0),S*1.5)
def ss(x,lo,hi): t=np.clip((x-lo)/(hi-lo),0,1); return t*t*(3-2*t)
body=ss(g,.50,.86)      # contrai ~0.5 px: tira a borda clara
# fios do topo da cabeca: borda mais macia
yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]/S
hair=ss(g,.34,.90)
w=np.clip((235-yy)/40,0,1)
al=body*(1-w)+hair*w
# cor de primeiro plano sem contaminacao do fundo
alS=cv2.resize(al,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float64)
F=estimate_foreground_ml(img,alS)
F3=cv2.resize(F,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4).clip(0,1)
np.save('al3.npy',al.astype(np.float32)); np.save('F3.npy',F3.astype(np.float32))
o=[]
for c in ((190,70,20),(248,240,235)):
    C=np.array(c)/255; r=F3*al[...,None]+C*(1-al[...,None])
    o.append((r[60*S:420*S,170*S:560*S]*255).clip(0,255).astype(np.uint8))
cv2.imwrite('chk.png',cv2.resize(np.hstack(o),None,fx=.85,fy=.85,interpolation=cv2.INTER_AREA))
