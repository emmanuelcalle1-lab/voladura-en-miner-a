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

test('prueba de integración simulada con backend nube', async () => {
  let endpointLlamado = '';
  const nube = crearNube({
    baseUrl: 'http://127.0.0.1:8090',
    almacenSesion: memoria(),
    fetchImpl: async (url, opts) => {
      endpointLlamado = url;
      return {
        ok: true,
        status: 200,
        text: async () => JSON.stringify({ token: 'tok_test', record: { id: 'u1', email: 'test@sosmin.ec' } })
      };
    }
  });

  const u = await nube.entrar({ email: 'test@sosmin.ec', password: 'password123' });
  assert.equal(u.id, 'u1');
  assert.match(endpointLlamado, /\/api\/collections\/users\/auth-with-password/);
  assert.equal(nube.sesionActual().token, 'tok_test');
});
