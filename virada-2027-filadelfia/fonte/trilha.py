"""Trilha e efeitos da virada, 100% sintetizados. Meia-noite em t=10.000 s. uso: trilha.py saida.wav"""
import numpy as np, sys
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 48000; DUR = 60.; N = int(SR * DUR); rng = np.random.default_rng(2027)
buses = {k: np.zeros((N + SR * 6, 2)) for k in ('tick', 'low', 'cordas', 'coro', 'metais', 'sinos', 'fx', 'perc')}
def t_(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def put(bus, x, t, g=1., pan=0.):
    i = int(round(t * SR)); b = buses[bus]
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414
    n = min(len(x), len(b) - i); b[i:i + n] += g * x[:n]
def hz(n):
    k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + (1 if '#' in n else 0) - (1 if 'b' in n else 0)
    return 440 * 2 ** ((k + 12 * (int(n[-1]) + 1) - 69) / 12)
def env(n, a, r): e = np.ones(n); A, R = min(n, int(a * SR)), min(n, int(r * SR)); e[:A] *= np.sin(np.linspace(0, np.pi / 2, A)) ** 2; e[n - R:] *= np.cos(np.linspace(0, np.pi / 2, R)) ** 2; return e

# ---------- instrumentos
def strings(f, d, a=.25, r=.5, bright=1., voices=5):
    t = t_(d + r); out = np.zeros((len(t), 2)); K = int(min(26, 9000 / f))
    for v in range(voices):
        det = 2 ** ((v - (voices - 1) / 2) * 6.5 / 1200); vib = 1 + .0028 * np.sin(2 * np.pi * (5.0 + .35 * v) * t + v * 2) * np.clip(t / .5, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * det * vib) / SR + rng.random() * 6; x = np.zeros(len(t))
        for k in range(1, K + 1): x += np.sin(k * ph + k * v) / k ** (1.35 - .3 * bright) * np.exp(-(k * f) / (3200 * bright + 1200))
        p = (v / (voices - 1) * 2 - 1) * .7; out[:, 0] += x * np.sqrt((1 - p) / 2); out[:, 1] += x * np.sqrt((1 + p) / 2)
    return out / voices * env(len(t), a, r)[:, None]
def brass(f, d, a=.06, r=.35, power=1.):
    t = t_(d + r); e = env(len(t), a, r); br = np.clip(t / (a * 2.2), 0, 1) * (.75 + .25 * np.exp(-t / .5)); out = np.zeros(len(t))
    for v, det in enumerate((-4, 0, 5)):
        ph = 2 * np.pi * np.cumsum(f * 2 ** (det / 1200) * (1 + .002 * np.sin(2 * np.pi * 4.8 * t + v))) / SR
        for k in range(1, int(min(22, 8000 / f)) + 1): out += np.sin(k * ph) * k ** -.75 * np.exp(-k * f / (500 + 2600 * power * br))
    return out / 3 * e
def choir(f, d, a=.5, r=.9):
    t = t_(d + r); out = np.zeros((len(t), 2))
    for v in range(6):
        vib = 1 + .006 * np.sin(2 * np.pi * (4.6 + .3 * v) * t + v * 1.7) + .0015 * np.interp(t, np.linspace(0, d + r, 40), rng.standard_normal(40))
        ph = 2 * np.pi * np.cumsum(f * 2 ** ((v - 2.5) * 5 / 1200) * vib) / SR; x = np.zeros(len(t))
        for k in range(1, int(min(30, 5200 / f)) + 1):
            h = k * f; g = np.exp(-((h - 680) / 190) ** 2) + .62 * np.exp(-((h - 1120) / 210) ** 2) + .24 * np.exp(-((h - 2850) / 420) ** 2) + .10 * np.exp(-h / 900)
            x += g * np.sin(k * ph + k * v * 1.3)
        p = (v / 5 * 2 - 1) * .8; out[:, 0] += x * np.sqrt((1 - p) / 2); out[:, 1] += x * np.sqrt((1 + p) / 2)
    return out / 5 * env(len(t), a, r)[:, None]
def bell(f, d=6., bright=1.):
    t = t_(d); x = np.zeros(len(t))
    for r_, a, dc in ((.5, .55, 5.5), (1, 1, 3.6), (1.19, .62, 2.6), (1.5, .35, 2.), (2, .85, 1.9), (2.52, .3, 1.1), (2.67, .28, 1.), (3.01, .3, .85), (4.1, .25 * bright, .55), (5.4, .18 * bright, .35), (6.8, .12 * bright, .22)):
        for s in (-.6, .6): x += .5 * a * np.sin(2 * np.pi * (f * r_ + s * .5) * t + rng.random() * 6) * np.exp(-t / dc * 1.6)
    x[:200] *= np.linspace(0, 1, 200); return x
def ping(f, d=1.6):
    """o 'pim': metal pequeno e limpo"""
    t = t_(d); x = np.zeros(len(t))
    for r_, a, dc in ((1, 1, .27), (2.0, .5, .19), (2.76, .42, .16), (4.07, .16, .09), (5.40, .20, .07), (8.93, .10, .03)): x += a * np.sin(2 * np.pi * f * r_ * t) * np.exp(-t / dc)
    x[:48] *= np.linspace(0, 1, 48); return x
def clack(d=.09, f=2600, q=1.):
    t = t_(d); n = rng.standard_normal(len(t)); x = filt(n, 'bandpass', [f * .7, min(f * 1.5, 20000)]) * np.exp(-t / .006) + .6 * filt(n, 'bandpass', [f * 2, min(22000, f * 3.4)]) * np.exp(-t / .003)
    x += .5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t / .016); return x * q
