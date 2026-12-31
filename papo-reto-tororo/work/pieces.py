import cv2,numpy as np,json
from scipy import ndimage as nd
OUT='../stage/a/'
im=cv2.imread('../an/logo.png',-1); im[im[...,3]<24]=0; a=im[...,3]
rgb=im[...,:3].astype(np.float32); V=rgb.max(2); mn=rgb.min(2); sat=V-mn
face=(V>205)&(sat>90)&(a>200); face=nd.binary_opening(face,iterations=2)
lab,n=nd.label(face); ob=nd.find_objects(lab); sz=nd.sum(face,lab,range(1,n+1))
names={'P1':(192,238),'A1':(303,246),'P2':(429,230),'O1':(534,215),'R1':(685,175),'E1':(815,177),'T1':(910,163),'O2':(1005,155),'C':(214,484),'Oc':(284,473),'M':(358,457),'T2':(476,413),'O3':(584,423),'R2':(703,405),'O4':(813,392),'R3':(934,377),'O5':(1045,364)}
seeds=np.zeros(a.shape,np.int32); order=list(names)
for i,(s,o) in enumerate(zip(sz,ob)):
    if s<900: continue
    x,y=o[1].start,o[0].start
    k=min(names,key=lambda q:abs(names[q][0]-x)+abs(names[q][1]-y)); seeds[lab==i+1]=order.index(k)+1
# acento do ultimo O
acc=(V>150)&(sat>90)&(a>200); l2,_=nd.label(acc); 
yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]
seeds[(acc)&(xx>1075)&(xx<1142)&(yy>312)&(yy<352)]=17
ink=(mn<200)&(a>128); L,m=nd.label(ink,structure=np.ones((3,3)))
big=np.isin(L,[int(np.unique(L[seeds==k+1])[-1]) for k in range(17)])
# watershed: custo alto no contorno escuro
grad=(255-V).astype(np.uint8); w=cv2.cvtColor(grad,cv2.COLOR_GRAY2BGR)
mk=seeds.copy(); mk[~big]=99; mk=cv2.watershed(w,mk.astype(np.int32))
# borda (-1) vai ao vizinho mais proximo
bad=(mk==-1); idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); mk=mk[tuple(idx)]
mk[~big]=0; mk[mk==99]=0
miss=big&(mk==0); s2=np.where(mk>0,mk,0); idx=nd.distance_transform_edt(s2==0,return_distances=False,return_indices=True); mk=np.where(miss,s2[tuple(idx)],mk)
meta={'letters':[],'bits':[]}
def save(mask,name,kind):
    if kind=='letters':
        core=nd.binary_opening(mask,iterations=2); l,q=nd.label(core); zz=nd.sum(core,l,range(1,q+1)); keep=np.isin(l,[i+1 for i,z in enumerate(zz) if z>=(500 if name!='L_O5' else 250)])
        mask=nd.binary_dilation(keep,iterations=3)&mask
        holes=nd.binary_fill_holes(mask)&~mask; hl,hn=nd.label(holes); hz=nd.sum(holes,hl,range(1,hn+1)); mask=mask|np.isin(hl,[i+1 for i,z in enumerate(hz) if z<260])
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33)); ol=cv2.dilate(nd.binary_fill_holes(mask).astype(np.uint8)*255,k); ol=cv2.GaussianBlur(ol,(5,5),0); yy_,xx_=np.where(ol>0); X0,X1,Y0,Y1=xx_.min(),xx_.max()+1,yy_.min(),yy_.max()+1
        oo=np.full(ol.shape+(4,),255,np.uint8); oo[...,3]=ol; cv2.imwrite(OUT+name+'_o.png',cv2.resize(oo[Y0:Y1,X0:X1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)); ometa=dict(ox=int(X0),oy=int(Y0),ow=int(X1-X0),oh=int(Y1-Y0))
    else: ometa={}
    ys,xs=np.where(mask); x0,x1,y0,y1=xs.min()-4,xs.max()+5,ys.min()-4,ys.max()+5
    # alfa suave 
    soft=cv2.GaussianBlur(mask.astype(np.float32),(3,3),0); soft=np.maximum(soft*0,mask.astype(np.float32))
    soft=cv2.GaussianBlur(cv2.dilate(mask.astype(np.float32),np.ones((2,2))),(3,3),.7)
    o=im.copy(); o[...,3]=(a*np.clip(soft,0,1)).astype(np.uint8)
    c=o[y0:y1,x0:x1]; c=cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); cv2.imwrite(OUT+name+'.png',c)
    meta[kind].append(dict(n=name,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),**ometa))
for i,k in enumerate(order): save(mk==i+1,'L_'+k,'letters')
# base branca (silhueta) sem as letras
main=nd.label(a>60)[0]; sil=main==main[300,250]
base=np.zeros_like(im); base[...,:3]=255; f=nd.binary_fill_holes(sil); base[...,3]=np.where(sil,a,0)
cv2.imwrite(OUT+'logo_base.png',cv2.resize(base,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
cv2.imwrite(OUT+'logo_full.png',cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
# enfeites soltos
others=[(j,s) for j in range(1,main.max()+1) if (s:=(main==j).sum())>200 and not sil[main==j].any()]
for q,(j,s) in enumerate(others): save(main==j,f'bit{q}','bits')
small=[j for j in range(1,m+1) if 200<(L==j).sum()<3000 and sil[L==j].any() and not big[L==j].any()]
for q,j in enumerate(small): save(nd.binary_fill_holes(L==j),f'ink{q}','bits')
# cabeca
h=cv2.imread('../an/cabeca.png',-1); h[h[...,3]<24]=0; l,_=nd.label(h[...,3]>60); s=nd.sum(np.ones(l.shape),l,range(1,l.max()+1)); keep=nd.binary_dilation(l==(np.argmax(s)+1),iterations=3); h[~keep]=0
cv2.imwrite(OUT+'head.png',h); ys,xs=np.where(h[...,3]>10); meta['head']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
json.dump(meta,open(OUT+'meta.json','w'))
print(len(meta['letters']),meta['bits'],meta['head'])
# explodida p/ conferir
C=np.full((900,1500,3),(90,40,20),np.uint8)
for i,p in enumerate(meta['letters']):
    g=cv2.imread(OUT+p['n']+'.png',-1); g=cv2.resize(g,(p['w'],p['h']),interpolation=cv2.INTER_AREA); X=int((p['x']-150)*1.28+20); Y=int((p['y']-100)*1.35+20)
    H,W=g.shape[:2]; H=min(H,900-Y);W=min(W,1500-X); al=g[:H,:W,3:]/255; C[Y:Y+H,X:X+W]=(C[Y:Y+H,X:X+W]*(1-al)+g[:H,:W,:3]*al)
cv2.imwrite('exp.png',C)
