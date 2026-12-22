"""artes estaticas  nome:overlay:saida:quadro:stary:res"""
import sys; sys.path.insert(0,'src')
from engine import *
O='../'
for a in sys.argv[1:]:
    ov,out,fr,sy,res=a.split(':'); res=float(res); f=ov[:4]
    S=Scene(f,stary=int(sy) or None,res=res,title=not ov.endswith('limpo'))
    if not ov.endswith('limpo'): S.overlay(f"layers/tx_{ov}{'@2x' if res==2 else ''}.png")
    o=to8(S.frame(int(fr))); ext=out.rsplit('.',1)[1]; cv2.imwrite(O+out,o,[1,95] if ext=='jpg' else [16,6]); print(out,o.shape,flush=True)
