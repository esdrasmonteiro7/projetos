import json,numpy as np,soundfile as sf
y,sr=sf.read('fala16.wav'); h=160
r=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(320)/320,'same'))[::h]+1e-6)
q=r<(np.percentile(r,8)+9); sil=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        if j-i>=30: sil.append((i/100,j/100))
        i=j
    else: i+=1
# cortes manuais (tropeços): "para almoçar," e aparte ininteligível
sil+= [(50.18,51.64),(75.63,77.49),(56.01,57.37),(63.18,64.57)]
sil.sort(); m=[]
for a,b in sil:
    if m and a<=m[-1][1]: m[-1]=(m[-1][0],max(b,m[-1][1]))
    else: m.append((a,b))
KEEP=dict(); segs=[]; cur=0.0; END=93.10
hard={50.18:(.02,.06),75.63:(.10,.16)}
for a,b in m:
    if b>=END: break
    pa,pb=hard.get(a,(.11,.13))
    if b-a<=pa+pb+.06: continue
    segs.append((cur,a+pa)); cur=b-pb
segs.append((cur,END+.18))
out=[];t=0
for a,b in segs: out.append(dict(a=round(a,3),b=round(b,3),t=round(t,4))); t+=round(b,3)-round(a,3)
json.dump(dict(segs=out,dur=round(t,4)),open('../stage/a/edl.json','w')); print(len(out),'dur',round(t,2)); print([(s['a'],s['b'],round(s['t'],2)) for s in out])
def M(x):
    for s in out:
        if x<s['a']: return s['t']
        if x<=s['b']: return s['t']+x-s['a']
    return t
print('S12',M(52.98)+6,'fim',t+6)
