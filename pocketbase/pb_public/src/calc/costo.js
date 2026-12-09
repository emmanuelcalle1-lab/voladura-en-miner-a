/** Costo unitario completo de un disparo. */
export function costoDisparo(entrada = {}) {
  const {
    zonas = [],
    accesorios = [],
    precios = {},
    metrosPerforados = 0,
    avance = 0,
    volumen = 0,
    densidad = 2.7,
    nCargados = 0
  } = entrada;

  const faltantes = [];
  const usdExplosivo = zonas.reduce((s, z) => s + (Number(z.usdZona) || 0), 0);
  if (zonas.some((z) => Number(z.kgZona) > 0 && (z.usdZona === null || z.usdZona === undefined || Number(z.usdZona) <= 0))) {
    faltantes.push('precio de explosivo');
  }
  if (!(Number(metrosPerforados) > 0)) faltantes.push('metros perforados');

  const items = [
    { concepto: 'Explosivo', cantidad: zonas.reduce((s, z) => s + (Number(z.kgZona) || 0), 0), unidad: 'kg', precioUnitario: null, subtotal: usdExplosivo }
  ];

  // Cada accesorio se cobra según su consumo por taladro cargado (editable).
  for (const a of accesorios) {
    const porTaladro = a.porTaladro === undefined ? (a.id === 'detonador' ? 1 : 0) : Number(a.porTaladro) || 0;
    const cantidad = (Number(nCargados) || 0) * porTaladro;
    items.push({
      concepto: a.nombre ?? a.id,
      cantidad,
      unidad: a.unidad ?? 'u',
      precioUnitario: Number(a.precio) || 0,
      subtotal: cantidad * (Number(a.precio) || 0)
    });
  }

  const rendimiento = Number(precios.rendimientoPerforacionMPorHora) || 0;
  const horas = rendimiento > 0 ? Number(metrosPerforados) / rendimiento : 0;

  items.push(
    { concepto: 'Perforación', cantidad: Number(metrosPerforados) || 0, unidad: 'm', precioUnitario: Number(precios.perforacionPorM) || 0, subtotal: (Number(metrosPerforados) || 0) * (Number(precios.perforacionPorM) || 0) },
    { concepto: 'Mano de obra', cantidad: horas, unidad: 'h', precioUnitario: Number(precios.manoObraPorHora) || 0, subtotal: horas * (Number(precios.manoObraPorHora) || 0) }
  );

  const totalUsd = items.reduce((s, i) => s + i.subtotal, 0);
  const rho = Number(densidad);
  return {
    items,
    totalUsd,
    porM: Number(avance) > 0 ? totalUsd / Number(avance) : null,
    porT: Number(volumen) > 0 && rho > 0 ? totalUsd / (Number(volumen) * rho) : null,
    porM3: Number(volumen) > 0 ? totalUsd / Number(volumen) : null,
    faltantes
  };
}
