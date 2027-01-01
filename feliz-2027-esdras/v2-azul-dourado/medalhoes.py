# recorta as fotos dos parceiros para os medalhoes: (arquivo, centro x, centro y, raio) em px de uma largura de 1126
from PIL import Image, ImageOps
for i,(f,cx,cy,r) in enumerate((('am1.jpg',640,985,455),('am2.jpg',540,812,300))):
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); k=im.width/1126
    im.crop([round(v*k) for v in (cx-r,cy-r,cx+r,cy+r)]).resize((680,680),Image.BICUBIC).save(f'med{i+1}.png')
