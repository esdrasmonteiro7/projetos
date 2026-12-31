import soundfile as sf,numpy as np,sys
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
a,_=sf.read('fala16.wav',dtype='float32')
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=2); tk=Tokenizer(m.hf_tokenizer,True,task='transcribe',language='pt')
T=[(1.2,4.95,' Olá, meus amigos, minhas amigas, povo querido de Manacapuru.'),(5.0,9.25,' Quero, nesse final de ano, te desejar aqui um feliz dois mil e vinte e sete,'),(8.9,11.7,' com muito amor no coração, com muitas conquistas,'),(11.3,13.75,' que o menino Jesus possa reinar em seus lares'),(13.5,15.6,' e você possa ter um ano muito próximo.'),(15.3,19.2,' Que dois mil e vinte e sete seja um ano de bênção pra você e todos os seus familiares.')]
for lo,hi,s in T:
    c=np.concatenate([np.zeros(3200,'f4'),a[int(lo*16000):int(hi*16000)]]); f=m.feature_extractor(c); nf=f.shape[-1]; f=np.pad(f,((0,0),(0,max(0,3000-nf))))[:,:3000]
    enc=m.encode(f.astype(np.float32)); t=tk.encode(s); al=m.find_alignment(tk,[t],enc,nf)[0]
    print(' '.join(f"{w['word'].strip()}<{w['start']+lo-.2:.2f},{w['end']+lo-.2:.2f}>" for w in al if w['word'].strip()))
