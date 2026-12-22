import cv2,numpy as np,onnxruntime as o
s=None
def matte(bgr):
    global s
    if s is None: s=o.InferenceSession('models/birefnet.onnx',providers=['CPUExecutionProvider'])
    h,w=bgr.shape[:2]
    x=cv2.resize(bgr,(1024,1024),interpolation=cv2.INTER_AREA if w>1024 else cv2.INTER_CUBIC)[:,:,::-1].astype(np.float32)/255
    x=(x-[.485,.456,.406])/[.229,.224,.225]
    r=s.run(None,{'input_image':x.astype(np.float32).transpose(2,0,1)[None]})[0][0,0]
    if r.min()<0 or r.max()>1: r=1/(1+np.exp(-r))
    return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
if __name__=='__main__':
    im=cv2.imread('layers/src.png')
    a=matte(im[290:612,125:1165]); print(a.mean())
    cv2.imwrite('z/mt.png',(a*255).astype(np.uint8))
    b=matte(cv2.imread('layers/plate1x.png')); cv2.imwrite('layers/matte_manger.png',(b*255).astype(np.uint8))
    cv2.imwrite('z/mm.png',cv2.resize((b*255).astype(np.uint8),None,fx=.5,fy=.5))
