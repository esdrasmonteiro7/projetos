import cv2,numpy as np,sys
sys.path.insert(0,'src'); import bire
p=cv2.imread('layers/plate1x.png')
# coroa sozinha (cartaz x 420-870 / y 740-960)
c=cv2.resize(p[735:965,410:860],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); a=bire.matte(c); print(a.mean(),flush=True)
cv2.imwrite('layers/a_crown.png',(a*255).astype(np.uint8))
b=bire.matte(p[640:,:]); full=np.zeros(p.shape[:2],np.uint8); full[640:]=(b*255).astype(np.uint8); print(b.mean(),flush=True)
cv2.imwrite('layers/a_manger.png',full)
cv2.imwrite('z/am.jpg',np.hstack([cv2.resize(full,None,fx=.5,fy=.5),cv2.resize(cv2.copyMakeBorder((a*255).astype(np.uint8),0,1576-460,0,0,cv2.BORDER_CONSTANT),None,fx=.5,fy=.5)]))
