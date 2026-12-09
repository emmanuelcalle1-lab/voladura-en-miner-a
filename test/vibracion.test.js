import test from 'node:test';
import assert from 'node:assert/strict';
import { ppv, kgPorVentana, distanciaMinima } from '../src/calc/vibracion.js';

const cerca = (a, b, tol = 1e-2) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('ppv con K 800, beta 1,6, 15 m y 10 kg', () => {
  cerca(ppv({ K: 800, beta: 1.6, D: 15, Q: 10 }), 66.2741, 0.01);
});

test('ppv devuelve 0 cuando no hay carga', () => {
  assert.equal(ppv({ K: 800, beta: 1.6, D: 15, Q: 0 }), 0);
});

test('kgPorVentana toma la mayor suma dentro de 8 ms', () => {
  const taladros = [
    { ms: 0, kg: 2 }, { ms: 3, kg: 3 }, { ms: 7, kg: 4 }, { ms: 20, kg: 5 }
  ];
  assert.equal(kgPorVentana(taladros, 8), 9);
});

test('kgPorVentana sin taladros cargados devuelve 0', () => {
  assert.equal(kgPorVentana([], 8), 0);
});

test('distanciaMinima crece al bajar el límite', () => {
  const a = distanciaMinima({ K: 800, beta: 1.6, Q: 10, limite: 25 });
  const b = distanciaMinima({ K: 800, beta: 1.6, Q: 10, limite: 10 });
  assert.ok(b > a);
});
