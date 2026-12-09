function esc(texto) {
  return String(texto ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function n(valor, decimales = 2) {
  return typeof valor === 'number' && Number.isFinite(valor)
    ? valor.toFixed(decimales).replace('.', ',')
    : '—';
}

/**
 * HTML imprimible de la ficha. Sin scripts y con todo el contenido escapado.
 */
export function htmlFicha(ficha = {}, meta = {}) {
  const consumo = ficha.consumo ?? { filas: [], totalKg: 0, totalUsd: 0 };
  const fc = ficha.factorCarga ?? {};
  const costo = ficha.costo ?? {};
  const avance = ficha.avance ?? {};

  const filas = (consumo.filas ?? []).map((f) => `
    <tr>
      <td>${esc(f.zona)}</td>
      <td class="num">${esc(f.n)}</td>
      <td>${esc(f.explosivo ?? '')}</td>
      <td class="num">${n(f.precio)}</td>
      <td class="num">${n(f.kgTaladro, 3)}</td>
      <td class="num">${n(f.kgZona)}</td>
      <td class="num">${n(f.usdZona)}</td>
      <td class="razon">${esc(f.razon ?? '')}</td>
    </tr>`).join('');

  const avisos = (ficha.avisos ?? []).map((a) => `<li>${esc(a)}</li>`).join('');

  return `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>SOSMIN · Voladura Pro — ${esc(meta.nombre ?? 'Ficha')}</title>
<style>
  @page { size: A4; margin: 12mm; }
  * { box-sizing: border-box; }
  body { font-family: Helvetica, Arial, sans-serif; color: #14202a; margin: 0; }
  header { border-bottom: 3px solid #E07B22; padding-bottom: 8px; margin-bottom: 16px; }
  .marca { font-size: 22px; font-weight: 800; letter-spacing: 2px; }
  .lema { font-size: 11px; color: #5b6b78; }
  h1 { font-size: 16px; margin: 10px 0 2px; }
  h2 { font-size: 12px; text-transform: uppercase; letter-spacing: 1px; color: #5b6b78; margin: 18px 0 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 10px; }
  th, td { border: 1px solid #cfd8de; padding: 4px 6px; text-align: left; }
  th { background: #eef2f5; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .razon { font-size: 9px; color: #445; }
  .resumen { display: flex; gap: 24px; flex-wrap: wrap; font-size: 11px; }
  .resumen div { border-left: 2px solid #E07B22; padding-left: 8px; }
  .confianza { display: inline-block; padding: 2px 8px; border-radius: 10px; background: #eef2f5; font-size: 10px; }
  ul { font-size: 10px; color: #a33; padding-left: 18px; }
</style>
</head>
<body>
  <header>
    <div class="marca">SOSMIN</div>
    <div class="lema">Sostenibilidad Minera · Precisión técnica. Minería responsable.</div>
  </header>
  <h1>${esc(meta.nombre ?? 'Ficha de voladura')}</h1>
  <div>Responsable: ${esc(meta.responsable ?? '—')}</div>

  <h2>Predicción</h2>
  <div class="resumen">
    <div><strong>Avance</strong><br>${n(avance.valor)} m (${n(avance.min)}–${n(avance.max)})</div>
    <div><strong>Factor de carga</strong><br>${n(fc.kgM3)} kg/m³ · ${n(fc.kgT)} kg/t</div>
    <div><strong>Costo total</strong><br>USD ${n(costo.totalUsd)}</div>
    <div><strong>Costo unitario</strong><br>USD ${n(costo.porM)}/m · USD ${n(costo.porT)}/t</div>
    <div><strong>Confianza</strong><br><span class="confianza">${esc(ficha.confianza ?? 'baja')}</span></div>
  </div>

  <h2>Consumo por zona y tipo de explosivo</h2>
  <table>
    <thead>
      <tr><th>Zona</th><th>N°</th><th>Tipo de explosivo</th><th>Precio $/kg</th><th>kg/taladro</th><th>Total kg</th><th>Costo USD</th><th>Razón técnica</th></tr>
    </thead>
    <tbody>${filas}</tbody>
    <tfoot>
      <tr><th colspan="5">Total</th><th class="num">${n(consumo.totalKg)}</th><th class="num">${n(consumo.totalUsd)}</th><th></th></tr>
    </tfoot>
  </table>

  ${avisos ? `<h2>Avisos</h2><ul>${avisos}</ul>` : ''}
</body>
</html>`;
}

/** Abre una ventana, escribe el HTML e imprime. */
export function imprimir(html, win = typeof window !== 'undefined' ? window.open('', '_blank') : null) {
  if (!win) return;
  win.document.write(html);
  win.document.close();
  if (typeof win.focus === 'function') win.focus();
  win.print();
}
