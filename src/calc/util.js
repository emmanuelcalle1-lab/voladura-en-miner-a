export function clamp(x, a, b) {
  return Math.min(b, Math.max(a, x));
}

export function redondear(x, paso) {
  // 1e10 elimina el arrastre binario (0,968 → 0,95 y no 0,9500000000000001)
  return Math.round((Math.round(x / paso) * paso) * 1e10) / 1e10;
}

export function numero(valor, defecto = 0) {
  const n = Number(valor);
  return Number.isFinite(n) ? n : defecto;
}
