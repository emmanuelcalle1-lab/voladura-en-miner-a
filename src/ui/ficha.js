import { dibujarSeccion } from './seccion.js';
import { esc } from './seguridad.js';

const fmt = (v, d = 2) => (typeof v === 'number' && Number.isFinite(v) ? v.toFixed(d).replace('.', ',') : '—');
const usd = (v) => (typeof v === 'number' && Number.isFinite(v) ? `$${v.toFixed(2).replace('.', ',')}` : '—');

function tarjeta(titulo, valor, detalle) {
  const d = document.createElement('div');
  d.className = 'kpi';
  const t = document.createElement('span');
  t.className = 'kpi-titulo';
  t.textContent = titulo;
  const v = document.createElement('strong');
  v.className = 'kpi-valor';
  v.textContent = valor;
  const det = document.createElement('span');
  det.className = 'kpi-detalle';
  det.textContent = detalle;
  d.append(t, v, det);
  return d;
}

export const FichaUI = {
  pintar(raiz, ficha, meta = {}, acciones = {}) {
    raiz.innerHTML = '';

    const cab = document.createElement('div');
    cab.className = 'cab-ficha';
    const h = document.createElement('h2');
    h.textContent = meta.nombre ?? 'Ficha de predicción';
    const conf = document.createElement('span');
    conf.className = `badge confianza-${ficha.confianza}`;
    conf.textContent = `Confianza ${ficha.confianza}`;
    cab.append(h, conf);
    raiz.appendChild(cab);

    if (ficha.avisos?.length) {
      const ul = document.createElement('ul');
      ul.className = 'avisos';
      ficha.avisos.forEach((a) => {
        const li = document.createElement('li');
        li.textContent = a;
        ul.appendChild(li);
      });
      raiz.appendChild(ul);
    }

    const kpis = document.createElement('div');
    kpis.className = 'kpis';
    kpis.appendChild(tarjeta('Avance', `${fmt(ficha.avance.valor)} m`,
      `rango ${fmt(ficha.avance.min)} – ${fmt(ficha.avance.max)} m`));
    kpis.appendChild(tarjeta('Factor de carga', `${fmt(ficha.factorCarga.kgM3)} kg/m³`,
      `${fmt(ficha.factorCarga.kgT)} kg/t`));
    kpis.appendChild(tarjeta('Explosivo', `${fmt(ficha.consumo.totalKg, 1)} kg`,
      `${usd(ficha.consumo.totalUsd)} en explosivo`));
    kpis.appendChild(tarjeta('Costo total', usd(ficha.costo.totalUsd),
      `${usd(ficha.costo.porM)}/m · ${usd(ficha.costo.porT)}/t`));
    kpis.appendChild(tarjeta('PPV estimado', `${fmt(ficha.vibracion.ppv, 1)} mm/s`,
      `límite ${fmt(ficha.vibracion.limite, 0)} mm/s`));
    kpis.appendChild(tarjeta('Fragmentación X50', `${fmt(ficha.fragmentacion.X50, 1)} cm`,
      `indicativa · bolones ${fmt(ficha.fragmentacion.bolones, 0)} %`));
    raiz.appendChild(kpis);

    const canvas = document.createElement('canvas');
    canvas.className = 'seccion-canvas';
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label',
      `Sección de ${fmt(ficha.seccion.ancho)} m por ${fmt(ficha.seccion.alto)} m, ${ficha.malla.nCargados} taladros cargados`);
    raiz.appendChild(canvas);
    requestAnimationFrame(() => {
      dibujarSeccion(canvas, {
        ancho: ficha.seccion.ancho,
        alto: ficha.seccion.alto,
        forma: ficha.seccion.forma,
        zonas: ficha.consumo.filas.map((f) => ({
          id: f.zonaId, n: f.n, color: f.color ?? undefined
        }))
      });
    });

    const h3 = document.createElement('h3');
    h3.textContent = 'Consumo por zona y tipo de explosivo';
    raiz.appendChild(h3);

    const tabla = document.createElement('table');
    tabla.className = 'tabla-ficha';
    tabla.innerHTML = `<thead><tr>
      <th>Zona</th><th>N°</th><th>Tipo de explosivo</th><th>Precio $/kg</th>
      <th>kg/taladro</th><th>Total kg</th><th>Costo USD</th><th>Razón técnica</th>
    </tr></thead>`;
    const tb = document.createElement('tbody');
    ficha.consumo.filas.forEach((f) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${esc(f.zona)}</td>
        <td class="num">${f.n}</td>
        <td>${esc(f.explosivo)}</td>
        <td class="num">${fmt(f.precio)}</td>
        <td class="num">${fmt(f.kgTaladro, 3)}</td>
        <td class="num">${fmt(f.kgZona)}</td>
        <td class="num">${usd(f.usdZona)}</td>
        <td class="razon">${esc(f.razon)}</td>`;
      tb.appendChild(tr);
    });
    const tf = document.createElement('tfoot');
    tf.innerHTML = `<tr><th colspan="5">Total</th>
      <th class="num">${fmt(ficha.consumo.totalKg, 1)}</th>
      <th class="num">${usd(ficha.consumo.totalUsd)}</th><th></th></tr>`;
    tabla.append(tb, tf);
    raiz.appendChild(tabla);

    const detalles = document.createElement('div');
    detalles.className = 'detalles';
    detalles.innerHTML = `
      <div><span>Burden</span><strong>${fmt(ficha.malla.B)} m</strong></div>
      <div><span>Espaciamiento</span><strong>${fmt(ficha.malla.E)} m</strong></div>
      <div><span>Sobreexcavación</span><strong>${fmt(ficha.sobreExcavacion.valor)} m · ${fmt(ficha.sobreExcavacion.pct, 1)} %</strong></div>
      <div><span>Taladros cargados</span><strong>${ficha.malla.nCargados}</strong></div>
      <div><span>PPV crítica</span><strong>${ficha.vibracion.critica ? `${fmt(ficha.vibracion.critica, 0)} mm/s` : '—'}</strong></div>
      <div><span>Carga en ventana 8 ms</span><strong>${fmt(ficha.vibracion.Q, 1)} kg</strong></div>
      <div><span>Perforación</span><strong>${usd(ficha.costo.items.find((i) => i.concepto === 'Perforación')?.subtotal)}</strong></div>`;
    raiz.appendChild(detalles);

    const barra = document.createElement('div');
    barra.className = 'acciones';
    const boton = (texto, fn, clase = '') => {
      const b = document.createElement('button');
      b.textContent = texto;
      b.className = clase;
      b.onclick = fn;
      return b;
    };
    barra.append(
      boton('Guardar diseño', acciones.onGuardar, 'primario'),
      boton('Exportar CSV', acciones.onCSV),
      boton('Imprimir / PDF', acciones.onPDF)
    );
    raiz.appendChild(barra);
  }
};
