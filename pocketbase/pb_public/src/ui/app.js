import { CONFIG } from '../config/defaults.js';
import { predecir } from '../calc/prediccion.js';
import { cargaLineal } from '../calc/malla.js';
import { Editor, estadoEntradaInicial } from './editor.js';
import { FichaUI } from './ficha.js';
import { ConfigEditor } from './config-editor.js';
import { RealUI } from './real.js';
import { CuentaUI } from './cuenta.js';
import { MinaUI } from './mina.js';
import { NubeUI } from './nube.js';
import { AsesoriaUI } from './asesoria.js';
import { DonacionesUI } from './donaciones.js';
import { PrivacidadUI } from './privacidad.js';
import { crearAlmacen } from '../io/storage.js';
import { crearNube } from '../io/nube.js';
import { NUBE_URL } from '../config/nube.js';
import { fichaACSV } from '../io/csv.js';
import { htmlFicha, imprimir } from '../io/pdf.js';
import { exportarConfig, importarConfig, fusionar } from '../io/config-io.js';

const K_CONFIG = 'sosmin.config';
const K_ENTRADA = 'sosmin.entrada';

const almacen = crearAlmacen(window.localStorage);
const nube = crearNube({ baseUrl: NUBE_URL, almacenSesion: window.localStorage, fetchImpl: window.fetch });
let avisoGuardado = null;

function avisar(mensaje) {
  avisoGuardado = mensaje;
  const region = document.getElementById('aviso');
  if (region) region.textContent = mensaje;
}

/** Guarda en localStorage sin romper la app si el almacenamiento está lleno. */
function persistir(clave, valor) {
  try {
    localStorage.setItem(clave, JSON.stringify(valor));
  } catch {
    avisar('No se pudo guardar: el almacenamiento del dispositivo está lleno.');
  }
}

function cargarConfig() {
  try {
    const raw = localStorage.getItem(K_CONFIG);
    if (!raw) return structuredClone(CONFIG);
    // Fusión profunda: una configuración guardada por una versión anterior
    // conserva las claves nuevas en vez de perderlas.
    return fusionar(structuredClone(CONFIG), JSON.parse(raw));
  } catch {
    return structuredClone(CONFIG);
  }
}

function guardarConfig(config) {
  persistir(K_CONFIG, config);
}

/** Sincroniza las zonas del estado con la configuración (altas, bajas y orden). */
export function reconciliarZonas(estado, config) {
  const previas = new Map((Array.isArray(estado.zonas) ? estado.zonas : []).map((z) => [z.id, z]));
  const ordenadas = [...config.zonas].sort((a, b) => (a.orden ?? 0) - (b.orden ?? 0));
  estado.zonas = ordenadas.map((base) => {
    const prev = previas.get(base.id) ?? {};
    return {
      id: base.id,
      n: Number(prev.n) || 0,
      longCargada: prev.longCargada,
      acopl: prev.acopl ?? base.acopl,
      explosivoId: prev.explosivoId ?? config.explosivos[0]?.id
    };
  });
  return estado;
}

function cargarEntrada(config) {
  const base = estadoEntradaInicial(config);
  let guardada = null;
  try {
    const raw = localStorage.getItem(K_ENTRADA);
    if (raw) guardada = JSON.parse(raw);
  } catch { /* se usa el estado inicial */ }

  if (!guardada || typeof guardada !== 'object') return base;
  const entrada = fusionar(base, guardada);
  // El estado necesita estas ramas para poder calcular.
  entrada.labor = entrada.labor ?? base.labor;
  entrada.roca = entrada.roca ?? base.roca;
  entrada.malla = entrada.malla ?? base.malla;
  entrada.vibracion = entrada.vibracion ?? base.vibracion;
  return reconciliarZonas(entrada, config);
}

let config = cargarConfig();
let estado = cargarEntrada(config);
let ficha = null;
let vista = 'diseno';

function longMaxima(malla, labor) {
  return Math.max(0.05, (Number(labor?.longitud) || 0) - (Number(malla?.taco) || 0));
}

function retardosDesdeZonas(zonasEntrada, config, estadoEntrada) {
  const porId = (id) => config.zonas.find((z) => z.id === id);
  const maxL = longMaxima(estadoEntrada.malla, estadoEntrada.labor);
  let ms = 0;
  return zonasEntrada
    .filter((z) => (z.carga ?? porId(z.id)?.carga) !== false)
    .map((z) => {
      const exp = config.explosivos.find((e) => e.id === z.explosivoId) ?? config.explosivos[0];
      const base = porId(z.id);
      const acopl = z.acopl ?? base?.acopl ?? estadoEntrada.malla.acopl ?? 1;
      const q = cargaLineal({ d: estadoEntrada.malla.d, acopl, rho: exp?.rho ?? 1 });
      const long = Math.min(Number(z.longCargada) || maxL, maxL);
      const kg = (Number(z.n) || 0) * q * long;
      const actual = ms;
      ms += 25;
      return { ms: actual, kg };
    });
}

function recalcular() {
  estado.retardos = retardosDesdeZonas(estado.zonas, config, estado);
  ficha = predecir(estado, config);
}

