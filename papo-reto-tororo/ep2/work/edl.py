import json,numpy as np,soundfile as sf
y,sr=sf.read('fala16.wav'); h=160
r=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(320)/320,'same'))[::h]+1e-6)
import os
r=np.load('lev.npy'); r=np.convolve(r,np.ones(7)/7,'same'); q=r<-28.2; q[-140:]=False; sil=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        if j-i>=32: sil.append((i/100,j/100))
        i=j
    else: i+=1
sil.sort(); m=[]
for a,b in sil:
    if m and a<=m[-1][1]: m[-1]=(m[-1][0],max(b,m[-1][1]))
    else: m.append((a,b))
KEEP=dict(); segs=[]; cur=0.0; END=54.84
hard={}
for a,b in m:
    if b>=END: break
    pa,pb=hard.get(a,(.11,.13))
    if b-a<=pa+pb+.06: continue
    segs.append((cur,a+pa)); cur=b-pb
segs.append((cur,END+.14))
out=[];t=0
for a,b in segs: out.append(dict(a=round(a,3),b=round(b,3),t=round(t,4))); t+=round(b,3)-round(a,3)
json.dump(dict(segs=out,dur=round(t,4)),open('../stage/a/edl.json','w')); print(len(out),'dur',round(t,2)); print([(s['a'],s['b'],round(s['t'],2)) for s in out])
print('silencios',m)
