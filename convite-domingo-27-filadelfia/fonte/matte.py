import sys,glob,numpy as np,cv2,onnxruntime as ort
B='/tmp/claude-0/s/022344465490/scratchpad'; d,o,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); cv2.setNumThreads(1)
q=ort.SessionOptions(); q.intra_op_num_threads=1; q.log_severity_level=3; S=ort.InferenceSession(B+'/eng/modnet.onnx',q,providers=['CPUExecutionProvider']); F=sorted(glob.glob(d+'/*.jpg'))[k::n]
for f in F:
    im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); x=cv2.resize(im,(576,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1
    a=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]; cv2.imwrite(o+'/'+f.split('/')[-1].replace('.jpg','.png'),(np.clip(a,0,1)*255).astype(np.uint8))
