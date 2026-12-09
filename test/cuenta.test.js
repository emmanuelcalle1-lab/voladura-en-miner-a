import test from 'node:test';
import assert from 'node:assert/strict';
import { validarRegistro } from '../src/ui/cuenta.js';

test('rechaza correo inválido y contraseña corta', () => {
  const errores = validarRegistro({ nombre: 'Ana', email: 'ana', password: '123', pais: 'Ecuador', aceptaPrivacidad: true });
  assert.ok(errores.some((e) => e.includes('correo')));
  assert.ok(errores.some((e) => e.includes('contraseña')));
});

test('exige aceptar la política de privacidad', () => {
  const errores = validarRegistro({ nombre: 'Ana', email: 'ana@x.ec', password: 'secreto123', pais: 'Ecuador', aceptaPrivacidad: false });
  assert.ok(errores.some((e) => e.includes('privacidad')));
});

test('acepta un registro completo', () => {
  assert.deepEqual(validarRegistro({ nombre: 'Ana', email: 'ana@x.ec', password: 'secreto123', pais: 'Ecuador', aceptaPrivacidad: true }), []);
});