def thump(f0=95, f1=42, d=.7, k=.05, dc=.22):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t / k); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dc) * np.clip(t / .002, 0, 1)
def taiko(g=1., d=1.4):
    t = t_(d); n = filt(rng.standard_normal(len(t)), 'lowpass', 900); return (thump(150, 58, d, .035, .30) + .5 * n * np.exp(-t / .035) + .25 * np.sin(2 * np.pi * 121 * t) * np.exp(-t / .12)) * g
def timp(f, d=1.8):
    t = t_(d); return sum(a * np.sin(2 * np.pi * f * r * t * (1 + .004 * np.exp(-t / .05))) * np.exp(-t / dc) for r, a, dc in ((1, 1, .7), (1.5, .5, .45), (1.99, .35, .3), (2.44, .2, .2))) + .2 * filt(rng.standard_normal(len(t)), 'lowpass', 1200) * np.exp(-t / .02)
def crash(d=5., dc=1.5, lo=2600):
    n = int(d * SR); t = np.arange(n) / SR; x = filt(rng.standard_normal((n, 2)), 'highpass', lo) * np.exp(-t / dc)[:, None]
    for f in rng.uniform(2800, 11000, 40): x += (.05 * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / rng.uniform(.3, 1.6)))[:, None] * rng.uniform(.3, 1, 2)
    return x * np.clip(t / .003, 0, 1)[:, None]
