"""Composicao final: luz, particulas, confete, textos e cor. 1920x1080, 30 fps, 60 s.
uso: composicao.py quadro <f,f,...> saida.png | composicao.py video <ini> <fim> saida.mp4   (pasta EXR em $EXR, fontes em $FONTES)"""
import os, sys, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exr import read
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30; F32 = np.float32
EXR = os.environ.get('EXR', 'fin'); FONTES = os.environ.get('FONTES', 'fonts'); ALT = os.environ.get('EXR_ALT', '')
CAM = np.load(os.environ.get('CAM', 'cam.npy')); FPX = W * 40 / 36; Y27 = 24.
T_END, L0, LN = 11.6, 348, 240
def rgb(r, g, b): return np.array([b, g, r], F32)
def ss(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def eo(t, p=4): t = np.clip(t, 0, 1); return 1 - (1 - t) ** p
def io(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)

# ---------------------------------------------------------------- camada 3D
@functools.lru_cache(4)
def layer(f):
    p = f'{EXR}/{f:04d}.exr'
    if not os.path.exists(p) and ALT:
        c = sorted(int(x[:4]) for d in ALT.split(':') for x in os.listdir(d) if x.endswith('.exr')); g = min(c, key=lambda k: (abs(k - f), k))
        p = [f'{d}/{g:04d}.exr' for d in ALT.split(':') if os.path.exists(f'{d}/{g:04d}.exr')][0]
    a = read(p); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC); a[..., :3] = limit(np.maximum(a[..., :3], 0), 2.6); a[..., 3] = np.clip(a[..., 3], 0, 1); return a

# ---------------------------------------------------------------- mundo de luz (fundo depois da porta)
QW, QH = 960, 540
yy, xx = np.mgrid[0:QH, 0:QW].astype(F32); _r = np.random.default_rng(7)
_ang = []
for n, oc in ((512, 7), (512, 17), (512, 41)):                                    # ruido angular periodico para os raios
    k = np.arange(1, oc + 1); ph = _r.random(oc) * 6.283; am = _r.random(oc); th = np.linspace(0, 2 * np.pi, 2048, endpoint=False)
    v = (am[:, None] * np.sin(k[:, None] * th + ph[:, None])).sum(0); v = (v - v.min()) / (v.max() - v.min()); _ang.append(v.astype(F32))
def fbm(n, seed):
    r = np.random.default_rng(seed); out = np.zeros((n, n), F32)
    for o in range(1, 7):
        m = 2 ** (o + 1); g = r.random((m, m), F32); g = np.pad(g, 2, mode='wrap'); s = n // m; g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s:2 * s + n, 2 * s:2 * s + n]; out += g * .55 ** o
    out -= out.min(); return out / out.max()
