import sys,warnings; warnings.filterwarnings('ignore'); import soundfile as sf,librosa,numpy as np; from speechmos import dnsmos
for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); q=dnsmos.run(y/abs(y).max()*.7,16000); print(f,{k[:4]:round(float(v),2) for k,v in q.items()},flush=True)
