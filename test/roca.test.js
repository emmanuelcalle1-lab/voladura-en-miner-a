import test from 'node:test';
import assert from 'node:assert/strict';
import { kRoca, constanteRoca, ppvCritica, factorA } from '../src/calc/roca.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('kRoca con RMR 65, UCS 120 y estructura moderada', () => {
  cerca(kRoca({ rmr: 65, ucs: 120, estructura: 'moderada' }), 1.0908);
});

test('kRoca nunca sale de 0,6–1,3', () => {
  assert.equal(kRoca({ rmr: 10, ucs: 20, estructura: 'muy' }), 0.6);
  assert.equal(kRoca({ rmr: 95, ucs: 300, estructura: 'masiva' }), 1.3);
});

test('constanteRoca auto: c = 0,4·Kr² y c̄ = c + 0,05', () => {
  const r = constanteRoca({ modo: 'auto', kr: 1.0908 });
  cerca(r.c, 0.4759);
  cerca(r.cbar, 0.5259);
});

test('constanteRoca con Q y RCS acota entre 0,20 y 1,00', () => {
  const r = constanteRoca({ modo: 'qrcs', q: 15, ucs: 120 });
  cerca(r.cbar, 0.635 * Math.pow(1.5, 0.08) * Math.pow(120 / 90, 0.2));
  assert.ok(r.cbar >= 0.2 && r.cbar <= 1);
});

test('ppvCritica con UCS 120 y Q 15', () => {
  const r = ppvCritica({ ucs: 120, q: 15 });
  cerca(r.vp, 4676.09, 0.1);
  cerca(r.st, 12);
  cerca(r.ei, 48);
  cerca(r.ppvc, 1169.02, 0.1);
});

test('ppvCritica devuelve null sin velocidad ni Q', () => {
  assert.equal(ppvCritica({ ucs: 120 }), null);
});

test('factorA queda entre 3 y 16', () => {
  const a = factorA({ rmr: 65, ucs: 120, estructura: 'moderada' });
  assert.ok(a >= 3 && a <= 16);
});
