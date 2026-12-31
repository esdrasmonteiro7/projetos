import numpy as np,glob,sys
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
fs=sorted({f[4:9] for f in glob.glob('sub/*.jpg')})
def j(f):
    a=sum(np.asarray(Image.open(f'sub/{f}_{k}.jpg'),np.float32) for k in range(4))/4
    Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(f'out/{f}.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: list(e.map(j,fs,chunksize=8))
    print(len(fs))
