function tablaEditable(titulo, filas, columnas, alCambiar, alEstructura, nuevaFila) {
  const box = document.createElement('fieldset');
  const leg = document.createElement('legend');
  leg.textContent = titulo;
  box.appendChild(leg);

  const tabla = document.createElement('table');
  tabla.className = 'tabla-config';
  const thead = document.createElement('thead');
  const trh = document.createElement('tr');
  columnas.forEach((c) => {
    const th = document.createElement('th');
    th.textContent = c.etiqueta;
    trh.appendChild(th);
  });
  const thAcc = document.createElement('th');
  thAcc.textContent = '';
  trh.appendChild(thAcc);
  thead.appendChild(trh);
  tabla.appendChild(thead);

  const tb = document.createElement('tbody');
  filas.forEach((fila, idx) => {
    const tr = document.createElement('tr');
    columnas.forEach((c) => {
      const td = document.createElement('td');
      if (c.tipo === 'boolean') {
        const sel = document.createElement('select');
        [['true', 'Sí'], ['false', 'No']].forEach(([v, t]) => {
          const o = document.createElement('option');
          o.value = v; o.textContent = t;
          if (String(fila[c.clave]) === v) o.selected = true;
          sel.appendChild(o);
        });
        sel.onchange = () => { fila[c.clave] = sel.value === 'true'; alCambiar(); };
        td.appendChild(sel);
      } else {
        const input = document.createElement('input');
        input.value = fila[c.clave] ?? '';
        input.type = c.tipo ?? 'text';
        if (c.tipo === 'number') input.step = 'any';
        input.oninput = () => {
          fila[c.clave] = c.tipo === 'number' ? Number(input.value) : input.value;
          alCambiar();
        };
        td.appendChild(input);
      }
      tr.appendChild(td);
    });
    const tdAcc = document.createElement('td');
    const del = document.createElement('button');
    del.textContent = '✕';
    del.className = 'mini';
    del.title = 'Eliminar fila';
    del.setAttribute('aria-label', 'Eliminar fila');
    del.onclick = () => { filas.splice(idx, 1); alEstructura(); };
    tdAcc.appendChild(del);
    tr.appendChild(tdAcc);
    tb.appendChild(tr);
  });
  tabla.appendChild(tb);
  box.appendChild(tabla);

  const add = document.createElement('button');
  add.textContent = '+ Añadir';
  add.className = 'mini';
  add.onclick = () => {
    filas.push(typeof nuevaFila === 'function' ? nuevaFila() : {});
    alEstructura();
  };
  box.appendChild(add);
  return box;
}

export const ConfigEditor = {
  montar(raiz, { config, alGuardar, alEstructura, onExportar, onImportar }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Configuración editable';
    raiz.appendChild(h);

    const p = document.createElement('p');
    p.className = 'ayuda';
    p.textContent = 'Todo lo que cambies aquí se guarda en este dispositivo y se aplica a los cálculos. Añade zonas o explosivos sin tocar código.';
    raiz.appendChild(p);

    const guardar = () => alGuardar(config);
    const estructura = () => (alEstructura ? alEstructura() : alGuardar(config));

    raiz.appendChild(tablaEditable('Zonas', config.zonas, [
      { clave: 'id', etiqueta: 'ID' },
      { clave: 'nombre', etiqueta: 'Nombre' },
      { clave: 'orden', etiqueta: 'Orden', tipo: 'number' },
      { clave: 'color', etiqueta: 'Color' },
      { clave: 'carga', etiqueta: '¿Lleva carga?', tipo: 'boolean' },
      { clave: 'acopl', etiqueta: 'Acoplamiento', tipo: 'number' }
    ], guardar, estructura, () => ({
      id: `zona_${Date.now().toString(36)}`, nombre: 'Zona nueva', orden: config.zonas.length + 1,
      color: '#E07B22', carga: true, acopl: 0.85, sb: 1.25
    })));

    raiz.appendChild(tablaEditable('Explosivos', config.explosivos, [
      { clave: 'id', etiqueta: 'ID' },
      { clave: 'nombre', etiqueta: 'Nombre' },
      { clave: 'rho', etiqueta: 'Densidad (g/cm³)', tipo: 'number' },
      { clave: 'rws', etiqueta: 'RWS', tipo: 'number' },
      { clave: 'vod', etiqueta: 'VOD (m/s)', tipo: 'number' },
      { clave: 'precio', etiqueta: 'Precio ($/kg)', tipo: 'number' }
    ], guardar, estructura, () => ({
      id: `exp_${Date.now().toString(36)}`, nombre: 'Explosivo nuevo', rho: 1.15, rws: 100, vod: 5000, precio: 0, unidad: 'kg'
    })));

    raiz.appendChild(tablaEditable('Accesorios', config.accesorios, [
      { clave: 'id', etiqueta: 'ID' },
      { clave: 'nombre', etiqueta: 'Nombre' },
      { clave: 'precio', etiqueta: 'Precio', tipo: 'number' },
      { clave: 'unidad', etiqueta: 'Unidad' },
      { clave: 'porTaladro', etiqueta: 'Consumo por taladro', tipo: 'number' }
    ], guardar, estructura, () => ({
      id: `acc_${Date.now().toString(36)}`, nombre: 'Accesorio nuevo', precio: 0, unidad: 'u', porTaladro: 0
    })));

    const umb = document.createElement('fieldset');
    umb.innerHTML = '<legend>Umbrales y precios</legend>';
    const grid = document.createElement('div');
    grid.className = 'grid-campos';
    const campo = (obj, clave, etiqueta) => {
      const l = document.createElement('label');
      l.className = 'campo';
      l.innerHTML = `<span>${etiqueta}</span>`;
      const i = document.createElement('input');
      i.type = 'number'; i.step = 'any'; i.value = obj[clave];
      i.oninput = () => { obj[clave] = Number(i.value); guardar(); };
      l.appendChild(i);
      grid.appendChild(l);
    };
    campo(config.umbrales, 'ppvLimite', 'PPV límite (mm/s)');
    campo(config.umbrales, 'sobreexcavacionMeta', 'Sobreexcavación meta (%)');
    campo(config.precios, 'perforacionPorM', 'Perforación ($/m)');
    campo(config.precios, 'manoObraPorHora', 'Mano de obra ($/h)');
    campo(config.precios, 'rendimientoPerforacionMPorHora', 'Rendimiento (m/h)');
    umb.appendChild(grid);
    raiz.appendChild(umb);

    const barra = document.createElement('div');
    barra.className = 'acciones';
    const bExp = document.createElement('button');
    bExp.textContent = 'Exportar configuración';
    bExp.onclick = onExportar;
    const bImp = document.createElement('button');
    bImp.textContent = 'Importar configuración';
    bImp.onclick = () => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = '.json,application/json';
      input.onchange = () => {
        const f = input.files?.[0];
        if (!f) return;
        f.text().then(onImportar);
      };
      input.click();
    };
    barra.append(bExp, bImp);
    raiz.appendChild(barra);
  }
};
