/**
 * Configuración por defecto de SOSMIN Voladura Pro.
 * Todo lo editable vive aquí; ningún cálculo escribe constantes propias.
 * Reproduce las tres hojas de la plantilla del usuario y añade el tipo de
 * explosivo por zona con su precio de mercado.
 */
export const CONFIG = {
  unidades: { sistema: 'SI', decimales: 2 },
  zonas: [
    { id: 'alivio',       nombre: 'Alivio (vacío)',            orden: 1, color: '#111111', carga: false, sb: null, acopl: null },
    { id: 'cuele',        nombre: 'Cuele',                     orden: 2, color: '#E07B22', carga: true,  sb: 1.0,  acopl: 0.95 },
    { id: 'contracuele',  nombre: 'Contracuele',               orden: 3, color: '#D9A21B', carga: true,  sb: 1.15, acopl: 0.85 },
    { id: 'destroza_int', nombre: 'Destroza (anillo interno)', orden: 4, color: '#16A09A', carga: true,  sb: 1.25, acopl: 0.85 },
    { id: 'destroza_ext', nombre: 'Destroza (anillo externo)', orden: 5, color: '#16A09A', carga: true,  sb: 1.25, acopl: 0.85 },
    { id: 'corona',       nombre: 'Corona / bóveda',           orden: 6, color: '#2F6FD6', carga: true,  sb: 1.25, acopl: 0.45 },
    { id: 'hastiales',    nombre: 'Hastiales',                 orden: 7, color: '#2F6FD6', carga: true,  sb: 1.25, acopl: 0.55 },
    { id: 'zapateras',    nombre: 'Zapateras',                 orden: 8, color: '#8A4FD1', carga: true,  sb: 1.25, acopl: 0.75 }
  ],
  explosivos: [
    { id: 'anfo',        nombre: 'ANFO',              rho: 0.85, rws: 100, vod: 4500, precio: 2.80, unidad: 'kg' },
    { id: 'emul-32',     nombre: 'Emulsión 32 mm',    rho: 1.15, rws: 115, vod: 5800, precio: 4.10, unidad: 'kg' },
    { id: 'emul-granel', nombre: 'Emulsión a granel', rho: 1.20, rws: 105, vod: 5500, precio: 3.30, unidad: 'kg' },
    { id: 'hidrogel',    nombre: 'Hidrogel',          rho: 1.20, rws: 95,  vod: 6100, precio: 3.60, unidad: 'kg' }
  ],
  accesorios: [
    { id: 'detonador', nombre: 'Detonador', precio: 4.00, unidad: 'u', porTaladro: 1 },
    { id: 'cordon',    nombre: 'Cordón detonante', precio: 0.90, unidad: 'm', porTaladro: 1 }
  ],
  formulas: {
    fijacion: 1.45,
    relacionEB: 1.15,
    factorTaco: 0.5,
    factorSigmaT: 0.1,
    factorModulo: 0.4,
    kRoca: { base: 0.75, porRmr: 0.005, exponenteUcs: 0.08 },
    constantesC: { auto: 0.4, qrcsA: 0.635, qrcsQ: 0.08, qrcsRcs: 0.20 }
  },
  umbrales: {
    ppvLimite: 50,
    sobreexcavacionMeta: 15,
    confianza: { baja: 0, media: 3, alta: 10 }
  },
  precios: {
    perforacionPorM: 14.5,
    manoObraPorHora: 8.0,
    rendimientoPerforacionMPorHora: 20
  }
};

export default CONFIG;
