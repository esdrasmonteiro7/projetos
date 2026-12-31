import librosa,numpy as np,json
y,sr=librosa.load('../an/musica.wav',sr=22050)
t,b=librosa.beat.beat_track(y=y,sr=sr,units='time'); print('bpm',t,len(b)); print(np.round(b[:40],3))
r=librosa.feature.rms(y=y,hop_length=512)[0]; T=librosa.times_like(r,sr=sr,hop_length=512)
S=np.abs(librosa.stft(y,hop_length=512)); f=librosa.fft_frequencies(sr=sr); low=S[f<120].mean(0); hi=S[f>4000].mean(0)
for k in range(int(T[-1])+1):
    m=(T>=k)&(T<k+1); print(k,'%.3f low %.1f hi %.2f'%(r[m].mean(),low[m].mean(),hi[m].mean()))
json.dump(list(map(float,b)),open('beats.json','w'))
