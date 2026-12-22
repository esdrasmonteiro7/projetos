import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
h4=cv2.imread('layers/h4.png').astype(np.float32); src=cv2.imread('layers/src.png')[:150]
lz=cv2.resize(src,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(np.float32)
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- FILADELFIA (branco) : offset no h4 = (1660,180), escala 0.8 na previa
x0,y0,w,h=1690,180,1800,344
c=h4[y0:y0+h,x0:x0+w]; mn=c.min(2)
a=sm(mn,150,222)
# nucleo da estrela entre D e E: espelha a metade superior das letras (eixo y=212)
ax=212
def mirror(xa,xb):
    for y in range(ax,min(h,2*ax)):
        a[y,xa:xb]=a[2*ax-y,xa:xb]
mirror(int(620/.8)-30,int(738/.8)-30)
a[:, int(724/.8)-30:int(747/.8)-30]=0
np.save('layers/fil_a.npy',a)
cv2.imwrite('z/fila.png',cv2.resize((a*255).astype(np.uint8),None,fx=.85,fy=.85,interpolation=cv2.INTER_AREA))
P=lambda v:int(v/.85)
a=np.load('layers/fil_a.npy'); h,w=a.shape
for y in range(212,min(h,424)):
    yy=424-y
    if yy<P(80): a[y]=0
    else: a[y,P(766):P(840)]=a[yy,P(766):P(840)]
a[:,P(747):P(771)]=0
a[P(276):]=0
a=np.maximum(a,cv2.GaussianBlur(a,(0,0),1.2)*1.25).clip(0,1)
# D: canto da curva
n,lab,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8))
for i in range(1,n):
    if st[i,4]<60 or (st[i,4]<260 and st[i,0]>P(1270) and st[i,3]<30 and st[i,2]<30): a[lab==i]=0
a[:P(78),P(352):P(818)]=0; a[:P(78),P(856):]=0
big=Image.fromarray((a*255).astype(np.uint8)); d=ImageDraw.Draw(big)
def spaced(txt,x0,x1,ytop,cap,font):
    f=ImageFont.truetype(font,100); f=ImageFont.truetype(font,int(100*cap/ (f.getbbox('H')[3]-f.getbbox('H')[1])))
    ws=[f.getlength(c) for c in txt]; sp=(x1-x0-sum(ws))/(len(txt)-1); x=x0; o=f.getbbox('H')[1]
    for c,cw in zip(txt,ws): d.text((x,ytop-o),c,font=f,fill=255); x+=cw+sp
spaced('AD TRADICIONAL',P(388),P(796),P(46),P(22),'fonts/montserrat-600.ttf')
spaced('CONGREGAÇÃO',P(888),P(1246),P(46),P(22),'fonts/montserrat-600.ttf')
al=np.array(big); out=np.dstack([np.full_like(al,255)]*3+[al]); ys,xs=np.where(al>40)
out=out[max(ys.min()-6,0):ys.max()+7,max(xs.min()-6,0):xs.max()+7]; cv2.imwrite('layers/logo_filadelfia.png',out); print(out.shape)
# ---- IEADTEM: retangulo + texto pequeno redigitado
bx=(4600+44,47,4600+411,558); c=h4[bx[1]:bx[3],bx[0]:bx[2]].copy().astype(np.uint8)
im=Image.fromarray(c[:,:,::-1]); d=ImageDraw.Draw(im); yel=tuple(int(v) for v in np.median(c[120:400,5:17].reshape(-1,3),0)[::-1]); print('amarelo',yel)
d.rectangle((0,429,367,511),fill=yel)
for txt,y in (('PRESENÇA ETERNA',432),('DO ESPÍRITO SANTO',466)):
    f=ImageFont.truetype('fonts/comic-neue-700.ttf',31); tw=f.getlength(txt); t=300 if 'PRES' in txt else 322
    L=Image.new('L',(int(tw)+20,50),0); ImageDraw.Draw(L).text((6,4),txt,font=f,fill=255,stroke_width=1); L=L.resize((t,50),Image.LANCZOS)
    L=L.transform(L.size,Image.AFFINE,(1,.18,-6,0,1,0),Image.BICUBIC)
    im.paste((22,40,20),((367-t)//2+2,y-3),L)
im=im.convert('RGBA'); im.save('layers/logo_ieadtem.png'); print(im.size)
# ---- CONFRADTAM
c=h4[0:520,70:760].copy(); L=lz[0:520,70:760]
m=np.zeros(c.shape[:2],np.float32); m[368:412,125:560]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]; c=c*(1-m)+L*m
hsv=cv2.cvtColor(c.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); g=np.zeros(c.shape[:2],np.uint8)
B,G,R=c[...,0],c[...,1],c[...,2]
g[((G>R+14)&(G>B+14)&(G>48))|((R>150)&(R>B+60))|((c.min(2)>150))]=255
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(g); k=1+np.argmax(st[1:,4]); g=((lab==k)*255).astype(np.uint8)
cn,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); g[:]=0; cv2.drawContours(g,cn,-1,255,-1)
g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
al=cv2.GaussianBlur(cv2.erode(g,np.ones((3,3),np.uint8)),(0,0),1.6); al=(sm(al.astype(np.float32),70,190)*255).astype(np.uint8)
out=np.dstack([c.clip(0,255).astype(np.uint8),al]); ys,xs=np.where(al>40); out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite('layers/logo_confradtam.png',out); print(out.shape)
