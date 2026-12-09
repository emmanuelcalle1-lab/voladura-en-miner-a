import { esc } from './seguridad.js';

export const PrivacidadUI = {
  montar(raiz, { nube, alCambiarSesion }) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Privacidad y datos';
    raiz.appendChild(h);

    const ses = nube.sesionActual();
    const div = document.createElement('div');
    div.className = 'grid-campos';

    div.innerHTML = `
      <p>En SOSMIN tus datos técnicos te pertenecen. Los cálculos se realizan en tu propio dispositivo.</p>
      <p>Si creas una cuenta opcional, guardamos tus diseños y disparos en la nube únicamente para que puedas restaurarlos y solicitar asesoría técnica.</p>
      <h3>Exportar tus datos locales</h3>
      <p class=\"nota\">Puedes descargar una copia íntegra en JSON de todos tus diseños y registros locales en cualquier momento.</p>
      <div class=\"grupo-botones\">
        <button type=\"button\" id=\"btn-exportar-json\" class=\"secundario\">Exportar JSON local</button>
      </div>
      ${
        ses
          ? `
        <h3 class=\"peligro\">Zona de cuenta</h3>
        <p class=\"nota\">Eliminar tu cuenta borrará permanentemente tus datos en la nube (diseños, disparos, faenas y solicitudes).</p>
        <div class=\"grupo-botones\">
          <button type=\"button\" id=\"btn-borrar-cuenta\" class=\"peligro\">Eliminar mi cuenta y datos en la nube</button>
        </div>
      `
          : ''
      }
    `;

    div.querySelector('#btn-exportar-json').onclick = () => {
      try {
        const datos = {
          version: '1.0',
          fecha: new Date().toISOString(),
          disparos: JSON.parse(localStorage.getItem('sosmin.reales') || '[]'),
          disenos: JSON.parse(localStorage.getItem('sosmin.disenos') || '[]'),
          mina: JSON.parse(localStorage.getItem('sosmin.mina') || '{}')
        };
        const blob = new Blob([JSON.stringify(datos, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `sosmin-exportacion-${new Date().toISOString().slice(0, 10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
      } catch (e) {
        alert(`Error al exportar: ${e.message}`);
      }
    };

    if (ses) {
      div.querySelector('#btn-borrar-cuenta').onclick = async () => {
        const conf = confirm(
          '¿Estás seguro de que deseas eliminar tu cuenta SOSMIN? Esta acción borrará todos tus datos en el servidor y no se puede deshacer.'
        );
        if (!conf) return;
        try {
          await nube.borrarCuenta();
          if (typeof alCambiarSesion === 'function') alCambiarSesion(null);
          alert('Tu cuenta y datos asociados en la nube han sido eliminados.');
          location.reload();
        } catch (e) {
          alert(`Error al eliminar cuenta: ${e.message}`);
        }
      };
    }

    raiz.appendChild(div);
  }
};
