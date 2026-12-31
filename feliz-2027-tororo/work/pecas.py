# separa a logo em retrato e nome, e copia os rostos do pacote npm @lobehub/fluent-emoji-3d
import sys
from PIL import Image
a=Image.open('an/logo.png').crop((465,1359,2239,1991)); a.crop((0,0,545,632)).save('stage/a/logo_foto.png'); a.crop((555,0,1774,632)).save('stage/a/logo_txt.png')
P=sys.argv[1]
for k,v in dict(homem='1f468-1f3fc',mulher='1f469-1f3fe',avo='1f475-1f3fc',avoh='1f474-1f3fe',menina='1f467-1f3fc',menino='1f466-1f3fe',bebe='1f476-1f3fc').items(): Image.open(f'{P}/{v}.webp').convert('RGBA').resize((256,256),Image.LANCZOS).save(f'stage/a/{k}.png')
