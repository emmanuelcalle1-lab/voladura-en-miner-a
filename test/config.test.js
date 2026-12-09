import test from 'node:test';
import assert from 'node:assert/strict';
import { CONFIG } from '../src/config/defaults.js';

test('la configuración trae las ocho zonas de la plantilla', () => {
  const ids = CONFIG.zonas.map(z => z.id);
  assert.deepEqual(ids, [
    'alivio', 'cuele', 'contracuele', 'destroza_int',
    'destroza_ext', 'corona', 'hastiales', 'zapateras'
  ]);
});

test('cada zona declara si lleva carga y su ratio S/B', () => {
  const alivio = CONFIG.zonas.find(z => z.id === 'alivio');
  assert.equal(alivio.carga, false);
  const corona = CONFIG.zonas.find(z => z.id === 'corona');
  assert.equal(corona.carga, true);
  assert.equal(typeof corona.sb, 'number');
});

test('el catálogo trae ANFO y emulsión con precio y RWS', () => {
  const anfo = CONFIG.explosivos.find(e => e.id === 'anfo');
  assert.equal(anfo.rho, 0.85);
  assert.equal(anfo.rws, 100);
  assert.ok(anfo.precio > 0);
});
