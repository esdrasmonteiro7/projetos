"""warp the 4K clip with the two locks: the wall above, the desk below, a soft blend between them"""
import cv2,numpy as np,subprocess,sys,os
from multiprocessing import Pool
cv2.setNumThreads(1); B='/tmp/claude-0/s/022344465490/scratchpad/v3'; A=np.load('nv/lock.npz')['A']; O=np.load('nv/wall.npy'); OUT=sys.argv[1] if len(sys.argv)>1 else 'web/n/trib'
FIRST,LAST=(int(v) for v in sys.argv[2:4]) if len(sys.argv)>3 else (0,314); X0,Y0,ZM=(float(v) for v in sys.argv[4:7]) if len(sys.argv)>6 else (112.,100.,1.22); RF={q:v for q,v in np.load('nv/ref.npz').items()} if os.path.exists('nv/ref.npz') else None; BX=dict(wall=(150,60,930,480,1),desk=(100,1690,960,1850,6)); GR="eq=contrast=1.05:saturation=.96:gamma=1.02,colorbalance=rs=-.035:gs=-.005:bs=.045:rm=-.01:bm=.012:rh=.015:bh=-.02,curves=all='0/0.012 0.25/0.235 0.5/0.505 0.75/0.77 1/0.985'"
def mp(k,n,raw=False):   # reference point -> point in the original frame
    if RF is not None and not raw: return RF['W' if n=='wall' else 'D'][k]
    a,b,c,d,j=BX[n]; cx,cy=(c-a)/2,(d-b)/2; dx,dy,r=O[k,j:j+3]; r=np.radians(r); R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]); ctr=np.array([a+cx,b+cy]); M=np.eye(3); M[:2,:2]=R; M[:2,2]=ctr+[dx,dy]-R@ctr; return np.linalg.inv(np.vstack([A[k],[0,0,1]]))@M
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32); RX,RY=xx/ZM+X0,yy/ZM+Y0; u=np.clip((RY-620)/(1560-620),0,1); BL=u*u*(3-2*u)
def part(q):
    a,b=q; s=1620/1080; W,H=1620,2880; p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss 0 -t 6.35 -i raw/c714.mov -an -vf \"scale={W}:{H}:flags=bicubic,fps=60,select='between(n,{a},{b-1})'\" -fps_mode passthrough -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=subprocess.PIPE,bufsize=W*H*6)
    o=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf \"{GR},unsharp=5:5:0.35:5:5:0,format=yuvj420p\" -threads 1 -q:v 3 -start_number {a+1-FIRST} {OUT}/%05d.jpg",shell=True,stdin=subprocess.PIPE)
    for k in range(a,b):
        f=np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3); w,d=mp(k,'wall'),mp(k,'desk'); m=[]
        for r in (0,1): m.append((((w[r,0]*RX+w[r,1]*RY+w[r,2])*(1-BL)+(d[r,0]*RX+d[r,1]*RY+d[r,2])*BL+.5)*s-.5).astype(np.float32))
        lo.append((k,-m[0].min(),m[0].max()-W,-m[1].min(),m[1].max()-H)); o.stdin.write(cv2.remap(f,m[0],m[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).tobytes())
    o.stdin.close(); o.wait(); p.stdout.close(); p.wait(); return lo
lo=[]
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); n=4; e=[FIRST+round((LAST-FIRST)*i/n) for i in range(n+1)]
    with Pool(n) as P: L=np.array(sum(P.map(part,list(zip(e,e[1:]))),[]))
    print('fora da imagem (px, negativo = ok):',L[:,1:].max(0).round(1),'quadros',len(L)); print('APLICADO')
