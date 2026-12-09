import { clamp } from './util.js';
import { kRoca, constanteRoca, ppvCritica, factorA } from './roca.js';
import {
  cargaLineal, corteAvance, burdenSugerido, mallaAutomatica,
  seccionesCorte, errorPerforacion
} from './malla.js';
import { factorCarga, consumoPorZona } from './carga.js';
import { ppv, kgPorVentana } from './vibracion.js';
import { kuzRam } from './fragmentacion.js';
import { costoDisparo } from './costo.js';

function areaSeccion({ forma, ancho, alto }) {
  if (forma === 'rect') return Number(ancho) * Number(alto);
  return Number(ancho) * (Number(alto) - Number(ancho) / 2) + (Math.PI * Number(ancho) ** 2) / 8;
}

/**
 * Ficha completa de predicción: avance, sección, fragmentación, vibración,
 * consumo, factor de carga, costo, confianza y avisos.
 *
 * Toda entrada inválida se sustituye por un valor razonable y se avisa,
 * nunca se propaga NaN ni Infinity al resultado.
 */
export function predecir(entrada = {}, config = {}) {
  const avisos = [];

  const positivo = (valor, defecto, nombre) => {
    const n = Number(valor);
    if (!(n > 0) || !Number.isFinite(n)) {
      avisos.push(`Valor inválido para ${nombre}: se usó ${defecto}`);
      return defecto;
    }
    return n;
  };

  const labor = entrada.labor ?? {};
  const roca = entrada.roca ?? {};
  const malla = entrada.malla ?? {};

  const ancho = positivo(labor.ancho, 3, 'ancho de la labor');
  const alto = positivo(labor.alto, 3, 'alto de la labor');
  const longitud = positivo(labor.longitud, 2.4, 'profundidad');
  let eficiencia = Number(labor.eficiencia);
  if (!Number.isFinite(eficiencia) || eficiencia <= 0) eficiencia = 90;
  if (eficiencia > 100) {
    avisos.push('La eficiencia no puede superar 100 %: se usó 100 %');
    eficiencia = 100;
  }
  const densidad = positivo(roca.densidad, 2.7, 'densidad de la roca');
  const diametro = positivo(malla.d, 45, 'diámetro de producción');

  const area = areaSeccion({ forma: labor.forma, ancho, alto });
  const avance = (longitud * eficiencia) / 100;
  const volumen = area * avance;

  const kr = kRoca(roca);
  const cr = constanteRoca({ modo: 'auto', kr });

  const zonasConfig = Array.isArray(config.zonas) ? config.zonas : [];
  const explosivos = Array.isArray(config.explosivos) ? config.explosivos : [];
  const formulas = config.formulas ?? {};
  const umbrales = config.umbrales ?? {};
  const precios = config.precios ?? {};

  const porId = (id) => zonasConfig.find((z) => z.id === id);
  const taco = Math.max(0, Number(malla.taco) || 0);
  const longMax = Math.max(0.05, longitud - taco);
  let longitudRecortada = false;

  const zonasEntrada = (Array.isArray(entrada.zonas) ? entrada.zonas : []).map((z) => {
    const base = porId(z.id);
    const explosivo = explosivos.find((e) => e.id === z.explosivoId) ?? explosivos[0];
    const acopl = clamp(Number(z.acopl ?? base?.acopl ?? malla.acopl ?? 1), 0, 1);
    let longCargada = Number(z.longCargada);
    if (!(longCargada > 0)) longCargada = longMax;
    if (longCargada > longMax + 1e-9) {
      longCargada = longMax;
      longitudRecortada = true;
    }
    return {
      ...z,
      nombre: base?.nombre ?? z.nombre ?? z.id,
      color: base?.color ?? z.color ?? null,
      carga: base?.carga ?? z.carga ?? true,
      acopl,
      longCargada,
      q: cargaLineal({ d: diametro, acopl, rho: explosivo?.rho ?? 1 })
    };
  });
  if (longitudRecortada) {
    avisos.push('La carga más el taco supera la profundidad: se recortó la longitud cargada');
  }

  const ref = zonasEntrada.find((z) => z.carga !== false) ?? zonasEntrada[0];
  const refExp = explosivos.find((e) => e.id === ref?.explosivoId) ?? explosivos[0];
  const q = ref ? cargaLineal({ d: diametro, acopl: ref.acopl ?? malla.acopl ?? 1, rho: refExp?.rho ?? 1 }) : 0;

  const errP = errorPerforacion(longitud);
  const Bmax = burdenSugerido({
    q,
    rws: refExp?.rws ?? 100,
    c: cr.c,
    f: formulas.fijacion ?? 1.45,
    EB: formulas.relacionEB ?? 1.15
  });
  const auto = mallaAutomatica({ Bsug: Bmax - errP });
  const B = Number(malla.B) > 0 ? Number(malla.B) : auto.B;
  const E = Number(malla.E) > 0 ? Number(malla.E) : auto.E;

  const corte = corteAvance({ dAlivMM: malla.alivioMM ?? 76, n: malla.nAlivio ?? 1 });
  const consumo = consumoPorZona(zonasEntrada, explosivos);
  const fc = factorCarga({ kgTotal: consumo.totalKg, volumen, densidad });

  const nCargados = zonasEntrada
    .filter((z) => z.carga !== false)
    .reduce((s, z) => s + (Number(z.n) || 0), 0);

  const retardos = Array.isArray(entrada.retardos) ? entrada.retardos : [];
  const Qventana = kgPorVentana(retardos, 8);
  const vib = entrada.vibracion ?? {};
  const dist = positivo(vib.dist, 15, 'distancia de vibración');
  const ppvResultado = ppv({ K: vib.K ?? 800, beta: vib.beta ?? 1.6, D: dist, Q: Qventana });
  const limite = Number(umbrales.ppvLimite) > 0 ? Number(umbrales.ppvLimite) : 50;

  const critica = ppvCritica(roca);
  const frag = kuzRam({
    A: factorA(roca),
    K: fc.kgM3 ?? 1,
    Q: nCargados > 0 ? consumo.totalKg / nCargados : 0.1,
    rws: refExp?.rws ?? 100,
    B,
    d: diametro,
    E,
    L: longitud,
    H: alto
  });

  const metrosPerforados = zonasEntrada.reduce((s, z) => s + (Number(z.n) || 0) * longitud, 0);
  const costo = costoDisparo({
    zonas: consumo.filas,
    accesorios: Array.isArray(config.accesorios) ? config.accesorios : [],
    precios,
    metrosPerforados,
    nCargados,
    avance,
    volumen,
    densidad
  });

  const disparos = Number(entrada.disparosCalibrados ?? (entrada.historial?.length ?? 0)) || 0;
  const conf = umbrales.confianza ?? { media: 3, alta: 10 };
  const confianza = disparos >= conf.alta ? 'alta' : disparos >= conf.media ? 'media' : 'baja';

  if (B > ancho * 0.5) {
    avisos.push(`El burden sugerido (${B.toFixed(2)} m) supera el ancho de la labor`);
  }
  if (corte.fueraRango) avisos.push('Geometría de alivio fuera de rango');
  if (costo.faltantes.length) avisos.push('Faltan precios para calcular el costo');
  if (ppvResultado > limite) avisos.push('El PPV estimado supera el límite');

  return {
    avance: {
      valor: avance,
      min: avance * 0.9,
      max: Math.max(avance, Math.min(longitud, avance * 1.08))
    },
    seccion: { ancho, alto, forma: labor.forma ?? 'herradura', area },
    sobreExcavacion: {
      valor: Math.max(0, B - auto.B),
      unidad: 'm',
      pct: ancho > 0 ? (Math.max(0, B - auto.B) / ancho) * 100 : 0
    },
    fragmentacion: frag,
    vibracion: { ppv: ppvResultado, Q: Qventana, limite, critica: critica?.ppvc ?? null },
    consumo,
    factorCarga: fc,
    costo,
    malla: { B, E, corte, nCargados },
    confianza,
    avisos
  };
}
