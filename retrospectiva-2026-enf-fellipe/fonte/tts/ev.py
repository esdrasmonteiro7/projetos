# ev.py files... : f0, rate, MOS, phonemes
import sys,json,warnings,os; warnings.filterwarnings('ignore')
import numpy as np,soundfile as sf,librosa,torch
torch.set_num_threads(2)
from speechmos import dnsmos
V=json.load(open('phon/vocab.json')); I={v:k for k,v in V.items()}
from transformers import Wav2Vec2ForCTC,Wav2Vec2Config
ph=None
if os.path.exists('phon/ok'):
    ph=Wav2Vec2ForCTC(Wav2Vec2Config.from_json_file('phon/config.json')); sd=torch.load('phon/pytorch_model.bin',map_location='cpu',weights_only=True)
    sd={k.replace('weight_g','parametrizations.weight.original0').replace('weight_v','parametrizations.weight.original1') if 'pos_conv' in k else k:v for k,v in sd.items()}; r=ph.load_state_dict(sd,strict=False); print('faltando',r.missing_keys[:3]); ph.eval()
for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); 
    f0,_,_=librosa.pyin(y,fmin=55,fmax=350,sr=16000,frame_length=1024); g=f0[~np.isnan(f0)]; y2=y/np.abs(y).max()*.7; q=dnsmos.run(y2,16000); 
    S=np.abs(librosa.stft(x.astype(np.float32),n_fft=2048))**2; fr=librosa.fft_frequencies(sr=sr,n_fft=2048); hi=10*np.log10(S[fr>10000].sum()/S.sum()+1e-9)
    p=''
    if ph is not None:
        with torch.no_grad(): L=ph(torch.tensor((y-y.mean())/y.std())[None]).logits[0].argmax(-1).tolist()
        p=''.join(I[i] for k,i in enumerate(L) if (k==0 or L[k-1]!=i) and i>3)
    print(os.path.basename(f),f'{len(x)/sr:.1f}s f0 {np.median(g):.0f}Hz [{np.percentile(g,10):.0f}-{np.percentile(g,90):.0f}] MOS ovr {q["ovrl_mos"]:.2f} sig {q["sig_mos"]:.2f} bak {q["bak_mos"]:.2f} p808 {q["p808_mos"]:.2f} agudos {hi:.0f}dB',p,flush=True)
