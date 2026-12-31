"""graded frames -> steady camera -> true 60 fps slow motion (optical flow at any speed) -> web/f/<id>"""
import sys,os,glob,json,subprocess,numpy as np,cv2; import cor; from edl_sk import C,G; from concurrent.futures import ProcessPoolExecutor
B='/tmp/claude-0/s/022344465490/scratchpad/sk'; W,H=1080,1920; cv2.setNumThreads(1)
def go(i):
    c,t0,D,sp,(cx,cy,z0),cam=C[i]; src=f'{B}/raw/IMG_{c}.MOV'; hdr=c not in cor.SDR; hd=c in('0004','0005','0006'); w,h=(1080,1920) if hd else (2160,3840) if z0>1.4 else (1440,2560); d=f'{B}/shots/{i}'; os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]
    n=int(np.ceil(D*sp*30))+2; f=cor.grab(src,t0+D*sp/2,216,384,hdr); cor.cube(d+'/l.cube',**cor.auto(f,hdr,**G.get(c,{})))
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-ss',f'{t0:.4f}','-i',src,'-frames:v',str(n),'-an','-vf',f"hqdn3d=1.2:1.0:3:2.5,scale={w}:{h}:in_color_matrix={'bt2020nc' if hdr else 'bt709'}:flags=lanczos,format=gbrp16le,lut3d={d}/l.cube:interp=tetrahedral,format=yuvj444p",'-c:v','mjpeg','-q:v','2',d+'/%04d.jpg'],capture_output=True,text=True)
    if r.returncode: return i,r.stderr[-300:]
    F=sorted(glob.glob(d+'/*.jpg')); n=len(F); g=[cv2.resize(cv2.imread(x,cv2.IMREAD_REDUCED_GRAYSCALE_2),(540,960),interpolation=cv2.INTER_AREA) for x in F]; P=np.zeros((n,4))
    for j in range(1,n):
        q=cv2.goodFeaturesToTrack(g[j-1],400,.008,12); m=None
        if q is not None and len(q)>12:
            k,st,_=cv2.calcOpticalFlowPyrLK(g[j-1],g[j],q,None,winSize=(25,25),maxLevel=4); ok=st[:,0]==1
            if ok.sum()>12: m,_=cv2.estimateAffinePartial2D(q[ok],k[ok],ransacReprojThreshold=1.2)
        if m is None: P[j]=P[j-1]; continue
        c_=np.array([270,480.]); t=m[:,:2]@c_+m[:,2]-c_; P[j]=P[j-1]+[t[0],t[1],np.arctan2(m[1,0],m[0,0]),np.log(np.hypot(m[0,0],m[1,0]))]
    x=np.arange(n)
    def path(cam):
        if cam=='fix': S=np.stack([np.polyval(np.polyfit(x,P[:,q],1),x) for q in range(4)],1)
        else: k=22; v=np.hanning(2*k+3)[1:-1]; v/=v.sum(); q=np.pad(P,((k,k),(0,0)),mode='reflect',reflect_type='odd'); S=np.stack([np.convolve(q[:,j],v,'valid') for j in range(4)],1)
        E=S-P; E[:,:2]*=2; need=max(1+2*max((abs(e[0])+abs(e[2])*960)/W,(abs(e[1])+abs(e[2])*540)/H)+abs(e[3]) for e in E); return E,need
    E,need=path(cam)
    if cam=='fix' and need>1.13: E,need=path('soft'); cam='soft*'
    zs=max(z0,min(need+.004,1.14)); u=w/W
    def fr(j):
        x,y,a,l=E[j]; lx,ly=(zs-1)*W/2,(zs-1)*H/2; ox=np.clip((.5-cx)*W*zs+x,-lx,lx); oy=np.clip((.5-cy)*H*zs+y,-ly,ly); s=zs*np.exp(l)/u; c_,n_=s*np.cos(a),s*np.sin(a); X,Y=w/2,h/2
        return cv2.warpAffine(cv2.imread(F[j]),np.array([[c_,-n_,540-c_*X+n_*Y+ox],[n_,c_,960-n_*X-c_*Y+oy]]),(W,H),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); o=f'{B}/web/f/{i}'; os.makedirs(o,exist_ok=True); [os.remove(f) for f in glob.glob(o+'/*')]
    sm=lambda a:cv2.cvtColor(cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); up=lambda f:cv2.resize(cv2.GaussianBlur(f,(0,0),1.5),(W,H))*2; cur=-1; N=int(min(D*60,(n-1)/(sp*.5)))
    for k in range(N):
        p=k*sp*.5; j=min(int(p+1e-6),n-2); q=p-j
        if j!=cur:
            a=fr(j) if cur!=j-1 or cur<0 else b; b=fr(j+1); ga,gb=sm(a),sm(b); f=up(dis.calc(ga,gb,None)); r_=up(dis.calc(gb,ga,None)); cur=j
        if q<.02: im=a
        else: m1=cv2.remap(a,X-f[...,0]*q,Y-f[...,1]*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m2=cv2.remap(b,X-r_[...,0]*(1-q),Y-r_[...,1]*(1-q),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); im=cv2.addWeighted(m1,1-q,m2,q,0)
        cv2.imwrite(f'{o}/{k+1:05d}.jpg',im,[1,92])
    [os.remove(x) for x in F]; return i,cam,'fonte',n,'saida',N,'zoom %.3f'%zs,'(pedia %.3f)'%need
if __name__=='__main__':
    L=sys.argv[1:] or list(C)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(go,L): print(*r,flush=True)
    json.dump({i:len(os.listdir(f'{B}/web/f/{i}')) for i in sorted(os.listdir(B+'/web/f'))},open(B+'/web/counts.json','w')); print('PRONTO',flush=True)
