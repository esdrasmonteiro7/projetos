"""Junta música e efeitos no volume final (-14 LUFS, pico até -1,5 dB). Uso: python3 junta_audio.py <musica.wav> <sfx.wav> <saida.wav>   (numpy, scipy, soundfile, pyloudnorm)"""
import sys, numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
(m, sr), (e, _) = sf.read(sys.argv[1]), sf.read(sys.argv[2]); n = min(len(m), len(e)); M = pl.Meter(sr)
lv = lambda x, alvo: x*10**((alvo-M.integrated_loudness(x))/20)
x = lv(m[:n], -14.5)+lv(e[:n], -24)                        # efeitos por baixo da música
for _ in range(3):
    x = lv(x, -14); teto = 10**(-1.6/20); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:n*4].reshape(n, 4).max(1)
    g = np.minimum(1, teto/np.maximum(pk, 1e-9)); w = int(.004*sr); g = uniform_filter1d(minimum_filter1d(g, 2*w+1), w); x = x*g[:, None]        # limitador com antecipação
sf.write(sys.argv[3], x, sr, subtype='PCM_24')
