const K_DISENOS = 'sosmin.disenos';
const K_REALES = 'sosmin.reales';

function leer(backend, clave) {
  try {
    const raw = backend.getItem(clave);
    const v = raw ? JSON.parse(raw) : [];
    return Array.isArray(v) ? v : [];
  } catch {
    return [];
  }
}

function nuevoId() {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) return crypto.randomUUID();
  return `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

function media(valores) {
  if (!valores.length) return 0;
  return valores.reduce((s, v) => s + v, 0) / valores.length;
}

export function crearAlmacen(backend) {
  function guardarDiseno(diseno) {
    const lista = leer(backend, K_DISENOS);
    const id = diseno.id ?? nuevoId();
    const registro = { ...diseno, id, creado: diseno.creado ?? new Date().toISOString() };
    const idx = lista.findIndex((d) => d.id === id);
    if (idx >= 0) lista[idx] = registro;
    else lista.push(registro);
    backend.setItem(K_DISENOS, JSON.stringify(lista));
    return id;
  }

  function listarDisenos() {
    return leer(backend, K_DISENOS);
  }

  function guardarReal(registro) {
    const lista = leer(backend, K_REALES);
    const id = registro.id ?? nuevoId();
    const fila = { ...registro, id, fecha: registro.fecha ?? new Date().toISOString() };
    const idx = registro.id ? lista.findIndex((r) => r.id === registro.id) : -1;
    if (idx >= 0) lista[idx] = fila;
    else lista.push(fila);
    backend.setItem(K_REALES, JSON.stringify(lista));
    return id;
  }

  function comparar(frenteId) {
    const disenos = leer(backend, K_DISENOS).filter((d) => d.frente === frenteId);
    const reales = leer(backend, K_REALES).filter((r) => r.frente === frenteId);
    const filas = [];

    for (const real of reales) {
      // Si el real apunta a un diseño concreto, se respeta; si ese diseño ya no
      // existe, se marca la fila en vez de compararla con otro diseño.
      const dis = real.disenoId
        ? disenos.find((d) => d.id === real.disenoId)
        : disenos[disenos.length - 1];

      if (!dis) {
        filas.push({ ...real, sinDiseno: true, deltaKgPct: null, deltaUsdPct: null });
        continue;
      }

      const kgDis = Number(dis.ficha?.consumo?.totalKg) || 0;
      const usdDis = Number(dis.ficha?.consumo?.totalUsd) || 0;
      filas.push({
        ...real,
        kgDiseno: kgDis,
        usdDiseno: usdDis,
        deltaKgPct: kgDis > 0 ? ((Number(real.kgReal) - kgDis) / kgDis) * 100 : null,
        deltaUsdPct: usdDis > 0 ? ((Number(real.usdReal) - usdDis) / usdDis) * 100 : null
      });
    }

    const conDiseno = filas.filter((f) => !f.sinDiseno);
    return {
      disparos: conDiseno.length,
      totalRegistros: filas.length,
      filas,
      desviacionKg: media(conDiseno.map((p) => p.deltaKgPct).filter((v) => v !== null)),
      desviacionUsd: media(conDiseno.map((p) => p.deltaUsdPct).filter((v) => v !== null)),
      tendencia: conDiseno.map((p) => ({ fecha: p.fecha, deltaUsdPct: p.deltaUsdPct }))
    };
  }

  function listarReales() {
    return leer(backend, K_REALES);
  }

  return { guardarDiseno, listarDisenos, guardarReal, comparar, listarReales };
}
