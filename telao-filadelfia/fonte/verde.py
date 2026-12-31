"""troca o azul-noite da contagem pelo verde da igreja, sem mexer no dourado nem no branco"""
import numpy as np
def lut_verde():
    # tabela 3D 33^3 em RGB (cube): azuis (matiz 185-290) viram verde ~150; ouro fica
    n=33; g=np.linspace(0,1,n); B,G,R=np.meshgrid(g,g,g,indexing='ij'); rgb=np.stack([R,G,B],-1)
    mx=rgb.max(-1); mn=rgb.min(-1); c=mx-mn; h=np.zeros_like(mx); e=1e-6
    r,gg,b=rgb[...,0],rgb[...,1],rgb[...,2]
    h=np.where(mx==r,((gg-b)/(c+e))%6,np.where(mx==gg,(b-r)/(c+e)+2,(r-gg)/(c+e)+4))*60
    ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    w=ss(h,170,200)*(1-ss(h,318,345))                       # peso do azul/roxo
    Y=.2126*r+.7152*gg+.0722*b; s=c/(mx+e)
    # verde da igreja com o mesmo valor (mx), um pouco mais claro que o azul para nao sumir
    v=mx*.80; tgt=np.stack([v*(1-s*.98),v*(1-s*.10),v*(1-s*.62)],-1)
    o=rgb*(1-w[...,None])+tgt*w[...,None]
    q=ss(h,300,335)+(h<14)*(1-ss(h,4,14)); q=np.clip(q,0,1)*(1-ss(mx,.45,.8))        # a sobra roxa/vinho da mistura vira marrom-dourado
    br=np.stack([mx,mx*(1-s*.45),mx*(1-s*.85)],-1); o=o*(1-q[...,None])+br*q[...,None]; return n,np.clip(o,0,1)
n,o=lut_verde()
with open('verde.cube','w') as f:
    f.write(f'LUT_3D_SIZE {n}\n'); [f.write('%.5f %.5f %.5f\n'%tuple(p)) for p in o.reshape(-1,3)]
