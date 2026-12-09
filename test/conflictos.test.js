import test from 'node:test';
import assert from 'node:assert/strict';
import { decidirRestauracion, comoCopia } from '../src/io/conflictos.js';

const r = (actualizado) => ({ id: 'n1', local_id: 'd1', actualizado });

test('si no existe localmente, se añade', () => {
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local: undefined }), 'nuevo');
});

test('si el local está sincronizado con esa versión, se reemplaza', () => {
  const local = { id: 'd1', nube: { id: 'n1', actualizado: '2026-12-09T10:00:00Z' } };
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local }), 'reemplazar');
});

test('si el local cambió después de sincronizar, se pregunta', () => {
  const local = { id: 'd1', nube: { id: 'n1', actualizado: '2026-12-08T10:00:00Z' } };
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local }), 'preguntar');
});

test('la copia pierde el id y el vínculo de nube', () => {
  const c = comoCopia({ id: 'd1', nombre: 'x', nube: { id: 'n1' } });
  assert.equal(c.id, undefined);
  assert.equal(c.nube, undefined);
  assert.equal(c.nombre, 'x');
});
