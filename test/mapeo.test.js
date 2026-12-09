import test from 'node:test';
import assert from 'node:assert/strict';
import { aDisenoNube, deDisenoNube, aDisparoNube, deDisparoNube } from '../src/io/mapeo.js';

test('el diseño sube con foto de configuración y vuelve igual', () => {
  const diseno = {
    id: 'd1',
    nombre: 'Galería',
    frente: 'F1',
    ficha: { consumo: { totalKg: 55.3, totalUsd: 1589 } },
    entrada: { nombre: 'Galería' }
  };
  const config = { zonas: [{ id: 'cuele' }], explosivos: [{ id: 'emul' }] };
  const nube = aDisenoNube({ diseno, config, usuarioId: 'u1', minaId: null });
  assert.equal(nube.local_id, 'd1');
  assert.deepEqual(nube.config_json, config);
  assert.equal(nube.user, 'u1');

  const vuelta = deDisenoNube({
    id: 'r1',
    local_id: 'd1',
    nombre: 'Galería',
    frente: 'F1',
    estado_json: diseno.entrada,
    ficha_json: diseno.ficha,
    config_json: config,
    actualizado: '2026-12-09T10:00:00.000Z'
  });
  assert.equal(vuelta.id, 'd1');
  assert.equal(vuelta.ficha.consumo.totalKg, 55.3);
  assert.deepEqual(vuelta.config, config);
  assert.equal(vuelta.nube.id, 'r1');
});

test('un disparo sin diseño en la nube se sube igual', () => {
  const n = aDisparoNube({
    real: { id: 'r1', disenoId: 'd1', kgReal: 60, usdReal: 180, avanceReal: 2.5, observacion: 'ok' },
    usuarioId: 'u1',
    minaId: null,
    disenoNubeId: null
  });
  assert.equal(n.diseno, '');
  assert.equal(n.diseno_local_id, 'd1');
  assert.equal(n.kg_real, 60);
  assert.equal(n.user, 'u1');

  const vuelta = deDisparoNube({
    id: 'db1',
    user: 'u1',
    diseno: '',
    diseno_local_id: 'd1',
    kg_real: 60,
    usd_real: 180,
    avance_real: 2.5,
    observacion: 'ok',
    fecha: '2026-12-09T10:00:00.000Z'
  });
  assert.equal(vuelta.kgReal, 60);
  assert.equal(vuelta.disenoId, 'd1');
});
