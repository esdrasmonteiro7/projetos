"""brilho e raios de luz por cima do render da fachada.  uso: templo_comp.py <pasta exr> <n quadros> <saida.mkv|quadro:saida.png>"""
import sys, subprocess, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from ver_exr import ler, tom
D, N, O = sys.argv[1], int(sys.argv[2]), sys.argv[3]; W, H = 1920, 1080; cv2.setNumThreads(1)
def fr(f):
    x = cv2.resize(ler(f'{D}/{f:04d}.exr'), (W, H), interpolation=cv2.INTER_CUBIC); x = np.maximum(x, 0) * 1.5
    s = cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA); h = np.maximum(s - 1.1, 0); h = np.minimum(h, 9)
    m = h.sum(2); ys, xs = np.mgrid[0:270, 0:480]; lo = m * (ys > 135)                    # os raios saem da porta
    if lo.sum() > 40: cx, cy = (lo * xs).sum() / lo.sum(), (lo * ys).sum() / lo.sum()
    else: cx, cy = 300, 200
    porta = np.minimum(np.maximum(s - 4.6, 0), 9); acc = np.zeros_like(h)
    for i in range(26): z = 1 + i * .055; M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]); acc += cv2.warpAffine(porta, M, (480, 270), flags=cv2.INTER_LINEAR) * .90 ** i
    glow = sum(cv2.GaussianBlur(h, (0, 0), q) * k for q, k in ((3, .10), (10, .10), (34, .12))) * np.float32([1, .82, .46]) + cv2.GaussianBlur(acc, (0, 0), 2) * .034 * np.float32([1, .84, .45])
    x = x + cv2.resize(glow, (W, H), interpolation=cv2.INTER_CUBIC); y = tom(x)
    n = np.random.default_rng(f).normal(0, .006, (H, W, 1)).astype(np.float32); return (np.clip(y + n, 0, 1) * 255 + .5).astype(np.uint8)
if ':' in O: f, p = O.split(':'); cv2.imwrite(p, fr(int(f))[..., ::-1]); sys.exit()
P = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v ffv1 {O}'.split(), stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as e:
    for i in range(0, N, 16):
        for q in e.map(fr, range(i, min(N, i + 16))): P.stdin.write(q.tobytes())
P.stdin.close(); P.wait(); print('PRONTO', N)
