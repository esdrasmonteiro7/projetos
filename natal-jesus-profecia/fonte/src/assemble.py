import cv2,numpy as np
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
t=cv2.imread('layers/t4.png'); H,W=t.shape[:2]; t2=cv2.resize(t,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32)
a=np.load('layers/title_alpha_raw.npy')
# refina a borda: matte da IA como guia + ouro (quente/claro) na faixa de incerteza
B,G,R=t2[...,0],t2[...,1],t2[...,2]
warm=sm(R-B,18,60)
core=cv2.erode((a>.6).astype(np.uint8),np.ones((7,7)));  near=cv2.dilate((a>.35).astype(np.uint8),np.ones((5,5)))
al=np.where(core>0,1,np.where(near>0,np.maximum(np.minimum(a,1)*0.35+warm*.65,0)*sm(a+warm*.6,.25,.85),0))
al=cv2.GaussianBlur(al.astype(np.float32),(0,0),.9); al=sm(al,.18,.86)
al[656:]=0
n,lab,st,_=cv2.connectedComponentsWithStats((al>.02).astype(np.uint8))
for i in range(1,n):
    if st[i,4]<4000: al[lab==i]=0
out=np.dstack([t2,al*255]).clip(0,255).astype(np.uint8); cv2.imwrite('layers/jesus_2x.png',out)   # origem cartaz (120,284) escala 2
# subtitulo dourado (y 600-672 do cartaz)
s=t2[2*(606-284):2*(668-284)]; mx=s.max(2); blur=cv2.GaussianBlur(mx,(0,0),25)
sat=(s[...,2]-s[...,0]); sa=sm(sat-cv2.GaussianBlur(sat,(0,0),25)*.6,35,95)*sm(mx,90,150)
n,lab,st,_=cv2.connectedComponentsWithStats((sa>.25).astype(np.uint8))
for i in range(1,n):
    if st[i,4]<70: sa[lab==i]=0
sub=np.dstack([s,sa*255]).clip(0,255).astype(np.uint8); cv2.imwrite('layers/sub_2x.png',sub); print(out.shape,sub.shape)
for nm,bg in (('g',(0,200,0)),('w',(235,235,235))):
    c=np.full((H//2,W//2,3),bg,np.float32); c=c*(1-out[...,3:]/255.)+out[...,:3]*(out[...,3:]/255.)
    y=2*(606-284); q=c[y:y+sub.shape[0]]; c[y:y+sub.shape[0]]=q*(1-sub[...,3:]/255.)+sub[...,:3]*(sub[...,3:]/255.)
    cv2.imwrite(f'z/jt_{nm}.jpg',cv2.resize(c,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
