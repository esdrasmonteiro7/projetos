import sys,glob,numpy as np,cv2,onnxruntime as ort
B='/tmp/claude-0/s/022344465490/scratchpad/v2/'; k,n=int(sys.argv[1]),int(sys.argv[2]); cv2.setNumThreads(1)
q=ort.SessionOptions(); q.intra_op_num_threads=1; q.log_severity_level=3; D=ort.InferenceSession(B+'dl/depth.onnx',q,providers=['CPUExecutionProvider']); M=np.array([.485,.456,.406],np.float32); V=np.array([.229,.224,.225],np.float32)
for f in sorted(glob.glob(B+'src/p/*.jpg'))[k::n]:
    im=cv2.imread(f)[:,:,::-1]; d=D.run(None,{D.get_inputs()[0].name:((cv2.resize(im,(294,518),interpolation=cv2.INTER_AREA).astype(np.float32)/255-M)/V).transpose(2,0,1)[None]})[0][0]
    d=(d-d.min())/(d.max()-d.min()); cv2.imwrite(B+'src/pd/'+f.split('/')[-1][:-4]+'.png',(cv2.resize(d,(576,1024),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8))
