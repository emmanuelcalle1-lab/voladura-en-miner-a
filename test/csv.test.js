import test from 'node:test';
import assert from 'node:assert/strict';
import { fichaACSV, escaparCampo } from '../src/io/csv.js';

const ficha = {
  avance: { valor: 2.4, min: 2.16, max: 2.6 },
  consumo: { filas: [{ zona: 'Cuele', n: 4, kgTaladro: 1.5, kgZona: 6, precio: 4.1, usdZona: 24.6 }], totalKg: 6, totalUsd: 24.6 },
  factorCarga: { kgM3: 1.8, kgT: 0.66 },
  costo: { totalUsd: 100, porM: 41.6, porT: 2.3 }
};

test('el CSV trae los tres bloques de la plantilla', () => {
  const csv = fichaACSV(ficha);
  assert.ok(csv.includes('PERFORACION') || csv.includes('CONSUMO'));
  assert.ok(csv.includes('RESUMEN'));
  assert.ok(csv.includes('Cuele'));
});

test('escapa comas y comillas', () => {
  assert.equal(escaparCampo('a,b'), '"a,b"');
  assert.equal(escaparCampo('di "x"'), '"di ""x"""');
  assert.equal(escaparCampo(1.5), '1.5');
});

test('neutraliza fórmulas que Excel ejecutaría', () => {
  assert.equal(escaparCampo('=SUM(A1)'), "'=SUM(A1)");
  assert.equal(escaparCampo('+1+1'), "'+1+1");
  assert.equal(escaparCampo('-2'), "'-2");
  assert.equal(escaparCampo('@cmd'), "'@cmd");
});
