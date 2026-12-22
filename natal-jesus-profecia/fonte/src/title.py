import cv2,numpy as np,sys
sys.path.insert(0,'src'); import bire
t=cv2.imread('layers/t4.png'); H,W=t.shape[:2]   # 4240x1568, origem no cartaz (x=120,y=284)
h2=cv2.resize(t,(W//2,H//2),interpolation=cv2.INTER_AREA)
# janelas de ~800px cobrindo cada par de letras, media ponderada
top,bot=60,660; A=np.zeros((H//2,W//2),np.float32); Wg=A.copy()
for x0 in (0,440,880,1320):
    x1=min(W//2,x0+800); c=h2[top:bot,x0:x1]; a=bire.matte(c)
    w=np.minimum(np.arange(x1-x0)+1,(x1-x0)-np.arange(x1-x0)).astype(np.float32)
    if x0==0: w[:400]=400
    if x1==W//2: w[-400:]=400
    A[top:bot,x0:x1]+=a*w; Wg[top:bot,x0:x1]+=w
    print(x0,a.mean(),flush=True)
np.save('layers/title_alpha_raw.npy',A/np.maximum(Wg,1e-6))
cv2.imwrite('z/ta.png',(255*A/np.maximum(Wg,1e-6)).astype(np.uint8))
