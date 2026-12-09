import { clamp } from './util.js';

/** Factor de roca Kr: 0,6–1,3 según RMR, UCS y estructura. */
export function kRoca(roca = {}) {
  const rmr = clamp(Number(roca.rmr) || 50, 10, 95);
  const ucs = clamp(Number(roca.ucs) || 80, 5, 300);
  const e = { masiva: 1.08, moderada: 1.0, fracturada: 0.9, muy: 0.82 }[roca.estructura] ?? 1;
  return clamp((0.75 + 0.005 * rmr) * Math.pow(ucs / 100, 0.08) * e, 0.6, 1.3);
}

/** Constante de roca c y su media c̄. */
export function constanteRoca({ modo = 'auto', kr = 1, q = 0, ucs = 80, c } = {}) {
  let valor;
  let cbar;
  if (modo === 'qrcs') {
    cbar = clamp(0.635 * Math.pow((q || 10) / 10, 0.08) * Math.pow(ucs / 90, 0.2), 0.2, 1);
    valor = cbar - 0.05;
  } else if (modo === 'manual' && Number(c) > 0) {
    valor = Number(c);
    cbar = valor + 0.05;
  } else {
    valor = 0.4 * kr * kr;
    cbar = valor + 0.05;
  }
  return {
    modo,
    c: valor,
    cbar,
    texto: modo === 'qrcs'
      ? 'Derivada de Q y resistencia a compresión'
      : modo === 'manual'
        ? 'Valor introducido por el usuario'
        : 'Derivada del factor de roca Kr'
  };
}

/** PPV crítica (Holmberg–Persson) y sus umbrales de daño. */
export function ppvCritica(roca = {}) {
  const vp = Number(roca.vp) > 0
    ? Number(roca.vp)
    : (Number(roca.q) > 0 ? 3500 + 1000 * Math.log10(Number(roca.q)) : null);
  if (!vp) return null;
  const ucs = Number(roca.ucs) || 80;
  const st = Number(roca.st) > 0 ? Number(roca.st) : ucs / 10;
  const ei = Number(roca.ei) > 0 ? Number(roca.ei) : 0.4 * ucs;
  const ppvc = (st * vp) / ei;
  return {
    vp,
    vpMedida: Number(roca.vp) > 0,
    st,
    stEst: !(Number(roca.st) > 0),
    ei,
    eiEst: !(Number(roca.ei) > 0),
    ppvc,
    zonas: [
      { n: 'Dilatación de fracturas', f: 0.25, v: ppvc / 4 },
      { n: 'Nuevas fracturas', f: 1, v: ppvc },
      { n: 'Daño notorio', f: 4, v: 4 * ppvc },
      { n: 'Trituración', f: 8, v: 8 * ppvc }
    ]
  };
}

/** Factor de fragmentación A de Kuz–Ram. */
export function factorA(roca = {}) {
  const rmr = Number(roca.rmr) || 50;
  const ucs = Number(roca.ucs) || 80;
  const est = roca.estructura === 'masiva' ? 50 : roca.estructura === 'moderada' ? 25 : 10;
  const base = 20 + (rmr < 40 ? 10 : rmr < 60 ? 30 : 50) + (ucs / 5) * 0.2 * (25 / 5) + est;
  return clamp(0.06 * base, 3, 16);
}
