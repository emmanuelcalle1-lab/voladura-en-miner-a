import { esc } from './seguridad.js';
import { aDisenoNube, aDisparoNube, deDisenoNube } from '../io/mapeo.js';
import { decidirRestauracion, comoCopia } from '../io/conflictos.js';

export function resumirSubida({ disenos = [], reales = [] }) {
  return {
    disenos: disenos.length,
    reales: reales.length
  };
}

export const NubeUI = {
  montar(raiz, { nube, almacen }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Respaldo y nube';
    raiz.appendChild(h);

    const ses = nube.sesionActual();
    if (!ses) {
      const aviso = document.createElement('div');
      aviso.className = 'panel-aviso';
      aviso.innerHTML = `
        <p>Para respaldar tus diseños y disparos en la nube, inicia sesión en la pestaña <strong>Cuenta</strong>.</p>
        <p class=\"nota\">La aplicación sigue funcionando de forma completamente gratuita y offline sin cuenta.</p>
      `;
      raiz.appendChild(aviso);
      return;
    }

    const panel = document.createElement('div');
    panel.className = 'grid-campos';
    panel.innerHTML = `
      <p>Conectado como <strong>${esc(ses.usuario.email)}</strong>.</p>
      <div class=\"grupo-botones\">\n        <button type=\"button\" id=\"btn-subir\" class=\"primario\">Subir mis datos locales a la nube</button>\n        <button type=\"button\" id=\"btn-bajar\" class=\"secundario\">Restaurar desde la nube</button>\n      </div>\n      <div id=\"estado-nube\" class=\"nota\"></div>\n    `;

    panel.querySelector('#btn-subir').onclick = async () => {
      const est = panel.querySelector('#estado-nube');
      est.textContent = 'Subiendo datos...';
      try {
        const disenosLocal = almacen.listarDisenos();
        const realesLocal = almacen.listarReales();
        const resumen = resumirSubida({ disenos: disenosLocal, reales: realesLocal });

        // Buscar mina del usuario si existe
        let minaId = null;
        try {
          const minas = await nube.listar('minas', { filtro: `user = '${ses.usuario.id}'` });
          if (minas.length) minaId = minas[0].id;
        } catch {}

        // Buscar diseños remotos existentes para asociar
        let remotos = [];
        try {
          remotos = await nube.listar('disenos', { filtro: `user = '${ses.usuario.id}'` });
        } catch {}
        const mapaRemotos = new Map(remotos.map((r) => [r.local_id, r]));

        let subidosD = 0;
        for (const d of disenosLocal) {
          const remotoExistente = mapaRemotos.get(d.id);
          const payload = aDisenoNube({ diseno: d, config: d.config || {}, usuarioId: ses.usuario.id, minaId });
          if (remotoExistente) {
            await nube.actualizar('disenos', remotoExistente.id, payload);
          } else {
            await nube.crear('disenos', payload);
          }
          subidosD++;
        }

        // Subir disparos reales
        let subidosR = 0;
        for (const r of realesLocal) {
          const disRemoto = r.disenoId ? mapaRemotos.get(r.disenoId) : null;
          const payload = aDisparoNube({
            real: r,
            usuarioId: ses.usuario.id,
            minaId,
            disenoNubeId: disRemoto ? disRemoto.id : null
          });
          // Verificar si ya existe por id local o similar
          await nube.crear('disparos', payload);
          subidosR++;
        }

        est.textContent = `¡Subida completada con éxito! ${subidosD} diseños y ${subidosR} disparos sincronizados.`;
      } catch (e) {
        est.textContent = `Error al subir: ${e.message}`;
      }
    };

    panel.querySelector('#btn-bajar').onclick = async () => {
      const est = panel.querySelector('#estado-nube');
      est.textContent = 'Descargando datos de la nube...';
      try {
        const remotos = await nube.listar('disenos', { filtro: `user = '${ses.usuario.id}'` });
        const localDisenos = almacen.listarDisenos();
        const mapaLocal = new Map(localDisenos.map((d) => [d.id, d]));

        let anadidos = 0;
        let reemplazados = 0;
        let copias = 0;

        for (const rem of remotos) {
          const local = mapaLocal.get(rem.local_id);
          const decision = decidirRestauracion({ remoto: rem, local });

          if (decision === 'nuevo') {
            almacen.guardarDiseno(deDisenoNube(rem));
            anadidos++;
          } else if (decision === 'reemplazar') {
            almacen.guardarDiseno(deDisenoNube(rem));
            reemplazados++;
          } else {
            // Preguntar
            const resp = confirm(
              `Conflicto en diseño '${rem.nombre}': fue modificado localmente y en la nube. ¿Deseas reemplazarlo con la versión de la nube (Cancelar = guardar como copia nueva)?`
            );
            if (resp) {
              almacen.guardarDiseno(deDisenoNube(rem));
              reemplazados++;
            } else {
              const copia = comoCopia(deDisenoNube(rem));
              copia.nombre = `${copia.nombre} (copia nube)`;
              almacen.guardarDiseno(copia);
              copias++;
            }
          }
        }

        est.textContent = `Restauración finalizada: ${anadidos} nuevos, ${reemplazados} actualizados, ${copias} guardados como copia.`;
      } catch (e) {
        est.textContent = `Error al restaurar: ${e.message}`;
      }
    };

    raiz.appendChild(panel);
  }
};
