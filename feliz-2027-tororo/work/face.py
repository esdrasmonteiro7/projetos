import cv2,json,numpy as np,glob
F=sorted(glob.glob('stage/f/*.jpg')); d=cv2.FaceDetectorYN.create('../work/yunet.onnx','',(540,960),0.5); out=[]
for i in range(0,len(F),3):
    f=cv2.resize(cv2.imread(F[i]),(540,960)); _,r=d.detect(f)
    if r is not None: b=max(r,key=lambda q:q[2]*q[3]); out.append([i]+[float(v)*2 for v in b[:4]])
a=np.array(out); json.dump(out,open('work/face.json','w')); print(len(F),len(a)); 
for k,n in enumerate(['x','y','w','h'],1): print(n,a[:,k].min().round(),a[:,k].max().round())

# caminho suave do centro do rosto, usado para enquadrar
from scipy.ndimage import gaussian_filter1d
i=np.arange(len(F)); cx=gaussian_filter1d(np.interp(i,a[:,0],a[:,1]+a[:,3]/2),14,mode='nearest'); cy=gaussian_filter1d(np.interp(i,a[:,0],a[:,2]+a[:,4]/2),14,mode='nearest')
json.dump([[round(float(x),1),round(float(y),1)] for x,y in zip(cx,cy)],open('stage/a/face.json','w'))
