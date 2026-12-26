"""Trilha original do vídeo de Ano Novo, casada com os tempos de cena.js.
Uso: python3 musica.py <saida.wav>   (numpy, scipy, soundfile, mido + fluidsynth e a fonte MuseScore_General, licença MIT)
Compasso 2/4: 1 tempo = 0,72 s, o mesmo passo da contagem 3-2-1. Tempo 0 = 0,03 s; virada do ano = tempo 9 (6,51 s); acorde final = tempo 17 (12,27 s)."""
import sys, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf, mido
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR, B, T0 = 48000, 14.4, .72, .03
SF = os.environ.get('SF', '/usr/share/sounds/sf3/MuseScore_General.sf3')
rng = np.random.default_rng(27); N = int(SR*DUR)
at = lambda b: T0+B*b                                     # tempo musical -> segundos
S16 = .25                                                 # semicolcheia, em tempos
stems = {}                                                # nome -> (programa, canal, notas)
def note(st, b, p, dur, v, prog=0, ch=0, jit=.004):       # dur em tempos
    t = max(0, at(b)+rng.normal(0, jit)); stems.setdefault(st, (prog, ch, []))[2].append((t, p, max(.03, dur*B), int(np.clip(v*(1+rng.normal(0, .05)), 1, 127))))
def strum(st, b, ps, dur, v, prog, up=False, gap=.011):
    for i, p in enumerate(ps[::-1] if up else ps): note(st, b+i*gap/B, p, dur, v*(1-.05*i), prog, 0, .0015)

D, G, Bm, Em, A7, As = [62, 66, 69, 74], [62, 67, 71, 74], [62, 66, 71, 74], [64, 67, 71, 74], [61, 64, 67, 69], [62, 64, 69, 74]
# ---- abertura: violão dedilhado e piano com o tema em câmera lenta (tempos 0 a 6)
for b0, bass, ch in ((0, 50, [57, 62, 64, 66]), (2, 47, [57, 62, 66, 69]), (4, 43, [59, 62, 67, 69])):
    note('violao', b0, bass, 1.9, 82, 24)
    for k, i in ((1, 0), (2, 1), (3, 3), (4, 2), (5, 1), (6, 3), (7, 2)): note('violao', b0+k*S16, ch[i], .8, 58+4*b0+(8 if k in (3, 6) else 0), 24)
    note('violao', b0+1, bass+12 if b0 else 57, .9, 60, 24)
    for p in ch: note('cordas', b0, p, 2.05, 38+7*b0, 48, 0, .001)
for b, p, d in ((0, 78, .5), (.5, 81, .75), (1.25, 83, .75), (2, 81, .5), (2.5, 78, 1.4), (4, 79, .5), (4.5, 83, .75), (5.25, 86, .75), (6, 85, .9)):
    note('piano', b, p, d, 64+3*b, 0); note('sinos', b, p+12, .5, 34+3*b, 9)
for k in range(8, 24): note('chocalho', k*S16, 70, .1, (48, 26, 38, 30)[k % 4]*(.7+k/30), 0, 9)
# ---- contagem 3, 2, 1 (tempos 6, 7, 8): cada número é um ataque, mais agudo a cada passo
for i, ch in enumerate(([57, 62, 64, 69], [57, 61, 64, 69, 73], [61, 64, 67, 73, 76])):
    for p in ch: note('metais', 6+i, p, .32, 74+13*i, 61, 0, .002)
    for p in (33, 45): note('baixo', 6+i, p, .5, 84+8*i, 33)
    note('palmas', 6+i, 39, .1, 84+10*i, 0, 9)
    for k in range(4): note('chocalho', 6+i+k*S16, 70, .1, (44, 24, 34, 26)[k]+9*i, 0, 9)
    for k, p in enumerate((57, 64, 69, 64)): note('violao', 6+i+k*S16, p+(0, 0, 2)[i]*(k == 2), .3, 66+8*i, 24)
