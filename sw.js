const CACHE = 'sosmin-voladura-v8';

const ARCHIVOS = [
  './',
  './index.html',
  './css/app.css',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './src/ui/app.js',
  './src/ui/editor.js',
  './src/ui/ficha.js',
  './src/ui/seccion.js',
  './src/ui/config-editor.js',
  './src/ui/real.js',
  './src/ui/seguridad.js',
  './src/ui/cuenta.js',
  './src/ui/mina.js',
  './src/ui/nube.js',
  './src/ui/asesoria.js',
  './src/ui/donaciones.js',
  './src/ui/privacidad.js',
  './src/config/defaults.js',
  './src/config/nube.js',
  './src/config/donaciones.js',
  './src/io/nube.js',
  './src/io/mapeo.js',
  './src/io/conflictos.js',
  './src/calc/util.js',
  './src/calc/roca.js',
  './src/calc/malla.js',
  './src/calc/carga.js',
  './src/calc/vibracion.js',
  './src/calc/fragmentacion.js',
  './src/calc/costo.js',
  './src/calc/prediccion.js',
  './src/io/storage.js',
  './src/io/csv.js',
  './src/io/pdf.js',
  './src/io/config-io.js'
];

self.addEventListener('install', (evento) => {
  evento.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      // Tolerante: si un archivo falla, el resto igual queda disponible.
      await Promise.allSettled(
        ARCHIVOS.map((url) => cache.add(new Request(url, { cache: 'reload' })))
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (evento) => {
  evento.waitUntil(
    caches.keys()
      .then((claves) => Promise.all(claves.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function guardarEnCache(request, resp) {
  // Solo se guardan respuestas válidas: nunca cachear una página de error.
  if (!resp || !resp.ok) return;
  const copia = resp.clone();
  caches.open(CACHE).then((c) => c.put(request, copia)).catch(() => {});
}

self.addEventListener('fetch', (evento) => {
  if (evento.request.method !== 'GET') return;

  // Navegación: red primero, caché como respaldo (permite actualizar en línea).
  if (evento.request.mode === 'navigate') {
    evento.respondWith(
      fetch(evento.request)
        .then((resp) => {
          if (resp.ok) {
            const copia = resp.clone();
            caches.open(CACHE).then((c) => c.put('./index.html', copia)).catch(() => {});
          }
          return resp;
        })
        .catch(() => caches.match('./index.html').then((r) => r || caches.match('./')))
    );
    return;
  }

  // Recursos: caché primero y refresco en segundo plano.
  evento.respondWith(
    caches.match(evento.request).then((cacheado) => {
      const red = fetch(evento.request)
        .then((resp) => {
          guardarEnCache(evento.request, resp);
          return resp;
        })
        .catch(() => cacheado || Response.error());
      return cacheado || red;
    })
  );
});
