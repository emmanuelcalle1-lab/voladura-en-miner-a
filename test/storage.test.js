import test from 'node:test';
import assert from 'node:assert/strict';
import { crearAlmacen } from '../src/io/storage.js';

function memoria() {
  const m = new Map();
  return {
    getItem: k => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: k => m.delete(k)
  };
}

test('guarda y lista diseños', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ nombre: 'Galería 3x3', frente: 'F1', ficha: { consumo: { totalKg: 40 } } });
  const l = a.listarDisenos();
  assert.equal(l.length, 1);
  assert.equal(l[0].nombre, 'Galería 3x3');
});

test('compara diseño contra real en kilos y dólares', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ id: 'd1', frente: 'F1', ficha: { consumo: { totalKg: 40, totalUsd: 120 }, costo: { porM: 400 } } });
  a.guardarReal({ disenoId: 'd1', frente: 'F1', kgReal: 44, usdReal: 132, avanceReal: 2.2 });
  const c = a.comparar('F1');
  assert.equal(c.disparos, 1);
  assert.ok(Math.abs(c.desviacionKg - 10) < 1e-6);
  assert.ok(Math.abs(c.desviacionUsd - 10) < 1e-6);
});

test('sin disparos reales la comparación es cero', () => {
  const a = crearAlmacen(memoria());
  const c = a.comparar('F1');
  assert.equal(c.disparos, 0);
  assert.equal(c.desviacionKg, 0);
});

test('un real que apunta a un diseño borrado no se compara con otro diseño', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ id: 'viejo', frente: 'F1', ficha: { consumo: { totalKg: 10, totalUsd: 30 } } });
  a.guardarReal({ disenoId: 'borrado', frente: 'F1', kgReal: 44, usdReal: 132, avanceReal: 2.2 });
  const c = a.comparar('F1');
  assert.equal(c.disparos, 0);
  assert.equal(c.totalRegistros, 1);
  assert.equal(c.filas[0].sinDiseno, true);
  assert.equal(c.filas[0].deltaKgPct, null);
});

test('guardar dos veces el mismo real actualiza en vez de duplicar', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ id: 'd1', frente: 'F1', ficha: { consumo: { totalKg: 40, totalUsd: 120 } } });
  const id = a.guardarReal({ disenoId: 'd1', frente: 'F1', kgReal: 44, usdReal: 132 });
  a.guardarReal({ id, disenoId: 'd1', frente: 'F1', kgReal: 48, usdReal: 144 });
  const c = a.comparar('F1');
  assert.equal(c.totalRegistros, 1);
  assert.ok(Math.abs(c.filas[0].kgReal - 48) < 1e-9);
});

test('lista los disparos reales guardados', () => {
  const a = crearAlmacen(memoria());
  a.guardarReal({ frente: 'F1', kgReal: 60 });
  assert.equal(a.listarReales().length, 1);
  assert.equal(a.listarReales()[0].kgReal, 60);
});
