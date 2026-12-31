import pillow_heif,glob,io,numpy as np,cv2,cor; from PIL import Image,ImageOps,ImageCms; pillow_heif.register_heif_opener()
from concurrent.futures import ThreadPoolExecutor as T
def go(f):
    n=f[-9:-5]; i=ImageOps.exif_transpose(Image.open(f)); icc=i.info.get('icc_profile'); i=ImageCms.profileToProfile(i.convert('RGB'),ImageCms.ImageCmsProfile(io.BytesIO(icc)),ImageCms.createProfile('sRGB')) if icc else i.convert('RGB'); i=i.resize((1500,2000),Image.LANCZOS); a=np.asarray(i)/255.; d=cor.auto(a[::6,::6],False,dev={'0495':.1}.get(n,.05)); o=np.concatenate([cor.look(b.reshape(-1,3),**d).reshape(b.shape) for b in np.array_split(a,8)]); cv2.imwrite(f'web/img/{n}.jpg',(o[...,::-1]*255).round().astype(np.uint8),[1,93]); return n,round(d['ev'],2),cv2.resize((o[...,::-1]*255).astype(np.uint8),(375,500),interpolation=cv2.INTER_AREA)
with T(2) as e: R=list(e.map(go,sorted(glob.glob('raw/*.HEIC')+glob.glob('raw/*.heic'))))
print([r[:2] for r in R]); cv2.imwrite('ref/fg.jpg',np.hstack([r[2] for r in R]),[1,92])
m=cv2.imread('web/img/logo.png',-1)                          # the three stars become their own layers; the mark itself is untouched
if m.dtype!=np.uint8: m=(m>>8).astype(np.uint8)
y=(m[...,3]>90)&(m[...,2]>170)&(m[...,0]<110); n,l,s,c=cv2.connectedComponentsWithStats(y.astype(np.uint8)); S=sorted([k for k in range(1,n) if s[k][4]>1200 and s[k][1]<140],key=lambda k:s[k][0]); print([tuple(s[k]) for k in S]); r=m.copy()
for j,k in enumerate(S):
    x,yy,w,h,_=s[k]; p=7; x0,y0,x1,y1=x-p,max(0,yy-p),x+w+p,yy+h+p; q=np.zeros_like(m[y0:y1,x0:x1]); q[:]=m[y0:y1,x0:x1]; near=cv2.dilate((l[y0:y1,x0:x1]==k).astype(np.uint8),np.ones((15,15)))>0; q[~near]=0; cv2.imwrite(f'web/img/star{j}.png',q); z=r[y0:y1,x0:x1]; z[near]=0; print(j,x0,y0,x1-x0,y1-y0)
cv2.imwrite('web/img/marca.png',r)
