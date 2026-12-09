import { DONACIONES_URL } from '../config/donaciones.js';

export const DonacionesUI = {
  montar(raiz) {
    raiz.innerHTML = '';
    const h = document.createElement('h2');
    h.textContent = 'Apoyar el proyecto SOSMIN';
    raiz.appendChild(h);

    const div = document.createElement('div');
    div.className = 'grid-campos';

    if (!DONACIONES_URL) {
      div.innerHTML = `
        <p>Estamos habilitando las plataformas de donación (Ko-fi y PayPal). Escríbenos a través de la pestaña <strong>Asesoría</strong> si quieres apoyar el desarrollo de herramientas libres para la minería.</p>
        <p class=\"nota\">Tu aporte ayuda a cubrir servidores, respaldos y tiempo de mantenimiento. La aplicación y las guías técnicas siguen y seguirán siendo 100% gratuitas y abiertas.</p>
      `;
    } else {
      div.innerHTML = `
        <p>SOSMIN es un proyecto independiente y de código abierto para optimizar la perforación y voladura en la minería latinoamericana.</p>
        <p>Tu contribución voluntaria nos permite mantener el servidor, los respaldos y continuar publicando código y guías técnicas libres para el sector.</p>
        <div class=\"grupo-botones\">
          <a href=\"${DONACIONES_URL}\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"primario btn-enlace\">Apoyar con donación</a>
        </div>
        <p class=\"nota\">La aplicación, el cálculo y la base de conocimientos siguen siendo completamente gratuitos para todos los usuarios.</p>
      `;
    }

    raiz.appendChild(div);
  }
};
