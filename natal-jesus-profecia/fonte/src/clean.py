import cv2,numpy as np,onnxruntime as o
im=cv2.imread('/root/.claude/uploads/ea03c7a1-ee40-5390-8f4b-961b08f2106b/afd8d7b0-image.jpg')[:,10:]
cv2.imwrite('layers/src.png',im)
H,W=im.shape[:2]
s=o.InferenceSession('models/lama.onnx',providers=['CPUExecutionProvider'])
def lama(img,m):
    r=s.run(None,{'image':(img[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None],'mask':(m>0).astype(np.float32)[None,None]})[0][0]
    r=r.transpose(1,2,0)
    if r.max()<2: r=r*255
    return r.clip(0,255).astype(np.uint8)[:,:,::-1]
def region(img,mask,x,y,w,h):
    """inpaint de uma janela qualquer, reamostrada p/ 512"""
    c=cv2.resize(img[y:y+h,x:x+w],(512,512),interpolation=cv2.INTER_AREA)
    m=cv2.resize(mask[y:y+h,x:x+w],(512,512),interpolation=cv2.INTER_NEAREST)
    r=cv2.resize(lama(c,m),(w,h),interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur((mask[y:y+h,x:x+w]>0).astype(np.float32),(0,0),2.0)[...,None]
    a=np.maximum(a,(mask[y:y+h,x:x+w]>0)[...,None])
    out=img.copy(); out[y:y+h,x:x+w]=(r*a+img[y:y+h,x:x+w]*(1-a)).astype(np.uint8); return out
# --- texto do rodape: branco pouco saturado
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); mn=im.min(2)
m=np.zeros((H,W),np.uint8)
t=((mn>118)).astype(np.uint8)*255
m[1395:1530,225:1065]=t[1395:1530,225:1065]
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
p=im.copy()
for x in (200,560,W-512-0): p=region(p,m*(1),x,1064,512,512); m2=m.copy(); 
cv2.imwrite('layers/mask_foot.png',m)
# --- ceu: logos, estrela, datas, titulo
k=np.zeros((H,W),np.uint8)
for a,b,c,d in [(15,0,185,130),(1150,5,1262,145),(350,295,945,330),(135,322,1160,610),(185,605,1165,668),(395,0,890,305)]: k[b:d,a:c]=255
p=region(p,k,0,0,W,860)
cv2.imwrite('layers/plate_raw.png',p); cv2.imwrite('layers/mask_sky.png',k)
