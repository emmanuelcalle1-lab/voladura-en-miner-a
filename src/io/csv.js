/** Escapa un campo para CSV. */
export function escaparCampo(valor) {
  if (typeof valor === 'number') return String(valor);
  let texto = String(valor ?? '');
  // Neutraliza inyección de fórmulas al abrir el CSV en Excel/LibreOffice.
  if (/^[=+\-@]/.test(texto)) texto = `'${texto}`;
  if (/[,;"\n\r]/.test(texto)) {
    return `"${texto.replace(/"/g, '""')}"`;
  }
  return texto;
}

function fila(celdas) {
  return celdas.map(escaparCampo).join(';');
}

function fmt(n) {
  return typeof n === 'number' && Number.isFinite(n) ? n.toFixed(2) : '';
}

/**
 * Exporta la ficha como CSV con los tres bloques de la plantilla del usuario:
 * CONSUMO, RESUMEN y COSTO. Separador «;» y salto CRLF para Excel en español.
 */
export function fichaACSV(ficha = {}) {
  const filas = [];
  const consumo = ficha.consumo ?? { filas: [], totalKg: 0, totalUsd: 0 };
  const fc = ficha.factorCarga ?? {};
  const costo = ficha.costo ?? {};

  filas.push(fila(['CONSUMO DE EXPLOSIVO']));
  filas.push(fila(['Zona', 'N°', 'Tipo de explosivo', 'Precio $/kg', 'kg/taladro', 'Total kg', 'Costo USD', 'Razón técnica']));
  for (const f of consumo.filas ?? []) {
    filas.push(fila([
      f.zona, f.n, f.explosivo ?? '', fmt(f.precio),
      fmt(f.kgTaladro), fmt(f.kgZona), fmt(f.usdZona), f.razon ?? ''
    ]));
  }
  filas.push(fila(['', '', '', 'TOTAL', '', fmt(consumo.totalKg), fmt(consumo.totalUsd), '']));

  filas.push('');
  filas.push(fila(['RESUMEN']));
  filas.push(fila(['Avance (m)', fmt(ficha.avance?.valor)]));
  filas.push(fila(['Factor de carga (kg/m³)', fmt(fc.kgM3)]));
  filas.push(fila(['Factor de carga (kg/t)', fmt(fc.kgT)]));
  filas.push(fila(['Confianza', ficha.confianza ?? '']));

  filas.push('');
  filas.push(fila(['COSTO']));
  filas.push(fila(['Costo total (USD)', fmt(costo.totalUsd)]));
  filas.push(fila(['Costo por metro (USD/m)', fmt(costo.porM)]));
  filas.push(fila(['Costo por tonelada (USD/t)', fmt(costo.porT)]));

  return filas.join('\r\n');
}