for p in (57, 64, 69): note('tremolo', 6, p, 2.88, 74, 44, 0, .001)
for k in range(15): note('caixa', 7+k*.125, 38, .1, 18+4.6*k, 0, 9, .002)                # rufo até a virada
# ---- virada (tempos 9 a 17): banda inteira, 4 compassos
T9 = 9; bars = [(D, D), (G, G), (Bm, Em), (A7, A7)]; roots = [(38, 38), (43, 43), (35, 40), (33, 33)]
TEMA = [[(0, 78, 2), (2, 81, 1), (3, 83, 2), (5, 81, 1), (6, 78, 2)], [(0, 83, 2), (2, 86, 1), (3, 88, 2), (5, 86, 1), (6, 83, 2)], [(0, 86, 2), (2, 85, 1), (3, 83, 2), (5, 81, 1), (6, 83, 2)], [(0, 81, 2), (2, 83, 1), (3, 85, 2), (5, 86, 1), (6, 88, 1.8)]]
TELE = [[0, 2, 4, 5, 7], [1, 3, 5, 6]]                                                     # levada do cavaquinho
for m in range(4):
    b0 = T9+2*m
    for k, p, d in TEMA[m]:
        v = 100 if k in (0, 3) else 88; note('trompete', b0+k*S16, p-12, d*S16*.9, v, 56); note('metais', b0+k*S16, p-12, d*S16*.85, v-14, 61); note('flauta', b0+k*S16, p, d*S16*.95, v-8, 73); note('sinos', b0+k*S16, p+12, .5, v-34, 9); note('marimba', b0+k*S16, p, .3, v-6, 12)
    for h in (0, 1):
        ch, r = bars[m][h], roots[m][h]; q = b0+h; nx = roots[(m+(h == 1)) % 4][(h+1) % 2] if (m, h) != (3, 1) else 38
        note('baixo', q, r if h == 0 or bars[m][0] is not bars[m][1] else r+7, .62, 104, 33); note('baixo', q+.75, r+7 if h == 0 else nx-2 if nx > 34 else nx+2, .2, 84, 33)
        for p in ch: note('sanfona', q, p, .97, 66, 21, 0, .001); note('cordas', q, p+12, 1.0, 62, 48, 0, .001)
        for k in (0, 3) if h == 0 else (2,):
            for p in ch[:3]: note('trombone', q+k*S16, p-12, .2, 80, 57)
        strum('piano', q, [r+12]+ch, .8, 72, 0, gap=.002)
    for k in TELE[m % 2]: ch = bars[m][k//4]; strum('cavaco', b0+k*S16, [p+12 for p in ch], .16 if k % 3 else .3, 88 if k in (0, 3, 5) else 72, 25, k % 2 == 1, .006)
    for k in range(8):
        strum('violao', b0+k*S16, bars[m][k//4], .22, (74, 40, 54, 66)[k % 4], 24, k % 2 == 1, .008)
        note('chocalho', b0+k*S16, 70, .1, (72, 40, 52, 64)[k % 4], 0, 9); note('pandeiro', b0+k*S16, 54, .1, (40, 26, 72, 34)[k % 4], 0, 9)
        note('caixa', b0+k*S16, 38, .1, (46, 20, 26, 58)[k % 4] if k != 6 else 62, 0, 9)
    for k, p in ((0, 67), (2, 68), (3, 68), (5, 67), (6, 67)) if m % 2 == 0 else ((0, 68), (1, 68), (3, 67), (4, 67), (6, 68)): note('agogo', b0+k*S16, p, .1, 66, 0, 9)
    note('palmas', b0+1, 39, .1, 96, 0, 9)
    if m == 3:
        for k in range(8): note('caixa', b0+1+k*.125, 38, .1, 50+8*k, 0, 9, .002)
        note('palmas', b0+1.5, 39, .1, 100, 0, 9); note('palmas', b0+1.75, 39, .1, 108, 0, 9)
        for k, p in enumerate((62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90)): note('harpa', b0+1.35+k*.05, p, 1.5, 62+3*k, 46, 0, .001)
note('pratos', 9, 49, 2, 112, 0, 9); note('pratos', 13, 57, 1, 70, 0, 9)
# ---- acorde final (tempo 17), deixado soar
F = 17; note('pratos', F, 49, 3, 116, 0, 9); note('palmas', F, 39, .1, 112, 0, 9); note('caixa', F, 38, .2, 112, 0, 9); note('baixo', F, 38, 2.2, 112, 33); note('baixo', F, 26+12, 2.2, 60, 33)
for p in (50, 57, 62, 66, 69): note('metais', F, p, .5, 104, 61, 0, .002)
for p in (66, 69, 74): note('trompete', F, p, .5, 100, 56, 0, .002)
for p in (62, 66, 69, 71, 74, 78): note('cordas', F, p, 2.3, 72, 48, 0, .001)
for p in (62, 66, 69, 74): note('sanfona', F, p, 1.2, 70, 21, 0, .001)
strum('violao', F, [50, 57, 62, 66, 69, 76], 2.6, 96, 24, gap=.018); strum('cavaco', F, [74, 78, 81, 86], 2, 86, 25, gap=.014); strum('piano', F, [38, 50, 57, 62, 66, 71, 76], 2.6, 88, 0, gap=.004)
note('flauta', F, 90, .9, 88, 73); note('marimba', F, 90, .5, 90, 12)
for k, p in enumerate((90, 93, 95, 98, 102)): note('sinos', F+k*.125, p, 1.5, 62-5*k, 9)

# ---- mixagem: ganho (dB, medido depois de igualar os volumes), panorama, corte de graves (Hz), reverberação
MIX = {'violao': (-6, -.35, 110, .22), 'cavaco': (-7, .5, 300, .15), 'piano': (-9, .12, 140, .25), 'cordas': (-13, 0, 220, .45), 'tremolo': (-11, 0, 160, .4), 'sinos': (-13, .2, 700, .45), 'marimba': (-12, -.25, 300, .2),
       'metais': (-10, .1, 180, .28), 'trompete': (-6, -.08, 240, .25), 'trombone': (-13, .3, 130, .2), 'flauta': (-10, .25, 400, .3), 'sanfona': (-13, -.4, 250, .2), 'harpa': (-10, .3, 250, .5),
       'baixo': (-1, 0, 36, .02), 'chocalho': (-11, .55, 1500, .1), 'pandeiro': (-10, -.55, 900, .12), 'caixa': (-8, .05, 170, .2), 'agogo': (-15, -.6, 500, .2), 'palmas': (-7, 0, 350, .35), 'pratos': (-9, 0, 400, .3)}
def render(st):
    prog, ch, ns = stems[st]; mid = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); tr.append(mido.Message('program_change', channel=ch, program=prog))
    ev = sorted([(round(t*1000), 1, p, v) for t, p, d, v in ns]+[(round((t+d)*1000), 0, p, 0) for t, p, d, v in ns]); last = 0        # 1 tique = 1 ms
    for t, on, p, v in ev: tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p, velocity=v, time=t-last)); last = t
    tr.append(mido.MetaMessage('end_of_track', time=max(0, 16000-last)))
    with tempfile.TemporaryDirectory() as d:
        mid.save(d+'/a.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-R', '0', '-C', '0', '-r', str(SR), '-F', d+'/a.wav', SF, d+'/a.mid'], check=True, capture_output=True); x, _ = sf.read(d+'/a.wav', always_2d=True)
    x = np.pad(x, ((0, max(0, N-len(x))), (0, 0)))[:N]; return st, x.mean(1)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def surdo(f, d, v):                                       # surdo afinado (grave da bateria)
    t = np.arange(int(d*SR))/SR; x = np.sin(2*np.pi*(f*t+1.6*f*.012*(1-np.exp(-t/.012))))*np.exp(-t/(d/3.6)); c = rng.standard_normal(len(t))*np.exp(-t/.006); return v*(x+.10*sosfilt(butter(2, [300, 2500], 'band', fs=SR, output='sos'), c))
