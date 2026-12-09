import test from 'node:test';
import assert from 'node:assert/strict';
import { clamp, redondear } from '../src/calc/util.js';

test('clamp acota por abajo y por arriba', () => {
  assert.equal(clamp(5, 0, 10), 5);
  assert.equal(clamp(-1, 0, 10), 0);
  assert.equal(clamp(99, 0, 10), 10);
});

test('redondear lleva al múltiplo de paso más cercano', () => {
  assert.equal(redondear(0.968, 0.05), 0.95);
  assert.equal(redondear(1.0922, 0.05), 1.1);
});