CLOUD = fbm(1024, 3)
def sample_ang(v, a): i = (a / (2 * np.pi) * 2048) % 2048; i0 = i.astype(np.int32) % 2048; fr = i - np.floor(i); return v[i0] * (1 - fr) + v[(i0 + 1) % 2048] * fr
def world(t, cx, cy, gain=1., calm=0.):
    """amanhecer: nucleo de luz, raios girando devagar, nevoa dourada, bordas azul-noite. (linear, 960x540)"""
    x, y = xx - cx / 2, yy - cy / 2; r = np.sqrt((x * .82) ** 2 + (y * 1.12) ** 2) / QH; a = np.arctan2(y, x)
    ray = (sample_ang(_ang[0], a + .030 * t) * .40 + sample_ang(_ang[1], a - .042 * t) * .42 + sample_ang(_ang[2], a + .065 * t) * .30); ray = np.clip((ray - .40) * 2.1, 0, 2) ** 1.5; ce = np.exp(-(r / .085) ** 2); ray = ray * (1 - ce) + .42 * ce
    core = np.exp(-(r / .17) ** 2); halo = 1 / (1 + (r / .27) ** 2.6); wide = np.exp(-(r / .62) ** 2)
    m1 = cv2.remap(CLOUD, (xx * .62 + 9 * t) % 1023, (yy * 1.05 + 40) % 1023, cv2.INTER_LINEAR); m2 = cv2.remap(CLOUD, (xx * 1.15 - 14 * t + 300) % 1023, (yy * 1.7 + 500) % 1023, cv2.INTER_LINEAR)
    fog = np.clip((m1 * .62 + m2 * .38 - .36) * 2.3, 0, 1.4) * (.22 + .78 * ss(.30, 1.0, yy / QH)) * (1 - calm * .3)
    k = 1 - .62 * calm; o = np.empty((QH, QW, 3), F32)
    amb, ouro, luz = rgb(.0012, .0095, .040), rgb(1., .39, .040), rgb(1., .70, .30)
    g1 = k * (.52 * halo * (.22 + 1.15 * ray) + .040 * wide) + fog * .12 * wide * k; g2 = k * (.80 * core * (.75 + .4 * ray) + .20 * halo * ray)
    frio = 1 / (1 + 22 * (g1 + g2))                                                # o azul some onde ha ouro: a passagem fica limpa, sem roxo
    ag = 1 + (gain - 1) * .10
    for c in range(3):
        o[..., c] = (ouro[c] * g1 + luz[c] * g2) * gain + (amb[c] * (1.25 - .5 * r) + fog * rgb(.0015, .017, .058)[c]) * frio * ag
    return np.maximum(o, 0)

# ---------------------------------------------------------------- particulas 3D
def camera(f): i = min(max(f, 0), 349.5) * 2; a = int(i); u = i - a; return CAM[a] * (1 - u) + CAM[min(a + 1, len(CAM) - 1)] * u
def project(P, f):
    M = camera(f); q = (P - M[:3, 3]) @ M[:3, :3]; z = -q[:, 2]; ok = z > .4; zz = np.where(ok, z, 1); return W / 2 + FPX * q[:, 0] / zz, H / 2 - FPX * q[:, 1] / zz, z, ok
def splat(buf, x, y, c):
    h, w = buf.shape[:2]; ok = (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2); x, y, c = x[ok], y[ok], c[ok]
    if not len(x): return
    xi, yi = x.astype(int), y.astype(int); fx, fy = x - xi, y - yi; n = h * w
    for dx, dy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        i = (yi + dy) * w + xi + dx
        for k in range(3): buf[..., k] += np.bincount(i, wt * c[:, k], n).reshape(h, w).astype(F32)
R0 = np.random.default_rng(2027)
def burst(n, t0, c, v, up=0., seed=0, spread=1., yv=1.):
    r = np.random.default_rng(seed); d = r.standard_normal((n, 3)); d[:, 1] = -np.abs(d[:, 1]) * yv; d /= np.linalg.norm(d, axis=1)[:, None]
    p = np.asarray(c) + d * r.random((n, 1)) ** .5 * np.array([spread, .2, spread]); sp = v * (.25 + r.random(n) ** 1.8 * 1.3)
    return dict(t0=t0, p=p, v=d * sp[:, None] + [0, 0, up], k=r.uniform(1.1, 2.6, n), g=r.uniform(1.5, 4.5, n), life=r.uniform(.5, 1., n), s=r.choice(3, n, p=[.62, .30, .08]), ph=r.random(n) * 6.28, w=r.uniform(14, 40, n), b=r.uniform(.4, 1.6, n))
