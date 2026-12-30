import cv2,numpy as np,json
from scipy import ndimage as nd
O={}
for nm,f in(('c','raw/logo_477.png'),('w','raw/logo_a.png')):
    i=cv2.imread(f,cv2.IMREAD_UNCHANGED); a=i[...,3]; H,W=a.shape; L,n=nd.label(a>40,structure=np.ones((3,3))); B=nd.find_objects(L); G={}
    for k,b in enumerate(B,1):
        y,x=b; ar=(L[b]==k).sum()
        if ar<30: continue
        cy,cx=(y.start+y.stop)/2/H,(x.start+x.stop)/2/W; hh=(y.stop-y.start)/H
        g='rib' if y.stop/H<.45 else 'ste' if y.start/H>.76 and (cx<.31 or cx>.69) else 'ver' if y.start/H>.80 else 'nome'
        print(nm,k,ar,'x %.2f-%.2f y %.2f-%.2f'%(x.start/W,x.stop/W,y.start/H,y.stop/H),g); G.setdefault(g,[]).append(k)
    for g,ks in G.items():
        m=nd.binary_dilation(np.isin(L,ks),iterations=2); o=i.copy(); o[...,3]=np.where(m,a,0); ys,xs=np.where(o[...,3]>0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; cv2.imwrite(f'web/img/{nm}_{g}.png',o[y0:y1,x0:x1]); O[f'{nm}_{g}']=[x0/W,y0/H,(x1-x0)/W,(y1-y0)/H]
    O[nm+'_ar']=H/W
json.dump({k:(np.round(v,5).tolist()) for k,v in O.items()},open('web/img/logo.json','w')); print(json.dumps({k:np.round(v,3).tolist() for k,v in O.items()}))