function descargar(nombre, contenido, tipo) {
  const blob = new Blob([contenido], { type: `${tipo};charset=utf-8` });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = nombre;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

function accionesFicha() {
  return {
    onCSV: () => descargar('voladura.csv', fichaACSV(ficha), 'text/csv'),
    onPDF: () => imprimir(htmlFicha(ficha, {
      nombre: estado.nombre ?? 'Galería de desarrollo',
      responsable: estado.responsable ?? ''
    })),
    onGuardar: () => {
      // Reutiliza el id del diseño actual para no duplicar en cada clic.
      estado.disenoId = almacen.guardarDiseno({
        id: estado.disenoId,
        nombre: estado.nombre ?? 'Galería',
        frente: estado.frente ?? 'F1',
        ficha,
        entrada: estado
      });
      persistir(K_ENTRADA, estado);
      avisar('Diseño guardado en este dispositivo.');
    }
  };
}

function pintarFichaEn(contenedor) {
  recalcular();
  FichaUI.pintar(contenedor, ficha, { nombre: estado.nombre ?? 'Galería de desarrollo' }, accionesFicha());
}

function pintar() {
  const app = document.getElementById('app');
  app.innerHTML = '';

  const nav = document.createElement('nav');
  nav.className = 'tabs';
  nav.setAttribute('role', 'tablist');
  [['diseno', 'Diseño'], ['config', 'Configuración'], ['real', 'Diseño vs real'], ['mina', 'Mi mina'], ['nube', 'Nube'], ['asesoria', 'Asesoría'], ['cuenta', 'Cuenta'], ['donaciones', 'Donar'], ['privacidad', 'Privacidad']].forEach(([id, texto]) => {
    const b = document.createElement('button');
    b.textContent = texto;
    b.className = vista === id ? 'tab activo' : 'tab';
    b.setAttribute('role', 'tab');
    b.setAttribute('aria-selected', String(vista === id));
    b.onclick = () => { vista = id; pintar(); };
    nav.appendChild(b);
  });
  app.appendChild(nav);

  const region = document.createElement('p');
  region.id = 'aviso';
  region.className = 'aviso-region';
  region.setAttribute('role', 'status');
  region.setAttribute('aria-live', 'polite');
  region.textContent = avisoGuardado ?? '';
  app.appendChild(region);

  const cont = document.createElement('div');
  cont.className = 'vista';
  app.appendChild(cont);

  if (vista === 'diseno') {
    const col = document.createElement('div');
    col.className = 'columna-editor';
    cont.appendChild(col);

    const colFicha = document.createElement('div');
    colFicha.className = 'columna-ficha';
    cont.appendChild(colFicha);

    Editor.montar(col, {
      config,
      estado,
      alCambiar: (nuevo) => {
        estado = nuevo;
        persistir(K_ENTRADA, estado);
        // Solo se repinta la ficha: el editor conserva el foco del campo.
        recalcular();
        FichaUI.pintar(colFicha, ficha, { nombre: estado.nombre ?? 'Galería de desarrollo' }, accionesFicha());
      }
    });

    pintarFichaEn(colFicha);
  }

  if (vista === 'config') {
    ConfigEditor.montar(cont, {
      config,
      alGuardar: (nuevo) => {
        config = nuevo;
        guardarConfig(config);
        reconciliarZonas(estado, config);
        recalcular();
      },
      alEstructura: () => {
        guardarConfig(config);
        reconciliarZonas(estado, config);
        persistir(K_ENTRADA, estado);
        recalcular();
        pintar();
      },
      onExportar: () => descargar('sosmin-config.json', exportarConfig(config), 'application/json'),
      onImportar: (texto) => {
        try {
          config = importarConfig(texto, config);
          guardarConfig(config);
          reconciliarZonas(estado, config);
          persistir(K_ENTRADA, estado);
          recalcular();
          pintar();
        } catch (e) {
          avisar(e.message);
        }
      }
    });
  }

  if (vista === 'real') {
    recalcular();
    RealUI.montar(cont, { almacen, frenteId: estado.frente ?? 'F1', ficha, estado });
  }

  if (vista === 'cuenta') {
    CuentaUI.montar(cont, {
      nube,
      alCambiarSesion: () => { pintar(); }
    });
  }

  if (vista === 'mina') {
    MinaUI.montar(cont, { nube });
  }

  if (vista === 'nube') {
    NubeUI.montar(cont, { nube, almacen });
  }

  if (vista === 'asesoria') {
    AsesoriaUI.montar(cont, { nube, almacen });
  }

  if (vista === 'donaciones') {
    DonacionesUI.montar(cont);
  }

  if (vista === 'privacidad') {
    PrivacidadUI.montar(cont, {
      nube,
      alCambiarSesion: () => { pintar(); }
    });
  }
}

pintar();

if ('serviceWorker' in navigator && (location.protocol === 'http:' || location.protocol === 'https:')) {
  navigator.serviceWorker.register('./sw.js').catch(() => {
    avisar('No se pudo activar el modo sin conexión (service worker).');
  });
}
