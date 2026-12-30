import cv2,numpy as np,json,soundfile as sf
from scipy.ndimage import gaussian_filter1d as gf
X=[];Y=[]
for i in range(1,558):
    a=cv2.imread(f'src/m/{i:05d}.png',0)>128; r=a[:,120:600].sum(1); 
    # head = first rows with a wide solid run near previous x
    y=np.argmax(r>40); band=a[y+10:y+90]; xs=np.where(band.sum(0)>30)[0]
    X.append(xs.mean()*1.5); Y.append(y*1.5)
from scipy.signal import medfilt
X=medfilt(np.array(X),15);Y=medfilt(np.array(Y),15); print(X[::40].round(),Y[::40].round())
x,sr=sf.read('v48c.wav'); h=sr//60; e=np.array([np.sqrt((x[i*h:i*h+1600]**2).mean()) for i in range(len(x)//h-2)]); e=np.clip((20*np.log10(e+1e-6)+48)/26,0,1); e=gf(e,1.2)
json.dump(dict(x=gf(X,14).round(1).tolist(),y=gf(Y,14).round(1).tolist(),e=e.round(3).tolist()),open('web/track.json','w'))
