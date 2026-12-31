# matte + depth, only for the frames where the pastor is on screen
import sys,os,numpy as np,cv2,onnxruntime as ort
B='/tmp/claude-0/s/022344465490/scratchpad'; k,n=int(sys.argv[1]),int(sys.argv[2]); cv2.setNumThreads(1)
q=ort.SessionOptions(); q.intra_op_num_threads=1; q.log_severity_level=3
S=ort.InferenceSession(B+'/eng/modnet.onnx',q,providers=['CPUExecutionProvider']); D=ort.InferenceSession(B+'/v2/dl/depth.onnx',q,providers=['CPUExecutionProvider']); M=np.array([.485,.456,.406],np.float32); V=np.array([.229,.224,.225],np.float32)
F=[*range(1,301),*range(562,686),*range(930,1269)]
if __name__=='__main__':
    for i in F[k::n]:
        o=f'src/pd/{i:05d}.png'
        if os.path.exists(o): continue
        im=cv2.cvtColor(cv2.imread(f'src/p/{i:05d}.jpg'),cv2.COLOR_BGR2RGB); x=cv2.resize(im,(384,672),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1
        a=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]; cv2.imwrite(f'src/pm/{i:05d}.png',(cv2.resize(a,(576,1024),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8))
        d=D.run(None,{D.get_inputs()[0].name:((cv2.resize(im,(294,518),interpolation=cv2.INTER_AREA).astype(np.float32)/255-M)/V).transpose(2,0,1)[None]})[0][0]; d=(d-d.min())/(d.max()-d.min()); cv2.imwrite(o,(cv2.resize(d,(576,1024),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8))
