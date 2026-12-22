# upscale 4x em tiles (com sobreposicao) -> salva 4x png
import cv2,numpy as np,onnxruntime as o,sys,time
inp,out=sys.argv[1],sys.argv[2]
im=cv2.imread(inp)[:,:,::-1].astype(np.float32)/255
so=o.SessionOptions(); so.intra_op_num_threads=4
s=o.InferenceSession('models/ultrasharp.onnx',so,providers=['CPUExecutionProvider'])
H,W=im.shape[:2]; T=192; P=16
O=np.zeros((H*4,W*4,3),np.float32); t=time.time()
for y in range(0,H,T):
  for x in range(0,W,T):
    y0,y1,x0,x1=max(0,y-P),min(H,y+T+P),max(0,x-P),min(W,x+T+P)
    r=s.run(None,{'input':im[y0:y1,x0:x1].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)
    ye,xe=min(H,y+T),min(W,x+T)
    O[y*4:ye*4,x*4:xe*4]=r[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]
  print(y,round(time.time()-t),flush=True)
F=int(sys.argv[3]) if len(sys.argv)>3 else 4; R=(O.clip(0,1)*255+.5).astype(np.uint8)[:,:,::-1]; cv2.imwrite(out,R if F==4 else cv2.resize(R,(W*F,H*F),interpolation=cv2.INTER_AREA))
