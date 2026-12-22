import cv2,numpy as np
exec(open('src/clean.py').read().split('# --- texto')[0])
p=cv2.imread('layers/plate_raw.png')
k=np.zeros((H,W),np.uint8); k[262:420,130:430]=255
p=region(p,k,0,60,700,700)
cv2.imwrite('layers/plate1x.png',p)
old=cv2.imread('layers/master1x.png')  # topo ja estendido
L,T=340,470
C=cv2.copyMakeBorder(p,T,0,L,L,cv2.BORDER_REFLECT_101)
C[:T,L:L+W]=old[:T,L:L+W]
C[:T]=cv2.copyMakeBorder(C[:T,L:L+W],0,0,L,L,cv2.BORDER_REFLECT_101)
base=C.copy(); outs=[]
for win,y0 in ((1000,800),(1200,860)):
    D=base.copy()
    for side in (0,1):
        M=np.zeros(C.shape[:2],np.uint8); xs=slice(0,L+8) if side==0 else slice(L+W-8,None)
        M[T+y0:,xs]=255
        x=0 if side==0 else C.shape[1]-win
        D=region(D,M,x,C.shape[0]-win,win,win)
    outs.append(D); cv2.imwrite(f'layers/master_{win}.png',D)
v=np.hstack([o[T+290:T+1370] for o in outs]); cv2.imwrite('z/ext.jpg',cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
cv2.imwrite('z/ext0.jpg',cv2.resize(base[T+290:T+1370],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
