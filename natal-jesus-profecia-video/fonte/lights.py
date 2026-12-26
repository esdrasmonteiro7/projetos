"""i3: after the hall lights come on the light source changes, so those frames get their own (per-frame, smoothed) white balance."""
import sys,subprocess,numpy as np; sys.path.insert(0,'eng')
import grade
from concurrent.futures import ProcessPoolExecutor
SRC='raw/8862.mov'; T0=39.92-16/30; I=list(range(86,125)); t=lambda i:T0+(i-1)/30
def meas(i): p,_=grade.auto(SRC,[t(i)+.004]); return p['ev'],*p['cast'],p['amber']
def one(a):
    i,ev,c0,c1=a; q=f'test/l{i}.cube'; grade.cube(q,n=33,ev=ev-.15,cast=(c0,c1),target=(.004,.016),sat=1.0,amber=0.)
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{t(i):.4f}','-i',SRC,'-frames:v','1','-vf',f'hqdn3d=1.2:1.0:0:0,scale=1080:1920:in_color_matrix=bt2020nc:flags=lanczos,format=gbrp16le,lut3d={q}:interp=tetrahedral,format=yuvj444p','-q:v','2',f'shots/i3/{i:05d}.jpg'],capture_output=True,text=True); return r.stderr
with ProcessPoolExecutor(4) as e:
    M=np.array(list(e.map(meas,I))); print(np.round(M[::6],3)); k=np.ones(5)/5; S=np.stack([np.convolve(np.pad(M[:,j],2,'edge'),k,'valid') for j in range(3)],1); print([x for x in e.map(one,[(i,*S[n]) for n,i in enumerate(I)]) if x][:2])
