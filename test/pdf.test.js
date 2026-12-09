import test from 'node:test';
import assert from 'node:assert/strict';
import { htmlFicha, imprimir } from '../src/io/pdf.js';

const ficha = {
  avance: { valor: 2.4, min: 2.16, max: 2.6 },
  consumo: { filas: [{ zona: 'Cuele', n: 4, kgZona: 6, precio: 4.1, usdZona: 24.6, razon: 'Máxima concentración' }], totalKg: 6, totalUsd: 24.6 },
  factorCarga: { kgM3: 1.8, kgT: 0.66 },
  costo: { totalUsd: 100, porM: 41.6, porT: 2.3 },
  confianza: 'media',
  avisos: []
};

test('el HTML trae la marca y los datos clave', () => {
  const h = htmlFicha(ficha, { nombre: 'Galería 3x3', responsable: 'Ing. X' });
  assert.ok(h.includes('SOSMIN'));
  assert.ok(h.includes('Galería 3x3'));
  assert.ok(h.includes('2.4') || h.includes('2,4'));
  assert.ok(!h.includes('<script'));
});

test('escapa el contenido del usuario', () => {
  const h = htmlFicha(ficha, { nombre: '<img src=x onerror=alert(1)>', responsable: '' });
  assert.ok(!h.includes('<img src=x'));
});

test('imprimir escribe en la ventana y llama print', () => {
  let escrito = '', impreso = false;
  const win = { document: { write: s => { escrito += s; }, close() {} }, print: () => { impreso = true; }, focus() {} };
  imprimir('<p>hola</p>', win);
  assert.ok(escrito.includes('hola'));
  assert.equal(impreso, true);
});
