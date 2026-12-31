"""Full church, no play: grade (eng/prep), steady the camera, 30 -> 60 fps with optical flow. web/f (1080, 60 fps) and web/s (360, 30 fps)"""
import sys,os,glob,json,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
import prep
from concurrent.futures import ProcessPoolExecutor
B='/tmp/claude-0/s/022344465490/scratchpad'; W,H=1080,1920; cv2.setNumThreads(1)
D=lambda x:dict(dev=x)
C=dict(corr=('8782',.1,3.6),larga=('8781',.8,4.6),pulp=('8785',.05,2.3),cad=('8788',.1,3.5),rost=('8789',.05,3.4),frente=('8790',.05,3.3),ora=('8791',.4,4.6),amp=('8794',.3,4.8),preg=('8800',.05,3.4),ig=('8807',.4,5.6),ig2=('8808',2.,5.),sent=('8863',.1,3.5),lou=('8786',2.2,4.6),lou2=('8787',8.,4.),plat=('8795',0.,1.65),mao=('8806',9.4,4.),porta=('8780',.1,3.9),lado=('8801',.2,4.4))
G=dict(ora=-.25,mao=-.3,rost=-.2)
def go(i):
    cv2.setNumThreads(1); c,t,d=C[i]; s=dict(id='V_'+i,clip=c,t=t,d=d,h=0,g=D(G.get(i,-.2))); p,m=prep.prep(s); F=sorted(glob.glob(p+'/*.jpg')); n=len(F)
    if not n: return i,m
    P=np.load(p+'/path.npy'); k=15; w=np.hanning(2*k+3)[1:-1]; w/=w.sum(); q=np.pad(P,((k,k),(0,0)),mode='reflect',reflect_type='odd'); S=np.stack([np.convolve(q[:,j],w,'valid') for j in range(4)],1); E=S-P; E[:,:2]*=4                    # 270 -> 1080
    o=f'{B}/v4/web/f/{i}'; os.makedirs(o,exist_ok=True); [os.remove(f) for f in glob.glob(o+'/*')]
    need=1.0                                                                       # smallest zoom that never shows the border
    for e in E: need=max(need,1+2*max((abs(e[0])+abs(e[2])*960)/W,(abs(e[1])+abs(e[2])*540)/H)+abs(e[3]))
    z=min(need+.004,1.12)
    def fr(j):
        x,y,a,l=E[j]; lim=((z-1)*W/2,(z-1)*H/2); x=np.clip(x,-lim[0],lim[0]); y=np.clip(y,-lim[1],lim[1]); s_=z*np.exp(l); c_,n_=s_*np.cos(a),s_*np.sin(a); M=np.array([[c_,-n_,540-c_*540+n_*960+x],[n_,c_,960-n_*540-c_*960+y]]); return cv2.warpAffine(cv2.imread(F[j]),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); a=fr(0); ga=cv2.cvtColor(cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); k=0
    sm=f'{B}/v4/web/s/{i}'; os.makedirs(sm,exist_ok=True); [os.remove(f) for f in glob.glob(sm+'/*')]
    for j in range(n):
        k+=1; cv2.imwrite(f'{o}/{k:05d}.jpg',a,[1,92]); cv2.imwrite(f'{sm}/{j+1:04d}.jpg',cv2.resize(a,(360,640),interpolation=cv2.INTER_AREA),[1,88])
        if j==n-1: break
        b=fr(j+1); gb=cv2.cvtColor(cv2.resize(b,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); f=cv2.resize(cv2.GaussianBlur(dis.calc(ga,gb,None),(0,0),2),(W,H)); r=cv2.resize(cv2.GaussianBlur(dis.calc(gb,ga,None),(0,0),2),(W,H))      # already halves: 540 -> 1080 is x2, midpoint is x.5
        m1=cv2.remap(a,X-f[...,0],Y-f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m2=cv2.remap(b,X-r[...,0],Y-r[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k+=1; cv2.imwrite(f'{o}/{k:05d}.jpg',cv2.addWeighted(m1,.5,m2,.5,0),[1,92]); a,ga=b,gb
    return i,n,k,'zoom %.3f'%z,m
if __name__=='__main__':
    L=[i for i in (sys.argv[1:] or C)]
    with ProcessPoolExecutor(int(os.environ.get('NW','2'))) as e:
        for r in e.map(go,L): print(r,flush=True)
    json.dump({i:len(os.listdir(f'{B}/v4/web/f/{i}')) for i in sorted(os.listdir(f'{B}/v4/web/f'))},open(B+'/v4/web/counts.json','w')); print('PRONTO',flush=True)
