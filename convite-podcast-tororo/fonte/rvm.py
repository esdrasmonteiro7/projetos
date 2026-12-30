# robust video matting: alpha + clean foreground colour, forward pass keeps temporal memory
import numpy as np,cv2,onnxruntime as ort,time
q=ort.SessionOptions(); q.intra_op_num_threads=3; q.log_severity_level=3; S=ort.InferenceSession('dl/rvm_gh.onnx',q,providers=['CPUExecutionProvider'])
r=[np.zeros((1,1,1,1),np.float32)]*4; t=time.time()
idx=[1]*6+list(range(1,558))
for k,i in enumerate(idx):
    im=cv2.imread(f'src/f/{i:05d}.jpg')[...,::-1].astype(np.float32)/255
    o=S.run(None,{'src':im.transpose(2,0,1)[None],'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.5],np.float32)}); r=o[2:]
    if k<6: continue
    cv2.imwrite(f'src/m/{i:05d}.png',(o[1][0,0].clip(0,1)*255+.5).astype(np.uint8)); cv2.imwrite(f'src/g/{i:05d}.jpg',(o[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255+.5).astype(np.uint8),[1,97])
    if i%50==0: print(i,round((time.time()-t)/(k+1),3),flush=True)
print('done')
