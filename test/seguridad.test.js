import test from 'node:test';
import assert from 'node:assert/strict';
import { esc } from '../src/ui/seguridad.js';

test('escapa etiquetas y comillas', () => {
  assert.equal(esc('<img src=x onerror=alert(1)>'), '&lt;img src=x onerror=alert(1)&gt;');
  assert.equal(esc('a "b" & c'), 'a &quot;b&quot; &amp; c');
  assert.equal(esc('x\'y'), 'x&#39;y');
});

test('deja intacto el texto normal', () => {
  assert.equal(esc('Corona / bóveda'), 'Corona / bóveda');
  assert.equal(esc(42), '42');
  assert.equal(esc(null), '');
});
