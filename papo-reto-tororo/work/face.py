import cv2,json,numpy as np
c=cv2.VideoCapture('../an/fala.mp4'); n=int(c.get(7)); fps=c.get(5); out=[]; d=None;i=0
while True:
    ok,f=c.read()
    if not ok: break
    if d is None:
        print(f.shape,fps,n); h,w=f.shape[:2]; d=cv2.FaceDetectorYN.create('yunet.onnx','',(w,h),0.5)
    if i%6==0:
        _,r=d.detect(f)
        if r is not None:
            b=max(r,key=lambda q:q[2]*q[3]); out.append([i/fps]+[float(v) for v in b[:4]])
    i+=1
json.dump(out,open('face.json','w')); a=np.array(out); print(i,len(a)); print('cx',(a[:,1]+a[:,3]/2).min(),(a[:,1]+a[:,3]/2).max(),'cy',(a[:,2]+a[:,4]/2).min(),(a[:,2]+a[:,4]/2).max(),'w',a[:,3].mean(),'h',a[:,4].mean(),'top',a[:,2].min())
