// Núcleo de tempo do Mono Motion: tudo na tela é função pura de t (segundos).
// Sem transições CSS, sem relógio: o mesmo t sempre produz o mesmo quadro.

export const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const mix = (a, b, p) => a + (b - a) * p;

export const ease = {
  linear: (x) => x,
  inCubic: (x) => x * x * x,
  outCubic: (x) => 1 - Math.pow(1 - x, 3),
  inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  outQuart: (x) => 1 - Math.pow(1 - x, 4),
  outExpo: (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  inOutExpo: (x) =>
    x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2,
  outBack: (x) => {
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  },
  // Curva "Apple": desacelera longo, quase sem overshoot.
  smooth: (x) => 1 - Math.pow(1 - x, 5),
};

// Progresso de t dentro da janela [a, b], com easing opcional.
export function prog(t, a, b, fn = ease.linear) {
  if (b <= a) return t >= b ? 1 : 0;
  return fn(clamp01((t - a) / (b - a)));
}

// Interpolação por keyframes [[tempo, valor], ...]; segura os extremos.
// O easing (opcional) vale para cada trecho; um keyframe pode ter um 3º item com easing próprio
// para o trecho que termina nele.
export function kf(t, keys, fn = ease.linear) {
  if (t <= keys[0][0]) return keys[0][1];
  const last = keys[keys.length - 1];
  if (t >= last[0]) return last[1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, f1] = keys[i];
    if (t <= t1) {
      const [t0, v0] = keys[i - 1];
      return mix(v0, v1, prog(t, t0, t1, f1 || fn));
    }
  }
  return last[1];
}

// PRNG determinístico (mulberry32).
export function seeded(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let r = Math.imul(a ^ (a >>> 15), 1 | a);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

// Janela de visibilidade de uma cena com entrada/saída (útil para opacidade).
export function windowed(t, inStart, inEnd, outStart, outEnd, fnIn = ease.outCubic, fnOut = ease.inCubic) {
  return prog(t, inStart, inEnd, fnIn) * (1 - prog(t, outStart, outEnd, fnOut));
}
