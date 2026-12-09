import test from 'node:test';
import assert from 'node:assert/strict';
import { crearNube, ErrorNube } from '../src/io/nube.js';

function memoria() {
  const m = new Map();
  return {
    getItem: k => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: k => m.delete(k)
  };
}

function falso(respuesta, status = 200) {
  return async () => ({
    ok: status >= 200 && status < 300,
    status,
    json: async () => respuesta,
    text: async () => JSON.stringify(respuesta)
  });
}

test('entrar guarda el token y devuelve el usuario', async () => {
  const nube = crearNube({
    almacenSesion: memoria(),
    fetchImpl: falso({ token: 't1', record: { id: 'u1', email: 'a@b.c' } })
  });
  const u = await nube.entrar({ email: 'a@b.c', password: 'secreto123' });
  assert.equal(u.id, 'u1');
  assert.equal(nube.sesionActual().token, 't1');
});

test('sin token no llama a la red al pedir sesión', () => {
  const nube = crearNube({
    almacenSesion: memoria(),
    fetchImpl: () => { throw new Error('no debe llamarse'); }
  });
  assert.equal(nube.sesionActual(), null);
});

test('un 401 se convierte en ErrorNube con mensaje en español', async () => {
  const nube = crearNube({
    almacenSesion: memoria(),
    fetchImpl: falso({ message: 'Unauthorized' }, 401)
  });
  await assert.rejects(
    () => nube.entrar({ email: 'a@b.c', password: 'x' }),
    (e) => e instanceof ErrorNube && e.estado === 401 && e.message.includes('sesión')
  );
});

test('salir borra la sesión guardada', async () => {
  const mem = memoria();
  const nube = crearNube({
    almacenSesion: mem,
    fetchImpl: falso({ token: 't1', record: { id: 'u1' } })
  });
  await nube.entrar({ email: 'a@b.c', password: 'x' });
  assert.ok(nube.sesionActual());
  nube.salir();
  assert.equal(nube.sesionActual(), null);
});
