# balões metalizados: letra -> campo inflado (Poisson) -> malha com costura e rugas
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
from fontTools.ttLib import TTFont
import os
if not os.path.exists('pop800.ttf'): f=TTFont('../npm/p/package/files/poppins-latin-800-normal.woff2'); f.flavor=None; f.save('pop800.ttf')
def mask(n,H=440,pad=46):
    S=4
    if n in '0123456789':
        ft=ImageFont.truetype('pop800.ttf',int(H*S*1.42)); b=ft.getbbox(n); im=Image.new('L',(b[2]-b[0]+2*pad*S,b[3]-b[1]+2*pad*S)); ImageDraw.Draw(im).text((pad*S-b[0],pad*S-b[1]),n,font=ft,fill=255)
    else:
        W=int(H*1.08); im=Image.new('L',(W*S+2*pad*S,H*S+2*pad*S)); t=np.linspace(0,2*np.pi,800)
        if n=='heart': x=16*np.sin(t)**3; y=-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); x=x/17; y=(y-2.6)/15.5
        else:
            k=np.arange(10); r=np.where(k%2==0,1.0,.50); a=k*np.pi/5-np.pi/2; x=r*np.cos(a); y=r*np.sin(a)+.06
        ImageDraw.Draw(im).polygon([(im.width/2+q*H*S*.52,im.height/2+w*H*S*.52) for q,w in zip(x,y)],fill=255)
    a=np.asarray(im,float)/255; a=np.asarray(Image.fromarray((a*255).astype('u1')).resize((im.width//S,im.height//S),Image.LANCZOS),float)/255
    r={'heart':9,'star':13}.get(n,8); return gaussian_filter(a,r)-.5      # cantos arredondados
def build(n):
    s=mask(n); M=s>0; h,w=M.shape
    din=distance_transform_edt(M); dout=distance_transform_edt(~M); sd=np.where(M,din-.5,-(dout-.5)); sd=gaussian_filter(sd,1.0)
    u=np.zeros((h,w)); 
    # Poisson por multirresolução simples
    for sc in (8,4,2,1):
        m=cv2.resize(M.astype('f4'),(w//sc,h//sc),interpolation=cv2.INTER_AREA)>.5; v=cv2.resize(u.astype('f4'),(w//sc,h//sc)).astype(float)
        for _ in range(1500 if sc>1 else 500):
            p=np.pad(v,1); v=(.25*(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+sc*sc))*m
        u=cv2.resize(v.astype('f4'),(w,h)).astype(float)
    R=din.max(); u=np.maximum(u,0)*M; prof=u/u.max(); T=R*(.98 if n not in('heart','star') else .62)
    z2=(T**2)*prof**.92; z2=np.where(M,z2,-(dout**2)*6)                         # negativo fora
    k=np.where(M,np.clip(din/3,0,1),1); z2=np.where(M,np.maximum(z2,(din*2.2)*k),z2)
    D=int(T+8); zs=np.arange(-D,D+1); F1=z2[None]-(zs[:,None,None]**2)
    F1=F1/(2*np.sqrt(np.abs(z2[None])+(zs[:,None,None])**2)+6)                  # ~distância
    F2=np.minimum(sd[None]+7.5,1.5-np.abs(zs[:,None,None])*1.0)                 # aba da costura
    F=np.maximum(F1,F2).astype('f4'); V,Fa,N,_=marching_cubes(F,0,step_size=1)
    z,y,x=V[:,0]-D,V[:,1],V[:,2]; nz=np.stack([N[:,2],N[:,1],N[:,0]],1)
    # coordenada ao longo da costura
    cs,_=cv2.findContours((cv2.resize(s.astype('f4'),(w*2,h*2))>0).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    lab=np.zeros((h*2,w*2)); B=np.ones((h*2,w*2),bool); off=0
    for c in cs:
        c=c[:,0]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]/2; lab[c[:,1],c[:,0]]=d+off; B[c[:,1],c[:,0]]=False; off+=d[-1]+37
    _,ix=distance_transform_edt(B,return_indices=True); arc=lab[ix[0],ix[1]]
    yi=np.clip((y*2).round().astype(int),0,h*2-1); xi=np.clip((x*2).round().astype(int),0,w*2-1); q=arc[yi,xi]; d=map_coordinates(din,[y,x],order=1)
    rg=np.random.default_rng(3); nq=int(off)+50; L=gaussian_filter(rg.standard_normal(nq),4.2); L/=np.abs(L).max(); L2=gaussian_filter(rg.standard_normal(nq),9); L2/=np.abs(L2).max(); am=.45+.55*np.clip(gaussian_filter(rg.standard_normal(nq),30)*9,-1,1)
    I=lambda A:np.interp(q,np.arange(nq),A)
    wr=I(L)*np.exp(-d/(R*.30))*2.6*I(am)+I(L2)*np.exp(-d/(R*.55))*2.6
    onf=(np.abs(z)<2.2)&(d<=1); wr=np.where(onf,0,wr)*np.clip(np.abs(z)/8,0,1); P=np.stack([x,y,z],1)+(-nz)*wr[:,None]*(-1)
    fl=(d<=0)&(np.abs(z)<3); P[fl,2]+=I(L)[fl]*1.6
    c=(np.array([x.min()+x.max(),y.min()+y.max()])/2); P[:,0]-=c[0]; P[:,1]-=c[1]; P/=440.; P[:,1]*=-1
    np.savez(f'm_{n}.npz',v=P.astype('f4')[:,[0,2,1]]*[1,-1,1],f=Fa.astype('i4')); print(n,len(P),len(Fa),P.min(0).round(2),P.max(0).round(2),'R',R)
build(sys.argv[1])
