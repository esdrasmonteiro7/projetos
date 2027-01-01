import numpy as np, cv2
al=np.load('al3.npy'); F=np.load('F3.npy')          # BGR 0..1
# limpa o granulado de compressao sem apagar textura
dn=F.astype(np.float32)
lab=cv2.cvtColor(dn,cv2.COLOR_BGR2Lab); L,a,b=cv2.split(lab)
# curva unica e suave: abre sombra e meio-tom, segura o preto do cabelo e as altas luzes
xs=np.array([0,4,10,18,28,40,55,70,85,100],float)
ys=np.array([0,4.5,14,27.5,41,53.5,66,77.5,89,100],float)
from scipy.interpolate import PchipInterpolator
lut=PchipInterpolator(xs,ys)
L2=lut(np.clip(L,0,100)).astype(np.float32)
# sombra do rosto: ganho adicional de baixa frequencia, sem criar borda
base=cv2.GaussianBlur(L2*al,(0,0),55)/np.maximum(cv2.GaussianBlur(al,(0,0),55),.05)
L2=L2*(1+.22*np.clip(1-base/58,0,1)*np.clip(L2/24,0,1))
# tira o esverdeado, aquece a pele
sk=np.clip((b-6)/14,0,1)
a2=a*1.04+1.6+3.0*sk; b2=b*1.06+1.6+b*.10*sk
# sombras puxam de leve para o azul do fundo
sh=np.clip(1-L2/35,0,1); b2-=3.5*sh
g=cv2.cvtColor(cv2.merge([L2.astype(np.float32),a2.astype(np.float32),b2.astype(np.float32)]),cv2.COLOR_Lab2BGR).clip(0,1)
g=(g+.22*(g-cv2.GaussianBlur(g,(0,0),3))).clip(0,1)
# cisco de fundo entre o rosto e o celular: segue a linha do rosto ate o aparelho
x0,y0=1215,1035; yy,xx=np.mgrid[y0:y0+56,x0:x0+75].astype(np.float32); vx=(xx-x0)*7; vy=(yy-y0)*7
face=452-(vy*.435)                                   # borda do rosto neste trecho
lum=g[y0:y0+56,x0:x0+75].max(2)
kill=np.clip((vx-face+4)/14,0,1)*np.clip((lum-.16)/.14,0,1)*(vy<392)
al[y0:y0+56,x0:x0+75]*=1-cv2.GaussianBlur(kill.astype(np.float32),(0,0),.7)
# luz do fundo vazando de leve na borda, para assentar no azul
edge=np.clip(1-cv2.GaussianBlur(al,(0,0),14),0,1)*al
g=(1-(1-g)*(1-np.array((.95,.42,.14))*(edge*.30)[...,None])).astype(np.float32).clip(0,1)
out=np.dstack([g,al]); cv2.imwrite('pessoa.png',(out*255+.5).astype(np.uint8))
C=np.array((150,62,18))/255
p=lambda q:(q*al[...,None]+C*(1-al[...,None]))
cv2.imwrite('chk.png',cv2.resize((np.hstack([p(F),p(g)])[:2500]*255).astype(np.uint8),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
