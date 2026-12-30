# shots.py [ids...] : graded, stabilised 1080x1920@60 jpg sequences in web/f/<id>, 360px@30 in web/s/<id>
import subprocess,sys,os,json
from concurrent.futures import ThreadPoolExecutor
B='/tmp/claude-0/s/022344465490/scratchpad/v3'
A60=dict(st=1); 
S={ # id: clip, in, dur, options
'rio':('m55',2.0,8.5,dict(mi=1,sat=1.05,con=1.03,z=1.16,ax=.62)), 'dji':('dji',0.2,11.6,dict(mi=1,sat=1.0,haze=1)),
'abr1':('c455',0.0,2.6,A60),'abr2':('c455',23.0,4.35,A60),'mao1':('c455',13.6,3.2,A60),
'men1':('c587',3.9,3.4,A60),'sor1':('c587',9.6,3.0,A60),'agac':('c587',30.4,4.2,A60),'men2':('c587',41.0,6.2,A60),'sor2':('c587',48.4,3.2,A60),
'casa':('c563',0.0,3.2,A60),'bez':('c563',4.6,6.2,A60),'esc':('c563',14.6,4.6,dict(st=1)),'conv':('c563',26.6,7.4,A60),'var':('c563',22.4,3.0,A60),
'cheg':('c567',0.0,5.6,A60),'comu':('c445',0.0,6.7,A60),'barco':('c552',0.0,5.6,A60),'trib':('c714',0.0,6.3,dict(st=0)),'self':('c743',0.0,4.4,A60),
'd_apt':('m8d',7.55,1.6,dict(wm=1)),'d_abr':('m8d',9.3,3.05,dict(wm=1)),'d_mae':('m8d',9.215,2.2,dict(wm=1,cx=240,gm=1.16)),'d_ent':('m8d',15.2,2.15,dict(wm=1)),'d_jan':('m8d',22.55,2.6,dict(wm=1)),'d_and':('m8d',25.3,2.5,dict(wm=1)),'d_men':('m8d',29.75,1.9,dict(wm=1)),'d_rua':('m8d',33.42,2.25,dict(wm=1)),'d_bai':('m8d',31.75,1.6,dict(wm=1)),'d_flam':('m8d',41.15,2.05,dict(wm=1)),'d_sac':('m8d',43.3,1.55,dict(wm=1)),'d_ces':('m8d',35.8,1.25,dict(wm=1)),
}
W={'w_sau':('w1628',0.5,12.0),'w_mul':('w1628',25.5,8.5),'w_ala':('w3757',0.2,6.4),'w_ban':('w1114',0.0,9.2),'w_tur':('w3274',0.5,10),'w_mus':('w7291',0.0,4.1),'w_gin':('w8747',0.2,5.2),'w_ev1':('w1923',8.4,5.6),'w_ev2':('w2213',14.6,10.4),'w_ev3':('w2213',5.0,6.5)}
GR='eq=contrast={con}:saturation={sat}:gamma=1.02,colorbalance=rs=-.035:gs=-.005:bs=.045:rm=-.01:bm=.012:rh=.015:bh=-.02,curves=all=\'0/0.012 0.25/0.235 0.5/0.505 0.75/0.77 1/0.985\''
def run(c): subprocess.run(c,shell=True,check=True)
def cam(i):
    c,a,d,o=S[i]; D=f'{B}/web/f/{i}'; 
    if os.path.exists(D+'.ok'): return
    os.makedirs(D,exist_ok=True); ext='mp4' if c=='dji' else 'mov'; src=f'-ss {a} -t {d+.05} -i {B}/raw/{c}.{ext}'
    g=GR.format(con=o.get('con',1.05),sat=o.get('sat',.96)); T=f'{B}/tmp/{i}.trf'; pre='scale=1296:2304:flags=bicubic'
    if c=='m8d': pre="zscale=t=linear:npl=203,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,crop=1125:2000:%d:20,scale=1296:2304"%o.get('cx',157)
    if o.get('gm'): g+=f",eq=gamma={o['gm']}"
    if o.get('haze'): g='curves=all=\'0/0 0.3/0.2 0.6/0.6 0.85/0.92 1/1\','+g
    if o.get('st'): return stab(i,src,g,D)
    if c in('m55','dji'): return flow60(i,src,g,D,o)
    if c=='m8d': return flow60(i,src,g,D,o,'fps=30,'+pre.replace('scale=1296:2304','scale=1080:1920:flags=lanczos'))
    st=''
    z=o.get('z',1.0); cr='' if z==1 else f",scale=iw*{z}:-2"
    mi=',minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if o.get('mi') else ',fps=60'
    fin=f",crop=ih*9/16:ih:(iw-ow)*{o.get('ax',.5)}:0" if z!=1 else ''
    cz=f",crop=iw/{z}:ih/{z}:(iw-ow)*{o.get('ax',.5)}:(ih-oh)*.5" if z!=1 else ''
    if c=='m8d': mi=',minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
    run(f"ffmpeg -v error -y {src} -an -vf \"{pre}{st}{cz},scale=1080:1920:flags=lanczos{mi},{g},unsharp=5:5:0.35:5:5:0,format=yuvj420p\" -threads 2 -q:v 3 {D}/%05d.jpg")
    small(i,D)
def pipe(cmd,w,h):
    import numpy as np
    p=subprocess.Popen(cmd,shell=True,stdout=subprocess.PIPE,bufsize=w*h*6); n=w*h*3
    while 1:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield np.frombuffer(b,np.uint8).reshape(h,w,3)
    p.wait()
