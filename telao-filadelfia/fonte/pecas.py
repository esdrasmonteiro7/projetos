"""renders 16 bits do Blender -> webp da pagina, mais a sombra de cada ponteiro.  uso: pecas.py <renders> <site>"""
import sys, cv2, numpy as np
from PIL import Image
src, dst = sys.argv[1:3]; N = 1600
def ler(p):
    a = cv2.imread(f'{src}/{p}.png', -1)[..., [2, 1, 0, 3]].astype(np.float32) / 65535
    a[..., :3] *= a[..., 3:]; a = cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA); al = a[..., 3:]
    return np.clip(a[..., :3] / np.maximum(al, 1e-4), 0, 1), np.clip(al, 0, 1)
def nivel(c): c = np.clip(c * 1.10, 0, 1); return np.clip(c + .10 * (c - .5) * (1 - np.abs(2 * c - 1)), 0, 1)
def salva(n, c, al, q=88): Image.fromarray((np.concatenate([c, al], -1) * 255 + .5).astype(np.uint8)).save(f'{dst}/{n}.webp', quality=q, method=6, alpha_quality=95)
for p, n in (('base', 'mostrador'), ('aceso', 'aceso'), ('hora', 'hora'), ('minuto', 'minuto'), ('segundo', 'segundo')):
    c, al = ler(p); c = nivel(c)
    if p == 'aceso':                                                       # so a pista das marcas, com borda suave
        y, x = np.mgrid[0:N, 0:N]; r = np.hypot(x - N / 2 + .5, y - N / 2 + .5) * 14 / N; al = al * (np.clip((r - 4.02) / .10, 0, 1) * np.clip((5.25 - r) / .12, 0, 1))[..., None]
    if p in ('hora', 'minuto'):                                            # o amarelo da placa da igreja, #fef011
        k = np.clip((c[..., :2].min(-1) - .62) / .16, 0, 1); c[..., 2] *= 1 - .88 * k; c[..., 1] *= 1 - .03 * k
    salva(n, c, al)
    if p in ('hora', 'minuto', 'segundo'): s = cv2.GaussianBlur(al[..., 0], (0, 0), 11)[..., None] * .62; salva(n + '-sombra', np.zeros_like(c) + [0, .06, .025], s, 70)
