import sys,os,glob,numpy as np,cv2
B='/tmp/claude-0/s/022344465490/scratchpad/v4/'; cv2.setNumThreads(1)
K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def near(d):
    t=np.median(d[560:840,200:376]); m=(d>t*.70).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,K(5))
    n,l,s,_=cv2.connectedComponentsWithStats(m); k=l[700,288] or 1+np.argmax(s[1:,4]); m=(l==k).astype(np.uint8)
    p=cv2.copyMakeBorder(m,0,1,0,0,cv2.BORDER_CONSTANT,value=1); c,_=cv2.findContours(p,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=np.zeros_like(p); cv2.drawContours(q,[max(c,key=cv2.contourArea)],-1,1,-1); return q[:-1]
def alpha(i):
    d=cv2.imread(B+f'src/pd/{i:05d}.png',0).astype(np.float32); a=cv2.imread(B+f'src/pm/{i:05d}.png',0).astype(np.float32)/255; m=near(d)
    inn=cv2.erode(m,K(11)); out=cv2.dilate(m,K(5)); fi=cv2.GaussianBlur(inn.astype(np.float32),(0,0),2.5); fo=cv2.GaussianBlur(out.astype(np.float32),(0,0),2.)
    a=np.maximum(a*fo,fi); h=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6); y=np.clip((np.arange(1024)-520)/80,0,1)[:,None]                  # torso: MODNet eats white shirt / cuffs, trust depth there
    A=np.maximum(a,h*y); a0=cv2.imread(B+f'src/pm/{i:05d}.png',0).astype(np.float32)/255; t=np.median(d[560:840,200:376]); q=cv2.morphologyEx(((a0<.30)&(A>.3)).astype(np.uint8),cv2.MORPH_OPEN,K(2)); n,l,s,_=cv2.connectedComponentsWithStats(q); H=np.zeros_like(a)
    for k in range(1,n):                                                             # gaps between arm and body, and the sofa: far away in depth -> not him
        if s[k,4]>90 and np.percentile(d[l==k],40)<t*.80: H[l==k]=1
    im=cv2.resize(cv2.imread(B+f'src/p/{i:05d}.jpg'),(576,1024),interpolation=cv2.INTER_AREA).astype(np.int16); sat=im.max(2)-im.min(2); S=((sat<34)&(im.mean(2)>70)&(d<t*.86)&(A>.2)).astype(np.uint8); S[:720]=0; S=cv2.morphologyEx(S,cv2.MORPH_OPEN,K(3)); S=cv2.dilate(S,K(4))*(d<t*.92); g=((sat<13)&(im.mean(2)>112)&(im.mean(2)<182)).astype(np.uint8); g[:850]=0; g[:,:440]=0; g=cv2.morphologyEx(g,cv2.MORPH_OPEN,K(3)); n,l,q2,_=cv2.connectedComponentsWithStats(g)
    for k in range(1,n):                                                             # the sofa always touches the right edge
        if q2[k,4]>150 and q2[k,0]+q2[k,2]>=572: S=np.maximum(S,cv2.dilate((l==k).astype(np.uint8),K(5)))
    H=cv2.dilate(H,K(3)); a0=np.where(S>0,0,a0); H=np.maximum(H,S); return np.minimum(A,1-cv2.GaussianBlur(H,(0,0),1.2)*(1-a0)).clip(0,1)
def grade(im):
    x=im.astype(np.float32)/255; x*=np.array([1.045,1.0,.975],np.float32); l=x@np.array([.114,.587,.299],np.float32); s=l+.10*(l-.42)*(1-abs(2*l-1).clip(0,1))*2; x*=((s+1e-3)/(l+1e-3))[...,None]
    g=x@np.array([.114,.587,.299],np.float32); w=(x[...,2]-x[...,0]).clip(0,1); sat=1.06-.22*np.clip((w-.45)/.4,0,1); x=g[...,None]+(x-g[...,None])*sat[...,None]; k=.86; x=np.where(x>k,k+(1-k)*np.tanh((x-k)/(1-k)),x); return (x.clip(0,1)*255+.5).astype(np.uint8)
def rim(im,a):
    """the wall and the tree tint the soft edge: replace the colour there with the colour of the solid inside"""
    A=cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA); s=cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA).astype(np.float32); w=(A>.985).astype(np.float32); w=cv2.erode(w,K(2))
    q=cv2.GaussianBlur(w,(0,0),5)+1e-4; f=np.dstack([cv2.GaussianBlur(s[...,c]*w,(0,0),5)/q for c in range(3)]); f=cv2.resize(f,(1080,1920)); al=cv2.resize(a,(1080,1920)); k=(np.clip((1-al)/.5,0,1)*np.clip(cv2.resize(q,(1080,1920))*40,0,1))[...,None]*.85
    return (im*(1-k)+f*k).clip(0,255).astype(np.uint8)
def run(i):
    im=grade(cv2.imread(B+f'src/p/{i:05d}.jpg')); a=alpha(i); a=np.clip((a-.06)/.90,0,1); f=f'{i:05d}'; im=rim(im,a); A=(cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC).clip(0,1)*255+.5).astype(np.uint8); im2=im.copy(); im2[A==0]=0; cv2.imwrite(B+f'web/c/{f}.webp',np.dstack([im2,A]),[cv2.IMWRITE_WEBP_QUALITY,93]); return im,a
if __name__=='__main__':
    F=[*range(1,301),*range(562,686),*range(930,1269)]
    if sys.argv[1]=='t':
        R=[]; bg=[cv2.imread(B+f'web/img/{n}.jpg') for n in('claro','noite')]
        for n_,i in enumerate(map(int,sys.argv[2:])):
            if not os.path.exists(B+f'src/pd/{i:05d}.png'): print('falta',i); continue
            im,a=run(i); a=cv2.resize(a,(1080,1920))[...,None]; R.append(cv2.resize((im*a+bg[n_%2]*(1-a)).astype(np.uint8),(400,711),interpolation=cv2.INTER_AREA))
        cv2.imwrite(B+'ref/cut.jpg',np.hstack(R))
    else:
        k,n=int(sys.argv[1]),int(sys.argv[2]); [run(i) for i in F[k::n] if not os.path.exists(B+f'web/c/{i:05d}.webp') and os.path.exists(B+f'src/pd/{i:05d}.png')]
