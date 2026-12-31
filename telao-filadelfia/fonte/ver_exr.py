import sys, numpy as np, cv2, OpenEXR
def ler(p):
    with OpenEXR.File(p) as f:
        ch = f.channels(); k = [k for k in ch if k.split('.')[-1] in ('RGB', 'RGBA')]
        return np.array(ch[k[0]].pixels[..., :3], np.float32) if k else np.stack([[ch[q].pixels for q in ch if q.split('.')[-1] == c][0] for c in 'RGB'], -1).astype(np.float32)
def tom(x, e=1.):
    x = np.maximum(x * e, 0); l = x.max(-1, keepdims=True); n = l * (1 + l / 9) / (1 + l); c = x / np.maximum(l, 1e-6) * n; w = np.clip((l - 2.2) / 14, 0, 1) ** .7; c = c * (1 - w) + n * w
    return np.clip(np.where(c < .0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 1e-8), 1 / 2.4) - .055), 0, 1)
if __name__ == '__main__':
    o = [cv2.resize(tom(ler(p), 1.5), (800, 450)) for p in sys.argv[2:]]; cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o) // 2 * 2, 2)])[..., ::-1] * 255)
