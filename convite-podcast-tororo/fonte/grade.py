# colour: person and room graded apart; writes full frame + person layer (clean edges)
import sys,os,numpy as np,cv2
cv2.setNumThreads(1); k,n=int(sys.argv[1]),int(sys.argv[2]); ids=[int(x) for x in sys.argv[3:]] or range(1+k,558,n)
W=np.array([.114,.587,.299],np.float32)
def tone(x,gain,con,piv,sat,knee=.86):
    x=x*gain; l=x@W; s=l+con*(l-piv)*(1-np.abs(2*l-1).clip(0,1)); x=x*((s+1e-3)/(l+1e-3))[...,None]; g=(x@W)[...,None]; x=g+(x-g)*sat
    return np.where(x>knee,knee+(1-knee)*np.tanh((x-knee)/(1-knee)),x).clip(0,1)
U=lambda a:cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
def sharp(x,a): return x+a*(x-cv2.GaussianBlur(x,(0,0),2.2))
def run(i):
    f=f'{i:05d}'; im=cv2.imread(f'src/d/{f}.jpg').astype(np.float32)/255; a=cv2.imread(f'src/m/{f}.png',0).astype(np.float32)/255; g=cv2.imread(f'src/g/{f}.jpg').astype(np.float32)/255
    im,a,g=U(im),U(a).clip(0,1),U(g); a=((a-.03)/.94).clip(0,1)
    s=((a-.90)/.10).clip(0,1)[...,None]; F=im*s+g*(1-s)                                                   # solid body from the footage, soft edge from the matting colour
    F=tone(sharp(F,.55).clip(0,1.2),np.array([1.11,1.10,1.13],np.float32),.22,.42,1.06)
    B=tone(im,np.array([1.17,1.165,1.165],np.float32),.10,.50,.90)
    A=a[...,None]; cv2.imwrite(f'web/p/{f}.jpg',((F*A+B*(1-A))*255+.5).astype(np.uint8),[1,94])
    cv2.imwrite(f'web/a/{f}.webp',(np.dstack([F,a])*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
for i in ids:
    if os.path.exists(f'web/a/{i:05d}.webp') and not sys.argv[3:]: continue
    run(i)
