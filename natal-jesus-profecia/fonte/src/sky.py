import cv2,numpy as np
p=cv2.imread('layers/plate1x.png').astype(np.float32); H,W=p.shape[:2]; L,T=340,470
C=cv2.imread('layers/master_1200.png').astype(np.float32)
low=cv2.GaussianBlur(C,(0,0),70); hiC=C-cv2.GaussianBlur(C,(0,0),25)
Y=T+800
def patch(sx,xs,fade):  # sx: origem no master do detalhe
    global C
    w=xs.stop-xs.start; det=hiC[:Y,sx:sx+w][:, ::-1]
    new=low[:Y,xs]+det; a=fade[None,:,None]*np.clip((Y-60-np.arange(Y))/120,0,1)[:,None,None]
    C[:Y,xs]=C[:Y,xs]*(1-a)+new*a
n=L+10
patch(L+430,slice(L+W-10,L+W+L),np.clip(np.arange(n)/70,0,1))
patch(L+760,slice(0,L+10),np.clip((n-1-np.arange(n))/70,0,1))
C=C.clip(0,255).astype(np.uint8); cv2.imwrite('layers/master1x.png',C); print(C.shape)
cv2.imwrite('z/w.jpg',cv2.resize(C[T+290:T+1370],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
cv2.imwrite('z/v.jpg',cv2.resize(C[T+1576-1920:,L+100:L+1180],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
