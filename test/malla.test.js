import test from 'node:test';
import assert from 'node:assert/strict';
import {
  cargaLineal, corteAvance, burdenSugerido, mallaAutomatica,
  seccionesCorte, errorPerforacion
} from '../src/calc/malla.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('cargaLineal de Ø45 con acoplamiento 0,85 y emulsión 1,15', () => {
  cerca(cargaLineal({ d: 45, acopl: 0.85, rho: 1.15 }), 1.32133);
});

test('corteAvance con alivio de 76 mm y un hueco', () => {
  const r = corteAvance({ dAlivMM: 76, n: 1 });
  cerca(r.phiEq, 0.076);
  cerca(r.Lmax, 2.51403);
  assert.equal(r.fueraRango, false);
});

test('corteAvance marca fuera de rango un alivio de 400 mm', () => {
  assert.equal(corteAvance({ dAlivMM: 400, n: 1 }).fueraRango, true);
});

test('burdenSugerido itera y converge con ANFO', () => {
  const B = burdenSugerido({ q: 1.32133, rws: 100, c: 0.4759, f: 1.45, EB: 1.15 });
  cerca(B, 1.0901, 1e-3);
});

test('mallaAutomatica baja a múltiplo de 5 cm y E = 1,15·B', () => {
  const r = mallaAutomatica({ Bsug: 0.9681, errP: 0.122 });
  cerca(r.B, 0.95);
  cerca(r.E, 1.1);
});

test('errorPerforacion crece con la longitud', () => {
  cerca(errorPerforacion(2.4), 0.122);
});

test('seccionesCorte reproduce la hoja del usuario', () => {
  const r = seccionesCorte({ D1: 0.075, L: 2.4, eff: 0.9 });
  cerca(r.secciones[0].B, 0.1125);
  cerca(r.secciones[0].lado, 0.15910);
  cerca(r.secciones[1].B, 0.15910);
  cerca(r.secciones[2].lado, 0.71599);
  cerca(r.secciones[3].lado, 1.51871);
  assert.equal(r.nTaladros, 17);
  assert.equal(r.cumple, true);
});

test('seccionesCorte avisa cuando la última sección es pequeña', () => {
  const r = seccionesCorte({ D1: 0.075, L: 4.0, eff: 0.95 });
  assert.equal(r.cumple, false);
});
