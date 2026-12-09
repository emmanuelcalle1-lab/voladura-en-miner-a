import { clamp } from './util.js';

/** Carga lineal del taladro en kg/m. */
export function cargaLineal({ d, acopl = 1, rho = 1 } = {}) {
  const diametro = (Number(d) / 1000) * Number(acopl);
  return (Math.PI / 4) * diametro * diametro * Number(rho) * 1000;
}

/** Longitud máxima de avance para un diámetro de alivio. */
export function corteAvance({ dAlivMM, n = 1 } = {}) {
  const phi = (Number(dAlivMM) / 1000) * Math.sqrt(Math.max(1, Number(n) || 1));
  const pc = clamp(phi, 0.02, 0.25);
  const Lmax = 0.15 + 34.1 * pc - 39.4 * pc * pc;
  return { phiEq: phi, Lmax, fueraRango: phi > 0.25 || phi < 0.05 };
}

/** Burden práctico de Langefors–Holmberg, corregido por roca. */
export function burdenSugerido({ q, rws = 100, c, f = 1.45, EB = 1.15 } = {}) {
  const s = Number(rws) / 100;
  const cBase = Number(c);
  const cB = (B) => cBase + (B >= 1.4 ? 0.05 : 0.07 / Math.max(0.3, B));
  let B = 0.9 * Math.sqrt((Number(q) * s) / ((cBase + 0.05) * f * EB));
  for (let i = 0; i < 4; i++) {
    B = 0.9 * Math.sqrt((Number(q) * s) / (cB(B) * f * EB));
  }
  return B;
}

/** Burden y espaciamiento redondeados a 5 cm. */
export function mallaAutomatica({ Bsug } = {}) {
  const B = Math.max(0.3, Math.floor(Number(Bsug) * 20) / 20);
  const E = Math.max(0.3, Math.round(B * 1.15 * 20) / 20);
  return { B, E };
}

/** Error de perforación en metros. */
export function errorPerforacion(L) {
  return 0.05 + 0.03 * Number(L);
}

/**
 * Corte de cuatro secciones (Langefors).
 * a = factores de burden, b = factores de lado libre.
 */
export function seccionesCorte({ D1, L, eff = 0.9, factores } = {}) {
  const a = factores?.a ?? [1.5, 1, 1.5, 1.5];
  const b = factores?.b ?? [1, 1.5, 1.5, 1.5];
  const raiz2 = Math.SQRT2;
  const secciones = [];
  let B = a[0] * Number(D1);
  for (let i = 0; i < 4; i++) {
    if (i > 0) B = a[i] * secciones[i - 1].B * raiz2;
    const lado = b[i] * B * raiz2;
    secciones.push({ n: i + 1, B, lado });
  }
  const avance = Number(L) * Number(eff);
  return {
    secciones,
    avance,
    cumple: secciones[3].lado >= Math.sqrt(Math.max(0, avance)),
    nTaladros: 4 * secciones.length + 1
  };
}
