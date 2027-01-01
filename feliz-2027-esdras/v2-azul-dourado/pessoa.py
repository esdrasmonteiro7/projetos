# posiciona a pessoa no quadro de cada formato (px de layout a 1080 de largura)
import sys
from PIL import Image
LAY={'feed':(1350,1.16,540,262),'story':(1920,1.25,540,462)}   # altura, escala, centro x, topo da cabeca
def monta(fmt,S,src='foto2.png',base=1.0):
    H,k,cx,top=LAY[fmt]; im=Image.open(src).convert('RGBA'); r=k*S/base
    im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    o=Image.new('RGBA',(1080*S,H*S)); o.paste(im,(round(cx*S-430*k*S),round(top*S-148*k*S))); return o
if __name__=='__main__':
    for f in LAY: monta(f,1).save(f'pessoa_{f}.png')
