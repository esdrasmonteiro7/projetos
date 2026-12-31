import cv2,numpy as np,glob,json
F=sorted(glob.glob('web/s/cad/*.jpg')); I=[cv2.cvtColor(cv2.imread(f),6) for f in F]; k=len(I)//2; x,y,w,h=66,430,120,110; T=I[k][y:y+h,x:x+w]; P={k:(x,y)}
for rg in (range(k+1,len(I)),range(k-1,-1,-1)):
    p=(x,y); tp=T
    for j in rg:
        a,b=max(0,p[0]-14),max(0,p[1]-14); r=cv2.matchTemplate(I[j][b:b+h+28,a:a+w+28],tp,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(r); p=(a+l[0],b+l[1]); P[j]=p
        if m>.9: tp=I[j][p[1]:p[1]+h,p[0]:p[0]+w]
Q=np.array([P[j] for j in range(len(I))],float); K=np.hanning(13)[1:-1]; K/=K.sum(); Q=np.stack([np.convolve(np.pad(Q[:,i],5,mode='edge'),K,'valid') for i in (0,1)],1); json.dump([[round((a+w/2)*3,1),round((b+h/2)*3,1)] for a,b in Q],open('web/cad.json','w'))
o=[]
for j in (0,20,45,70,90,106): m=cv2.imread(F[j]); a,b=Q[j].astype(int); cv2.rectangle(m,(a,b),(a+w,b+h),(0,255,0),2); o.append(m)
cv2.imwrite('ref/cad.jpg',np.hstack(o))
