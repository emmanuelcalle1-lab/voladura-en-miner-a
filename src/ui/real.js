const fmt = (v, d = 2) => (typeof v === 'number' && Number.isFinite(v) ? v.toFixed(d).replace('.', ',') : '—');

const fmtFecha = (valor) => {
  const d = new Date(valor);
  return Number.isNaN(d.getTime()) ? '—' : d.toLocaleDateString('es-EC');
};

export const RealUI = {
  montar(raiz, { almacen, frenteId, ficha, estado }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = `Diseño vs real — frente ${frenteId}`;
    raiz.appendChild(h);

    const form = document.createElement('fieldset');
    form.innerHTML = '<legend>Registrar disparo real</legend>';
    const grid = document.createElement('div');
    grid.className = 'grid-campos';
    const campos = {};
    [['kgReal', 'kg reales cargados'], ['usdReal', 'USD reales'], ['avanceReal', 'Avance real (m)']].forEach(([k, t]) => {
      const l = document.createElement('label');
      l.className = 'campo';
      l.innerHTML = `<span>${t}</span>`;
      const i = document.createElement('input');
      i.type = 'number'; i.step = 'any';
      campos[k] = i;
      l.appendChild(i);
      grid.appendChild(l);
    });
    const obs = document.createElement('label');
    obs.className = 'campo';
    obs.innerHTML = '<span>Observación</span>';
    const obsInput = document.createElement('input');
    obsInput.type = 'text';
    obs.appendChild(obsInput);
    grid.appendChild(obs);
    form.appendChild(grid);

    const btn = document.createElement('button');
    btn.className = 'primario';
    btn.textContent = 'Guardar disparo real';
    btn.onclick = () => {
      // Si aún no hay un diseño guardado para este frente, se guarda el actual
      // como línea base antes de registrar el disparo real.
      const delFrente = almacen.listarDisenos().filter((d) => d.frente === frenteId);
      let disenoId = delFrente[delFrente.length - 1]?.id;
      if (!disenoId && ficha) {
        disenoId = almacen.guardarDiseno({
          nombre: estado?.nombre ?? 'Diseño base',
          frente: frenteId,
          ficha,
          entrada: estado
        });
      }
      almacen.guardarReal({
        disenoId,
        frente: frenteId,
        kgReal: Number(campos.kgReal.value) || 0,
        usdReal: Number(campos.usdReal.value) || 0,
        avanceReal: Number(campos.avanceReal.value) || 0,
        observacion: obsInput.value
      });
      this.render(raiz, almacen, frenteId, ficha);
    };
    form.appendChild(btn);
    raiz.appendChild(form);

    this.render(raiz, almacen, frenteId, ficha);
  },

  render(raiz, almacen, frenteId, ficha) {
    const existente = raiz.querySelector('.tabla-real');
    if (existente) existente.remove();
    const existente2 = raiz.querySelector('.tendencia');
    if (existente2) existente2.remove();

    const c = almacen.comparar(frenteId);

    const tabla = document.createElement('table');
    tabla.className = 'tabla-real';
    tabla.innerHTML = `<thead><tr>
      <th>Fecha</th><th>kg diseño</th><th>kg real</th><th>Δ kg %</th>
      <th>USD diseño</th><th>USD real</th><th>Δ USD %</th><th>Avance m</th>
    </tr></thead>`;
    const tb = document.createElement('tbody');
    c.filas.forEach((f) => {
      const tr = document.createElement('tr');
      if (f.sinDiseno) tr.className = 'sin-diseno';
      tr.innerHTML = `
        <td>${fmtFecha(f.fecha)}${f.sinDiseno ? ' · sin diseño' : ''}</td>
        <td class="num">${fmt(f.kgDiseno, 1)}</td>
        <td class="num">${fmt(f.kgReal, 1)}</td>
        <td class="num">${fmt(f.deltaKgPct, 1)}</td>
        <td class="num">${fmt(f.usdDiseno, 2)}</td>
        <td class="num">${fmt(f.usdReal, 2)}</td>
        <td class="num">${fmt(f.deltaUsdPct, 1)}</td>
        <td class="num">${fmt(f.avanceReal, 2)}</td>`;
      tb.appendChild(tr);
    });
    tabla.appendChild(tb);
    raiz.appendChild(tabla);

    const tend = document.createElement('div');
    tend.className = 'tendencia';
    tend.textContent = c.disparos
      ? `Desviación media acumulada: ${fmt(c.desviacionKg, 1)} % en kg · ${fmt(c.desviacionUsd, 1)} % en USD (${c.disparos} disparo${c.disparos === 1 ? '' : 's'}).`
      : 'Aún no hay disparos reales registrados para este frente.';
    raiz.appendChild(tend);
  }
};
