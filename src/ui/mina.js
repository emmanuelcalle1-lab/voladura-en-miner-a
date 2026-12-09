import { esc } from './seguridad.js';

const K_MINA = 'sosmin.mina';

export function validarMina(datos) {
  const errs = [];
  if (!datos.nombre || !datos.nombre.trim()) {
    errs.push('El nombre de la mina es obligatorio.');
  }
  return errs;
}

export const MinaUI = {
  montar(raiz, { nube }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Mi mina';
    raiz.appendChild(h);

    const ses = nube.sesionActual();
    let local = {};
    try {
      const raw = localStorage.getItem(K_MINA);
      if (raw) local = JSON.parse(raw);
    } catch {}

    const form = document.createElement('fieldset');
    form.className = 'grid-campos';
    form.innerHTML = `
      <legend>Datos de la faena minera</legend>
      <label class="campo"><span>Nombre de la mina / faena</span><input type="text" id="mina-nombre" value="${esc(local.nombre || '')}" required></label>
      <label class="campo"><span>País</span><input type="text" id="mina-pais" value="${esc(local.pais || 'Ecuador')}"></label>
      <label class="campo"><span>Región / Provincia</span><input type="text" id="mina-region" value="${esc(local.region || '')}"></label>
      <label class="campo"><span>Tipo de explotación</span>
        <select id="mina-tipo">
          <option value="subterranea" ${local.tipo === 'subterranea' ? 'selected' : ''}>Subterránea</option>
          <option value="cielo_abierto" ${local.tipo === 'cielo_abierto' ? 'selected' : ''}>Cielo abierto</option>
          <option value="mixta" ${local.tipo === 'mixta' ? 'selected' : ''}>Mixta</option>
        </select>
      </label>
      <label class="campo"><span>Mineral principal</span><input type="text" id="mina-mineral" value="${esc(local.mineral || 'Oro / Polimetálico')}"></label>
      <label class="campo"><span>Capacidad (TPD - Toneladas por día)</span><input type="number" id="mina-cap" value="${esc(local.capacidad_tpd || '')}"></label>
      <label class="campo"><span>Notas / Descripción</span><input type="text" id="mina-notas" value="${esc(local.notas || '')}"></label>
      <div class="grupo-botones">
        <button type="button" id="btn-guardar-mina" class="primario">Guardar datos de la mina</button>
      </div>
      <p class="nota">${ses ? 'Se guardará en este dispositivo y se sincronizará con tu cuenta en la nube.' : 'Guardado solo en este dispositivo. Inicia sesión en Cuenta para respaldarlo.'}</p>
    `;

    form.querySelector('#btn-guardar-mina').onclick = async () => {
      const datos = {
        nombre: form.querySelector('#mina-nombre').value.trim(),
        pais: form.querySelector('#mina-pais').value.trim(),
        region: form.querySelector('#mina-region').value.trim(),
        tipo: form.querySelector('#mina-tipo').value,
        mineral: form.querySelector('#mina-mineral').value.trim(),
        capacidad_tpd: Number(form.querySelector('#mina-cap').value) || 0,
        notas: form.querySelector('#mina-notas').value.trim()
      };

      const errs = validarMina(datos);
      if (errs.length) {
        alert(errs.join('\n'));
        return;
      }

      localStorage.setItem(K_MINA, JSON.stringify(datos));

      if (ses) {
        try {
          // Buscar si ya existe mina del usuario
          const items = await nube.listar('minas', { filtro: `user = '${ses.usuario.id}'` });
          if (items.length > 0) {
            await nube.actualizar('minas', items[0].id, datos);
          } else {
            await nube.crear('minas', datos);
          }
          alert('¡Mina guardada localmente y en la nube con éxito!');
        } catch (e) {
          alert(`Guardado local OK, pero falló la nube: ${e.message}`);
        }
      } else {
        alert('¡Mina guardada en este dispositivo con éxito!');
      }
    };

    raiz.appendChild(form);
  }
};
