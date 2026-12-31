# backdrops without the tree: his own curtain, softened (claro) and a midnight stage (noite)
import cv2,numpy as np
F=[cv2.imread(f'src/p/{i:05d}.jpg') for i in (30,200,640,1010,1240)]; m=np.median(np.stack(F),0).astype(np.uint8)
c=m[60:900,700:1070].astype(np.float32); c=cv2.GaussianBlur(c,(0,0),6); c=np.hstack([c[:,::-1],c,c[:,::-1]]); c=c.mean(0,keepdims=True).repeat(64,0); c=cv2.resize(c,(1080,1920),interpolation=cv2.INTER_CUBIC)
c=cv2.GaussianBlur(c,(0,0),16); mu=c.mean((0,1)); c=mu+(c-mu)*.55; y,x=np.mgrid[0:1920,0:1080].astype(np.float32); r=np.hypot((x-560)/900,(y-640)/1250); v=np.clip(1.22-.62*r**1.5,.35,1.25)[...,None]; t=np.array([.99,1.,1.02],np.float32)
o=np.clip(c/mu.mean()*176*v*t+np.random.default_rng(1).normal(0,1.1,(1920,1080,1)),0,255); cv2.imwrite('web/img/claro.jpg',o.astype(np.uint8),[1,93])
g=lambda cx,cy,rx,ry,p=1.:np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2)**p)[...,None]
n=np.array([24,9,6],np.float32)+g(540,640,560,700)*np.array([104,46,24])+g(900,260,460,460)*np.array([14,44,86])*.9+g(150,1050,420,620)*np.array([74,30,52])*.42; fold=(c.mean(2)/c.mean())[...,None]; n=n*(1+(fold-1)*.8)*np.clip(1.08-.42*((y-500)/1420).clip(0,1)[...,None],0,2)+np.random.default_rng(2).normal(0,1.2,(1920,1080,1)); cv2.imwrite('web/img/noite.jpg',np.clip(n,0,255).astype(np.uint8),[1,94])
