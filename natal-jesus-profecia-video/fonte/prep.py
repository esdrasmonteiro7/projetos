"""Prepare shots: graded frames (jpg 4:4:4), smoothed camera path, optional person matte."""
import sys,os,subprocess,json,glob,numpy as np,cv2,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import grade
B='/tmp/claude-0/s/022344465490/scratchpad'; PAD=16
cv2.setNumThreads(1)
def shot_dir(s): return f"{B}/shots/{s['id']}"
def need(s):                                                       # source seconds needed (with handles)
    h=s.get('h',PAD/30); return max(0,s['t']-h*s.get('sp',1)), s['t']+s['d']*s.get('sp',1)+h*s.get('sp',1)
def prep(s):
    d=shot_dir(s); t0,t1=need(s); src=f"{B}/raw/{s['clip']}.mov"
    sig=json.dumps([s['clip'],round(t0,3),round(t1,3),s.get('g',{}),s.get('matte',False),'v3'])
    if os.path.exists(d+'/sig') and open(d+'/sig').read()==sig: return d,'cached'
    os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]
    ts=np.linspace(t0+.05,max(t0+.06,min(t1,t0+9)-.2),4); g=dict(s.get('g',{})); de=g.pop('dev',0)
    p,_=grade.auto(src,ts,**g); p['ev']+=de; grade.cube(d+'/l.cube',n=41,**p)
    rot='transpose=2,' if s['clip']=='8821' else ''
    vf=f"{rot}hqdn3d=1.2:1.0:3.5:3,scale=1080:1920:in_color_matrix=bt2020nc:flags=lanczos,format=gbrp16le,lut3d={d}/l.cube:interp=tetrahedral,format=yuvj444p"
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-ss',f'{t0:.4f}','-i',src,'-t',f'{t1-t0+.05:.4f}','-an','-vf',vf,'-r','30','-c:v','mjpeg','-q:v','2',d+'/%05d.jpg'],capture_output=True,text=True)
    if r.returncode: return d,'ERR '+r.stderr[-300:]
    F=sorted(glob.glob(d+'/*.jpg')); n=len(F); G=[cv2.resize(cv2.imread(f,0),(270,480),interpolation=cv2.INTER_AREA) for f in F]
    P=np.zeros((n,4))                                              # cumulative x,y,rot,logscale (in 270-wide px)
    for i in range(1,n):
        q=cv2.goodFeaturesToTrack(G[i-1],220,.01,9); m=None
        if q is not None and len(q)>12:
            k,st,_=cv2.calcOpticalFlowPyrLK(G[i-1],G[i],q,None,winSize=(21,21),maxLevel=3); ok=st[:,0]==1
            if ok.sum()>12: m,_=cv2.estimateAffinePartial2D(q[ok],k[ok],ransacReprojThreshold=1.5)
        if m is None: P[i]=P[i-1]+(P[i-1]-P[i-2] if i>1 else 0); continue
        a=np.arctan2(m[1,0],m[0,0]); z=np.hypot(m[0,0],m[1,0]); c=np.array([135,240.]); t=m[:,:2]@c+m[:,2]-c
        P[i]=P[i-1]+[t[0],t[1],a,np.log(z)]
    np.save(d+'/path.npy',P)
    if s.get('matte'):
        import onnxruntime as ort; o=ort.SessionOptions(); o.intra_op_num_threads=2; o.log_severity_level=3
        S=ort.InferenceSession(B+'/eng/modnet.onnx',o,providers=['CPUExecutionProvider']); prev=None
        for i,f in enumerate(F):
            im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); x=cv2.resize(im,(576,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1
            a=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]
            cv2.imwrite(f.replace('.jpg','_m.png'),(np.clip(a,0,1)*255).astype(np.uint8))
    open(d+'/sig','w').write(sig); return d,f"{n}f ev{p['ev']:.2f}"
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    import importlib; sys.path.insert(0,B+'/eng'); E=importlib.import_module('edl')
    S=[s for s in E.SHOTS if len(sys.argv)<2 or s['id'] in sys.argv[1:]]
    with ProcessPoolExecutor(3) as e:
        for s,r in zip(S,e.map(prep,S)): print(s['id'],s['clip'],r[1],flush=True)