def swell(d, lo=1800, p=3.): t = t_(d); return filt(rng.standard_normal((len(t), 2)), 'highpass', lo) * ((t / d) ** p)[:, None]
def sweep_noise(d, f0, f1, q=.5, shape=2.):
    n = int(d * SR); X = rng.standard_normal((n, 2)); out = np.zeros((n, 2)); B = 2048; w = np.hanning(B)[:, None]
    for i in range(0, n - B, B // 2):
        u = i / n; f = f0 * (f1 / f0) ** u; F = np.fft.rfft(X[i:i + B] * w, axis=0); fr = np.fft.rfftfreq(B, 1 / SR); F *= np.exp(-(np.log2(np.maximum(fr, 1) / f) / q) ** 2)[:, None]; out[i:i + B] += np.fft.irfft(F, B, axis=0)
    return out * (np.linspace(0, 1, n) ** shape)[:, None] * 3
def groan(d=.9, f=58):
    """a porta cedendo: metal pesado"""
    t = t_(d); x = np.zeros(len(t))
    for r_, a in ((1, 1), (1.41, .8), (2.23, .7), (3.17, .5), (4.6, .4), (6.9, .25), (9.7, .15)): x += a * np.sin(2 * np.pi * f * r_ * t + 3 * np.sin(2 * np.pi * 27 * t) * np.exp(-t / .2)) * np.exp(-t / (.45 / r_ ** .4))
    return np.tanh(1.5 * x) * np.clip(t / .002, 0, 1)

# ---------- 1) contagem: 0 a 10 s
for k in range(10):
    hot = k / 9; last = k >= 7
    put('tick', ping(hz('D6') if not last else hz('D6') * 2 ** (1 / 1), 1.8), k, .30 if not last else .20, .0)
    put('tick', ping(hz('A6') if not last else hz('A5'), 1.4), k, .09 + .10 * hot, .25); put('tick', bell(hz('D5'), 2.2, 1.6), k, .07 + .07 * hot, -.1)
    put('tick', clack(f=2300), k, .85); put('tick', clack(f=3100), k + .035, .35, .3); put('tick', clack(f=3600, d=.06), k + .5, .34, -.35)
    for j in range(5): put('tick', clack(.03, 4200 + 300 * j), k + .055 + .022 * j, .10 - .015 * j, .4)          # catraca
    put('low', thump(105, 40, .9, .05, .26), k, .55 + .40 * hot); put('perc', taiko(), k, .22 + .55 * hot)
    if k >= 4: put('perc', taiko(.8, .9), k + .5, .14 + .30 * hot, -.3)
    if k >= 6: put('perc', taiko(.6, .7), k + .75, .30, .35); put('perc', taiko(.6, .7), k + .25, .18, -.2)
for k, g in ((7, .50), (8, .68), (9, .85)):
    put('fx', groan(1.1, 52 + 4 * (k - 7)), k, .30 * g, 0); put('metais', brass(hz('D2'), .75, .02, .3, 1.5), k, .42 * g); put('metais', brass(hz(('D3', 'Eb3', 'E3')[k - 7]), .75, .02, .3, 1.4), k, .34 * g, .2)
    put('metais', brass(hz(('A3', 'Bb3', 'C4')[k - 7]), .75, .02, .3, 1.3), k, .24 * g, -.2)
put('cordas', strings(hz('D2'), 9.4, 1.2, .4, .5), 0, .30); put('cordas', strings(hz('A2'), 9.4, 2.0, .4, .5), 0, .16)
OST = ['D3', 'D3', 'F3', 'D3', 'A3', 'D3', 'G3', 'F3']
for i in range(2 * 4, 39):                                                       # ostinato em colcheias
    t = i * .25; g = .05 + .27 * (t / 9.7) ** 1.7; put('cordas', strings(hz(OST[i % 8]), .15, .012, .10, 1.2, 3), t, g)
    if t >= 5: put('cordas', strings(hz(OST[i % 8]) * 2, .13, .012, .10, 1.3, 3), t, g * .7)
t = t_(5.8); up = np.zeros(len(t))                                               # subida
for m in range(5): f = hz('D3') * 2 ** (m * .5 + 1.35 * (t / 5.8) ** 2); up += np.sin(2 * np.pi * np.cumsum(f) / SR + 1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.8 ** m)
put('fx', up * (t / 5.8) ** 3 * env(len(t), .01, .02), 4.05, .085); put('fx', sweep_noise(5.8, 300, 7000), 4.05, .20); put('fx', swell(1.45, 2500, 4), 8.40, .28)

# ---------- 2) meia-noite
B0 = 10.0
t = t_(4.5); f = 32 + 95 * np.exp(-t / .16); put('low', np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / 1.25) * np.clip(t / .0015, 0, 1), B0, .82)
n = rng.standard_normal((int(1.8 * SR), 2)); tt = np.arange(len(n)) / SR
put('fx', filt(n, 'lowpass', 2600) * np.exp(-tt / .16)[:, None], B0, .75); put('fx', filt(n, 'highpass', 3000) * np.exp(-tt / .05)[:, None], B0, .35)
put('fx', groan(1.8, 41), B0, .34); put('perc', crash(6, 1.9), B0, .23); put('perc', crash(4, 1.1, 4200), B0 + .9, .10)
put('fx', sweep_noise(1.3, 900, 5200, .8, .6)[::-1], B0 + .05, .20)              # a camera atravessa a porta
for i in range(5): put('perc', taiko(), B0 + (0, .02, .9, 1.4, 1.75)[i], (.95, .6, .55, .4, .5)[i], (0, .3, 0, -.3, .3)[i])
for i in range(90):                                                              # ouro caindo
    put('fx', ping(rng.choice([hz('D7'), hz('F#7'), hz('A7'), hz('D8'), hz('E7')]) * rng.uniform(.996, 1.004), .7), B0 + .1 + rng.exponential(1.3), .022 * rng.uniform(.4, 1.2), rng.uniform(-.9, .9))

# ---------- 3) hino: compassos de 2 s, 120 bpm
CH = {'D': 'D2 D3 A3 D4 F#4 A4', 'Dhi': 'D2 D3 A3 F#4 A4 D5', 'D9': 'D2 A2 D3 A3 E4 F#4 A4', 'G/D': 'D2 D3 B3 D4 G4 B4', 'Bm': 'B1 B2 F#3 D4 F#4 B4', 'G': 'G1 G2 D3 B3 D4 G4', 'A': 'A1 A2 E3 C#4 E4 A4',
      'A/C#': 'C#2 C#3 A3 C#4 E4 A4', 'D/F#': 'F#1 F#2 A3 D4 F#4 A4', 'Em7': 'E2 E3 B3 D4 G4 B4', 'As': 'A1 A2 E3 D4 E4 A4', 'D/A': 'A1 A2 D3 F#4 A4 D5'}
