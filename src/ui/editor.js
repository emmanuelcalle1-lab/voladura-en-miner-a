/** Estado inicial que reproduce la plantilla del usuario. */
export function estadoEntradaInicial(config) {
  const zona = (id) => config.zonas.find((z) => z.id === id);
  const filas = [
    ['alivio', 1, 0, null],
    ['cuele', 4, 1.3, 'emul-32'],
    ['contracuele', 4, 1.3, 'emul-32'],
    ['destroza_int', 8, 1.25, 'anfo'],
    ['destroza_ext', 8, 1.25, 'anfo'],
    ['corona', 10, 1.25, 'emul-granel'],
    ['hastiales', 8, 1.25, 'hidrogel'],
    ['zapateras', 7, 1.35, 'emul-32']
  ];
  return {
    nombre: 'Galería 2,40 × 2,60',
    responsable: '',
    frente: 'F1',
    labor: { forma: 'herradura', ancho: 2.4, alto: 2.6, longitud: 1.55, eficiencia: 90 },
    roca: { rmr: 65, ucs: 120, q: 15, densidad: 2.7, estructura: 'moderada', vp: 0 },
    malla: { d: 45, B: 0, E: 0, taco: 0.2, acopl: 0.85, alivioMM: 76, nAlivio: 1 },
    vibracion: { K: 400, beta: 1.6, dist: 15 },
    zonas: filas.map(([id, n, longCargada, explosivoId]) => ({
      id, nombre: zona(id)?.nombre ?? id, n, longCargada, explosivoId,
      carga: zona(id)?.carga ?? true
    })),
    historial: []
  };
}

function campo(etiqueta, valor, paso, alCambiar) {
  const wrap = document.createElement('label');
  wrap.className = 'campo';
  const span = document.createElement('span');
  span.textContent = etiqueta;
  const input = document.createElement('input');
  input.type = 'number';
  input.step = paso;
  input.value = valor;
  input.oninput = () => alCambiar(Number(input.value));
  wrap.append(span, input);
  return wrap;
}

function seleccion(etiqueta, valor, opciones, alCambiar) {
  const wrap = document.createElement('label');
  wrap.className = 'campo';
  const span = document.createElement('span');
  span.textContent = etiqueta;
  const sel = document.createElement('select');
  opciones.forEach(([v, t]) => {
    const o = document.createElement('option');
    o.value = v;
    o.textContent = t;
    if (v === valor) o.selected = true;
    sel.appendChild(o);
  });
  sel.onchange = () => alCambiar(sel.value);
  wrap.append(span, sel);
  return wrap;
}

