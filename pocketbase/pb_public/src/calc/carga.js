/** Kilos por taladro a partir de la carga lineal y la longitud cargada. */
export function kgPorTaladro({ q, longCargada } = {}) {
  return Number(q) * Number(longCargada);
}

/** Kilos equivalentes en energía respecto a un explosivo de referencia. */
export function equivalenciaEnergetica({ kg, rws, rwsRef = 100 } = {}) {
  return (Number(kg) * Number(rws)) / Number(rwsRef);
}

/** Factor de carga en kg/m³ y kg/t. Null si no hay volumen. */
export function factorCarga({ kgTotal, volumen, densidad } = {}) {
  const v = Number(volumen);
  if (!(v > 0)) return { kgM3: null, kgT: null };
  const rho = Number(densidad);
  return {
    kgM3: Number(kgTotal) / v,
    kgT: rho > 0 ? Number(kgTotal) / (v * rho) : null
  };
}

function razonTecnica(zona) {
  if (zona.carga === false) return 'Sin carga: hueco libre que crea cara libre';
  if (zona.id === 'cuele') return 'Máxima concentración por máximo confinamiento';
  if (['contorno', 'corona', 'hastiales'].includes(zona.id)) {
    return 'Carga reducida para no sobrepasar el PPVc del contorno';
  }
  return 'Carga según burden de la zona';
}

/**
 * Consumo por zona × tipo de explosivo.
 * Cada zona trae su propio explosivo, de modo que cambiarlo altera kilos y costo.
 */
export function consumoPorZona(zonas = [], explosivos = []) {
  const filas = zonas.map((zona) => {
    const explosivo = explosivos.find((e) => e.id === zona.explosivoId);
    const carga = zona.carga !== false;
    const kgTal = carga ? kgPorTaladro({ q: zona.q, longCargada: zona.longCargada }) : 0;
    const kgZona = carga ? Number(zona.n) * kgTal : 0;
    const precio = explosivo ? Number(explosivo.precio) : null;
    const usdZona = precio === null ? null : kgZona * precio;
    return {
      zonaId: zona.id,
      zona: zona.nombre ?? zona.id,
      n: Number(zona.n) || 0,
      color: zona.color ?? null,
      explosivo: explosivo ? explosivo.nombre : '—',
      explosivoId: zona.explosivoId ?? null,
      precio,
      kgTaladro: kgTal,
      kgZona,
      usdZona,
      razon: zona.razon ?? razonTecnica(zona)
    };
  });
  return {
    filas,
    totalKg: filas.reduce((s, f) => s + f.kgZona, 0),
    totalUsd: filas.reduce((s, f) => s + (f.usdZona ?? 0), 0)
  };
}
