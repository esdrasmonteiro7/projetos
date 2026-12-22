"""cenario sem a manjedoura (para as cortinas da abertura)"""
import cv2,numpy as np,onnxruntime as o
OX,OY=340,470
m1=cv2.imread('layers/master1x.png'); H,W=m1.shape[:2]
g=cv2.imread('layers/a_manger.png',0); k=np.zeros((H,W),np.uint8); h,w=g.shape; h=min(h,H-OY); w=min(w,W-OX); k[OY:OY+h,OX:OX+w]=g[:h,:w]
mj=cv2.imread('layers/manjedoura.png',-1)[...,3]; mj=cv2.resize(mj,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); y,x=OY+735,OX+60; hh=min(mj.shape[0],H-y); k[y:y+hh,x:x+mj.shape[1]]=np.maximum(k[y:y+hh,x:x+mj.shape[1]],mj[:hh])
k=cv2.dilate((k>12).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))); k[y+hh-40:]=np.maximum(k[y+hh-40:],k[y+hh-60:y+hh-59])
s=o.InferenceSession('models/lama.onnx',providers=['CPUExecutionProvider'])
x0,y0,n=0,H-1500,None; c=m1[y0:H]; mk=k[y0:H]
a=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA); b=(cv2.resize(mk,(512,512),interpolation=cv2.INTER_AREA)>0).astype(np.float32)
r=s.run(None,{'image':(a[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None],'mask':b[None,None]})[0][0].transpose(1,2,0)
r=r*255 if r.max()<2 else r; r=cv2.resize(r[:,:,::-1].clip(0,255),(W,H-y0),interpolation=cv2.INTER_CUBIC)
f=cv2.GaussianBlur((mk>0).astype(np.float32),(0,0),6)[...,None]; f=np.maximum(f,0)
m2=cv2.imread('layers/master2x.png').astype(np.float32); F=np.zeros((H,W,1),np.float32); F[y0:]=f; Q=np.zeros((H,W,3),np.float32); Q[y0:]=r
F2=cv2.resize(F,(m2.shape[1],m2.shape[0]))[...,None]; Q2=cv2.resize(Q,(m2.shape[1],m2.shape[0]),interpolation=cv2.INTER_CUBIC)
F2=np.maximum(F2,(cv2.resize(cv2.erode(k,np.ones((9,9))),(m2.shape[1],m2.shape[0]))>0)[...,None])
rng=np.random.default_rng(2).normal(0,3.2,Q2.shape[:2])[...,None]
out=m2*(1-F2)+(Q2+rng)*F2; cv2.imwrite('layers/master2x_semmanj.png',out.clip(0,255).astype(np.uint8)); cv2.imwrite('z/sm.jpg',cv2.resize(np.hstack([m2,out]).clip(0,255).astype(np.uint8),None,fx=.25,fy=.25)); print(m2.shape,H,W)
