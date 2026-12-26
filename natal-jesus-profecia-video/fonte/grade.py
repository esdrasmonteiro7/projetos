"""HLG BT.2020 -> graded Rec.709, as a per-shot 3D LUT (all maths in linear light / OKLab)."""
import numpy as np, subprocess, sys, os
M2020_709=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
I1,I2=np.linalg.inv(M1),np.linalg.inv(M2)
def hlg_lin(e):
    a,b,c=.17883277,.28466892,.55991073
    return np.where(e<=.5,e*e/3,(np.exp((e-c)/a)+b)/12)/.265     # 1.0 = HLG reference white
def lab(rgb): return np.cbrt(np.maximum(rgb,0)@M1.T)@M2.T
def rgb(l): return ((l@I2.T)**3)@I1.T
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def film(L):
    """filmic S on OKLab lightness: soft lifted toe, gentle contrast, long shoulder"""
    x=np.clip(L,0,1.6)
    p=.54; k=1.38
    s=np.where(x<p,p*(x/p)**k,x)
    hi=p+(1-p)*(1-np.exp(-(s-p)/(1-p)*1.35))*1.0
    y=np.where(s<p,s,hi)
    return .050+y*.940
def look(sig,ev=0.,cast=(0,0),target=(.004,.012),sat=1.,amber=0.,csh=.0):
    lin=np.maximum(hlg_lin(sig)@M2020_709.T,0)*2**ev
    o=lab(lin); L,a,b=o[...,0],o[...,1],o[...,2]
    # cast removal proportional to lightness (a light-source cast scales with luminance)
    w=np.clip(L/.8,0,1.25)
    a=a-(cast[0]-target[0])*w; b=b-(cast[1]-target[1])*w
    C=np.hypot(a,b)+1e-9; h=np.arctan2(b,a)
    if amber:                                                     # lemon/green-yellow light -> candle gold
        t=np.exp(-((h-np.deg2rad(98))/np.deg2rad(26))**2)*amber
        h=h-t*np.deg2rad(26); C=C*(1-.18*t)
        r=np.exp(-((h-np.deg2rad(2))/np.deg2rad(24))**2)*smooth(C,.045,.11)*amber   # magenta velvet -> crimson
        h=h+r*np.deg2rad(23); L=L*(1-.12*r); C=C*(1+.06*r)
    C=C*sat; C=.21*np.tanh(C/.21)                                 # film-like saturation compression
    L=film(L)
    a,b=C*np.cos(h),C*np.sin(h)
    sh=1-smooth(L,.08,.50); hi=smooth(L,.60,.98)
    a=a-.0125*sh+.0025*hi; b=b-.0145*sh+.0170*hi                  # teal shadows, cream highlights
    lin=rgb(np.stack([L,a,b],-1))
    y=(lin@np.array([.2126,.7152,.0722]))[...,None]               # gamut: pull to luma instead of clipping hue
    mx=lin.max(-1,keepdims=True); mn=lin.min(-1,keepdims=True)
    k=np.ones_like(y); k=np.minimum(k,np.where(mx>1,(1-y)/np.maximum(mx-y,1e-6),1)); k=np.minimum(k,np.where(mn<0,y/np.maximum(y-mn,1e-6),1))
    lin=np.clip(y+(lin-y)*np.clip(k,0,1),0,1)
    return np.where(lin<=.0031308,lin*12.92,1.055*np.maximum(lin,1e-9)**(1/2.4)-.055)
def cube(path,n=49,**kw):
    g=np.linspace(0,1,n); B,G,R=np.meshgrid(g,g,g,indexing='ij')
    o=look(np.stack([R,G,B],-1).reshape(-1,3),**kw)
    with open(path,'w') as f:
        f.write(f'LUT_3D_SIZE {n}\n'); np.savetxt(f,o,fmt='%.5f')
def frames(src,ts,w=216,h=384):
    out=[]
    for t in ts:
        r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',src,'-frames:v','1','-vf',f'scale={w}:{h}:in_color_matrix=bt2020nc,format=rgb48le','-f','rawvideo','-pix_fmt','rgb48le','-'],capture_output=True)
        if len(r.stdout)==w*h*6: out.append(np.frombuffer(r.stdout,np.uint16).reshape(h,w,3)/65535.)
    return np.stack(out)
def auto(src,ts,**over):
    """measure exposure and light cast of a shot, return look() params"""
    f=frames(src,ts).reshape(-1,3); lin=np.maximum(hlg_lin(f)@M2020_709.T,0); o=lab(lin); L=o[:,0]
    p50,p90,p97=np.percentile(L,[50,90,97]); m=(L>np.percentile(L,72))&(L<np.percentile(L,98))
    cast=np.median(o[m,1:],0); amb=np.hypot(*cast)>.085
    ev=np.clip(np.log2((.88/p90)**3)*.62,-1.1,1.3) if not amb else np.clip(np.log2((.80/p90)**3)*.62,-1.,1.4)
    w=np.clip(p90*2**(ev/3)/.8,.3,1.25); c=cast*2**(ev/3)/w
    if amb: d=dict(ev=float(ev),cast=tuple(c),target=(.016,.066),sat=.95,amber=.85)
    else:   d=dict(ev=float(ev),cast=tuple(c),target=(.004,.014),sat=.92,amber=0.)
    d.update(over); return d,dict(p50=p50,p90=p90,cast=cast,amb=bool(amb))
if __name__=='__main__':
    import cv2
    B='/tmp/claude-0/s/022344465490/scratchpad'
    T=[('8782',2),('8803',1.5),('8806',9),('8788',1.5),('8807',2),('8866',14),('8815',4.7),('8818',7),('8827',5.5),('8831',4),('8836',5),('8839',5),('8843',17),('8846',7),('8850',1.5),('8853',15),('8854',1),('8857',.6),('8859',33),('8864',12)]
    if len(sys.argv)>2: T=[(x.split('@')[0],float(x.split('@')[1])) for x in sys.argv[2:]]
    R=[]
    for b,t in T:
        s=f'{B}/raw/{b}.mov'; d,i=auto(s,[t]); f=frames(s,[t],270,480)[0]
        g=look(f.reshape(-1,3),**d).reshape(480,270,3); R.append((g[...,::-1]*255).astype(np.uint8).copy())
        cv2.putText(R[-1],f'{b} {t} ev{d["ev"]:.1f}',(4,16),0,.45,(255,255,255),1); print(b,{k:np.round(v,3).tolist() if not isinstance(v,bool) else v for k,v in i.items()},round(d['ev'],2))
    while len(R)%7: R.append(np.zeros_like(R[0]))
    cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else B+'/test/g.jpg',np.vstack([np.hstack(R[i:i+7]) for i in range(0,len(R),7)]))
