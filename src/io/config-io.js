/** Exporta la configuración completa con número de versión. */
export function exportarConfig(config) {
  return JSON.stringify({ version: 1, exportado: new Date().toISOString(), config }, null, 2);
}

function esObjeto(v) {
  return v && typeof v === 'object' && !Array.isArray(v);
}

const CLAVES_PELIGROSAS = new Set(['__proto__', 'constructor', 'prototype']);

/** Fusiona en profundidad: los objetos se combinan, los arreglos se reemplazan. */
export function fusionar(base, encima) {
  if (!esObjeto(base) || !esObjeto(encima)) return encima;
  const salida = { ...base };
  for (const [k, v] of Object.entries(encima)) {
    if (CLAVES_PELIGROSAS.has(k)) continue;
    salida[k] = esObjeto(v) && esObjeto(base[k]) ? fusionar(base[k], v) : v;
  }
  return salida;
}

function validar(config) {
  for (const clave of ['zonas', 'explosivos', 'accesorios']) {
    if (config[clave] !== undefined && !Array.isArray(config[clave])) {
      throw new Error(`La configuración no es válida: «${clave}» debe ser una lista`);
    }
  }
  for (const clave of ['formulas', 'umbrales', 'precios', 'unidades']) {
    if (config[clave] !== undefined && !esObjeto(config[clave])) {
      throw new Error(`La configuración no es válida: «${clave}» debe ser un objeto`);
    }
  }
  const ids = new Set();
  for (const exp of config.explosivos ?? []) {
    if (!esObjeto(exp) || typeof exp.id !== 'string' || !exp.id) {
      throw new Error('La configuración no es válida: cada explosivo necesita un id');
    }
    if (ids.has(exp.id)) throw new Error(`Explosivo repetido: ${exp.id}`);
    ids.add(exp.id);
  }
}

/** Importa y fusiona una configuración sobre una base existente. */
export function importarConfig(texto, base) {
  let datos;
  try {
    datos = JSON.parse(texto);
  } catch {
    throw new Error('El archivo no es un JSON válido');
  }
  const config = datos?.config ?? datos;
  if (!esObjeto(config)) throw new Error('El archivo no es un JSON válido');
  validar(config);
  return fusionar(base, config);
}
