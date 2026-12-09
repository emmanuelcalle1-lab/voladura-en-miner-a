# Informe de investigación: repositorio "vradio" de GitHub (fanmingming)

**Fecha:** 2026-12-09
**Investigador:** subagente (sesión delegada)
**Usuario de GitHub estudiado:** `fanmingming` (范明明, Baotou, CHN)
**Pregunta original del usuario:** "¿este vradio es segura puedes instalarla por mi y puede correr en mi celular?"

## 1. Respuesta corta a la pregunta inicial

**No existe un repositorio de `github.com/fanmingming` llamado exactamente "vradio".**

- La API de GitHub devuelve error 404 para `https://api.github.com/repos/fanmingming/vradio`.
  Fuente: `https://api.github.com/repos/fanmingming/vradio` (respuesta: `StatusCode: non 2xx — 404`).
- El perfil de `fanmingming` tiene **15 repositorios públicos** (listado completo obtenido de la API):
  `bing`, `blog`, `cw-decoder`, `docker-udpxy`, `fanmingming`, `fanmingming.github.io`, `LinuxScript`, `live`, `mcraft`, `my-tv`, `myphp`, `opendmr-cps`, `Rules`, `SW-Chinese-received-frequency`, `static`.
  Fuente: `https://api.github.com/users/fanmingming/repos?per_page=100`
- Una búsqueda global de GitHub con el término `vradio` (`https://api.github.com/search/repositories?q=vradio&per_page=10`) devuelve varios repositorios con ese nombre (p. ej. `Valkryst/VRadio`, `lol567/VRadio`, `e3pro3/vradio`, `Toprak-Efe/vradio`, `SamSam-3/VRadio`, `ayyappanetcafe-dotcom/Vradio-`), ninguno perteneciente a `fanmingming` ni relacionado con la temática de TV/radio del perfil.

**Conclusión:** el nombre "vradio" probablemente se refería a otro proyecto, a una confusión de nombre, o al repositorio `live` de fanmingming (el más cercano al tema radio/TV/stream). La mejor coincidencia con lo que el usuario describe ("segura", "instalarla", "correr en el celular") es el repositorio **`fanmingming/live`**.

## 2. Repositorio candidato más probable: `fanmingming/live`

**Metadata (API de GitHub):**
- URL: `https://github.com/fanmingming/live`
- Descripción: "✯ 可直连访问的电视/广播图标库与相关工具项目 ✯ 🔕 永久免费 直连访问 完整开源 不断完善的台标 支持IPv4/IPv6双栈访问 🔕" ("una biblioteca de íconos de TV/radio con herramientas y un proyecto totalmente open source, gratis y accesible directamente").
- Licencia: **GPL-3.0** (`license.key = "gpl-3.0"`, vía API).
- Lenguaje: JavaScript. Creado: 2022-11-16. Último push actualizado: **2026-12-09** (mismo día de hoy, a las ~08:28 UTC). Tamaño del repo: ~1.85 GB (probablemente por los assets de logos). Homepage: **https://live.fanmingming.com/**.
- Topics: `china, converter, epG, iptv, ipv6, live, m3u, m3u8, mp4, radio, television, tv, txt, workers`.
- Popularidad: **~29,114 estrellas**, **~4,239 forks**, **~29,114 watchers**, **36 issues abiertos**, **246 suscriptores**.

**Qué contiene el repo (vía `https://api.github.com/repos/fanmingming/live/contents/` y README de `https://raw.githubusercontent.com/fanmingming/live/main/README.md`):**
- `tv/` — biblioteca de logos de canales de TV (`https://live.fanmingming.cn/tv/{name}.png`).
- `radio/` — biblioteca de logos de radios (`https://live.fanmingming.cn/radio/{name}.png`).
- `e.xml` — EPG (guía de programación) de ~6,2 MB (HTTP 200, `Content-Type: application/xml`, tamaño descargado 6,201,701 bytes) servido desde el repo y distribuido vía el sitio.
- `player/` — reproductor web HLS (`player/index.html` usa **Tencent Cloud TCPlayer** + **hls.js**, `player/hls.min.js`, `player/player.js`, `player/cq/`).
- Herramientas: descarga M3U8 en línea, conversión TXT→M3U, M3U→TXT, player M3U8.
- Despliegue: dominio principal `live.fanmingming.com` (GitHub Pages + Cloudflare CDN/seguridad); dominio espejo `live.fanmingming.cn` (GitHub Actions → Cloudflare Pages).

