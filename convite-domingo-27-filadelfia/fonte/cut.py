import sys,os,glob,numpy as np,cv2
B='/tmp/claude-0/s/022344465490/scratchpad/v2/'; cv2.setNumThreads(1)
K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def near(d):
    t=np.median(d[560:840,200:376]); m=(d>t*.70).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,K(5))
    n,l,s,_=cv2.connectedComponentsWithStats(m); k=l[700,288] or 1+np.argmax(s[1:,4]); m=(l==k).astype(np.uint8)
    p=cv2.copyMakeBorder(m,0,1,0,0,cv2.BORDER_CONSTANT,value=1); c,_=cv2.findContours(p,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=np.zeros_like(p); cv2.drawContours(q,[max(c,key=cv2.contourArea)],-1,1,-1); return q[:-1]
def alpha(i):
    d=cv2.imread(B+f'src/pd/{i:05d}.png',0).astype(np.float32); a=cv2.imread(B+f'src/pm/{i:05d}.png',0).astype(np.float32)/255; m=near(d)
    inn=cv2.erode(m,K(11)); out=cv2.dilate(m,K(5)); fi=cv2.GaussianBlur(inn.astype(np.float32),(0,0),2.5); fo=cv2.GaussianBlur(out.astype(np.float32),(0,0),2.)
    a=np.maximum(a*fo,fi); h=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6); y=np.clip((np.arange(1024)-520)/80,0,1)[:,None]                  # torso: MODNet eats white shirt / cuffs, trust depth there
    return np.maximum(a,h*y).clip(0,1)
def grade(im):
    x=im.astype(np.float32)/255; x*=np.array([1.045,1.0,.975],np.float32); l=x@np.array([.114,.587,.299],np.float32); s=l+.10*(l-.42)*(1-abs(2*l-1).clip(0,1))*2; x*=((s+1e-3)/(l+1e-3))[...,None]
    g=x@np.array([.114,.587,.299],np.float32); w=(x[...,2]-x[...,0]).clip(0,1); sat=1.06-.22*np.clip((w-.45)/.4,0,1); x=g[...,None]+(x-g[...,None])*sat[...,None]; k=.86; x=np.where(x>k,k+(1-k)*np.tanh((x-k)/(1-k)),x); return (x.clip(0,1)*255+.5).astype(np.uint8)
def run(i):
    im=grade(cv2.imread(B+f'src/p/{i:05d}.jpg')); a=alpha(i); f=f'{i:05d}'
    cv2.imwrite(B+f'web/p/{f}.jpg',im,[1,93]); la=np.zeros((1024,576,4),np.uint8); la[...,3]=(a*255+.5).astype(np.uint8); cv2.imwrite(B+f'web/a/{f}.png',la,[16,3])
    s=cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA).astype(np.float32); w=1-cv2.dilate(cv2.resize(a,(540,960)),K(5)); w=(w**2)[...,None]+1e-3
    L=(s/255)**2.2; n=cv2.GaussianBlur(L*w,(0,0),13); q=cv2.GaussianBlur(w,(0,0),13)[...,None]; o=(n/q).clip(0,1)**(1/2.2)*255; cv2.imwrite(B+f'web/b/{f}.jpg',o.astype(np.uint8),[1,88])
if __name__=='__main__':
    if sys.argv[1]=='t':
        R=[]
        for i in map(int,sys.argv[2:]):
            if not os.path.exists(B+f'src/pd/{i:05d}.png'): continue
            run(i); im=cv2.imread(B+f'web/p/{i:05d}.jpg'); a=cv2.resize(cv2.imread(B+f'web/a/{i:05d}.png',-1)[...,3],(1080,1920))[...,None]/255.; b=cv2.resize(cv2.imread(B+f'web/b/{i:05d}.jpg'),(1080,1920))
            R.append(cv2.resize((im*a+np.array([70,200,70])*(1-a)).astype(np.uint8),(360,640))); R.append(cv2.resize((im*a+b*.8*(1-a)).astype(np.uint8),(360,640)))
        cv2.imwrite(B+'ref/cut.jpg',np.hstack(R))
    else:
        k,n=int(sys.argv[1]),int(sys.argv[2]); [run(i) for i in range(1+k,650,n) if not os.path.exists(B+f'web/b/{i:05d}.jpg')]
