import glob,os,cv2,sys
from concurrent.futures import ProcessPoolExecutor
B='/tmp/claude-0/s/022344465490/scratchpad/'; cv2.setNumThreads(1)
IDS=[os.path.basename(d) for d in glob.glob(B+'shots/*') if os.path.isdir(d)]
def go(i):
    F=sorted(glob.glob(B+f'shots/{i}/*.jpg'))
    for s,w,h,q,st in (('m',720,1280,90,1),('s',270,480,84,2)):
        o=B+f'v2/web/{s}/{i}'; os.makedirs(o,exist_ok=True)
        if len(glob.glob(o+'/*.jpg'))>=len(F)//st: continue
        for n,f in enumerate(F[::st]): cv2.imwrite(o+f'/{n+1:03d}.jpg',cv2.resize(cv2.imread(f),(w,h),interpolation=cv2.INTER_AREA),[1,q])
    return i,len(F)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e: print(dict(e.map(go,IDS)))
