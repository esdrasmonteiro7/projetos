"""Motor de cena: cenario do cartaz animado em loop perfeito.
Toda a animacao depende so de u = quadro/N (0..1) por funcoes periodicas -> quadro N == quadro 0."""
import math, cv2, numpy as np, subprocess, os
from multiprocessing import get_context
cv2.setNumThreads(1)
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TAU = 2*math.pi
_s = lambda x: math.sin(float(x))
_c = lambda x: math.cos(float(x))
_e = lambda x: math.exp(float(x))
OX, OY = 340, 470      # src(x,y) -> master (x+340, y+470)   [src = cartaz sem a borda de 10px]
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))


def tile(h, w, beta, seed, lo=0):
    """ruido fractal que se repete sem emenda"""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]*h; fx = np.fft.fftfreq(w)[None]*w*(h/w)
    k = np.sqrt(fy**2+fx**2); k[0, 0] = 1; a = k**(-beta/2); a[k < lo] = 0; a[0, 0] = 0
    n = np.real(np.fft.ifft2(f*a)); n = (n-n.mean())/n.std(); return n.astype(np.float32)


def glow(size, s):
    g = np.arange(size, dtype=np.float32)-size/2+.5
    return np.exp(-(g[None]**2+g[:, None]**2)/(2*s*s))


def add_sprite(img, spr, x, y, gain=1.):
    """soma um sprite (h,w,3) com precisao subpixel"""
    h, w = spr.shape[:2]; fx, fy = x-w/2, y-h/2; ix, iy = int(np.floor(fx)), int(np.floor(fy))
    M = np.float32([[1, 0, fx-ix], [0, 1, fy-iy]])
    s = cv2.warpAffine(spr, M, (w+1, h+1)) if max(h, w) < 500 else spr
    h, w = s.shape[:2]; H, W = img.shape[:2]
    x0, y0, x1, y1 = max(ix, 0), max(iy, 0), min(ix+w, W), min(iy+h, H)
    if x1 <= x0 or y1 <= y0: return
    img[y0:y1, x0:x1] += s[y0-iy:y1-iy, x0-ix:x1-ix]*gain


def star4(size, core, length, color, thin=1.1):
    """brilho de 4 pontas"""
    g = np.abs(np.arange(size, dtype=np.float32)-size/2+.5)
    X, Y = np.meshgrid(g, g)
    s = np.exp(-(X**2+Y**2)/(2*core**2))
    s += .8*np.exp(-X/length)*np.exp(-(Y/thin)**2/2)+.8*np.exp(-Y/length)*np.exp(-(X/thin)**2/2)
    s *= sm(np.maximum(X, Y), size/2, size/2*.7)
    return (s[..., None]*np.array(color, np.float32)).astype(np.float32)


GOLD = np.array([92, 178, 255], np.float32)/255      # BGR
WARM = np.array([140, 205, 255], np.float32)/255


