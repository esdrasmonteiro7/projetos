"""Efeitos sonoros do vídeo de Ano Novo (sem música), sintetizados e sincronizados com cena.js. uso: sfx.py <saida.wav>"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR = 48000, 14.4; N = int(SR*DUR); rng = np.random.default_rng(26); dry = np.zeros((2, N)); wet = np.zeros((2, N))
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
def crackle(d=1.0, k=70):                     # crepitar de fogos
    n = int(d*SR); x = np.zeros(n)
    for _ in range(k):
        s = int(rng.beta(1.3, 2.4)*n*.92); m = min(n-s, int(rng.uniform(.002, .009)*SR)); x[s:s+m] += rng.standard_normal(m)*np.exp(-np.arange(m)/(m/4))*rng.uniform(.15, 1)
    x = bp(x, 1500, 9000); return x/np.abs(x).max()
def boom(d=1.3): n = int(d*SR); t = np.arange(n)/SR; x = thump(40, d)+.35*bp(rng.standard_normal(n), 60, 420)*np.exp(-t/.22); return x/np.abs(x).max()
def tick(): n = int(.09*SR); t = np.arange(n)/SR; x = bp(rng.standard_normal(n), 1400, 5200)*np.exp(-t/.008)+.35*np.sin(2*np.pi*1710*t)*np.exp(-t/.014); return x/np.abs(x).max()
B = 6.51                                      # virada do ano
for t, g in ((.20, .20), (.80, .24), (1.35, .24)): put(whoosh(.42, 500, 3200), t, g, rng.uniform(-.3, .3))
for t in (1.0, 1.55): put(thump(62, .34), t, .30, 0, .15)
put(whoosh(.75, 350, 2600, .35), 1.92, .32); put(thump(56, .45), 2.22, .40, 0, .2); put(whoosh(.55, 600, 4200, .7), 3.62, .24)
for k in range(3):                            # 3, 2, 1
    t = 4.35+.72*k; put(tick(), t, .34, 0, .3); put(thump(74+7*k, .30), t, .42+.06*k, 0, .2); put(tick(), t+.36, .12, 0, .2)
put(whoosh(1.0, 250, 5200, .93), B-.98, .40, 0, .3)                                                    # sobe até a virada
put(boom(), B, .95, 0, .4); put(shimmer(1.5, 70), B+.03, .20, 0, .7); put(crackle(1.3, 90), B+.12, .22, -.5, .5); put(crackle(1.4, 90), B+.26, .22, .5, .5); put(whoosh(.9, 500, 4000, .12, False), B, .30, 0, .4)
put(thump(56, .4), 6.98, .30, 0, .2); put(whoosh(1.1, 300, 2400, .55, False), 7.45, .32, 0, .3); put(thump(50, .55), 8.22, .44, 0, .25); put(whoosh(.7, 500, 3600, .3), 8.42, .18)
for i, pan in enumerate((-.25, .25, -.7, .7, -.25, .25)):
    t = 9.30+i*.17+.17; put(crinkle(), t-.04, .22, pan, .2); put(thump(84-4*i, .22), t, .34, pan*.6, .12)
for t, pan in ((8.7, -.7), (9.3, .7), (10.4, -.3), (11.0, .3), (11.8, -.7), (12.3, .7)): put(boom(.5), t, .10, pan, .8); put(crackle(.8, 40), t+.06, .08, pan, .8)   # fogos ao longe
put(shimmer(1.5, 60, 4000, 13000), 11.5, .13, 0, .7); put(whoosh(1.2, 700, 3000), 11.5, .09, 0, .4)
n = int(1.7*SR); ir = np.stack([bp(rng.standard_normal(n), 300, 8500)*np.exp(-np.arange(n)/SR/.42) for _ in range(2)]); ir /= np.sqrt((ir**2).sum(1, keepdims=True))
mix = dry+np.stack([fftconvolve(wet[k], ir[k])[:N] for k in (0, 1)])*.9
mix *= np.minimum(1, np.linspace(DUR, 0, N)/.5); mix = np.tanh(mix/np.abs(mix).max()*1.25); mix *= 10**(-2/20)/np.abs(mix).max()
sf.write(sys.argv[1], mix.T, SR, subtype='PCM_24')
