# align.py : forced alignment of every take in n/ -> n/<take>.json [[word,start,end,score]]
import sys,json,glob,os,re,numpy as np,soundfile as sf,librosa,torch
import acc
from acc import ph,V,B,Separator
SEP=Separator(phone='|',word=' ',syllable='')
def wids(word):
    s=B['pt-br'].phonemize([word],separator=SEP)[0]; o=[]
    for p in re.split(r'[| ]+',s.strip()):
        if not p: continue
        if p in V: o.append(V[p])
        else: o+=[V[c] for c in p.replace('\u0303','') if c in V]
    return o
def align(f,t):
    x,sr=sf.read(f); y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000)
    with torch.no_grad(): L=ph(torch.tensor((y-y.mean())/y.std())[None]).logits[0].log_softmax(-1).numpy()
    ws=re.findall(r"[\wÀ-ÿ]+",t); ids=[];own=[]
    for i,w in enumerate(ws):
        for q in wids(w): ids.append(q); own.append(i)
    bl=V['<pad>']; S=[bl]
    for q in ids: S+=[q,bl]
    S=np.array(S); T,K=len(L),len(S); D=np.full((T,K),-1e9); P=np.zeros((T,K),int); D[0,0]=L[0,S[0]]; D[0,1]=L[0,S[1]]
    for a in range(1,T):
        for k in range(K):
            c=[(D[a-1,k],k)]
            if k: c.append((D[a-1,k-1],k-1))
            if k>1 and S[k]!=bl and S[k]!=S[k-2]: c.append((D[a-1,k-2],k-2))
            b=max(c); D[a,k]=b[0]+L[a,S[k]]; P[a,k]=b[1]
    k=K-1 if D[-1,K-1]>D[-1,K-2] else K-2; path=[k]
    for a in range(T-1,0,-1): k=P[a,k]; path.append(k)
    path=path[::-1]; h=len(y)/16000/T; R=[]
    for i,w in enumerate(ws):
        fr=[a for a,k in enumerate(path) if k%2 and own[k//2]==i]; R.append([w,round(fr[0]*h,3),round((fr[-1]+1)*h+.02,3),round(float(np.mean([L[a,S[path[a]]] for a in fr])),2)] if fr else [w,None,None,-9])
    return R,len(y)/16000
if __name__=='__main__':
    T=json.load(open('lines.json')); fs=sys.argv[1:] or sorted(glob.glob('n/*.wav'))
    for f in fs:
        o=f[:-4]+'.json'
        if os.path.exists(o): continue
        k=os.path.basename(f).split('_')[0]; r,d=align(f,T[k]); s=acc.score(f,T[k]); json.dump(dict(w=r,d=d,br=s['pt-br'],adv=s['pt-br']-s['pt']),open(o,'w'),ensure_ascii=False); lo=[a for a in r if a[3]<-3]; print(f"{f} {d:.1f}s BR {s['pt-br']:.2f} vant {s['pt-br']-s['pt']:+.2f} fracas:",[(a[0],a[1],a[3]) for a in lo],flush=True)
