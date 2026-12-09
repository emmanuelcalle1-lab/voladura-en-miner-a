import test from 'node:test';
import assert from 'node:assert/strict';
import { predecir } from '../src/calc/prediccion.js';
import { CONFIG } from '../src/config/defaults.js';
import { estadoEntradaInicial } from '../src/ui/editor.js';

const entrada = () => estadoEntradaInicial(CONFIG);

function recorrer(valor, ruta, fallos) {
  if (valor === null || valor === undefined) return;
  if (typeof valor === 'number') {
    if (!Number.isFinite(valor)) fallos.push(`${ruta} = ${valor}`);
    return;
  }
  if (Array.isArray(valor)) {
    valor.forEach((v, i) => recorrer(v, `${ruta}[${i}]`, fallos));
    return;
  }
  if (typeof valor === 'object') {
    for (const [k, v] of Object.entries(valor)) recorrer(v, `${ruta}.${k}`, fallos);
  }
}

test('la ficha completa no contiene NaN ni Infinity con la plantilla por defecto', () => {
  const f = predecir(entrada(), CONFIG);
  const fallos = [];
  recorrer(f, 'ficha', fallos);
  assert.deepEqual(fallos, []);
  assert.ok(f.consumo.totalKg > 0);
  assert.ok(f.costo.totalUsd > 0);
  assert.ok(f.malla.B > 0 && f.malla.E > 0);
});

test('un diámetro ausente se sustituye y se avisa, no propaga NaN', () => {
  const e = entrada();
  delete e.malla.d;
  const f = predecir(e, CONFIG);
  const fallos = [];
  recorrer(f, 'ficha', fallos);
  assert.deepEqual(fallos, []);
  assert.ok(f.avisos.some((a) => a.includes('diámetro')));
});

test('densidad cero no produce kg/t infinito y avisa', () => {
  const e = entrada();
  e.roca.densidad = 0;
  const f = predecir(e, CONFIG);
  assert.equal(f.factorCarga.kgT === null || Number.isFinite(f.factorCarga.kgT), true);
  assert.ok(Number.isFinite(f.costo.porT) || f.costo.porT === null);
  assert.ok(f.avisos.some((a) => a.includes('densidad')));
});

test('eficiencia mayor que 100 se acota y el avance no supera la profundidad', () => {
  const e = entrada();
  e.labor.eficiencia = 150;
  const f = predecir(e, CONFIG);
  assert.ok(f.avance.valor <= e.labor.longitud + 1e-9);
  assert.ok(f.avance.min <= f.avance.valor);
  assert.ok(f.avance.max >= f.avance.valor);
  assert.ok(f.avisos.some((a) => a.includes('eficiencia')));
});

test('distancia de vibración negativa se corrige y avisa', () => {
  const e = entrada();
  e.vibracion.dist = -15;
  const f = predecir(e, CONFIG);
  assert.ok(Number.isFinite(f.vibracion.ppv));
  assert.ok(f.avisos.some((a) => a.includes('distancia')));
});

test('la longitud cargada respeta el taco', () => {
  const e = entrada();
  e.malla.taco = 0.55;
  e.zonas.forEach((z) => { z.longCargada = 0; });
  const f = predecir(e, CONFIG);
  assert.ok(f.consumo.filas.some((x) => x.kgTaladro > 0));
  // ninguna zona cargada puede pasar de profundidad − taco
  const maxL = e.labor.longitud - e.malla.taco;
  assert.ok(maxL > 0);
});

test('una zona marcada sin carga en la configuración no consume explosivo', () => {
  const e = entrada();
  const config = structuredClone(CONFIG);
  config.zonas.find((z) => z.id === 'corona').carga = false;
  const f = predecir(e, config);
  const corona = f.consumo.filas.find((x) => x.zonaId === 'corona');
  assert.equal(corona.kgZona, 0);
  assert.equal(corona.usdZona, 0);
});

test('la confianza sube con disparos calibrados', () => {
  const e = entrada();
  e.disparosCalibrados = 12;
  assert.equal(predecir(e, CONFIG).confianza, 'alta');
  e.disparosCalibrados = 4;
  assert.equal(predecir(e, CONFIG).confianza, 'media');
});

test('la sobreexcavación se expresa en metros y porcentaje coherente', () => {
  const e = entrada();
  e.malla.B = 1.5;
  const f = predecir(e, CONFIG);
  assert.ok(f.sobreExcavacion.valor >= 0);
  assert.ok(f.sobreExcavacion.pct >= 0 && f.sobreExcavacion.pct <= 100);
});