def stab(i,src,g,D,W=1296,H=2304,sm=34):
    import cv2,numpy as np; from scipy.ndimage import gaussian_filter1d; cv2.setNumThreads(1)
    w,h=432,768; prev=None; M=[]; Q=[]
    for f in pipe(f"ffmpeg -v error -threads 2 {src} -an -vf fps=60,scale={W}:{H}:flags=bicubic -f rawvideo -pix_fmt bgr24 -",W,H):
        Q.append(cv2.cvtColor(f,cv2.COLOR_BGR2YUV_I420)); q=cv2.resize(Q[-1][:H],(w,h),interpolation=cv2.INTER_AREA)
        if prev is not None:
            p=cv2.goodFeaturesToTrack(prev,350,.01,9); n,k,_=cv2.calcOpticalFlowPyrLK(prev,q,p,None,winSize=(21,21),maxLevel=3); k=k.ravel()==1; m,_=cv2.estimateAffinePartial2D(p[k],n[k],method=cv2.RANSAC,ransacReprojThreshold=1.2)
            M.append([m[0,2]+(m[0,0]-1)*w/2+m[0,1]*h/2,m[1,2]+(m[1,1]-1)*h/2+m[1,0]*w/2,np.arctan2(m[1,0],m[0,0]),np.log(np.hypot(m[0,0],m[1,0]))] if m is not None else [0]*4)
        prev=q
    C=np.vstack([[0]*4,np.cumsum(M,0)]); E=gaussian_filter1d(C,sm,axis=0,mode='nearest')-C; 
    k=W/w; mx,my=(W-1080)/2/k,(H-1920)/2/k; lim=np.array([mx*.92,my*.92]); r=np.maximum(np.abs(E[:,:2])/lim,1).max(1); r=gaussian_filter1d(np.maximum(r,1),10); E[:,:2]/=np.maximum(r,np.abs(E[:,:2]/lim).max(1).clip(1))[:,None]; E[:,2]=np.clip(E[:,2],-.03,.03); E[:,3]=np.clip(E[:,3],-.03,.03)
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf \"{g},unsharp=5:5:0.35:5:5:0,format=yuvj420p\" -threads 2 -q:v 3 {D}/%05d.jpg",shell=True,stdin=subprocess.PIPE)
    for n in range(len(Q)):
        f=cv2.cvtColor(Q[n],cv2.COLOR_YUV2BGR_I420); Q[n]=None; dx,dy,a,l=E[min(n,len(E)-1)]; z=np.exp(l); c,s_=z*np.cos(a),z*np.sin(a); A=np.array([[c,-s_,540+dx*k-c*W/2+s_*H/2],[s_,c,960+dy*k-s_*W/2-c*H/2]]); p.stdin.write(cv2.warpAffine(f,A,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).tobytes())
    p.stdin.close(); p.wait(); small(i,D)
def flow60(i,src,g,D,o,pre=None,us=.35):
    """30 -> 60 fps with dense optical flow"""
    import cv2,numpy as np; cv2.setNumThreads(2); z=o.get('z',1.0); W,H=1080,1920; sw=round(1080*z/2)*2; sh=round(1920*z/2)*2
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 60 -i - -vf \"{g},unsharp=5:5:{us}:5:5:0,format=yuvj420p\" -threads 2 -q:v 3 {D}/%05d.jpg",shell=True,stdin=subprocess.PIPE)
    vf=pre or f"fps=30,scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:(iw-ow)*{o.get('ax',.5)}:(ih-oh)*.5"
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); a=ga=None
    for f in pipe(f"ffmpeg -v error -threads 2 {src} -an -vf \"{vf}\" -f rawvideo -pix_fmt bgr24 -",W,H):
        gb=cv2.cvtColor(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        if a is not None:
            F=cv2.resize(cv2.GaussianBlur(dis.calc(ga,gb,None),(0,0),2),(W,H))*2; B_=cv2.resize(cv2.GaussianBlur(dis.calc(gb,ga,None),(0,0),2),(W,H))*2
            m=cv2.addWeighted(cv2.remap(a,X-F[...,0]*.5,Y-F[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),.5,cv2.remap(f,X-B_[...,0]*.5,Y-B_[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),.5,0); p.stdin.write(m.tobytes())
        p.stdin.write(f.tobytes()); a,ga=f,gb
    p.stdin.close(); p.wait(); small(i,D)
def low(i):
    c,a,d=W[i]; D=f'{B}/web/f/{i}'
    if os.path.exists(D+'.ok'): return
    os.makedirs(D,exist_ok=True); up='curves=all=\'0/0.02 0.25/0.33 0.5/0.58 0.8/0.85 1/0.99\',' if c in('w1923','w2213','w1114') else ''
    flow60(i,f'-ss {a} -t {d} -i {B}/raw/{c}.mp4',up+GR.format(con=1.04,sat=.97),D,{},'fps=30,hqdn3d=1.5:1.5:4:4,crop=464:824,scale=1080:1920:flags=lanczos',.5)
def small(i,D):
    d=f'{B}/web/s/{i}'; os.makedirs(d,exist_ok=True); run(f"ffmpeg -v error -y -framerate 60 -i {D}/%05d.jpg -vf fps=30,scale=360:640 -q:v 4 {d}/%04d.jpg"); open(D+'.ok','w').close(); print(i,len(os.listdir(D)),flush=True)
def go(i):
    try: (cam if i in S else low)(i)
    except Exception as e: print('ERRO',i,str(e)[:300],flush=True)
if __name__=='__main__':
    L=sys.argv[1:] or [*S,*W]
    with ThreadPoolExecutor(int(os.environ.get('NW','2'))) as e: list(e.map(go,L))
    json.dump({i:len(os.listdir(f'{B}/web/f/{i}')) for i in [*S,*W] if os.path.exists(f'{B}/web/f/{i}.ok')},open(B+'/web/counts.json','w')); print('DONE',flush=True)
