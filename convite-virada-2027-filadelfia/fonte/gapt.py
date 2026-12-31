"""gap.py, second pass: a hole that lives less than MIN frames (60 fps) would blink, so it is given back"""
import cv2,numpy as np,sys,os,glob
from concurrent.futures import ProcessPoolExecutor as P
cv2.setNumThreads(1); A,B='web/c_antes/','web/c/'; Y=slice(1180,1800); X=slice(0,440); MIN=16
def comp(f):
    if os.path.samefile(A+f,B+f): return []
    a=cv2.imread(A+f,-1)[Y,X,3].astype(int); b=cv2.imread(B+f,-1)[Y,X,3].astype(int); n,l,q,c=cv2.connectedComponentsWithStats(((a-b)>70).astype(np.uint8)); return [tuple(int(v) for v in q[k]) for k in range(1,n) if q[k,4]>60]
def back(j):
    f,L=j; a=cv2.imread(A+f,-1); b=cv2.imread(B+f,-1)
    for x,y,w,h,_ in L: s=(slice(max(0,Y.start+y-12),Y.start+y+h+12),slice(max(0,x-12),x+w+12)); b[s]=a[s]
    os.remove(B+f); cv2.imwrite(B+f,b,[cv2.IMWRITE_WEBP_QUALITY,93]); return f
if __name__=='__main__':
    F=sorted(os.path.basename(f) for f in glob.glob(B+'*.webp')); t=lambda f:int(f[:5])*2+('b' in f)
    with P(4) as e:
        C=list(e.map(comp,F,chunksize=16)); near=lambda p,q:p[0]-10<q[0]+q[2] and q[0]-10<p[0]+p[2] and p[1]-10<q[1]+q[3] and q[1]-10<p[1]+p[3]
        run=[[1]*len(c) for c in C]; bwd=[[1]*len(c) for c in C]
        for i in range(1,len(F)):
            if t(F[i])-t(F[i-1])>2: continue
            for k,p in enumerate(C[i]): run[i][k]+=max([run[i-1][m] for m,q in enumerate(C[i-1]) if near(p,q)],default=0)
        for i in range(len(F)-2,-1,-1):
            if t(F[i+1])-t(F[i])>2: continue
            for k,p in enumerate(C[i]): bwd[i][k]+=max([bwd[i+1][m] for m,q in enumerate(C[i+1]) if near(p,q)],default=0)
        J=[(f,[p for k,p in enumerate(c) if run[i][k]+bwd[i][k]-1<MIN]) for i,(f,c) in enumerate(zip(F,C))]; J=[j for j in J if j[1]]; print(len([c for c in C if c]),'quadros limpos;',len(J),'com furo passageiro:',[(j[0][:-5],[p[:4] for p in j[1]]) for j in J][:60])
        if 'ok' in sys.argv: print(len(list(e.map(back,J))),'devolvidos')