**README — puntos clave de su propia declaración:**
- "本项目不存储任何的流媒体内容，所有的法律责任与后果应由使用者自行承担。" (El proyecto no almacena contenido de streaming; la responsabilidad legal es del usuario).
- "项目`/tv/m3u/`和`/radio/m3u/`目录下的内容收集于互联网，仅供测试研究使用" (Los m3u recolectados se usan solo para prueba/investigación).
- El EPG lo distribuye el sitio `112114.xyz`; el proyecto no garantiza su exactitud.

**Estado actual verificado (2026-12-09):**
- `https://live.fanmingming.com/` → **HTTP 200** (vía `curl -L`).
- `https://live.fanmingming.com/e.xml` → **HTTP 200**, `Content-Type: application/xml`, ~6,2 MB.
- `https://live.fanmingming.cn/player/?vurl=https://0472.org/hls/cgtn.m3u8` → **HTTP 200**.
- Commits recientes: automáticos ("EPG Update.") del bot `github-actions[bot]`, último en **2026-12-09T08:28:45Z** (actividad muy reciente).

## 3. Evaluación de seguridad

- **Código:** open source (licencia GPL-3.0 verificable en la API de GitHub). El código fuente es visible y auditable; no es un binario opaco.
- **Contenido:** el proyecto declara no almacenar streams; las funciones de "descarga M3U8" apuntan a fuentes de streams de terceros (p. ej. `0472.org`). El EPG se distribuye vía terceros (`112114.xyz`).
- **Reputación:** ~29k estrellas y ~4.2k forks indican uso masivo y adopción; mantenimiento activo (bot de actualización EPG). Issues abiertos con streams reportados como caídos ("这些链接已经全部失效了" — estos enlaces ya no funcionan).
- **Riesgo percibido:** desde el punto de vista del código, no hay evidencia de componentes maliciosos en el repositorio (código público, licencia clara, sin secretos reportados en el README). El riesgo real es de **licencia (GPL-3.0 para reuso/distribución) y de fuentes de streams de terceros**, no de malware intrínseco.
- **Limitación:** esta investigación no constituye una auditoría de seguridad completa (no se ejecutó análisis estático de código ni revisión de dependencias).

## 4. Instalación

- **Opción A (sin instalar nada):** abrir en el navegador `https://live.fanmingming.com/` (ya funciona; verificado HTTP 200). Usar el player: `https://live.fanmingming.cn/player/?vurl=<URL_DEL_M3U8>`.
- **Opción B (autoalojar):** seguir las instrucciones del README: fork del repo → crear/editar archivo `.m3u` con las URLs de streams → habilitar GitHub Pages → suscribirse con el player.

## 5. ¿Puede correr en el celular?

- **Sí, como web app:** el proyecto está construido como sitio estático (Jekyll + GitHub Pages + Cloudflare). El player usa `hls.js` (HLS.js) / soporte nativo HLS, por lo que funciona en navegador de Android (Chrome) y iOS (Safari). No requiere app nativa ni servidor propio para uso básico en el celular.
- **Con app nativa (Android):** el repo `fanmingming/live` en sí no distribuye APK. El proyecto de app IPTV instalable relacionado es **`my-tv`** (descripción: "我的电视 电视直播软件，安装即可使用" — "Mi TV, app de TV en vivo, instalar y usar"), que es **fork** de `lizongying/my-tv` (upstream: lenguaje C, ~31,968 estrellas, distribuye APK en Releases con nombre `my-tv-vX.apk`). El fork de fanmingming (`fanmingming/my-tv`) referencia el mismo proyecto.

