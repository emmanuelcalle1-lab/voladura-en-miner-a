import test from 'node:test';
import assert from 'node:assert/strict';
import { validarMina } from '../src/ui/mina.js';

test('el nombre de la mina es obligatorio', () => {
  assert.ok(validarMina({ nombre: '   ' }).some((e) => e.includes('nombre')));
});

test('una mina válida no da errores', () => {
  assert.deepEqual(validarMina({ nombre: 'La Esperanza', pais: 'Ecuador', tipo: 'subterranea' }), []);
});

test('un nombre con caracteres especiales no rompe la validación', () => {
  const datos = { nombre: '<script>alert(1)</script> & "Mina"', pais: 'Ecuador', tipo: 'mixta' };
  assert.deepEqual(validarMina(datos), []);
});
