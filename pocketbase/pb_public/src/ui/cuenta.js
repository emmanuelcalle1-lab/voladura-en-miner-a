import { esc } from './seguridad.js';

export function validarRegistro(datos) {
  const errs = [];
  if (!datos.nombre || !datos.nombre.trim()) errs.push('El nombre es obligatorio.');
  if (!datos.email || !datos.email.includes('@') || !datos.email.includes('.')) errs.push('El correo electrónico no es válido.');
  if (!datos.password || datos.password.length < 8) errs.push('La contraseña debe tener al menos 8 caracteres.');
  if (!datos.pais || !datos.pais.trim()) errs.push('El país es obligatorio.');
  if (!datos.aceptaPrivacidad) errs.push('Debes aceptar la política de privacidad y términos.');
  return errs;
}

export const CuentaUI = {
  montar(raiz, { nube, alCambiarSesion, alNavegar }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Cuenta SOSMIN';
    raiz.appendChild(h);

    const ses = nube.sesionActual();
    if (ses) {
      const div = document.createElement('div');
      div.className = 'panel-cuenta';
      div.innerHTML = `
        <p>Sesión iniciada como <strong>${esc(ses.usuario.email)}</strong> (${esc(ses.usuario.nombre || 'Minero')}).</p>
        <p>País: ${esc(ses.usuario.pais || '—')} ${ses.usuario.verified ? '· Verificado ✅' : '· Correo no verificado ⚠️'}</p>
        <div class="grupo-botones">
          <button type="button" id="btn-salir" class="secundario">Cerrar sesión</button>
        </div>
      `;
      div.querySelector('#btn-salir').onclick = () => {
        nube.salir();
        if (typeof alCambiarSesion === 'function') alCambiarSesion(null);
        this.montar(raiz, { nube, alCambiarSesion, alNavegar });
      };
      raiz.appendChild(div);
      return;
    }

    const tabsNav = document.createElement('div');
    tabsNav.className = 'tabs-sub';
    tabsNav.innerHTML = `
      <button type="button" class="tab-sub activo" data-tab="login">Iniciar sesión</button>
      <button type="button" class="tab-sub" data-tab="registro">Crear cuenta</button>
      <button type="button" class="tab-sub" data-tab="recuperar">Recuperar contraseña</button>
    `;
    raiz.appendChild(tabsNav);

    const contenedorForm = document.createElement('div');
    contenedorForm.className = 'contenedor-form';
    raiz.appendChild(contenedorForm);

    const mostrarForm = (tipo) => {
      contenedorForm.innerHTML = '';
      tabsNav.querySelectorAll('button').forEach((b) => {
        b.classList.toggle('activo', b.dataset.tab === tipo);
      });

      if (tipo === 'login') {
        const form = document.createElement('fieldset');
        form.innerHTML = '<legend>Iniciar sesión en la nube</legend>';
        form.className = 'grid-campos';
        form.innerHTML = `
          <label class="campo"><span>Correo electrónico</span><input type="email" id="log-email" required></label>
          <label class="campo"><span>Contraseña</span><input type="password" id="log-pass" required></label>
          <div class="grupo-botones">
            <button type="button" id="btn-log" class="primario">Entrar</button>
          </div>
          <p class="nota">¿No tienes cuenta? <a href="#" id="link-reg">Créala gratis aquí</a>.</p>
        `;
        form.querySelector('#link-reg').onclick = (e) => { e.preventDefault(); mostrarForm('registro'); };
        form.querySelector('#btn-log').onclick = async () => {
          const email = form.querySelector('#log-email').value.trim();
          const password = form.querySelector('#log-pass').value;
          try {
            await nube.entrar({ email, password });
            if (typeof alCambiarSesion === 'function') alCambiarSesion(nube.sesionActual());
            this.montar(raiz, { nube, alCambiarSesion, alNavegar });
          } catch (e) {
            alert(e.message);
          }
        };
        contenedorForm.appendChild(form);
      } else if (tipo === 'registro') {
        const form = document.createElement('fieldset');
        form.innerHTML = '<legend>Crear cuenta gratis (opcional)</legend>';
        form.className = 'grid-campos';
        form.innerHTML = `
          <label class="campo"><span>Nombre y apellido</span><input type="text" id="reg-nombre" required></label>
          <label class="campo"><span>Correo electrónico</span><input type="email" id="reg-email" required></label>
          <label class="campo"><span>Contraseña (mín. 8 caracteres)</span><input type="password" id="reg-pass" required></label>
          <label class="campo"><span>País</span><input type="text" id="reg-pais" value="Ecuador" required></label>
          <label class="campo"><span>Empresa / Mina (opcional)</span><input type="text" id="reg-empresa"></label>
          <label class="campo"><span>Teléfono / WhatsApp (opcional)</span><input type="text" id="reg-tel"></label>
          <label class="campo check">
            <input type="checkbox" id="reg-priv">
            <span>Acepto la <a href="#privacidad" id="link-priv">política de privacidad y términos</a>.</span>
          </label>
          <label class="campo check">
            <input type="checkbox" id="reg-contacto">
            <span>Doy consentimiento para que SOSMIN me contacte para ofrecer asesoría técnica.</span>
          </label>
          <div class="grupo-botones">
            <button type="button" id="btn-reg" class="primario">Registrarse</button>
          </div>
          <p class="nota">¿Ya tienes cuenta? <a href="#" id="link-log">Inicia sesión</a>.</p>
        `;
        form.querySelector('#link-log').onclick = (e) => { e.preventDefault(); mostrarForm('login'); };
        if (typeof alNavegar === 'function') {
          form.querySelector('#link-priv').onclick = (e) => { e.preventDefault(); alNavegar('privacidad'); };
        }
        form.querySelector('#btn-reg').onclick = async () => {
          const datos = {
            nombre: form.querySelector('#reg-nombre').value,
            email: form.querySelector('#reg-email').value,
            password: form.querySelector('#reg-pass').value,
            pais: form.querySelector('#reg-pais').value,
            empresa: form.querySelector('#reg-empresa').value,
            telefono: form.querySelector('#reg-tel').value,
            acepta_privacidad: form.querySelector('#reg-priv').checked,
            acepta_contacto: form.querySelector('#reg-contacto').checked
          };
          const errs = validarRegistro(datos);
          if (errs.length) {
            alert(errs.join('\n'));
            return;
          }
          try {
            await nube.registrar(datos);
            alert('¡Cuenta creada e iniciada con éxito! Revisa tu correo para verificarlo si deseas.');
            if (typeof alCambiarSesion === 'function') alCambiarSesion(nube.sesionActual());
            this.montar(raiz, { nube, alCambiarSesion, alNavegar });
          } catch (e) {
            alert(e.message);
          }
        };
        contenedorForm.appendChild(form);
      } else if (tipo === 'recuperar') {
        const form = document.createElement('fieldset');
        form.innerHTML = '<legend>Recuperar contraseña</legend>';
        form.className = 'grid-campos';
        form.innerHTML = `
          <label class="campo"><span>Correo electrónico</span><input type="email" id="rec-email" required></label>
          <div class="grupo-botones">
            <button type="button" id="btn-rec" class="primario">Enviar enlace de restablecimiento</button>
          </div>
          <p class="nota"><a href="#" id="link-log2">Volver al inicio de sesión</a>.</p>
        `;
        form.querySelector('#link-log2').onclick = (e) => { e.preventDefault(); mostrarForm('login'); };
        form.querySelector('#btn-rec').onclick = async () => {
          const email = form.querySelector('#rec-email').value.trim();
          if (!email) { alert('Introduce tu correo.'); return; }
          try {
            await nube.recuperar(email);
            alert('Si el correo existe, se ha enviado un enlace para restablecer la contraseña.');
            mostrarForm('login');
          } catch (e) {
            alert(e.message);
          }
        };
        contenedorForm.appendChild(form);
      }
    };

    mostrarForm('login');
  }
};