export const Editor = {
  montar(raiz, { config, estado, alCambiar }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Datos del frente';
    raiz.appendChild(h);

    const nombre = document.createElement('label');
    nombre.className = 'campo';
    nombre.innerHTML = '<span>Nombre del diseño</span>';
    const inp = document.createElement('input');
    inp.type = 'text';
    inp.value = estado.nombre ?? '';
    inp.oninput = () => { estado.nombre = inp.value; alCambiar(estado); };
    nombre.appendChild(inp);
    raiz.appendChild(nombre);

    const grupo = (titulo, claves, contenedor) => {
      const box = document.createElement('fieldset');
      const leg = document.createElement('legend');
      leg.textContent = titulo;
      box.appendChild(leg);
      const grid = document.createElement('div');
      grid.className = 'grid-campos';
      claves.forEach(([k, etiqueta, paso]) => {
        grid.appendChild(campo(etiqueta, contenedor[k], paso, (v) => {
          contenedor[k] = v;
          alCambiar(estado);
        }));
      });
      box.appendChild(grid);
      return box;
    };

    raiz.appendChild(grupo('Labor', [
      ['ancho', 'Ancho (m)', 0.05],
      ['alto', 'Alto (m)', 0.05],
      ['longitud', 'Profundidad (m)', 0.05],
      ['eficiencia', 'Eficiencia (%)', 1]
    ], estado.labor));

    const forma = seleccion('Forma de la sección', estado.labor.forma,
      [['herradura', 'Herradura'], ['rect', 'Rectangular']],
      (v) => { estado.labor.forma = v; alCambiar(estado); });
    raiz.appendChild(forma);

    raiz.appendChild(grupo('Roca', [
      ['rmr', 'RMR', 1],
      ['ucs', 'UCS (MPa)', 1],
      ['q', 'Índice Q', 0.5],
      ['densidad', 'Densidad (t/m³)', 0.05],
      ['vp', 'Vp (m/s, opcional)', 50]
    ], estado.roca));

    raiz.appendChild(seleccion('Estructura', estado.roca.estructura,
      [['masiva', 'Masiva'], ['moderada', 'Moderada'], ['fracturada', 'Fracturada'], ['muy', 'Muy fracturada']],
      (v) => { estado.roca.estructura = v; alCambiar(estado); }));

    raiz.appendChild(grupo('Malla', [
      ['d', 'Ø producción (mm)', 1],
      ['alivioMM', 'Ø alivio (mm)', 1],
      ['nAlivio', 'N° alivios', 1],
      ['acopl', 'Acoplamiento (0–1)', 0.05],
      ['taco', 'Taco (m)', 0.05],
      ['B', 'Burden (m, 0 = auto)', 0.05],
      ['E', 'Espaciamiento (m, 0 = auto)', 0.05]
    ], estado.malla));

    raiz.appendChild(grupo('Vibración', [
      ['K', 'K (mm/s)', 10],
      ['beta', 'β', 0.05],
      ['dist', 'Distancia al punto (m)', 1]
    ], estado.vibracion));

    const hz = document.createElement('h3');
    hz.textContent = 'Zonas, taladros y explosivo';
    raiz.appendChild(hz);

    const tabla = document.createElement('table');
    tabla.className = 'tabla-editor';
    tabla.innerHTML = '<thead><tr><th>Zona</th><th>N°</th><th>Long. cargada (m)</th><th>Acopl. (0–1)</th><th>Tipo de explosivo</th></tr></thead>';
    const tb = document.createElement('tbody');
    estado.zonas.forEach((z) => {
      const tr = document.createElement('tr');
      const td0 = document.createElement('td');
      const cz = config.zonas.find((c) => c.id === z.id);
      const conCarga = cz?.carga ?? z.carga ?? true;
      td0.textContent = cz?.nombre ?? z.nombre;
      td0.style.color = cz?.color ?? '#fff';
      tr.appendChild(td0);

      const td1 = document.createElement('td');
      const n = document.createElement('input');
      n.type = 'number'; n.min = '0'; n.step = '1'; n.value = z.n;
      n.setAttribute('aria-label', `Número de taladros en ${td0.textContent}`);
      n.oninput = () => { z.n = Number(n.value); alCambiar(estado); };
      td1.appendChild(n);
      tr.appendChild(td1);

      const td2 = document.createElement('td');
      const lc = document.createElement('input');
      lc.type = 'number'; lc.min = '0'; lc.step = '0.05'; lc.value = z.longCargada ?? 0;
      lc.setAttribute('aria-label', `Longitud cargada en ${td0.textContent}`);
      lc.disabled = !conCarga;
      lc.oninput = () => { z.longCargada = Number(lc.value); alCambiar(estado); };
      td2.appendChild(lc);
      tr.appendChild(td2);

      const td3 = document.createElement('td');
      const acopl = document.createElement('input');
      acopl.type = 'number'; acopl.min = '0'; acopl.max = '1'; acopl.step = '0.05';
      acopl.value = z.acopl ?? cz?.acopl ?? 1;
      acopl.setAttribute('aria-label', `Acoplamiento en ${td0.textContent}`);
      acopl.disabled = !conCarga;
      acopl.oninput = () => { z.acopl = Number(acopl.value); alCambiar(estado); };
      td3.appendChild(acopl);
      tr.appendChild(td3);

      const td4 = document.createElement('td');
      const sel = document.createElement('select');
      sel.setAttribute('aria-label', `Tipo de explosivo en ${td0.textContent}`);
      if (!conCarga) {
        const o = document.createElement('option');
        o.textContent = 'Sin carga (vacío)';
        sel.appendChild(o);
        sel.disabled = true;
      } else {
        config.explosivos.forEach((e) => {
          const o = document.createElement('option');
          o.value = e.id;
          o.textContent = `${e.nombre} · ${Number(e.precio ?? 0).toFixed(2)} $/kg`;
          if (e.id === z.explosivoId) o.selected = true;
          sel.appendChild(o);
        });
        sel.onchange = () => { z.explosivoId = sel.value; alCambiar(estado); };
      }
      td4.appendChild(sel);
      tr.appendChild(td4);

      tb.appendChild(tr);
    });
    tabla.appendChild(tb);
    raiz.appendChild(tabla);
  }
};
