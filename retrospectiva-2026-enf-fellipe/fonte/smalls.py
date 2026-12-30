# wall-only shots: 360x640 @30 straight from the source
import subprocess,os,json,sys; sys.argv=['x']; from shots import S,W,GR,B
from concurrent.futures import ThreadPoolExecutor
def go(i):
    d=f'{B}/web/s/{i}'; os.makedirs(d,exist_ok=True)
    if i in S: c,a,t,_=S[i]; src=f'-ss {a} -t {t} -i {B}/raw/{c}.mov'; pre="zscale=t=linear:npl=203,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,crop=1125:2000:157:20,"; g=GR.format(con=1.05,sat=.96)
    else: c,a,t=W[i]; t=min(t,6.5); src=f'-ss {a} -t {t} -i {B}/raw/{c}.mp4'; pre='crop=464:824,'; g=('curves=all=\'0/0.02 0.25/0.33 0.5/0.58 0.8/0.85 1/0.99\',' if c in('w1923','w2213','w1114') else '')+GR.format(con=1.04,sat=.97)
    subprocess.run(f'ffmpeg -v error -y {src} -an -vf "fps=30,{pre}scale=360:640:flags=area,{g},format=yuvj420p" -threads 1 -q:v 4 {d}/%04d.jpg',shell=True,check=True); return i,2*len(os.listdir(d))
with ThreadPoolExecutor(2) as e: R=dict(e.map(go,['d_abr','w_ev1','w_ev2','w_ev3','w_tur','w_gin']))
json.dump(R,open(B+'/web/small.json','w')); print(R)
