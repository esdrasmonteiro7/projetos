"""moments for the wall: people first, food in between; neighbours never come from the same shot"""
import cv2,json,glob,numpy as np
W,H=308,548                                                      # shown at 154x274
P=[('mesa',.1,.38,.60,.42),('mesa',.9,.70,.61,.40),('mesa',.5,.60,.56,.62),('mesa',.3,.30,.62,.36),('fam',.2,.30,.60,.42),('fam',.6,.66,.60,.42),('fam',.9,.50,.58,.70),('fam',.4,.52,.60,.36),('casa',.1,.30,.62,.46),('casa',.5,.60,.60,.44),('casa',.9,.45,.58,.70),('casa',.7,.78,.59,.34),
 ('sorriso',.3,.5,.45,.95),('ri',.8,.5,.45,.95),('ano',.3,.50,.40,.62),('casa',.3,.18,.62,.34),('casa',.6,.62,.62,.32),('mesa',.7,.86,.62,.30),('fam',.7,.42,.60,.34),('fam',.1,.74,.60,.36),('balcao',.3,.45,.55,.60),('balcao',.8,.25,.55,.42),('parc',.7,.62,.40,.62),('colab',.5,.45,.45,.7),('molho',.4,.5,.45,.6),
 ('hero',.6,.5,.52,.80),('batata',.4,.5,.42,.80),('pizza',.5,.5,.45,.8),('queijo',.5,.5,.5,.75),('recheio',.6,.5,.45,.75),('sal',.7,.6,.55,.6),('chapa',.5,.5,.5,.6),('fach',.3,.5,.40,.75),('fach',.8,.5,.45,.5)]
F=[('0495',.45,.38,.55),('0500',.5,.42,.42),('0503',.47,.46,.42),('0505',.5,.52,.6)]
R=[];K=[]
def cut(i,x,y,w): h_,w_=i.shape[:2]; w=int(w*w_); h=int(w*H/W); 
def crop(i,x,y,w):
    h_,w_=i.shape[:2]; w=int(min(w*w_,h_*W/H)); h=int(w*H/W); a=int(np.clip(x*w_-w/2,0,w_-w)); b=int(np.clip(y*h_-h/2,0,h_-h)); return cv2.resize(i[b:b+h,a:a+w],(W,H),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC)
for n,q,x,y,w in P: L=sorted(glob.glob(f'web/f/{n}/*.jpg')); R.append(crop(cv2.imread(L[int(q*(len(L)-1))]),x,y,w)); K.append(n)
for n,x,y,w in F: R.append(crop(cv2.imread(f'web/img/{n}.jpg'),x,y,w)); K.append(n[:3])
n=len(R); C=8; 
while len(R)%C: R.append(R[0]*0)
cv2.imwrite('web/img/tiles.jpg',np.vstack([np.hstack(R[k:k+C]) for k in range(0,len(R),C)]),[1,92])
r=np.random.default_rng(3); base=list(range(n)); best=None
ppl={i for i in range(n) if K[i] in('mesa','fam','casa','sorriso','ri','ano','conv','balcao','parc','049','050')}
def cost(o):
    s=0
    for a in range(9):
        for b in range(9):
            i=o[a*9+b]
            for da,db in((0,1),(1,0),(1,1),(1,-1),(0,2),(2,0)):
                if a+da<9 and 0<=b+db<9: j=o[(a+da)*9+b+db]; s+=(8 if i==j else 3 if K[i]==K[j] else 0)+(1 if i not in ppl and j not in ppl and da+abs(db)==1 else 0)
    return s
o=(base*3)[:81]; r.shuffle(o); s=cost(o)
for it in range(6000):
    a,b=r.integers(0,81,2); o[a],o[b]=o[b],o[a]; q=cost(o)
    if q<=s: s=q
    else: o[a],o[b]=o[b],o[a]
print('custo',s,n); json.dump(dict(c=C,w=W,h=H,o=[int(x) for x in o]),open('web/tiles.json','w'))
