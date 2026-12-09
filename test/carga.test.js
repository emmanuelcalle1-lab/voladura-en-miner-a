import test from 'node:test';
import assert from 'node:assert/strict';
import {
  kgPorTaladro, equivalenciaEnergetica, factorCarga, consumoPorZona
} from '../src/calc/carga.js';

const cerca = (a, b, tol = 1e-6) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('kgPorTaladro multiplica carga lineal por longitud cargada', () => {
  cerca(kgPorTaladro({ q: 1.32133, longCargada: 1.3 }), 1.71773, 1e-4);
});

test('equivalencia energética lleva a RWS de referencia', () => {
  cerca(equivalenciaEnergetica({ kg: 10, rws: 85, rwsRef: 100 }), 8.5);
});

test('factorCarga con volumen válido', () => {
  const r = factorCarga({ kgTotal: 41.7, volumen: 18, densidad: 2.7 });
  cerca(r.kgM3, 2.316667, 1e-5);
  cerca(r.kgT, 0.858025, 1e-5);
});

test('factorCarga devuelve null con volumen cero', () => {
  const r = factorCarga({ kgTotal: 41.7, volumen: 0, densidad: 2.7 });
  assert.equal(r.kgM3, null);
  assert.equal(r.kgT, null);
});

test('consumoPorZona suma kilos y dinero y deja razón técnica', () => {
  const zonas = [
    { id: 'cuele', nombre: 'Cuele', n: 4, longCargada: 1.3, q: 1.5, explosivoId: 'emul-32' },
    { id: 'alivio', nombre: 'Alivio', n: 1, longCargada: 0, q: 0, explosivoId: 'anfo', carga: false }
  ];
  const explosivos = [
    { id: 'emul-32', nombre: 'Emulsión 32 mm', precio: 4.1, rws: 115 },
    { id: 'anfo', nombre: 'ANFO', precio: 2.8, rws: 100 }
  ];
  const r = consumoPorZona(zonas, explosivos);
  cerca(r.totalKg, 7.8);
  cerca(r.totalUsd, 31.98);
  assert.equal(r.filas[1].kgZona, 0);
  assert.ok(r.filas[0].razon.length > 10);
});
