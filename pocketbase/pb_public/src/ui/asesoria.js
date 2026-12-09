import { esc } from './seguridad.js';

export function validarAsesoria(datos) {
  const errs = [];
  if (!datos.mensaje || !datos.mensaje.trim()) {
    errs.push('El mensaje o consulta técnica es obligatorio.');
  }
  return errs;
}

export const AsesoriaUI = {
  montar(raiz, { nube, almacen }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Asesoría técnica SOSMIN';
    raiz.appendChild(h);

    const ses = nube.sesionActual();
    if (!ses) {
      const aviso = document.createElement('div');
      aviso.className = 'panel-aviso';
      aviso.innerHTML = `
        <p>Para solicitar asesoría técnica directa con nuestros ingenieros, <strong>debes iniciar sesión</strong> en la pestaña Cuenta.</p>
        <p class=\"nota\">Esto nos ayuda a evitar spam y garantizar que cada consulta reciba atención profesional personalizada.</p>
      `;
      raiz.appendChild(aviso);
      return;
    }

    if (!ses.usuario.verified) {
      const aviso = document.createElement('div');
      aviso.className = 'panel-aviso';
      aviso.innerHTML = `
        <p>⚠️ Tu correo electrónico aún no está verificado. Te recomendamos revisar tu bandeja de entrada y confirmar tu cuenta para recibir la respuesta sin problemas.</p>
      `;
      raiz.appendChild(aviso);
    }

    // Cargar diseños locales para permitir compartir opcionalmente
    let disenos = [];
    try {
      disenos = almacen.listarDisenos();
    } catch {}

    const form = document.createElement('fieldset');
    form.className = 'grid-campos';
    form.innerHTML = `
      <legend>Solicitar consulta de ingeniería de voladura</legend>
      <label class=\"campo\"><span>Tu consulta o problema técnico</span>
        <textarea id=\"asesoria-msg\" rows=\"5\" placeholder=\"Describe tu tipo de roca, diámetro de perforación, problemas de vibración o sobreexcavación...\"></textarea>
      </label>
      <label class=\"campo\"><span>Compartir diseño local para análisis (opcional)</span>
        <select id=\"asesoria-diseno\">
          <option value=\"\">— Ninguno (solo consulta general) —</option>
          ${disenos.map((d) => `<option value=\"${esc(d.id)}\">${esc(d.nombre || 'Sin nombre')} (${esc(d.frente || 'F1')})</option>`).join('')}
        </select>
      </label>
      <label class=\"campo check\">
        <input type=\"checkbox\" id=\"asesoria-compartir-config\" checked>
        <span>Permitir a SOSMIN leer la configuración técnica y ficha de cálculo de este diseño.</span>
      </label>
      <div class=\"grupo-botones\">
        <button type=\"button\" id=\"btn-enviar-asesoria\" class=\"primario\">Enviar solicitud de asesoría</button>
      </div>
      <div id=\"estado-asesoria\" class=\"nota\"></div>
    `;

    form.querySelector('#btn-enviar-asesoria').onclick = async () => {
      const mensaje = form.querySelector('#asesoria-msg').value;
      const disenoId = form.querySelector('#asesoria-diseno').value;
      const comparteConfig = form.querySelector('#asesoria-compartir-config').checked;

      const errs = validarAsesoria({ mensaje });
      if (errs.length) {
        alert(errs.join('\\n'));
        return;
      }

      const est = form.querySelector('#estado-asesoria');
      est.textContent = 'Enviando solicitud...';

      try {
        let disenoCompartidoPayload = null;
        if (disenoId && comparteConfig) {
          const dLocal = disenos.find((x) => x.id === disenoId);
          if (dLocal) {
            disenoCompartidoPayload = {
              nombre: dLocal.nombre,
              frente: dLocal.frente,
              ficha: dLocal.ficha,
              config: dLocal.config
            };
          }
        }

        await nube.crear('solicitudes', {
          tipo: 'asesoria',
          mensaje: mensaje.trim(),
          diseno_compartido: disenoCompartidoPayload ? JSON.stringify(disenoCompartidoPayload) : '',
          estado: 'pendiente'
        });

        est.textContent = '¡Solicitud enviada con éxito! Nos pondremos en contacto contigo a la brevedad.';
        form.querySelector('#asesoria-msg').value = '';
      } catch (e) {
        est.textContent = `Error al enviar: ${e.message}`;
      }
    };

    raiz.appendChild(form);
  }
};
