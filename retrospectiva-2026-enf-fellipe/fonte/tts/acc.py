# acc.py wav|text ... : log-likelihood per phone of the Brazilian vs the European pronunciation (CTC)
import sys,json,warnings,re; warnings.filterwarnings('ignore')
import numpy as np,soundfile as sf,librosa,torch
torch.set_num_threads(2)
import espeakng_loader; from phonemizer.backend.espeak.wrapper import EspeakWrapper; EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer.backend import EspeakBackend
from phonemizer.separator import Separator
V=json.load(open('phon/vocab.json')); from transformers import Wav2Vec2ForCTC,Wav2Vec2Config
ph=Wav2Vec2ForCTC(Wav2Vec2Config.from_json_file('phon/config.json')); sd=torch.load('phon/pytorch_model.bin',map_location='cpu',weights_only=True)
ph.load_state_dict({k.replace('weight_g','parametrizations.weight.original0').replace('weight_v','parametrizations.weight.original1') if 'pos_conv' in k else k:v for k,v in sd.items()},strict=False); ph.eval()
B={k:EspeakBackend(k,with_stress=False) for k in('pt-br','pt')}
def ids(t,k):
    s=B[k].phonemize([t],separator=Separator(phone='|',word=' ',syllable=''))[0]; o=[]
    for p in re.split(r'[| ]+',s.strip()):
        if not p: continue
        if p in V: o.append(V[p])
        else:
            for c in p.replace('\u0303',''):
                if c in V: o.append(V[c])
    return o,s
def score(f,t):
    x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000)
    with torch.no_grad(): L=ph(torch.tensor((y-y.mean())/y.std())[None]).logits[0].log_softmax(-1)
    r={}
    for k in B: i,s=ids(t,k); r[k]=-torch.nn.functional.ctc_loss(L[:,None],torch.tensor([i]),torch.tensor([len(L)]),torch.tensor([len(i)]),blank=V['<pad>'],reduction='sum').item()/len(i)
    return r
if __name__=='__main__':
    for a in sys.argv[1:]:
        a=a.replace('|@','|Um ano é feito de momentos, desafios e escolhas. Mas, acima de tudo, é feito de pessoas. A cidade, a gente, a noite: tudo isso é verdade.')
        f,t=a.split('|'); r=score(f,t); print(f'{f:24s} BR {r["pt-br"]:.2f}  PT {r["pt"]:.2f}  vantagem Brasil {r["pt-br"]-r["pt"]:+.2f}',flush=True)