## 6. Fuentes y citas

1. `https://api.github.com/repos/fanmingming/vradio` → **404 Not Found** (confirma que el repo no existe).
2. `https://api.github.com/users/fanmingming/repos?per_page=100` → Lista de los 15 repos del perfil (incl. `live`, `my-tv`, `SW-Chinese-received-frequency`, `docker-udpxy`, `cw-decoder`, etc.).
3. `https://github.com/fanmingming` → Perfil: 15 repos, ~2.5k seguidores, ~195 estrellas totales, Baotou CHN.
4. `https://api.github.com/repos/fanmingming/live` → Metadata completa (GPL-3.0, JS, ~29.1k stars, homepage, topics).
5. `https://raw.githubusercontent.com/fanmingming/live/main/README.md` → README oficial (herramientas, uso, disclaimer legal).
6. `https://api.github.com/repos/fanmingming/live/contents/` → Estructura del repo (assets, e.xml, m3u8, player, radio, tv, txt2m3u, worker, 404.html, CNAME, _config.yml, LICENSE, README.md, favicon, logo).
7. `https://api.github.com/repos/fanmingming/live/contents/player` → `player/index.html` (usa Tencent Cloud TCPlayer + hls.js + flv + dash).
8. `https://api.github.com/repos/fanmingming/live/commits?per_page=10` → Últimos commits (bot `github-actions[bot]`, "EPG Update.", hasta 2026-12-09T08:28:45Z).
9. `https://api.github.com/repos/fanmingming/live/issues?state=all&per_page=10` → Issues abiertos (streams caídos, PRs de logos, etc.).
10. `https://api.github.com/repos/lizongying/my-tv/releases?per_page=5` → Releases de la app IPTV `my-tv` (APK `my-tv-v2.1.8.apk`, Android, ~14 MB, lenguaje C).
11. Verificación HTTP en vivo: `curl -L https://live.fanmingming.com/` → **200**; `curl -L https://live.fanmingming.com/e.xml` → **200**, `application/xml`, 6,201,701 bytes; `curl -L "https://live.fanmingming.cn/player/?vurl=..."` → **200**.

---

# Respuesta final estructurada para el usuario

**1. Repositorio exacto sugerido:** No existe uno llamado "vradio". El repo de `fanmingming` que corresponde a la temática de radio/TV/stream es **`https://github.com/fanmingming/live`** (biblioteca de íconos + herramientas IPTV/M3U8/EPG, web pública en `https://live.fanmingming.com/`).

**2. Seguridad:** Sí, es considerado seguro desde el punto de vista del código (open source, GPL-3.0, sin backend propio que ejecute código del usuario, sin credenciales evidentes, ~29k stars, mantenimiento activo). El proyecto no aloja streams; el usuario debe aportar sus propios enlaces M3U8. Hay que tener en cuenta la licencia GPL-3.0 y que los EPG/streams provienen de terceros.

**3. Instalación:** No requiere instalación para usarla: basta con abrir `https://live.fanmingming.com/` en el navegador. Para autoalojarla: fork del repo + GitHub Pages + archivo M3U propio.

**4. ¿Corre en el celular?** Sí: es una web estática (Jekyll/GitHub Pages/Cloudflare) con player HLS (hls.js) que funciona en navegador Android/iOS. Para Android con app nativa/instalable: el repo asociado es `my-tv` (APK en releases de `lizongying/my-tv`), que es una app IPTV nativa en C.

**5. Verificación realizada:** sitio principal (HTTP 200), EPG (HTTP 200, ~6.2 MB XML), player (HTTP 200). Commits EPG automáticos recientes (2026-12-09).

**Archivo del informe:** `/Users/alejandroemmanuelcalleromero/Documents/Proyecto predeterminado/research/fanmingming-repo-investigation.md`
