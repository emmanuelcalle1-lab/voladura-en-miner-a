import { clamp } from './util.js';

/** Fragmentación Kuz–Ram por Cunningham. */
export function kuzRam({ A = 8, K = 1, Q = 1, rws = 100, B = 1, d = 45, E = 1.15, L = 2.4, H = 2.4 } = {}) {
  const X50 = Number(A)
    * Math.pow(Math.max(Number(K), 0.1), -0.8)
    * Math.pow(Math.max(Number(Q), 0.1), 1 / 6)
    * Math.pow(115 / (Number(rws) || 100), 19 / 30);

  const b = Number(B) > 0 ? Number(B) : 1;
  const dd = Number(d) > 0 ? Number(d) : 45;
  const ee = Number(E) > 0 ? Number(E) : 1;
  const ll = Number(L) > 0 ? Number(L) : 1;
  const hh = Number(H) > 0 ? Number(H) : 1;
  const n = clamp(
    (2.2 - (14 * b) / dd) * Math.sqrt((1 + ee / b) / 2) * 0.95 * (ll / hh),
    0.6,
    2.2
  );

  const pas = (x) => 1 - Math.exp(-0.693 * Math.pow(x / X50, n));
  const P80 = X50 * Math.pow(Math.log(5) / Math.log(2), 1 / n);
  return {
    X50,
    n,
    P80,
    bolones: (1 - pas(50)) * 100,
    curva: [1, 2, 5, 10, 20, 50, 100].map((x) => [x, pas(x) * 100])
  };
}
