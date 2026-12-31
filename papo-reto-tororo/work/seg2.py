import cv2,numpy as np,json
from scipy import ndimage as nd
im=cv2.imread('../an/logo.png',-1); a=im[...,3]; rgb=im[...,:3].astype(np.float32)
V=rgb.max(2); mn=rgb.min(2); sat=V-mn
face=(V>205)&(sat>90)&(a>200)
face=nd.binary_opening(face,iterations=2)
lab,n=nd.label(face); ob=nd.find_objects(lab); sz=nd.sum(face,lab,range(1,n+1))
L=[(i+1,int(s),o) for i,(s,o) in enumerate(zip(sz,ob)) if s>900]
for i,s,o in sorted(L,key=lambda q:q[2][1].start): print(i,s,'x',o[1].start,o[1].stop,'y',o[0].start,o[0].stop)
vis=np.full(im.shape[:2]+(3,),40,np.uint8); rng=np.random.default_rng(3)
for i,s,o in L:
    vis[lab==i]=rng.integers(90,255,3); cv2.putText(vis,str(i),(o[1].start+20,o[0].start+40),0,.8,(255,255,255),2)
cv2.imwrite('seg.png',vis)
