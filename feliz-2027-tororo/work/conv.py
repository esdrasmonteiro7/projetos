import glob,os,shutil
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
O='stage/a/b/'
def f(n,i):
    s=f'b3/seq/{n}_{i:02d}.png'; o=f'{O}{n}_{i:02d}.webp'
    if not os.path.exists(s):
        c=sorted(glob.glob(f'b3/seq/{n}_*.png')) or sorted(glob.glob(f'b3/seq/2_*.png')); s=min(c,key=lambda q:abs(int(q[-6:-4])-i))
    H=640 if n in '207' else 560; im=Image.open(s).convert('RGBA'); im.resize((round(im.width*H/im.height),H),Image.LANCZOS).save(o,quality=93,method=3)
with ThreadPoolExecutor(4) as e: list(e.map(lambda a:f(*a),[(n,i) for n in('2','0','7','heart','star') for i in range(33)]))
for k,fb,w in(('vila_on','vila',2300),('vila_off','vila',2300),('vila_dawn','vila',2300),('boat_on','boat',1200),('boat_dawn','boat',1200)):
    s=f'b3/w_{k}.png'; s=s if os.path.exists(s) else f'b3/w_{fb}.png'; im=Image.open(s).convert('RGBA'); w=min(w,im.width); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'stage/a/{k}.webp',quality=93)
