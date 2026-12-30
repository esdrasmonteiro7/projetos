# the loose sheet at the bottom-left corner distracts: cover it with table texture taken from just beside it
import cv2,numpy as np,sys,glob
k,n=int(sys.argv[1]),int(sys.argv[2])
for f in sorted(glob.glob('web/p/*.jpg'))[k::n]:
    im=cv2.imread(f); 
    if im is None: continue
    roi=im[1560:,:330]; h=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV); m=((h[...,1]<62)&(h[...,2]>120)).astype(np.uint8); m[:, 260:]=0; N,l,st,_=cv2.connectedComponentsWithStats(m)
    if N<2 or st[1:,4].max()<800: continue
    m=(l==1+np.argmax(st[1:,4])).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))); w=int(np.where(m.any(0))[0].max())+8; dx=w+30; dy=int(-dx*.10)
    y0,y1=1560-40,1920; a=np.zeros((1920,1080),np.float32); a[1560:,:330]=m; a=cv2.GaussianBlur(a,(0,0),9)[y0:,:330]; yy=np.clip(np.arange(y0,y1)+dy,0,1919); src=im[yy][:,dx:dx+330].astype(np.float32); dst=im[y0:y1,:330].astype(np.float32)
    ring=(a>.02)&(a<.4); g=(dst[ring].mean(0)/src[ring].mean(0)) if ring.any() else 1.; im[y0:y1,:330]=(dst*(1-a[...,None])+np.clip(src*g,0,255)*a[...,None]+.5).astype(np.uint8); cv2.imwrite(f,im,[1,94])
