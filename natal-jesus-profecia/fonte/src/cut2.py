import cv2,numpy as np
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
m=cv2.imread('layers/master2x.png'); H,W=1576,1280; p=m[940:940+2*H,680:680+2*W]
a=cv2.resize(cv2.imread('layers/a_manger.png',0),(2*W,2*H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
cr=cv2.imread('layers/a_crown.png',0).astype(np.float32)/255
z=a[1470:1930,820:1720]; k=np.clip((1860-np.arange(1470,1930))/50,0,1)[:,None]; a[1470:1930,820:1720]=z*(1-k)+cr*k
a=sm(a,.12,.9); rgba=np.dstack([p,(a*255).astype(np.uint8)])
cv2.imwrite('layers/manjedoura.png',rgba[1440:3080,120:2480])
n=rgba[1470:2260,120:2480].astype(np.float32); h,w=n.shape[:2]; yy=np.arange(h,dtype=np.float32)[:,None]/2; xx=np.abs(np.arange(w)-1180)/1180.
n[...,3]*=1-sm(yy+np.zeros((h,w),np.float32)-sm(xx,.30,.62)[None]*62,262,332); cv2.imwrite('layers/ninho.png',n.astype(np.uint8))
c=rgba[1470:1930,820:1720].copy(); c[...,3]=(sm(cr,.12,.9)*255).astype(np.uint8); cv2.imwrite('layers/coroa.png',c)