SEQ = [(10, 'Dhi', 2), (12, 'D9', 2), (14, 'G/D', 2), (16, 'Bm', 2), (18, 'G', 2), (20, 'A', 2), (22, 'D', 2), (24, 'A/C#', 2), (26, 'G', 2),
       (28, 'Bm', 2), (30, 'G', 2), (32, 'D/F#', 2), (34, 'Em7', 2), (36, 'As', 1), (37, 'A', 1), (38, 'Dhi', 2), (40, 'A/C#', 2), (42, 'Bm', 2), (44, 'G', 2),
       (46, 'D/A', 2), (48, 'A', 2), (50, 'G', 2), (52, 'As', 1), (53, 'A', 1), (54, 'Dhi', 4.2)]
def level(t): return 1.15 if t < 12 else .95 if t < 16 else .74 if t < 22 else .92 if t < 28 else .60 if t < 36 else .70 if t < 38 else 1.08 if t < 54 else 1.2
for t0, c, d in SEQ:
    L = level(t0); ns = CH[c].split(); soft = 28 <= t0 < 36; fast = t0 in (10, 38, 54)
    for i, nn in enumerate(ns):
        put('cordas', strings(hz(nn), d, .03 if fast else .16, .55, .6 if soft else 1.), t0, L * (.24 if i < 2 else .15))
        if i >= 2: put('coro', choir(hz(nn), d, .06 if fast else .35, .8), t0, L * (.19 if soft else .16))
        if not soft and i in (0, 1, 2, 4): put('metais', brass(hz(nn), d - .1, .03 if fast else .12, .35, .9), t0, L * .13, (-.3, .3, -.15, .2, .1)[min(i, 4)])
    put('low', strings(hz(ns[0]) / (1 if hz(ns[0]) < 60 else 2), d, .05, .4, .3, 3), t0, L * .30)
    if not soft:
        put('perc', timp(hz(ns[0]) * (2 if hz(ns[0]) < 60 else 1)), t0, .36 * L); put('perc', taiko(), t0, .34 * L)
        if t0 >= 16 and d == 2: put('perc', taiko(.8, .9), t0 + 1.0, .20 * L, .2); put('perc', taiko(.6, .7), t0 + 1.5, .16 * L, -.3); put('perc', taiko(.6, .7), t0 + 1.75, .16 * L, .3)
    if t0 >= 16 and t0 < 54:                                                     # harpa/piano em arpejo
        up_ = [hz(x) for x in ns[2:]]; pat = [0, 1, 2, 3, 2, 1, 3, 2]
        for j in range(int(d * 4)):
            fq = up_[pat[j % 8] % len(up_)] * 2; tt = t_(1.3); x = sum(np.sin(2 * np.pi * fq * h * tt) * np.exp(-tt * (2.4 + 1.6 * h)) / h ** 1.5 for h in range(1, 7)); x[:96] *= np.linspace(0, 1, 96)
            put('sinos', x, t0 + j * .25, .075 * (1.3 if soft else 1), .5 * np.sin(j * 1.3))
def mel(notes, bus_g, octv=False):
    for t0, nn, d in notes:
        put('metais', brass(hz(nn) / 2, d, .05, .3, 1.15), t0, .30 * bus_g, -.1); put('cordas', strings(hz(nn), d, .06, .35, 1.3), t0, .34 * bus_g)
        if octv: put('cordas', strings(hz(nn) * 2, d, .08, .35, 1.1), t0, .16 * bus_g)
