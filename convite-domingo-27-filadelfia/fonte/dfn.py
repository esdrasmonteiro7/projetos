import sys,numpy as np,soundfile as sf,onnxruntime as ort,libdf
B='/tmp/claude-0/s/022344465490/scratchpad/v2/'
aux=np.fromfile(B+'dfn/deepfilter-auxiliary.bin','<f4'); inv=aux[481*32:2*481*32].reshape(32,481)
S=ort.InferenceSession(B+'dfn/deepfilter.onnx',providers=['CPUExecutionProvider'])
def enhance(x,sr=48000,atten=None,pf=.02):
    x=np.concatenate([x,np.zeros(960+480*4)]).astype(np.float32)[None]; df=libdf.DF(sr=48000,fft_size=960,hop_size=480,nb_bands=32,min_nb_erb_freqs=2); X=df.analysis(x)
    fe=libdf.erb_norm(libdf.erb(X,df.erb_widths()),.99); fs=libdf.unit_norm(X[...,:96].copy(),.99)
    m,c=S.run(None,{'feat_erb':fe[None].astype(np.float32),'feat_spec':np.stack([fs.real,fs.imag],1).astype(np.float32)})
    m=m[0,0]; c=c[0]; c=c[...,0]+1j*c[...,1]; X0=X[0]; T=X0.shape[0]; g=np.repeat(m,df.erb_widths().astype(int),axis=1) if hasattr(df.erb_widths(),'astype') else m@inv
    if pf: gs=g*np.sin(np.pi*np.clip(g,0,1)/2); g=(1+pf)*g/(1+pf*(g/np.maximum(gs,1e-6))**2)
    Y=X0*g; P=np.pad(X0[:,:96],((2,2),(0,0))); Y[:,:96]=sum(c[o]*P[o:o+T] for o in range(5))
    if atten is not None: a=10**(-atten/20); Y=Y*(1-a)+X0*a
    y=df.synthesis(Y[None].astype(np.complex64))[0]; return y[480:][:x.shape[1]-960-480*4]
if __name__=='__main__':
    f,o=sys.argv[1:3]; x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; y=enhance(x,sr); sf.write(o,y,sr)
    db=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9); fr=lambda s:np.array([db(s[i:i+4800]) for i in range(0,len(s)-4800,4800)]); a,b=fr(x),fr(y); print(o,'p10/p50/p90 antes',np.percentile(a,[10,50,90]).round(1),'depois',np.percentile(b,[10,50,90]).round(1))
