import test from 'node:test';
import assert from 'node:assert/strict';
import { AsesoriaUI, validarAsesoria } from '../src/ui/asesoria.js';

test('valida mensaje de asesoría obligatorio', () => {
  const errs = validarAsesoria({ mensaje: '   ' });
  assert.ok(errs.some((e) => e.includes('mensaje')));
});

test('asesoría válida con diseño compartido o no', () => {
  assert.deepEqual(validarAsesoria({ mensaje: 'Necesito optimizar mi malla', disenoCompartido: true }), []);
});