def main(out):
    with ThreadPoolExecutor(4) as ex: res = dict(ex.map(render, stems))
    mix(res, out)
def mix(res, out):
    dry, send = np.zeros((N, 2)), np.zeros((N, 2))
    for st, x in res.items():
        g, pan, cut, rv = MIX[st]; x = hp(x, cut); act = np.abs(x) > .02*np.abs(x).max(); x = x/np.sqrt((x[act]**2).mean())*10**(g/20)*.5
        a = (pan+1)*np.pi/4; y = np.stack([x*np.cos(a), x*np.sin(a)], 1)*1.414; dry += y; send += y*rv
    kick = np.zeros(N)
    for b, f, d, v in [(6, 55, .5, .55), (7, 55, .5, .65), (8, 55, .5, .78), (9, 73.4, .7, 1), (17, 73.4, 1.1, 1)]+[(9+2*m+k, f, .55, v) for m in range(4) for k, f, v in ((0, 73.4, .5), (.75, 73.4, .34), (1, 55, .85), (1.75, 73.4, .3)) if (m, k) != (0, 0)]:
        s = int(at(b)*SR); x = surdo(f, d, v); n = min(len(x), N-s); kick[s:s+n] += x[:n]
    dry += kick[:, None]*1.15
    n = int(1.6*SR); t = np.arange(n)/SR; ir = hp(rng.standard_normal((n, 2)), 300)*np.exp(-t/.34)[:, None]; ir[:int(.012*SR)] = 0; ir = sosfilt(butter(1, 6500, 'low', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
    wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1); x = dry+.9*wet
    u = np.arange(N)/SR; auto = np.interp(u, [0, at(6), at(9)-.02, at(9), DUR], [1, .5, -.5, 0, 0]); x *= 10**(auto/20)[:, None]          # volume por trecho (dB)
    x += .75*sosfilt(butter(1, 5000, 'high', fs=SR, output='sos'), x, axis=0)                                                                                    # brilho
    x *= .20/np.sqrt((x[int(at(9)*SR):int(at(17)*SR)]**2).mean()); env = np.sqrt(sosfilt(butter(1, 6, 'low', fs=SR, output='sos'), (x**2).mean(1)).clip(1e-9)); th = .17; x *= np.where(env > th, (env/th)**(-.3), 1)[:, None]    # compressão suave
    x = np.where(np.abs(x) > .6, np.sign(x)*(.6+.35*np.tanh((np.abs(x)-.6)/.35)), x); x *= (np.clip(u/.02, 0, 1)*np.clip((DUR-u)/.75, 0, 1)**1.3)[:, None]                 # só apara os picos
    sf.write(out, x, SR, subtype='PCM_24')
if __name__ == '__main__': main(sys.argv[1])