def bpos(b, t): d = t - b['t0']; e = (1 - np.exp(-b['k'] * d)) / b['k']; p = b['p'] + b['v'] * e[:, None]; p[:, 2] -= .5 * b['g'] * d * d * .5; return p
def tip(k): a = math.radians((50 + k) * 6); return (4.7 * math.sin(a), -.7, 4.7 * math.cos(a))
BURSTS = [(burst(46, k, tip(k), 5.5, seed=k + 1, spread=.05), .75, 1.) for k in range(1, 10)] + [(burst(70, k, (0, -2.2, 0), 8., seed=50 + k, spread=2.4, yv=.25), .7, .55) for k in range(1, 10)]
BURSTS += [(burst(5200, 10., (0, -1.5, 0), 24., 1., 99, 3.2, 1.0), 2.6, 1.5), (burst(2600, 10.05, (0, Y27, 0), 17., 3., 98, 5., .5), 3.4, 1.1), (burst(3000, 38., (0, Y27 - 1, 0), 16., 4., 97, 5., .5), 3.6, 1.0)]
GOLDC = np.stack([rgb(1., .62, .20), rgb(1., .78, .42), rgb(1., .92, .74)])
def sparks(t, f):
    bufs = [np.zeros((H, W, 3), F32), np.zeros((H, W, 3), F32), np.zeros((H // 2, W // 2, 3), F32)]; used = False
    for b, L, g in BURSTS:
        d = t - b['t0']
        if d < 0 or d > L * 1.05: continue
        used = True; h = .25 / FPS; a = np.clip(1 - d / (L * b['life']), 0, 1) ** 1.4 * b['b'] * g * (.55 + .45 * np.sin(b['ph'] + b['w'] * d)) ** 2
        x0, y0, z, ok = project(bpos(b, max(b['t0'], t - h)), f - .25); x1, y1, z1, ok1 = project(bpos(b, t + h), f + .25); ok &= ok1 & (a > .01)
        for s in range(3):
            m = ok & (b['s'] == s)
            if not m.any(): continue
            A = (a * np.clip(16 / z, .25, 3) ** 1.3)[m] * (5, 26, 34)[s]; ln = np.hypot(x1 - x0, y1 - y0)[m]; K = int(np.clip(np.percentile(ln, 90), 2, 26)); q = (1, 1, .5)[s]; col = GOLDC[(b['ph'][m] * 7).astype(int) % 3] * (A / K)[:, None]
            u = np.linspace(0, 1, K)[:, None]; splat(bufs[s], ((x0[m] + (x1 - x0)[m] * u) * q).ravel(), ((y0[m] + (y1 - y0)[m] * u) * q).ravel(), np.tile(col, (K, 1)))
    if not used: return None
    return cv2.GaussianBlur(bufs[0], (0, 0), .8) + cv2.GaussianBlur(bufs[1], (0, 0), 1.9) + cv2.resize(cv2.GaussianBlur(bufs[2], (0, 0), 2.6), (W, H))
# poeira dourada suspensa
ND = 520; DP = np.stack([R0.uniform(-15, 15, ND), R0.uniform(4, 26, ND), R0.uniform(-9, 9, ND)], 1); DV = np.stack([R0.uniform(-.25, .25, ND), R0.uniform(-.1, .1, ND), R0.uniform(.10, .45, ND)], 1); DPH = R0.random(ND) * 6.28; DS = R0.choice(3, ND, p=[.6, .3, .1])
CP = np.stack([R0.uniform(-12, 12, 300), R0.uniform(-9, 0, 300), R0.uniform(-7, 7, 300)], 1)
DISC = cv2.GaussianBlur(cv2.circle(np.zeros((13, 13), F32), (6, 6), 4, 1., -1), (0, 0), .7); DISC /= DISC.sum()
def dust(t, f):
    o = np.zeros((H // 2, W // 2, 3), F32); big = np.zeros((H // 4, W // 4, 3), F32)
    if t < 10: P = CP + np.array([.12, 0, .16]) * t; g = .5; ph = DPH[:300]; sz = DS[:300]
    else: P = DP + DV * (t - 10); P[:, 2] = (P[:, 2] + 9) % 18 - 9; g = 1.; ph = DPH; sz = DS
    x, y, z, ok = project(P, f); a = g * (.35 + .65 * np.sin(ph + t * (1 + ph * .3)) ** 2) * ok * np.clip(z / 3, 0, 1); c = GOLDC[(ph * 9).astype(int) % 3] * a[:, None]
    m = sz < 2; splat(o, x[m] / 2, y[m] / 2, c[m] * np.where(sz[m] == 0, 3., 7.)[:, None]); splat(big, x[~m] / 4, y[~m] / 4, c[~m] * 17)
    return cv2.resize(cv2.GaussianBlur(o, (0, 0), 1.1), (W, H)) + cv2.resize(cv2.filter2D(big, -1, DISC), (W, H), interpolation=cv2.INTER_CUBIC)
# confete metalico
NC = 430; CR = np.random.default_rng(31); CX = CR.uniform(-15, 15, NC); CY = np.concatenate([CR.uniform(6.5, 12, 60), CR.uniform(12, 21, 190), CR.uniform(26, 36, NC - 250)]); CZ = CR.uniform(0, 24, NC); CVZ = CR.uniform(1.5, 2.9, NC)
CSZ = np.stack([CR.uniform(.09, .17, NC), CR.uniform(.05, .10, NC)], 1); CAX = CR.standard_normal((NC, 3)); CAX /= np.linalg.norm(CAX, axis=1)[:, None]; CW = CR.uniform(2.5, 7, NC) * CR.choice([-1, 1], NC); CPH = CR.random(NC) * 6.28
CC = np.array([(1., .66, .24), (1., .66, .24), (1., .84, .55), (.95, .93, .90), (.16, .30, .85)], F32)[CR.integers(0, 5, NC)][:, ::-1]
def confetti(t, f):
    """devolve (fundo, frente) como (cor_linear, alfa)"""
    if t < 10.15: return None
    d = t - 10.15; bl = eo(d / 1.6, 3)
    z = 12 - (CZ + CVZ * d) % 24; z0 = -9 + 0 * z; first = CZ + CVZ * d < 24; z = np.where(first, z0 * (1 - bl) + z * bl, z)
    x = CX * np.where(first, .25 + .75 * bl, 1) + .55 * np.sin(CPH + 1.3 * t); y = CY + .3 * np.cos(CPH * 2 + 1.1 * t); P = np.stack([x, y, z], 1); out = []
    th = CPH + CW * t; K = CAX; u0 = np.tile([1., 0, 0], (NC, 1)); v0 = np.tile([0, 0, 1.], (NC, 1))
    rot = lambda v: v * np.cos(th)[:, None] + np.cross(K, v) * np.sin(th)[:, None] + K * (K * v).sum(1)[:, None] * (1 - np.cos(th))[:, None]
    u, v = rot(u0) * CSZ[:, :1], rot(v0) * CSZ[:, 1:]; n = np.cross(rot(u0), rot(v0)); sh = .22 + .75 * np.abs(n @ np.array([.35, -.75, .55])) + 2.6 * np.abs(n @ np.array([-.2, -.93, .3])) ** 24
    pts = [project(P + a * u + b * v, f) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; zc = pts[0][2]; ok = pts[0][3] & (zc > 1.2)
    for sel, blur in ((CY > Y27, 1.2), ((CY < Y27) & (CY >= 12), 0), (CY < 12, 5.)):
        col = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), np.uint8)
        for i in np.nonzero(sel & ok)[0]:
            q = np.array([[p[0][i], p[1][i]] for p in pts])
            if q[:, 0].max() < -9 or q[:, 0].min() > W + 9 or q[:, 1].max() < -9 or q[:, 1].min() > H + 9: continue
            c = np.sqrt(np.clip(CC[i] * sh[i] / 4, 0, 1)) * 255; qi = np.round(q * 16).astype(np.int32); cv2.fillConvexPoly(al, qi, 255, cv2.LINE_AA, 4)
            cc = q.mean(0); q2 = np.round((cc + (q - cc) * 1.35 + np.sign(q - cc) * 1.5) * 16).astype(np.int32); cv2.fillConvexPoly(col, q2, [int(k) for k in c], 8, 4)
        L = (col.astype(F32) / 255) ** 2 * 4; A = al.astype(F32)[..., None] / 255; L *= A
        if blur: L = cv2.GaussianBlur(L, (0, 0), blur); A = cv2.GaussianBlur(A, (0, 0), blur)[..., None] if A.ndim == 3 else A
        out.append((L, A * .96))
    return out

# ---------------------------------------------------------------- textos
IVORY = rgb(1.0, .915, .76); OURO = rgb(1.0, .60, .17)
@functools.lru_cache(None)
def fnt(n, s): return ImageFont.truetype(f'{FONTES}/{n}.ttf', s)
def width(s, F, tr): return sum(F.getlength(c) + tr for c in s) - tr if tr else F.getlength(s)
class Word:
    def __init__(self, s, F, x, base, col, tr):
        pad = 60; w = int(width(s, F, tr)) + 2 * pad; asc, desc = F.getmetrics(); h = asc + desc + 2 * pad; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); X = float(pad)
        if tr:
            for c in s: d.text((X, pad + asc), c, 255, F, anchor='ls'); X += F.getlength(c) + tr
        else: d.text((pad, pad + asc), s, 255, F, anchor='ls')
        self.m = np.asarray(im).astype(F32) / 255; self.x, self.y = x - pad, base - asc - pad; self.col = col; self.s = s
def line(s, font, size, base, tr=0, col=IVORY, marks={}, cx=W / 2):
    F = fnt(font, size); sp = F.getlength(' ') + tr; ws = s.split(' '); wd = [width(w, F, tr) for w in ws]; tot = sum(wd) + sp * (len(ws) - 1); x = cx - tot / 2; out = []
    for w, k in zip(ws, wd): out.append(Word(w, F, x, base, marks.get(w, col), tr)); x += k + sp
    assert tot < W - 150, (s, tot); return out
TXT = []                                                                          # (palavras, entrada, saida, passo)
def add(words, a, b, stg=.09): TXT.append((words, a, b, stg))
add(line('Que Deus abençoe', 'archivo_xbold', 142, 262), 16.05, 21.75, .16)
add(line('Filadélfia', 'archivo_xblack', 236, 640), 22.0, 27.7)
add(line('congregação abençoada por Deus', 'archivo_xmed', 74, 782), 22.7, 27.7, .13)
V = dict(size=126); 
for i, s in enumerate(('Eis que diante de ti', 'pus uma porta aberta,', 'e ninguém a pode fechar.')):
    add(line(s, 'news_v', 134, 372 + i * 158, marks={'porta': OURO, 'aberta,': OURO}), 28.3 + i * 1.15, 37.55, .13)
add(line('Apocalipse 3.8, à igreja em Filadélfia', 'archivo_xmed', 52, 876), 32.3, 37.55, .07)
add(line('Feliz Ano Novo, Filadélfia', 'archivo_xbold', 92, 872), 39.0, 99, .16)
def draw_text(img, t):
    for words, a, b, stg in TXT:
        if t < a or t > b + .6: continue
        for i, w in enumerate(words):
            e = eo((t - a - i * stg) / .85, 4); q = io((t - b) / .55)
            if e <= 0 or q >= 1: continue
            m = w.m; bl = 16 * (1 - e) + 14 * q; dy = 46 * (1 - e) - 34 * q; al = min(1, e * 1.25) * (1 - q)
            if bl > .5: m = cv2.GaussianBlur(m, (0, 0), bl)
            x, y = w.x, w.y + dy; xi, yi = int(math.floor(x)), int(math.floor(y)); M = np.float32([[1, 0, x - xi], [0, 1, y - yi]]); m = cv2.warpAffine(m, M, (m.shape[1] + 1, m.shape[0] + 1), flags=cv2.INTER_LINEAR)
            x0, y0, x1, y1 = max(0, xi), max(0, yi), min(W, xi + m.shape[1]), min(H, yi + m.shape[0])
            if x1 <= x0 or y1 <= y0: continue
            m = m[y0 - yi:y1 - yi, x0 - xi:x1 - xi, None] * al
            X = np.arange(x0, x1, dtype=F32); swp = np.exp(-((X - (-300 + 1500 * max(0, t - a - .35))) / 150) ** 2)[None, :, None]     # brilho que corre pelo texto
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + m * w.col * (1.12 + 1.9 * swp + 1.6 * (1 - e))

# ---------------------------------------------------------------- posicao do 2027: (tempo, escala, y, opacidade)
KEYS = [(10, 1, 540, 1), (15.7, 1, 540, 1), (16.7, .86, 610, 1), (21.6, .86, 610, 1), (22.6, .36, 262, 1), (27.6, .36, 262, 1), (28.4, .22, 190, 0), (37.95, .22, 190, 0), (38.0, .55, 455, 1), (38.75, .97, 455, 1), (60, .97, 455, 1)]
def place27(t):
    for (a, s0, y0, o0), (b, s1, y1, o1) in zip(KEYS, KEYS[1:]):
        if a <= t <= b: u = io((t - a) / (b - a)) if a != 38. else eo((t - a) / (b - a), 5); return s0 + (s1 - s0) * u, y0 + (y1 - y0) * u, o0 + (o1 - o0) * u
    return KEYS[-1][1:]

# ---------------------------------------------------------------- cor e luz
def limit(x, m):
    """comprime altas luzes sem mudar o matiz (o ouro continua ouro)"""
    k = x.max(-1, keepdims=True); return x * np.where(k > m, (m + (k - m) / (1 + (k - m) / (m * 1.5))) / np.maximum(k, 1e-6), 1)
def bloom(x, thr=1.0, k=(.20, .17, .15, .13, .12)):
    k_ = x.max(-1, keepdims=True); b = x * np.maximum(k_ - thr, 0) / np.maximum(k_, 1e-6); b = limit(b, 3.5); b = cv2.resize(b, (W // 2, H // 2), interpolation=cv2.INTER_AREA); acc = None; lv = []
    for i in range(5): lv.append(cv2.GaussianBlur(b, (0, 0), 2.4)); b = cv2.resize(lv[-1], (max(2, b.shape[1] // 2), max(2, b.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    for w, l in zip(k[::-1], lv[::-1]): l = l * w; acc = l if acc is None else cv2.resize(acc, (l.shape[1], l.shape[0]), interpolation=cv2.INTER_LINEAR) + l
    return cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)
def godrays(src, cx, cy, n=6, z=.86):
    """espalha a luz do fundo a partir do centro: raios que passam pelos vaos"""
    s = cv2.resize(src, (480, 270), interpolation=cv2.INTER_AREA); k = z ** (1 / 2 ** (n - 1)); acc = s
    for i in range(n):
        q = 1 / (k ** (2 ** i)) if False else k ** (-(2 ** i)); M = np.float32([[q, 0, (1 - q) * cx / 4], [0, q, (1 - q) * cy / 4]]); acc = .5 * acc + .5 * cv2.warpAffine(acc, M, (480, 270), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * .985
    return cv2.resize(cv2.GaussianBlur(acc, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
YY, XX = np.mgrid[0:H, 0:W].astype(F32); VIG = 1 - .42 * np.clip((((XX - W / 2) / (W * .62)) ** 2 + ((YY - H / 2) / (H * .72)) ** 2), 0, 1.3)[..., None] ** 1.5
def tone(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)

def zona(t):
    """(mascara livre de particulas, escurecimento) em volta dos textos que estao na tela"""
    m = np.zeros((H, 1), F32); e = m.copy()
    for ta, tb, y0, y1, g in ((15.6, 21.9, 60, 330, .40), (21.6, 28, 420, 830, .48), (28.0, 37.9, 190, 920, .30), (38.7, 99, 770, 920, .42)):
        w = ss(ta, ta + .7, t) * (1 - ss(tb, tb + .5, t))
        if w > 0: k = w * ss(y0 - 130, y0 + 20, YY[:, :1]) * (1 - ss(y1 - 20, y1 + 130, YY[:, :1])); m = np.maximum(m, k); e = np.maximum(e, k * g)
    x = np.exp(-((XX[:1] - W / 2) / 900) ** 4); return (1 - np.clip(1.25 * m, 0, 1))[..., None], (e * x)[..., None]

def frame(f):
    t = f / FPS; post = t >= 10 - 1e-6; k = int(t + 1e-6); d = t - k; pul = math.exp(-d / .12) if not post else 0
    if not post:
        a = layer(f); A = a[..., 3:]; leak = np.interp(t, [6.99, 7, 7.3, 8, 8.05, 9, 9.05, 9.6, 10], [0, 3, 2.2, 2.4, 5, 4, 8, 9, 26]); hole = (1 - A) * rgb(1, .80, .48) * leak
        img = a[..., :3] * (1 + .22 * pul) + hole
        dk = 1 - .80 * ss(9.80, 9.90, t); img = a[..., :3] * (1 + .22 * pul) * dk + hole                                   # a sala prende a respiracao
        if t >= 7: img += godrays(hole, W / 2, H / 2) * .9 * leak / 6
        img += dust(t, f) * dk; s = sparks(t, f)
        if s is not None: img += s * dk
        ex = .86
    else:
        q = t - 10; calm = ss(28.1, 29.2, t) * (1 - ss(37.6, 38.05, t)); sc, cy, op = place27(t)
        gain = 1 + 9 * math.exp(-q / .11) + (0 if t < 38 else 3.2 * math.exp(-(t - 38) / .28)); gy = cy - 78 * sc if op > .02 else np.interp(t, [28.4, 30, 36, 38], [172, 110, 110, 380])
        bg = cv2.resize(world(t, W / 2, gy, gain, calm), (W, H), interpolation=cv2.INTER_CUBIC); C = confetti(t, f)
        cd = 1 - .75 * calm
        livre, esc = zona(t)                                                       # nada de confete em cima das letras
        if C: L, A = C[0]; m = cd * livre; bg = bg * (1 - A * m) + L * m
        fi = f if f < L0 else L0 + (f - L0) % LN; a = layer(fi)
        if f >= L0:
            if op <= .01: a = None
            else: M = np.float32([[sc, 0, W / 2 * (1 - sc)], [0, sc, cy - H / 2 * sc]]); a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR) * op
        if a is not None:
            A = a[..., 3:]; img = bg * (1 - A) + a[..., :3] * (1 - .30 * math.exp(-q / .7)); vis = bg * (1 - A)
        else: img = bg; vis = bg
        img += godrays(np.minimum(vis, 9), W / 2, gy) * (.17 + .5 * math.exp(-q / .35)) * (1 - .5 * calm)
        img += dust(t, f) * (1 - .3 * calm) * (.12 + .88 * livre); s = sparks(t, f)
        if s is not None: img += s * (.3 + .7 * livre)
        img *= 1 - esc
        draw_text(img, t)
        if C:
            for (L, A), g in zip(C[1:], (1, .8)): g *= cd * (1 - .72 * ss(15.8, 16.6, t) * (1 - ss(37.8, 38, t) * (1 - ss(39, 41, t)))) ; g = g * livre; img = img * (1 - A * g) + L * g
        img += rgb(1, .93, .80) * 2.6 * math.exp(-q / .085); ex = .90
        if t >= 38: img += rgb(1, .9, .7) * .8 * math.exp(-(t - 38) / .10)
    img = img + (bloom(img, 1.0) if post else bloom(img, 1.15) * .58); img *= VIG * ex
    ca = .0016 * pul + (.006 * math.exp(-(t - 10) / .18) if post else 0)                                                    # leve aberracao no impacto
    if ca > 3e-4:
        for c, s in ((0, 1 - ca), (2, 1 + ca)): img[..., c] = cv2.warpAffine(img[..., c], np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    y = tone(np.maximum(img, 0)) ** (1 / 2.2); r = np.random.default_rng(f); y += (r.random((H, W, 1), F32) - r.random((H, W, 1), F32)) * (1.7 / 255)
    return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'quadro':
        fs = [int(x) for x in sys.argv[2].split(',')]; ims = [frame(f) for f in fs]
        if len(ims) > 1: ims = [cv2.resize(i, (800, 450), interpolation=cv2.INTER_AREA) for i in ims]; ims += [ims[0] * 0] * (-len(ims) % 2); ims = [np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)])]
        cv2.imwrite(sys.argv[3], ims[0])
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', '-pix_fmt', 'bgr24', o], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f).tobytes()); print(f, flush=True)
        p.stdin.close(); sys.exit(p.wait())
