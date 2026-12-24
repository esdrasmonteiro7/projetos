"""Efeitos sonoros do vídeo de Natal (sem música), sintetizados e sincronizados com cena.js. uso: sfx.py <saida.wav>"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR = 48000, 13.0; N = int(SR*DUR); rng = np.random.default_rng(26); dry = np.zeros((2, N)); wet = np.zeros((2, N))
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def put(x, t, g=1, pan=0, rv=.25):
    i = int(t*SR); n = min(len(x), N-i)
    if n <= 0: return
    a = (pan+1)*np.pi/4; st = np.stack([x[:n]*np.cos(a), x[:n]*np.sin(a)])*g; dry[:, i:i+n] += st; wet[:, i:i+n] += st*rv
def whoosh(d, lo, hi, peak=.45, up=True):
    n = int(d*SR); u = np.linspace(0, 1, n); x = rng.standard_normal(n); k = 6; out = np.zeros(n); e = np.linspace(lo, hi, k) if up else np.linspace(hi, lo, k)
    for i, f in enumerate(e): out += bp(x, f*.7, f*1.5)*np.exp(-((u-(i+.5)/k)/(1.1/k))**2)
    env = np.where(u < peak, (u/peak)**2, ((1-u)/(1-peak))**2); return out*env/np.abs(out*env).max()
def thump(f=70, d=.35): n = int(d*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(f*t+f*.9*.03*(1-np.exp(-t/.03))))*np.exp(-t/(d/4.5))*np.minimum(1, t/.004)
def jingle(d=.45, k=26):                      # guizo: parciais altos e inarmônicos, sem nota definida
    n = int(d*SR); t = np.arange(n)/SR; x = np.zeros(n)
    for _ in range(k):
        s = int(rng.uniform(0, .05)*SR); f = rng.uniform(3800, 11500); y = np.sin(2*np.pi*f*t+rng.uniform(0, 6))*np.exp(-t/rng.uniform(.03, .13)); x[s:] += y[:n-s]*rng.uniform(.3, 1)
    return x/np.abs(x).max()
def shimmer(d=1.1, k=44, lo=3500, hi=12500):
    n = int(d*SR); x = np.zeros(n)
    for i in range(k):
        s = int(rng.uniform(0, .8)*n); f = lo+(hi-lo)*(s/n)**.8*rng.uniform(.7, 1.1); m = min(n-s, int(.22*SR)); t = np.arange(m)/SR; x[s:s+m] += np.sin(2*np.pi*f*t)*np.exp(-t/.045)*rng.uniform(.2, 1)
    return x/np.abs(x).max()
def crinkle(d=.32, k=60):                     # plástico da embalagem
    n = int(d*SR); x = np.zeros(n)
    for _ in range(k):
        s = int(rng.beta(1.2, 3)*n*.9); m = min(n-s, int(rng.uniform(.002, .012)*SR)); x[s:s+m] += rng.standard_normal(m)*np.hanning(m)*rng.uniform(.2, 1)
    x = bp(x, 2200, 11000); return x/np.abs(x).max()
def rustle(d=1.1): n = int(d*SR); u = np.linspace(0, 1, n); g = np.repeat(rng.uniform(.1, 1, n//900+1), 900)[:n]; g = np.convolve(g, np.ones(500)/500, 'same'); x = bp(rng.standard_normal(n), 2500, 9000)*g*np.sin(np.pi*u)**.8; return x/np.abs(x).max()
for t, g in ((.20, .20), (.66, .26), (1.18, .26), (2.50, .22)): put(whoosh(.42, 500, 3200), t, g, rng.uniform(-.3, .3))
for t in (.86, 1.38): put(thump(62, .34), t, .34, 0, .15)
put(whoosh(.75, 350, 2600, .35), 1.82, .34); put(thump(56, .45), 2.12, .42, 0, .2); put(jingle(.5), 2.2, .07, .1, .5)     # faixa abre
put(whoosh(.55, 600, 4200, .7), 3.86, .26); put(thump(46, .75), 4.42, .62, 0, .3); put(shimmer(.95, 40), 4.55, .13, -.1, .6)       # selo
put(whoosh(1.35, 300, 2300, .55, False), 5.45, .42, 0, .4); put(rustle(1.15), 5.95, .13, -.35, .3); put(rustle(1.05), 6.02, .13, .35, .3)
put(jingle(.14, 10), 6.24, .12, 0, .4); put(whoosh(.3, 900, 3000, .3), 6.74, .16)
for i, t in enumerate((6.62, 6.86, 7.05, 7.92, 8.12)): put(jingle(.5), t, (.15, .12, .17, .08, .06)[i], (-.35, .3, 0, -.2, .25)[i], .6)
put(thump(52, .6), 7.12, .46, 0, .3); put(whoosh(.8, 500, 4000, .3), 6.98, .22); put(shimmer(1.2, 50), 8.0, .09, 0, .6)
for i, pan in enumerate((-.25, .25, -.7, .7, -.25, .25)):
    t = 8.0+i*.17+.17; put(crinkle(), t-.04, .22, pan, .2); put(thump(84-4*i, .22), t, .34, pan*.6, .12)
for i in range(4): put(jingle(.12, 7), 8.86+i*.07, .07, (-.7, .7, -.6, .6)[i], .4)
put(shimmer(1.5, 60, 4000, 13000), 10.2, .13, 0, .7); put(whoosh(1.2, 700, 3000), 10.2, .10, 0, .4)
for i, t in enumerate((10.95, 11.2, 11.42)): put(jingle(.6), t, (.09, .07, .05)[i], (-.2, .25, 0)[i], .7)
n = int(1.7*SR); ir = np.stack([bp(rng.standard_normal(n), 300, 8500)*np.exp(-np.arange(n)/SR/.42) for _ in range(2)]); ir /= np.sqrt((ir**2).sum(1, keepdims=True))
mix = dry+np.stack([fftconvolve(wet[k], ir[k])[:N] for k in (0, 1)])*.9
mix *= np.minimum(1, np.linspace(DUR, 0, N)/.5); mix = np.tanh(mix/np.abs(mix).max()*1.25); mix *= 10**(-2/20)/np.abs(mix).max()
sf.write(sys.argv[1], mix.T, SR, subtype='PCM_24')
