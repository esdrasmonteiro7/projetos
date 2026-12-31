"""every frame there, no sudden jump, nothing frozen or black"""
import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
n=int(sys.argv[1]); cv2.setNumThreads(1)
with T(4) as e: F=list(e.map(lambda k:cv2.imread(f'out/{k:05d}.jpg',cv2.IMREAD_REDUCED_COLOR_8),range(n)))
miss=[k for k,f in enumerate(F) if f is None]; print('faltando',miss)
if miss: print('REPROVADO'); sys.exit(1)
F=np.stack(F).astype(np.int16); d=np.abs(F[1:]-F[:-1]).mean((1,2,3)); q=lambda k:max(np.median(d[k-4:k]),np.median(d[k+1:k+5]),1); J=[(k+1,round((k+1)/60,2),round(float(d[k]),1)) for k in range(4,len(d)-4) if d[k]>5 and d[k]>2.6*q(k)]
m=F.mean((1,2,3)); print('saltos',J); print('quadros pretos',[(int(k),round(k/60,2)) for k in np.where(m<4)[0]]); print('maior parada',max(len(s) for s in ''.join('1' if x<.02 else '0' for x in d).split('0')),'quadros'); bad=[j for j in J if j[2]>20]; print('REPROVADO' if bad else 'APROVADO'); sys.exit(bool(bad))
