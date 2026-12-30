# bake.py ids... : shallow depth of field behind the person (privacy and focus)
import cv2,numpy as np,onnxruntime as rt,os,sys,shutil,glob; from shots import small,B
from concurrent.futures import ThreadPoolExecutor
so=rt.SessionOptions(); so.intra_op_num_threads=1; s=rt.InferenceSession('/tmp/claude-0/s/022344465490/scratchpad/eng/modnet.onnx',so,providers=['CPUExecutionProvider']); nm=s.get_inputs()[0].name; cv2.setNumThreads(1)
dp=rt.InferenceSession('/tmp/claude-0/s/022344465490/scratchpad/v2/dl/depth.onnx',so,providers=['CPUExecutionProvider']); MN=np.array([.485,.456,.406],np.float32); SD=np.array([.229,.224,.225],np.float32)
Y,X=np.mgrid[0:1920,0:1080].astype(np.float32); X/=1080; Y/=1920; sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
Z={'sor1':(1-sm(Y,.36,.42),9),'men1':(1-sm(Y,.33,.40),9),'agac':(1-sm(Y,.30,.36),9),'men2':(1-sm(Y,.27,.33),9),'sor2':(1-sm(Y,.36,.42),9),'w_sau':(sm(X,.41,.46)*(1-sm(X,.74,.80))*sm(Y,.31,.35)*(1-sm(Y,.44,.48)),26)}
DT={'men1':(.13,.22)}
def go(a):
    i,f=a; o=f.replace('/web/f/','/web/o/'); 
    if not os.path.exists(o): shutil.copy(f,o)
    im=cv2.imread(o).astype(np.float32); q=cv2.resize(im,(288,512),interpolation=cv2.INTER_AREA)[...,::-1]/127.5-1; m=s.run(None,{nm:q.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_CUBIC).clip(0,1); z,sg=Z[i]
    if i!='w_sau':   # whoever is close to the camera stays sharp: matte OR depth, so the matte can never punch a hole in the person
        d=dp.run(None,{dp.get_inputs()[0].name:((cv2.resize(im,(294,518),interpolation=cv2.INTER_AREA)[...,::-1]/255-MN)/SD).transpose(2,0,1)[None].astype(np.float32)})[0][0]; d=(d-np.percentile(d,2))/(np.percentile(d,98)-np.percentile(d,2)); d=cv2.resize(d,(1080,1920),interpolation=cv2.INTER_CUBIC); m=np.maximum(m,sm(d,*DT.get(i,(.30,.42))))
    if i=='w_sau': m=np.maximum(m*sm(X,.632,.65),m*(1-sm(X,.36,.40)))
    k=.25; bg=1-cv2.dilate(m,np.ones((9,9)))[...,None]; S=cv2.resize(im*bg,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); W=cv2.resize(bg,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); S=cv2.GaussianBlur(S,(0,0),sg*k*1.6); W=cv2.GaussianBlur(W,(0,0),sg*k*1.6); b=cv2.resize(S/(W[...,None]+1e-3),(1080,1920),interpolation=cv2.INTER_CUBIC)
    w=(z*(1-m))[...,None]; cv2.imwrite(f,(im*(1-w)+b*w).clip(0,255).astype(np.uint8),[1,93])
for i in sys.argv[1:]:
    os.makedirs(f'{B}/web/o/{i}',exist_ok=True); F=sorted(glob.glob(f'{B}/web/f/{i}/*.jpg')); F=F[:int(os.environ.get('LIM','99999'))] if os.environ.get('LIM') else F
    with ThreadPoolExecutor(int(os.environ.get('NW','2'))) as e: list(e.map(go,[(i,f) for f in F]))
    if not os.environ.get('LIM'): small(i,f'{B}/web/f/{i}')
