import sys,json,heapq,numpy as np,cv2; sys.path.insert(0,'v2'); from hw import word
from scipy.ndimage import gaussian_filter1d as gf
def route(k,P):
    pts=np.argwhere(k>0)[:,::-1]; sn=[tuple(pts[np.argmin(((pts-p)**2).sum(1))]) for p in P]; out=[sn[0]]
    for a,b in zip(sn,sn[1:]):
        D={a:0}; Q=[(0,a)]; pv={}
        while Q:
            d,u=heapq.heappop(Q)
            if u==b: break
            if d>D[u]: continue
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    v=(u[0]+dx,u[1]+dy)
                    if v!=u and k[v[1],v[0]]:
                        e=d+np.hypot(dx,dy)
                        if e<D.get(v,1e9): D[v]=e; pv[v]=u; heapq.heappush(Q,(e,v))
        s=[]; u=b
        while u!=a: s.append(u); u=pv[u]
        out+=s[::-1]
    p=np.array(out,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.arange(0,L[-1],3.); p=np.c_[np.interp(u,L,p[:,0]),np.interp(u,L,p[:,1])]
    return p
def smooth(p,keep=()):
    n=len(p); q=np.r_[2*p[0]-p[1:16][::-1],p,2*p[-1]-p[-16:-1][::-1]]; return gf(q,3.6,axis=0)[15:15+n]
W={'Feliz':[[(212,455),(326,281),(629,340),(815,357),(908,293),(850,260),(735,310),(695,444),(695,560),(489,697),(291,577)],[(537,494),(820,484)],
 [(821,656),(879,590),(848,561),(811,613),(873,695),(955,625),(1011,503),(1054,345),(1025,267),(969,398),(972,572),(1036,695),(1106,636),(1123,554),(1120,642),(1165,697),(1252,601),(1328,537),(1374,590),(1333,660),(1292,681),(1333,660),(1366,740),(1312,954),(1281,863),(1351,759),(1380,720),(1470,607)]],
 'Natal':[[(412,530),(305,476),(180,584),(323,692),(532,584),(596,421),(614,275),(689,468),(761,685),(788,468),(841,299),(949,240)],
 [(983,573),(946,561),(878,631),(911,689),(966,650),(971,622),(971,642),(1015,691),(1085,627),(1134,502),(1127,343),(1091,444),(1095,596),(1161,691),(1237,642)],[(977,393),(1315,393)],
 [(1341,573),(1307,561),(1239,631),(1272,689),(1324,650),(1329,622),(1330,642),(1371,691),(1452,619),(1497,503),(1540,345),(1511,267),(1455,398),(1458,572),(1522,695),(1620,600)]]}
O={}
for w,S in W.items():
    a,k=word(w); O[w]=[np.round(smooth(route(k,s)),1).tolist() for s in S]
O['dot']=[1127,460]; json.dump(O,open('v2/web/hw.json','w'),separators=(',',':'))
c=np.full((1100,3800,3),255,np.uint8)
for i,w in enumerate(('Feliz','Natal')):
    for s,col in zip(O[w],((200,60,30),(30,150,40),(40,40,220),(160,40,160))): cv2.polylines(c,[(np.array(s)+[1900*i,0]).astype(np.int32)],False,col,26,cv2.LINE_AA)
cv2.circle(c,(1127,460),20,(0,0,0),-1); cv2.imwrite('v2/ref/hw2.png',cv2.resize(c[180:1020],None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA)); print({w:[len(s) for s in O[w]] for w in W})
