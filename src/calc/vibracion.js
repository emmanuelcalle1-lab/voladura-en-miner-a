/** Ley de distancia escalada (Holmberg–Persson). */
export function ppv({ K = 800, beta = 1.6, D, Q } = {}) {
  const q = Number(Q);
  if (!(q > 0)) return 0;
  return Number(K) * Math.pow(Number(D) / Math.sqrt(q), -Number(beta));
}

/** Máxima suma de kilos cargados dentro de una ventana de retardo. */
export function kgPorVentana(taladros = [], ventanaMs = 8) {
  if (!taladros.length) return 0;
  const orden = [...taladros].sort((a, b) => a.ms - b.ms);
  let j = 0;
  let suma = 0;
  let max = 0;
  for (let i = 0; i < orden.length; i++) {
    suma += Number(orden[i].kg) || 0;
    while (orden[i].ms - orden[j].ms > ventanaMs) {
      suma -= Number(orden[j].kg) || 0;
      j++;
    }
    if (suma > max) max = suma;
  }
  return max;
}

/** Distancia mínima para no superar un límite de PPV. */
export function distanciaMinima({ K = 800, beta = 1.6, Q, limite = 25 } = {}) {
  return Math.sqrt(Number(Q)) * Math.pow(Number(limite) / Number(K), -1 / Number(beta));
}