class Scene:
    """fmt: 'wide' 1920x1080 | 'vert' 1080x1920 | 'feed' 1080x1350"""

    def __init__(self, fmt='wide', N=360, res=1.0, title=True, star=True, beam=1.0, dark=0., seed=7, stary=None, crop=None, starx=None):
        f32 = lambda a: a.astype(np.float32)
        self.N = N; self.fmt = fmt; self.res = res
        W, H, s, x0, y0, sy = {'wide': (1920, 1080, 1.0, 10, OY+196, 62),
                               'vert': (1080, 1920, .94, 972-1080/.94/2+18-0, 3, 392),
                               'feed': (1080, 1350, .88, 990-1080/.88/2, 2046-1350/.88, 92),
                               }[fmt]
        if stary: sy = stary
        self.cx = OX+638  # centro da coroa no master
        if fmt != 'wide': x0 = self.cx-W/s/2
        else: x0 = min(max(self.cx-W/s/2, 0), 1960-W/s)
        if crop: s, cxs, cys = crop; x0, y0 = cxs+OX-W/s/2, cys+OY-H/s/2     # plano fechado (centro em src)
        self.W, self.H, self.s = int(W*res), int(H*res), s*res; self.x0, self.y0 = x0, y0
        W, H = self.W, self.H; S = self.s
        src2 = R+'layers/master2x.png'
        if os.path.exists(src2): m = cv2.imread(src2); k = 2
        else: m = cv2.imread(R+'layers/master1x.png'); k = 1
        M = np.float32([[k/S, 0, x0*k], [0, k/S, y0*k]])
        if k/S > 1: m = cv2.GaussianBlur(m, (0, 0), .42*(k/S))
        self.map = lambda im, kk=1, ox=0, oy=0: cv2.warpAffine(im, np.float32([[kk/S, 0, (x0-ox)*kk], [0, kk/S, (y0-oy)*kk]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)
        self.plate = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
        self.grade0 = True
        am = cv2.imread(R+'layers/a_manger.png', 0).astype(np.float32)/255
        self.manger = self.map(am, 1, OX, OY)
        self.px = lambda x, y: ((x+OX-x0)*S, (y+OY-y0)*S)   # coord. do cartaz -> tela
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        hor = self.px(0, 830)[1]                        # horizonte
        self.sky = np.clip((hor+40*S-yy)/(120*S), 0, 1)*(1-self.manger)
        # ceu: devolve o azul-noite do cartaz onde a reconstrucao ficou acinzentada
        lum = self.plate @ np.array([.114, .587, .299], np.float32)
        navy = lum[..., None]*np.array([1.95, .98, .46], np.float32)+np.array([.030, .010, .0], np.float32)
        near_b = np.exp(-(((xx-W/2)/(210*S))**2+((yy-self.px(0, 830)[1])/(230*S))**2))      # preserva o brilho quente atras da coroa
        k = (cv2.GaussianBlur(self.sky.astype(np.float32), (0, 0), 5*S)*self.sky*.72*(1-.95*near_b)*(1-sm(self.plate[..., 2]-self.plate[..., 0], .05, .14)))[..., None]
        self.plate = f32(self.plate*(1-k)+np.minimum(navy, 1)*k)
        # profundidade para o movimento de camera 2.5D
        near = cv2.GaussianBlur(cv2.dilate(self.manger, np.ones((int(41*S),)*2)), (0, 0), 26*S)
        ground = sm(yy, self.px(0, 1180)[1], self.px(0, 1560)[1])
        self.depth = np.maximum(near, ground*.9)+.28*sm(yy, hor-60*S, hor+160*S)*(1-near)
        # ---- estrela de Belem + facho
        self.sx, self.sy = (W/2 if starx is None else starx*res), sy*res; self.star = star; self.beam = beam
        dx, dy = xx-self.sx, yy-self.sy; r = np.hypot(dx, dy)+1e-3; th = np.arctan2(dy, dx); u = r/S
        self.halo = f32(.95*np.exp(-(u/13)**2)+.52*np.exp(-u/30)+.30*np.exp(-u/105)+.07*np.exp(-u/300))
        self.corew = f32(np.exp(-(u/10)**2)+.45*np.exp(-(u/21)**2))
        hx, vy = np.abs(dx)/S, np.abs(dy)/S
        up = np.where(dy < 0, 120., 165.)
        self.spike = f32(.95*np.exp(-(hx/(1.1+.012*0+2.6*np.exp(-vy/34)))**2)*np.exp(-vy/up)*(1-sm(vy, up*1.2, up*2.6))
                      + .85*np.exp(-(vy/(1.0+2.4*np.exp(-hx/30)))**2)*np.exp(-hx/170)*(1-sm(hx, 200, 460)))
        rr = np.random.default_rng(3); self.rays = []
        for i in range(5):
            n = np.zeros_like(th)
            for _ in range(9):
                a0, wd, am_ = rr.uniform(-np.pi, np.pi), rr.uniform(.012, .05), rr.uniform(.3, 1)
                d = np.angle(np.exp(1j*(th-a0))).astype(np.float32); n += am_*np.exp(-(d/wd)**2)
            self.rays.append(cv2.resize((n*np.exp(-u/95)*sm(u, 10, 40)).astype(np.float32), None, fx=.5, fy=.5))
        cy = self.px(0, 905)[1]; t = (yy-self.sy)/(cy-self.sy)      # facho ate a coroa
        half = (16+np.clip(t, 0, 1.3)*205)*S; q = dx/half
        env = np.exp(-(q*1.05)**4*1.2)*np.exp(-(q*.85)**2)*sm(t, -.02, .07)*(1-sm(t, .80, 1.13))*(.62+.38*np.clip(t, 0, 1))
        self.streak = []
        for i in range(5):
            n = np.zeros_like(q)
            for _ in range(5):
                n += rr.uniform(.4, 1)*np.exp(-((q-rr.uniform(-.95, .95))/rr.uniform(.05, .2))**2)
            self.streak.append(cv2.resize((env*n).astype(np.float32), None, fx=.5, fy=.5))
        self.env = env.astype(np.float32)
        # ---- estrelas cintilantes
        rs = np.random.default_rng(seed); self.tw = []
        k = int((60 if crop else 230)*W*H/(1920*1080)/res**2)
        while len(self.tw) < k:
            x, y = rs.uniform(0, W-1), rs.uniform(0, min(hor, H-1))
            if self.sky[min(int(y), H-1), int(x)] < .8: continue
            sz = rs.choice([.8, 1.05, 1.5, 2.1], p=[.45, .33, .17, .05])
            self.tw.append((x, y, sz, rs.integers(1, 7), rs.uniform(0, 1), rs.uniform(.25, 1), rs.uniform(0, 1)))
        # ---- poeira dourada
        self.dust = []
        area = W*H/(1920*1080)/res**2
        for i in range(int(210*area)):
            big = i < 20*area
            inbeam = rs.random() < .45
            y = rs.uniform(max(self.sy, 0)/H+.1, 1.05)*H
            x = (W/2+rs.normal(0, 135)*S*(.35+y/H)) if inbeam else rs.uniform(-.03, 1.03)*W
            sz = rs.uniform(7, 19) if big else rs.choice([1.1, 1.5, 2.1, 3.0], p=[.4, .33, .2, .07])
            self.dust.append((x, y, sz*S, rs.integers(1, 4 if not big else 2), rs.uniform(0, 1), rs.uniform(-34, 34)*S, -rs.uniform(35, 150)*S,
                              rs.uniform(5, 26)*S, rs.uniform(0, TAU), rs.uniform(.05, .13) if big else rs.uniform(.3, 1), rs.integers(2, 9)))
        self.spr = {}
        # ---- nevoa / nuvens (dois campos em crossfade)
        q4 = (H//4+1, W//4+1); self.fog = [tile(256, 512, 3.0, 11+i, 1.5) for i in range(3)]; self.q4 = q4
        fy = yy[::4, ::4][:q4[0], :q4[1]]
        self.fogm = (np.exp(-((fy-(hor+30*S))/(135*S))**2))[:H//4, :W//4]
        self.cloudm = (np.clip((hor-fy)/(260*S), 0, 1)*(1-.6*np.exp(-((xx[::4, ::4]-W/2)/(330*S))**2)))[:H//4, :W//4]
        self.mq = cv2.resize(1-near, (W//4, H//4))
        # ---- janelas acesas
        b, g, r_ = [self.plate[..., i] for i in range(3)]
        win = sm(r_-b, .30, .55)*sm(r_, .55, .85)*(1-np.clip(near*1.6, 0, 1))*(yy > hor-90*S)*(yy < self.px(0, 1260)[1])
        n, lab, st, ce = cv2.connectedComponentsWithStats((win > .25).astype(np.uint8)); self.win = np.zeros((H, W), np.float32); self.wins = []
        for i in range(1, n):
            if 25*S*S < st[i, 4] < 1500*S*S and st[i, 3] > st[i, 2]*.8: self.wins.append((ce[i], st[i, 4], rs.integers(2, 6), rs.uniform(0, 1)))
        # ---- coroa: pontos de brilho (coord. cartaz)
        self.gl = [(645, 757, 1, .05), (494, 790, 1, .42), (786, 790, 1, .71), (432, 805, 1, .23), (849, 808, 1, .88), (644, 893, 1, .55), (572, 897, 1, .15), (717, 897, 1, .33), (520, 905, 1, .8), (770, 905, 1, .63)]
        self.gls = star4(int(150*S)//2*2, 3.2*S, 17*S, WARM, 1.0*S)
        self.crown = self.map(cv2.imread(R+'layers/a_crown.png', 0).astype(np.float32)/255, 2, 0, 0)*0
        ac = cv2.resize(cv2.imread(R+'layers/a_crown.png', 0), (450, 230)).astype(np.float32)/255
        self.crown = self.map(ac, 1, OX+410, OY+735)
        # vinheta
        d = np.hypot((xx-W/2)/(W*.5), (yy-H*.52)/(H*.5)); self.vig = (1-.52*sm(d, .62, 1.42))[..., None].astype(np.float32)
        if fmt == 'wide':
            self.vig *= (1-.62*sm(np.abs(xx-W/2), W*.33, W*.5)*sm(yy, hor-140*S, hor+200*S))[..., None]
        self.vig *= 1-dark
        # titulo
        self.title = title
        if title: self.load_title()

    def load_title(self, scale=None, pos=None):
        """pos/scale em tela; padrao: mesma posicao do cartaz"""
        S = self.s; t = cv2.imread(R+'layers/jesus_2x.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        px, py = self.px(120, 284) if pos is None else pos; sc = S if scale is None else scale
        self.tsc = sc; self.tpos = (px, py)
        self.tt = self.place(t, 2, sc, px, py)
        a = self.tt[..., 3]; self.tsh = cv2.GaussianBlur(a, (0, 0), 9*sc)
        lum = self.tt[..., :3].max(2); g = cv2.GaussianBlur(lum, (0, 0), 6*sc)
        self.trel = np.clip((lum-g)*2.4+.55, 0, 1.4)*sm(lum, .15, .8)*a
        self.tgl = cv2.GaussianBlur(a, (0, 0), 34*sc)
        self.jf = star4(int(420*sc)//2*2, 6*sc, 46*sc, GOLD*np.array([.8, 1, 1], np.float32), 1.5*sc)
        q = int(420*sc)//2*2; self.jf += (glow(q, 34*sc)*.42)[..., None]*GOLD
        self.subl = None

    def place(self, im, k, sc, px, py):
        f = k/sc
        if f > 1: im = cv2.GaussianBlur(im, (0, 0), .42*f)
        # premultiplica antes de interpolar
        im = im.copy(); im[..., :3] *= im[..., 3:]
        return cv2.warpAffine(im, np.float32([[f, 0, -px*f], [0, f, -py*f]]), (self.W, self.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)

    def dot(self, sz, soft):
        key = (round(sz*4)/4, soft)
        if key not in self.spr:
            z = max(key[0], .5)
            if soft:   # bokeh
                n = int(z*2.6)//2*2+4; g = np.hypot(*np.meshgrid(*(np.arange(n)-n/2+.5,)*2)); s = (1-sm(g, z*.92, z*1.12))*(.55+.45*sm(g, z*.5, z))
            else:
                n = int(z*9)//2*2+6; s = glow(n, z*.62)+.22*glow(n, z*1.7)
            self.spr[key] = s.astype(np.float32)[..., None]*np.array([.42, .74, 1.], np.float32)
        return self.spr[key]

    def drift(self, f, u, amp, scale, off=0.):
        """campo de nevoa andando devagar; loop por crossfade de duas copias"""
        out = 0; h, w = self.H//4, self.W//4
        for j in (0, .5):
            p = (u+j+off) % 1; wgt = _s(np.pi*p)**2
            M = np.float32([[scale, 0, (p-.5)*amp+97*j*2], [0, scale*.9, 31*j*2]])
            out = out+wgt*cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
        return out

    def light(self, u, starg=1., beamg=1.):
        """luz aditiva da estrela + facho"""
        W, H = self.W, self.H; pul = 1+.06*_s(TAU*2*u)+.035*_s(TAU*5*u+1.3)+.02*_s(TAU*9*u+.4)
        L = np.zeros((H, W, 3), np.float32)
        if self.star:
            ray = 0
            for i, rn in enumerate(self.rays): ray = ray+rn*(.55+.45*_s(TAU*((i % 3+1)*u+i*.21)))
            ray = cv2.resize(ray, (W, H)); a = self.halo*pul+ray*.26
            sp = self.spike*(1+.12*_s(TAU*3*u+.7))
            L += (a[..., None]*GOLD*1.0+sp[..., None]*WARM+(self.corew*pul)[..., None])*starg
        if self.beam:
            st = 0
            for i, sn in enumerate(self.streak): st = st+sn*(.55+.45*_s(TAU*((i % 3+1)*u+i*.37)))
            st = cv2.resize(st, (W, H)); L += ((self.env*.20*pul+st*.085)*self.beam*beamg)[..., None]*np.array([.40, .73, 1.], np.float32)
        return L

    def particles(self, u, gain=1.):
        P = np.zeros((self.H, self.W, 3), np.float32)
        for (x, y, sz, n, ph, vx, vy, sw, p2, al, tk) in self.dust:
            p = (u*n+ph) % 1
            a = _s(np.pi*p)**.8*al*(.72+.28*_s(TAU*(tk*u)+p2))
            add_sprite(P, self.dot(sz, sz > 6*self.s), x+vx*p+sw*_s(TAU*p+p2), y+vy*p, a*gain)
        return P

    def camera(self, u):
        a = TAU*u; return 7*self.s*_s(a), 2.6*self.s*_s(a*1+np.pi/2)

    def sheen(self, u, t0=.10, dur=.30):
        """faixa de luz que varre as letras 1x por loop"""
        p = (u-t0)/dur
        if not 0 <= p <= 1: return None
        sc = self.tsc; x = self.tpos[0]+(-260+p*1580)*sc; d = (self.xx-x)+(self.yy-self.tpos[1])*.42
        b = np.exp(-(d/(62*sc))**2)+.55*np.exp(-((d+120*sc)/(20*sc))**2)
        return (self.trel*b)[..., None]*np.array([.72, .92, 1.], np.float32)*.95

    def draw_title(self, out, u, alpha=1., glowg=1.):
        t = self.tt; a = t[..., 3:]*alpha
        out *= 1-.62*np.maximum(self.tsh-0, 0)[..., None]*alpha
        out += (self.tgl*.13*(1+.25*_s(TAU*u))*glowg*alpha)[..., None]*GOLD
        out = out*(1-a)+t[..., :3]*(1.06+.03*_s(TAU*2*u))*alpha
        s = self.sheen(u)
        if s is not None: out = out+s*alpha
        sc = self.tsc; px, py = self.tpos
        fl = .62+.24*_s(TAU*2*u)+.14*_s(TAU*5*u+1)
        add_sprite(out, self.jf, px+159*sc, py+(334-284)*sc, fl*alpha*.85)
        g2 = _e(-(((u-.28+.5) % 1-.5)/.045)**2); add_sprite(out, self.jf, px+542*sc, py+(440-284)*sc, .15*alpha+.55*g2*alpha)
        g3 = _e(-(((u-.36+.5) % 1-.5)/.045)**2); add_sprite(out, self.jf, px+1003*sc, py+(362-284)*sc, .5*g3*alpha)
        return out

    def background(self, u, starg=1., beamg=1., dustg=1.):
        W, H, S = self.W, self.H, self.s
        cx, cy = self.camera(u); D = self.depth
        z = 1.018-.006*_c(TAU*u)          # respiro de camera
        mx = (self.xx-W/2)/z+W/2-cx*(D-.35); my = (self.yy-H*.55)/z+H*.55-cy*(D-.35)
        out = cv2.remap(self.plate, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        # nuvens e nevoa
        c = np.clip(self.drift(self.fog[0], u, 34, 1.1*1.0)*.5+.05, 0, 1.6)*self.cloudm*.10
        f = np.clip(self.drift(self.fog[1], u, -46, .9)*.5+.45, 0, 1.6)*self.fogm*.15*self.mq
        c, f = cv2.resize(c, (W, H)), cv2.resize(f, (W, H))
        out += c[..., None]*np.array([.80, .56, .42], np.float32)+f[..., None]*np.array([.62, .60, .66], np.float32)
        # luz do facho iluminando a coroa e o feno
        pul = 1+.09*_s(TAU*2*u)+.04*_s(TAU*5*u+1.3)
        lit = cv2.GaussianBlur(cv2.resize(self.manger, None, fx=.25, fy=.25), (0, 0), 3) if False else self.manger
        rad = np.exp(-(((self.xx-W/2)/(330*S))**2+((self.yy-self.px(0, 900)[1])/(170*S))**2))
        out *= 1+(rad*lit*.24*pul*beamg)[..., None]*np.array([.8, 1, 1.1], np.float32)
        for (ce, ar, n, ph) in self.wins:
            v = .5+.3*_s(TAU*(n*u+ph))+.2*_s(TAU*((n+3)*u+2*ph)); add_sprite(out, self.dot(max(np.sqrt(ar)*.9, 2*S), False), ce[0]-cx*(.28-.35), ce[1], .16+.22*v)
        for (x, y, sz, n, ph, b, warm) in self.tw:
            a = b*(.35+.65*(.5+.5*_s(TAU*(n*u+ph)))**2)
            c3 = np.array([1, .93, .86], np.float32) if warm < .7 else np.array([.75, .9, 1], np.float32)
            k = (sz, warm < .7)
            if k not in self.spr: q = int(sz*S*8)//2*2+6; self.spr[k] = (glow(q, sz*S*.8)+.16*glow(q, sz*S*2.2))[..., None].astype(np.float32)*c3
            add_sprite(out, self.spr[k], x+cx*.35, y, a)
        out *= self.vig
        L = self.light(u, starg, beamg)
        if beamg < 1 and self.beam: out *= 1-(np.clip(self.env*1.15, 0, 1)*(1-self.manger)*(1-max(beamg, 0))*.72)[..., None]*np.array([.55, .85, 1.], np.float32)
        if self.beam: out *= 1-(self.env*.55*self.beam*beamg)[..., None]*np.array([1, .35, .05], np.float32)     # facho dourado, nao cinza
        out = 1-(1-np.clip(out, 0, 1))*(1-np.clip(L, 0, .995))
        P = self.particles(u, dustg); out += P*(.9)
        for (x, y, n, ph) in self.gl:
            g = _e(-(((u*n-ph+.5) % 1-.5)/.030)**2)
            if g > .01: X, Y = self.px(x-10, y); add_sprite(out, self.gls, (X-W/2)*z+W/2+cx*.65, (Y-H*.55)*z+H*.55+cy*.65, g*1.0*beamg)
        return out

    def overlay(self, path):
        """textos/logos (png com alpha) + sombra suave"""
        t = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        if t.shape[:2] != (self.H, self.W): t = cv2.resize(t, (self.W, self.H), interpolation=cv2.INTER_AREA)
        sh = np.maximum(cv2.GaussianBlur(t[..., 3], (0, 0), 12*self.res)*.75, cv2.GaussianBlur(t[..., 3], (0, 0), 3*self.res)*.6)
        self.ov = (t[..., :3]*t[..., 3:], t[..., 3:], sh[..., None]); return self

    def frame(self, i):
        u = i/self.N; o = self.background(u)
        if self.title: o = self.draw_title(o, u)
        if getattr(self, 'ov', None): c, a, sh = self.ov; o = o*(1-sh*.8)*(1-a)+c
        return o


def to8(o, seed=0):
    n = np.random.default_rng(seed).random(o.shape[:2], np.float32)[..., None]-.5       # dither: evita faixas no degrade
    return (np.clip(o, 0, 1)*255+n+.5).clip(0, 255).astype(np.uint8)


X264 = lambda crf=17, extra=(): ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', '60', '-x264-params', 'aq-mode=3:aq-strength=1.1:ipratio=1.15:pbratio=1.1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', *extra]
VF709 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv']


_FN = None
def _call(i): return _FN(i)


def render(fn, frames, w, h, out, fps=30, enc=None, pix='bgr24', procs=4, vf=None, audio=None, init=None, initargs=()):
    """fn(i)->uint8 HxWx3/4; roda em paralelo e envia ao ffmpeg"""
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', pix, '-s', f'{w}x{h}', '-r', str(fps), '-i', '-']
    if audio: cmd += ['-i', audio]
    cmd += (vf if vf is not None else VF709)+(enc or X264())
    if audio: cmd += ['-c:a', 'aac', '-b:a', '256k', '-shortest']
    global _FN; _FN = fn
    p = subprocess.Popen(cmd+[out], stdin=subprocess.PIPE)
    with get_context('fork').Pool(procs, init, initargs) as pool:
        for b in pool.imap(_call, frames, chunksize=2): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0, out
