export function aDisenoNube({ diseno, config, usuarioId, minaId = null }) {
  return {
    user: usuarioId,
    mina: minaId || '',
    nombre: diseno.nombre ?? 'Galería',
    frente: diseno.frente ?? 'F1',
    local_id: diseno.id,
    estado_json: diseno.entrada ?? {},
    ficha_json: diseno.ficha ?? {},
    config_json: config ?? {},
    version: diseno.version ?? 1,
    actualizado: diseno.actualizado ?? new Date().toISOString()
  };
}

export function deDisenoNube(registro) {
  return {
    id: registro.local_id || registro.id,
    nombre: registro.nombre,
    frente: registro.frente,
    ficha: registro.ficha_json || {},
    entrada: registro.estado_json || {},
    config: registro.config_json || null,
    version: registro.version || 1,
    actualizado: registro.actualizado,
    nube: {
      id: registro.id,
      actualizado: registro.actualizado
    }
  };
}

export function aDisparoNube({ real, usuarioId, minaId = null, disenoNubeId = null }) {
  return {
    user: usuarioId,
    mina: minaId || '',
    diseno: disenoNubeId || '',
    diseno_local_id: real.disenoId || real.diseno_local_id || '',
    fecha: real.fecha ?? new Date().toISOString(),
    kg_real: Number(real.kgReal ?? real.kg_real) || 0,
    usd_real: Number(real.usdReal ?? real.usd_real) || 0,
    avance_real: Number(real.avanceReal ?? real.avance_real) || 0,
    ppv_real: Number(real.ppvReal ?? real.ppv_real) || 0,
    dist_ppv: Number(real.distPpv ?? real.dist_ppv) || 0,
    x50_real: Number(real.x50Real ?? real.x50_real) || 0,
    sobrexcavacion_real: Number(real.sobrexcavacionReal ?? real.sobrexcavacion_real) || 0,
    observacion: real.observacion ?? ''
  };
}

export function deDisparoNube(registro) {
  return {
    id: registro.id,
    disenoId: registro.diseno_local_id || '',
    disenoNubeId: registro.diseno || '',
    frente: registro.frente || 'F1',
    kgReal: Number(registro.kg_real) || 0,
    usdReal: Number(registro.usd_real) || 0,
    avanceReal: Number(registro.avance_real) || 0,
    ppvReal: Number(registro.ppv_real) || 0,
    distPpv: Number(registro.dist_ppv) || 0,
    x50Real: Number(registro.x50_real) || 0,
    sobrexcavacionReal: Number(registro.sobrexcavacion_real) || 0,
    observacion: registro.observacion || '',
    fecha: registro.fecha
  };
}
