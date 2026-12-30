import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
cv2.setNumThreads(1); rd=lambda k:cv2.imread(f'out/{k:05d}.jpg',cv2.IMREAD_REDUCED_COLOR_8)
with T(4) as e: F=list(e.map(rd,range(int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 7320)))
print('faltando',[k for k,f in enumerate(F) if f is None]); F=np.stack(F).astype(np.int16); d=np.abs(F[1:]-F[:-1]).mean((1,2,3)); np.save('ref/d.npy',d)
print('saltos',[(k+1,round(float(d[k]),1)) for k in range(4,len(d)-4) if d[k]>5 and d[k]>2.6*max(np.median(d[k-4:k]),np.median(d[k+1:k+5]),1)])
m=F.mean((1,2,3)); print('escuros',int((m<6).sum()),'maior parada',max(len(s) for s in ''.join('1' if x<.02 else '0' for x in d).split('0')))

big=[k for k in range(4,len(d)-4) if d[k]>20 and d[k]>2.6*max(np.median(d[k-4:k]),np.median(d[k+1:k+5]),1)]; print('REPROVADO' if big or any(f is None for f in [0]) and False else 'APROVADO'); __import__('sys').exit(bool(big))
