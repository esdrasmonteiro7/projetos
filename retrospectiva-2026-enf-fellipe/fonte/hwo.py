import sys,json,numpy as np,cv2; sys.path.insert(0,'v2')
from hw import thin,g
from PIL import Image,ImageDraw
im=Image.new('L',(2700,1100),0); ImageDraw.Draw(im).text((160,120),'Obrigado',255,font=g); a=np.array(im)>127; k=thin(a); np.savez_compressed('v3/hwo.npz',a=a,k=k)
n,l,s,_=cv2.connectedComponentsWithStats(k,connectivity=8); nb=cv2.filter2D(k,-1,np.ones((3,3)))*k-k; print(s[1:].tolist()); e=np.argwhere(nb==1); j=np.argwhere(nb>=3)
v=np.dstack([a*90]*3).astype(np.uint8); v[k>0]=(255,255,255)
for y,x in e: cv2.circle(v,(x,y),9,(0,255,255),2); cv2.putText(v,f'{x},{y}',(x+8,y-8),0,.6,(0,255,255),1)
for y,x in j: cv2.circle(v,(x,y),3,(0,0,255),-1)
for x in range(0,2700,100): cv2.line(v,(x,150),(x,160),(255,120,0),1); cv2.putText(v,str(x),(x,148),0,.5,(255,160,60),1)
for y in range(200,1100,100): cv2.line(v,(0,y),(2700,y),(70,50,0),1); cv2.putText(v,str(y),(4,y-4),0,.5,(255,160,60),1)
cv2.imwrite('v3/ref/ob.png',v[130:1050,:])