mel([(16, 'F#4', 1.5), (17.5, 'E4', .5), (18, 'D4', 1), (19, 'G4', 1), (20, 'E4', 1.9)], .55)
mel([(22, 'A4', 1), (23, 'D5', 1), (24, 'E5', 1.5), (25.5, 'D5', .5), (26, 'B4', 1), (27, 'D5', 1)], .8)
mel([(28, 'F#4', 2), (30, 'G4', 1), (31, 'D5', 1), (32, 'A4', 2), (34, 'G4', 1), (35, 'B4', 1), (36, 'A4', 1.9)], .42)
mel([(38, 'A4', 1), (39, 'D5', 1), (40, 'E5', 1.5), (41.5, 'D5', .5), (42, 'F#5', 1), (43, 'D5', 1), (44, 'B4', 1), (45, 'D5', 1), (46, 'F#5', 1.5), (47.5, 'G5', .5), (48, 'A5', 1), (49, 'E5', 1), (50, 'G5', 1), (51, 'F#5', .5), (51.5, 'E5', .5), (52, 'E5', 1), (53, 'C#5', 1), (54, 'D5', 4)], 1., True)
# sinos: doze badaladas a partir da meia-noite, e os carrilhoes no final
for i in range(12): put('sinos', bell(hz('D4'), 6), B0 + i * 1.0, .30 * (.93 ** i), -.25 if i % 2 else .25); put('sinos', bell(hz('A4') if i % 2 else hz('F#4'), 4), B0 + i * 1.0 + .5, .10 * (.93 ** i), .5)
PEAL = ['D5', 'C#5', 'B4', 'A4', 'G4', 'F#4', 'E4', 'D4']
for i in range(32): put('sinos', bell(hz(PEAL[i % 8]), 3.2), 38 + i * .5, .085, .6 * np.sin(i))
for i, nn in enumerate(('D4', 'A4', 'D5', 'F#5')): put('sinos', bell(hz(nn), 6), 54 + i * .02, .16, (-.4, .4, -.2, .2)[i])
for t0 in (22, 38, 54): put('perc', crash(5, 1.5), t0, .15 if t0 != 22 else .09); put('perc', swell(1.9, 3000, 3), t0 - 1.92, .11)
put('perc', swell(1.5, 3000, 3), 14.45, .06); t = t_(2.0)
for i in range(16): put('perc', timp(hz('A2'), .8), 52 + i * .125, .05 + .013 * i)
t = t_(5); put('low', thump(90, 36, 3, .1, .9), 54, .6); put('low', thump(90, 36, 3, .1, .9), 38, .5)

# ---------- mix
def ir(d, dc, lp):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal((n, 2)); y = np.zeros((n, 2)); hi = filt(x, 'highpass', 2200); lo = filt(x, 'lowpass', 2200)
    y = lo * np.exp(-t / dc)[:, None] + lp * hi * np.exp(-t / (dc * .45))[:, None]; y[:int(.018 * SR)] *= np.linspace(0, 1, int(.018 * SR))[:, None]; return y / np.sqrt((y ** 2).sum(0))
HALL = ir(5.0, .95, .6)
G = dict(tick=(1.15, .17), low=(.95, .03), cordas=(1.08, .46), coro=(1.12, .58), metais=(.60, .36), sinos=(.90, .50), fx=(.85, .35), perc=(.95, .28))
pre = np.zeros((N, 2)); pos = np.zeros((N, 2)); cut = int((B0 - .15) * SR); mid = int(B0 * SR)
for k, b in buses.items():
    d, w = G[k]
    for dst, x in ((pre, np.where(np.arange(len(b))[:, None] < mid - 200, b, 0)), (pos, np.where(np.arange(len(b))[:, None] >= mid - 200, b, 0))):
        dst += (x * d)[:N]; dst += .9 * w * np.stack([fftconvolve(x[:N, c], HALL[:, c])[:N] for c in (0, 1)], 1)
if '-v' in sys.argv:
    for a, b in ((0, 4), (7, 9.8), (10, 12), (16, 22), (28, 36), (38, 54)): print(a, b, {k: round(20 * np.log10(np.sqrt(((v[int(a * SR):int(b * SR)] * G[k][0]) ** 2).mean()) + 1e-9), 1) for k, v in buses.items()})
g = np.ones(N); r = int(.05 * SR); g[cut:cut + r] = np.linspace(1, .03, r); g[cut + r:] = .03; g[mid:] = np.exp(-np.arange(N - mid) / SR / .1) * .03  # silencio antes da virada
x = pre * g[:, None] * .92 + pos
x = filt(x, 'highpass', 24); x[-int(1.6 * SR):] *= (np.cos(np.linspace(0, np.pi / 2, int(1.6 * SR))) ** 2)[:, None]
# limitador suave com antecipacao
x *= 1.0 / np.percentile(np.abs(x), 99.7); x = x * .86
pk = np.abs(x).max(1); W_ = int(.004 * SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d
gr = np.minimum(1, .92 / np.maximum(maximum_filter1d(pk, 2 * W_ + 1), 1e-6)); gr = uniform_filter1d(gr, W_); x = np.clip(x * gr[:, None], -.95, .95)
wavfile.write(sys.argv[1], SR, (x * 32767).astype(np.int16))
for a, b in ((0, 1), (4, 5), (8, 9), (9.88, 9.99), (10, 11), (14, 16), (18, 20), (30, 34), (40, 50), (54, 57)): s = x[int(a * SR):int(b * SR)]; print(f'{a:>5}-{b:<5} rms {20*np.log10(np.sqrt((s**2).mean())+1e-9):6.1f} dB pico {np.abs(s).max():.2f}')
