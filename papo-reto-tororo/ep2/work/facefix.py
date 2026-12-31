import json,numpy as np
from scipy.ndimage import gaussian_filter1d
a=np.array(json.load(open('face.json'))); t=a[:,0]; g=np.arange(0,55.1,.1)
o=[g]
for v in (a[:,1]+a[:,3]/2,a[:,2]+a[:,4]/2): o.append(gaussian_filter1d(np.interp(g,t,v),6,mode='nearest'))
json.dump(np.array(o).T.round(2).tolist(),open('../stage/a/face.json','w')); print(np.array(o).T[::60].round(1).tolist())
