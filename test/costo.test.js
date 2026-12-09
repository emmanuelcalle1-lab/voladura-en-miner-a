import test from 'node:test';
import assert from 'node:assert/strict';
import { costoDisparo } from '../src/calc/costo.js';

const cerca = (a, b, tol = 1e-2) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

const base = {
  zonas: [{ kgZona: 39, usdZona: 129.4 }],
  accesorios: [{ id: 'detonador', precio: 4 }],
  precios: { perforacionPorM: 14.5, manoObraPorHora: 8, rendimientoPerforacionMPorHora: 20 },
  metrosPerforados: 48,
  nCargados: 32,
  avance: 2.4,
  volumen: 17.28,
  densidad: 2.7
};

test('suma explosivo, detonadores, perforación y mano de obra', () => {
  const r = costoDisparo(base);
  cerca(r.totalUsd, 129.4 + 128 + 696 + 19.2, 0.05);
  cerca(r.porM, r.totalUsd / 2.4, 0.05);
  cerca(r.porT, r.totalUsd / (17.28 * 2.7), 0.05);
  assert.equal(r.faltantes.length, 0);
});

test('sin volumen no inventa costo por tonelada', () => {
  const r = costoDisparo({ ...base, volumen: 0, avance: 0 });
  assert.equal(r.porT, null);
  assert.equal(r.porM, null);
});

test('precio de explosivo en cero se reporta como faltante', () => {
  const r = costoDisparo({ ...base, zonas: [{ kgZona: 39, usdZona: null }] });
  assert.ok(r.faltantes.includes('precio de explosivo'));
});
