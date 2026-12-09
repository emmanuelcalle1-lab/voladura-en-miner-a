import test from 'node:test';
import assert from 'node:assert/strict';
import { exportarConfig, importarConfig } from '../src/io/config-io.js';
import { CONFIG } from '../src/config/defaults.js';

test('exportar produce JSON válido con versión', () => {
  const t = exportarConfig(CONFIG);
  const o = JSON.parse(t);
  assert.equal(o.version, 1);
  assert.ok(Array.isArray(o.config.zonas));
});

test('importar fusiona y conserva lo no enviado', () => {
  const t = JSON.stringify({ version: 1, config: { umbrales: { ppvLimite: 30 } } });
  const c = importarConfig(t, CONFIG);
  assert.equal(c.umbrales.ppvLimite, 30);
  assert.equal(c.umbrales.sobreexcavacionMeta, CONFIG.umbrales.sobreexcavacionMeta);
});

test('importar rechaza JSON inválido con mensaje claro', () => {
  assert.throws(() => importarConfig('{no es json', CONFIG), /no es un JSON válido/i);
});

test('importar rechaza listas malformadas', () => {
  const t = JSON.stringify({ version: 1, config: { zonas: 'no-array' } });
  assert.throws(() => importarConfig(t, CONFIG), /zonas.*lista/i);
});

test('importar rechaza explosivos sin id o repetidos', () => {
  assert.throws(() => importarConfig(JSON.stringify({ config: { explosivos: [{ nombre: 'x' }] } }), CONFIG), /id/);
  assert.throws(() => importarConfig(JSON.stringify({ config: { explosivos: [{ id: 'a' }, { id: 'a' }] } }), CONFIG), /repetido/i);
});

test('la fusión no contamina el prototipo', () => {
  const t = '{"config":{"__proto__":{"contaminado":true},"umbrales":{"ppvLimite":40}}}';
  const c = importarConfig(t, CONFIG);
  assert.equal({}.contaminado, undefined);
  assert.equal(c.umbrales.ppvLimite, 40);
});

test('añadir una zona nueva la deja disponible sin tocar código', () => {
  const t = JSON.stringify({ version: 1, config: { zonas: [
    ...CONFIG.zonas,
    { id: 'zapatera_aux', nombre: 'Zapatera auxiliar', orden: 9, color: '#888', carga: true, sb: 1.2 }
  ] } });
  const c = importarConfig(t, CONFIG);
  assert.ok(c.zonas.some(z => z.id === 'zapatera_aux'));
});
