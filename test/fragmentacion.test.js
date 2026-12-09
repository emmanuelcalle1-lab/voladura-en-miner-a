import test from 'node:test';
import assert from 'node:assert/strict';
import { kuzRam } from '../src/calc/fragmentacion.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('X50 con A 8, K 1,5, Q 2 y RWS 100', () => {
  const r = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  cerca(r.X50, 7.0931);
});

test('n queda acotado entre 0,6 y 2,2', () => {
  const alto = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 0.1, d: 200, E: 5, L: 2.4, H: 2.4 });
  const bajo = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 5, d: 30, E: 0.1, L: 0.1, H: 8 });
  assert.ok(alto.n >= 0.6 && alto.n <= 2.2);
  assert.ok(bajo.n >= 0.6 && bajo.n <= 2.2);
});

test('P80 es mayor que X50', () => {
  const r = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  assert.ok(r.P80 > r.X50);
});

test('con K y Q cero no produce NaN', () => {
  const r = kuzRam({ A: 8, K: 0, Q: 0, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  assert.ok(Number.isFinite(r.X50));
});
