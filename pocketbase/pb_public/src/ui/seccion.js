/** Dibuja la sección 2D del frente y un marcador por zona. */
export function dibujarSeccion(canvas, { ancho = 3, alto = 3, forma = 'herradura', zonas = [] } = {}) {
  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const W = canvas.clientWidth || 360;
  const H = canvas.clientHeight || 300;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);

  const margen = 26;
  const esc = Math.min((W - margen * 2) / ancho, (H - margen * 2) / alto);
  const cx = W / 2;
  const baseY = H - margen;
  const m = (x) => cx + x * esc;
  const y = (v) => baseY - v * esc;

  ctx.strokeStyle = '#8fa6b8';
  ctx.lineWidth = 2;
  ctx.beginPath();
  const hw = ancho / 2;
  if (forma === 'rect') {
    ctx.moveTo(m(-hw), y(0));
    ctx.lineTo(m(-hw), y(alto));
    ctx.lineTo(m(hw), y(alto));
    ctx.lineTo(m(hw), y(0));
    ctx.closePath();
  } else {
    const spring = alto - hw;
    ctx.moveTo(m(-hw), y(0));
    ctx.lineTo(m(-hw), y(spring));
    ctx.arc(m(0), y(spring), hw * esc, Math.PI, 0, false);
    ctx.lineTo(m(hw), y(0));
    ctx.closePath();
  }
  ctx.stroke();

  ctx.fillStyle = 'rgba(224,123,34,0.05)';
  ctx.fill();

  // radios relativos por zona cargada
  const radios = {
    alivio: 0, cuele: 0.12, contracuele: 0.24,
    destroza_int: 0.4, destroza_ext: 0.56,
    corona: 0.72, hastiales: 0.78, zapateras: 0.84
  };

  for (const z of zonas) {
    const n = Math.max(0, Number(z.n) || 0);
    if (!n) continue;
    const r = (radios[z.id] ?? 0.5) * Math.min(ancho, alto) * 0.5;
    for (let i = 0; i < n; i++) {
      const t = (2 * Math.PI * i) / n + 0.4;
      const px = r === 0 ? 0 : Math.cos(t) * r;
      const py = r === 0 ? alto * 0.5 : alto * 0.5 + Math.sin(t) * r;
      ctx.beginPath();
      ctx.arc(m(px), y(py), 3, 0, 2 * Math.PI);
      ctx.fillStyle = z.color ?? '#E07B22';
      ctx.fill();
    }
  }

  ctx.fillStyle = '#6f8496';
  ctx.font = '11px system-ui, sans-serif';
  ctx.fillText(`${ancho.toFixed(2)} × ${alto.toFixed(2)} m`, margen, 16);
}
