# SOSMIN · Cuentas opcionales y nube con PocketBase — Diseño

Fecha: 2026-12-09
Autor: Alejandro · SOSMIN Sostenibilidad Minera
Estado: borrador para revisión y aprobación

---

## 1. Intención y porqué

La app de voladura ya funciona y calcula sin internet. Lo que falta es que el
minero pueda **guardar su mina y sus diseños en la nube**, y que SOSMIN pueda
**recibir solicitudes de asesoría** de quienes quieran ayuda. El acceso a la
información sigue siendo libre; la cuenta es un servicio adicional, no un
peaje.

El modelo se sostiene con **donaciones** y con la **consultoría** que nace de
quienes piden ayuda. Por eso la cuenta debe ser **opcional**, transparente y
barata de operar: un servidor propio con software open source, sin cobro por
usuario.

## 2. Lo que pidió el usuario (en sus palabras)

- «Que sea opcional, pero que exista un sistema de registro por lo menos
  alternativo que indique que si se registra se podrá dar asesoría completa.»
- «Que se almacene en el servidor toda la información de los que ingresan a
  crear la mina gratis; esa información me servirá para ofrecerles servicios
  en la consultora.»
- «Que exista una opción de donaciones para seguir autogestionándonos y seguir
  aportando de manera libre y universal la información a todo el sector
  minero.»
- «PocketBase suena bien.»

Queda **fuera de alcance** la biblioteca de libros comerciales. Solo se
contemplarán documentos propios, de dominio público o con licencia que permita
distribuirlos.

## 3. Objetivos

1. **Cuenta opcional**: la app sigue funcionando sin registro y sin internet.
2. **Respaldo en la nube**: guardar mina, diseños, configuración y disparos
   reales, y recuperarlos en otro dispositivo.
3. **Asesoría**: un usuario registrado puede enviar una solicitud; SOSMIN la ve
   en un panel y la contacta.
4. **Donaciones**: enlaces visibles y transparentes, sin guardar datos de pago.
5. **Bajo costo**: software open source, un servidor pequeño, sin cobro por
   registro.
6. **Privacidad por diseño**: consentimiento explícito, datos mínimos,
   exportación y borrado de cuenta.

## 4. No-objetivos (fase 1)

- Biblioteca de libros comerciales o material sin licencia.
- Sincronización automática bidireccional en tiempo real (fase 2).
- Google OAuth, equipos multiusuario y roles avanzados (fase 2).
- Pagos dentro de la app; las donaciones se hacen en una plataforma externa.
- Notificaciones por correo automatizadas (fase 2; en fase 1 el panel basta).
- Aplicación móvil nativa; se mantiene la PWA.

## 5. Anti-objetivos (esto sería un fracaso)

- Obligar a registrarse para calcular.
- Vender o compartir datos personales sin consentimiento.
- Exponer la Mac o el puerto 5432 a internet.
- Un servidor que se cae y pierde los diseños por no tener respaldos.
- Cobrar por registro o depender de un servicio que cobre por usuario.
- Prometer «asesoría completa gratis e ilimitada» y no poder sostenerla.

## 6. Restricciones

- **Legal**: Ley Orgánica de Protección de Datos Personales (Ecuador); GDPR si
  se atiende a otros países. Consentimiento informado y finalidad clara.
- **Técnica**: la app debe seguir funcionando offline; la nube es opcional.
- **Operativa**: una sola persona mantiene el sistema; debe ser simple.
- **Económica**: servidor de 5–8 USD/mes como máximo; donaciones lo cubren.
- **De confianza**: el minero debe poder usar la app sin cuenta y borrar la
  suya cuando quiera.

## 7. Enfoques considerados

| Enfoque | Qué es | Trade-off | Veredicto |
|---|---|---|---|
| **A. PocketBase** | Un binario con cuentas, SQLite, archivos y panel admin | No usa PostgreSQL; SQLite para todo | **Elegido** |
| B. Supabase self-hosted | Postgres + auth + storage en Docker | Usa PostgreSQL, pero ~4 GB RAM y más mantenimiento | Descartado para v1 |
| C. Backend propio (Fastify + Postgres) | Control total con la base ya instalada | Hay que escribir y mantener la seguridad | Fase 2 si hace falta |
| D. Formulario + correo | Sin cuentas reales | No hay respaldo ni biblioteca protegida | Descartado |

**Elegido: A.** Porque entrega cuentas, base de datos, archivos y panel en un
solo programa, con respaldo de un archivo y consumo mínimo. PostgreSQL queda
para GIS y análisis, no para este servicio.

### 7.1 Decisión de despliegue

PocketBase sirve **la app estática y la API en el mismo origen**:

- `pb_public/` contiene la PWA (HTML, CSS, JS, iconos).
- La API vive en `/api/`.
- No hay CORS ni cookies de terceros.
- Caddy pone HTTPS delante.

Esto evita mantener dos servidores y simplifica la seguridad.

## 8. Arquitectura

```
Teléfono / PC
   │ HTTPS
   ▼
Caddy (Let's Encrypt)
   │ reverse proxy 127.0.0.1:8090
   ▼
PocketBase
   ├── pb_public/   → PWA (offline vía service worker)
   ├── /api/        → cuentas, minas, diseños, disparos, solicitudes
   └── pb_data/     → SQLite + archivos + respaldos
```

- **Offline**: la app calcula con el motor local; el service worker cachea la
  interfaz. La nube solo se usa al guardar o recuperar.
- **En línea**: el usuario inicia sesión y sube o baja sus datos manualmente.
- **Mismo origen**: la sesión de PocketBase se guarda como cookie/token del
  propio dominio; no hay claves secretas en el frontend.

## 9. Modelo de datos

### `users` (colección de autenticación)

| Campo | Tipo | Notas |
|---|---|---|
| email | email | único, obligatorio |
| password | password | mínimo 8 caracteres |
| verified | bool | verificación por correo |
| nombre | text | obligatorio |
| pais | text | obligatorio |
| empresa | text | opcional |
| telefono | text | opcional |
| acepta_privacidad | bool | obligatorio, con fecha |
| acepta_contacto | bool | opcional, por defecto no |

`acepta_benchmark` **no existe en fase 1**: pedir consentimiento para un uso que
todavía no se implementa es una mala práctica legal. Se añadirá cuando el
benchmark exista (fase 2), con su propio texto.

### `minas`

| Campo | Tipo | Notas |
|---|---|---|
| user | relation → users | obligatorio, borrado en cascada |
| nombre | text | obligatorio |
| pais / region | text | |
| tipo | select | subterránea, cielo abierto, mixta |
| mineral | text | |
| capacidad_tpd | number | opcional |
| notas | text | |

**Qué es una mina aquí**: una agrupación con nombre (p. ej. «Mina La Esperanza»)
a la que se pueden asociar diseños y disparos. **No es obligatoria y no bloquea
nada**: la app sigue calculando sin mina. Aparece como una ficha «Mi mina» que
el usuario puede llenar cuando quiera, y se ofrece al guardar por primera vez en
la nube. Los diseños que ya existen en el dispositivo se suben sin mina y se
pueden asignar después.

### `disenos`

| Campo | Tipo | Notas |
|---|---|---|
| user | relation → users | obligatorio, cascada |
| mina | relation → minas | opcional |
| nombre / frente | text | |
| local_id | text | id del diseño en el dispositivo |
| estado_json | json | entrada completa del editor |
| ficha_json | json | resultado calculado al guardar |
| config_json | json | **copia de la configuración usada** (zonas, explosivos, precios, umbrales) |
| version | number | |
| actualizado | date | para detectar conflictos entre dispositivos |

`config_json` es obligatorio: sin él, al restaurar un diseño en otro dispositivo
la ficha guardada no se podría reproducir, porque los precios y explosivos
pudieron cambiar. La configuración del usuario sigue existiendo aparte como
preferencia actual; la del diseño es una **foto histórica**.

### `disparos`

| Campo | Tipo | Notas |
|---|---|---|
| user / mina / diseno | relations | diseno opcional |
| fecha | date | |
| kg_real / usd_real / avance_real | number | |
| ppv_real / dist_ppv | number | opcional |
| x50_real | number | opcional |
| sobrexcavacion_real | number | opcional |
| observacion | text | |

### `configuraciones`

| Campo | Tipo | Notas |
|---|---|---|
| user | relation → users | único por usuario |
| datos | json | zonas, explosivos, precios, umbrales |
| updated | date | |

### `solicitudes`

| Campo | Tipo | Notas |
|---|---|---|
| user | relation → users | **obligatorio**: para pedir asesoría hay que tener cuenta |
| nombre / email | text | precargados desde el perfil |
| mina | relation → minas | opcional |
| diseno_compartido | relation → disenos | **opcional y explícito**: el diseño que el usuario autoriza revisar |
| tipo | select | asesoría, donación, otro |
| mensaje | text | obligatorio |
| urgencia | select | baja, media, alta |
| estado | select | nuevo, contactado, cerrado |
| created | date | automático |

**Consentimiento de lectura técnica**: SOSMIN no puede leer los diseños de un
usuario solo porque existan en el servidor. Para revisar un diseño, el usuario
debe **elegirlo explícitamente** al enviar la solicitud. El panel muestra ese
diseño únicamente mientras la solicitud esté abierta. Esto es lo que hace
verdadera la frase «no se ceden datos a terceros».

### `documentos` (fase 2)

| Campo | Tipo | Notas |
|---|---|---|
| titulo / categoria / descripcion | text | |
| archivo | file | protegido |
| nivel | select | público, registrado |
| licencia / fuente_url | text | obligatorio para material ajeno |

## 10. Reglas de acceso

- **Registro**: público (`create` en `users`).
- **Cada usuario** solo puede ver, crear, editar y borrar sus propias `minas`,
  `disenos`, `disparos` y `configuraciones`.
  Regla: `user = @request.auth.id`.
- **Solicitudes**: el usuario crea y ve las suyas; el administrador ve todas
  desde el panel de PocketBase (los superusuarios saltan las reglas). El
  administrador **solo** abre un diseño si viene enlazado en una solicitud
  abierta.
- **Documentos**: lectura pública solo si `nivel = "publico"`; lectura de
  registrados si hay sesión; escritura solo administrador.
- **Archivos**: protegidos por las mismas reglas; nunca URLs públicas
  adivinables.
- **Borrado de cuenta**: el usuario se elimina y con él, por cascada, sus
  minas, diseños, disparos, configuración y solicitudes (incluido el mensaje).
  Antes de borrar se pide confirmación escribiendo el correo.

## 11. Flujos de usuario

### 11.1 Sin cuenta (por defecto)

1. Abre la app.
2. Calcula, edita y guarda en el dispositivo como hoy.
3. Ve un aviso discreto: «Crea una cuenta si quieres respaldar en la nube y
   pedir asesoría».

### 11.2 Registro

1. Nombre, correo, contraseña, país.
2. Acepta política de privacidad y términos (obligatorio).
3. Dos casillas separadas: «pueden contactarme para asesoría» y «usar mis datos
   de forma anónima para mejorar la app» (ambas opcionales).
4. Verificación por correo (si el SMTP está configurado).
5. Queda creada la cuenta; la app sigue funcionando igual.

### 11.3 Respaldo en la nube

1. Con sesión iniciada, botón **Guardar en la nube**.
2. Se sube el estado actual, la ficha y una copia de la configuración usada; se
   actualiza si ya existía (`local_id`) y se guarda la fecha `actualizado`.
3. **Mis diseños** lista lo guardado; se puede restaurar en otro dispositivo.
4. En fase 1 no hay sincronización automática: el usuario decide cuándo subir y
   cuándo bajar.

#### Regla de restauración (no perder trabajo)

Al bajar un diseño que ya existe en el dispositivo con el mismo `local_id`:

- Si el local **no ha cambiado** desde la última sincronización: se reemplaza
  sin preguntar.
- Si el local **sí cambió** o no se sabe: la app pregunta
  **«Ya tienes este diseño en este dispositivo: reemplazar o guardar como
  copia»**. Nunca sobrescribe en silencio.
- «Guardar como copia» crea un `local_id` nuevo y conserva ambos.

Si el mismo diseño se subió desde dos dispositivos, gana el que tenga
`actualizado` más reciente, pero **el anterior no se borra**: queda como copia
en el servidor. Es la política más simple que garantiza que nada se pierda; la
resolución fina de conflictos es fase 2.

### 11.4 Asesoría

1. El usuario registrado abre **Solicitar asesoría**.
2. Describe la mina, el problema y la urgencia.
3. Puede marcar **«Compartir este diseño con SOSMIN para que lo revise»** y
   elegir uno de sus diseños guardados. Sin marcar, el mensaje basta.
4. Se crea una `solicitud` visible en el panel de SOSMIN.
5. SOSMIN contacta por el correo o teléfono indicado y cambia el estado.

### 11.5 Donaciones

1. Sección **Apoyar el proyecto** con enlaces a Ko-fi, PayPal o Stripe Payment
   Link.
2. Se explica en qué se usa el dinero: servidor, dominio, respaldos, tiempo.
3. No se procesan tarjetas ni se guardan datos de pago en la app.

### 11.6 Borrar cuenta

1. Ajustes → **Borrar mi cuenta**.
2. Confirmación escribiendo el correo.
3. Se eliminan usuario, minas, diseños, disparos, configuración y solicitudes,
   incluido el texto del mensaje.
4. **Consecuencia comercial asumida**: si la solicitud se borra, ese contacto se
   pierde. Por eso se avisa antes de confirmar: «si tienes una asesoría en
   curso, escríbenos antes de borrar la cuenta».
5. No se conservan registros anónimos en fase 1 porque el benchmark aún no
   existe.

## 12. Privacidad, consentimiento y legal

- **Datos mínimos**: nombre, correo, país; empresa y teléfono opcionales.
- **Finalidad**: prestar el servicio de respaldo y responder solicitudes de
  asesoría. No se venden ni se ceden a terceros.
- **Consentimiento**: obligatorio para privacidad/términos; separado y
  revocable para contacto comercial. Compartir un diseño con SOSMIN es una
  acción aparte, por solicitud, nunca implícita en el registro.
- **Derechos**: acceso, exportación en JSON, rectificación y borrado.
- **Retención**: hasta que el usuario borre la cuenta; respaldos hasta 30 días.
- **Seguridad**: HTTPS, contraseñas cifradas por PocketBase, respaldos
  cifrados, acceso al panel restringido.
- **Descargo técnico**: las predicciones son indicativas y no sustituyen el
  criterio del ingeniero responsable.
- **Revisión legal**: este diseño no es asesoría jurídica; conviene que un
  abogado revise la política de privacidad antes de publicar.

## 13. Seguridad

- HTTPS obligatorio con Caddy y Let's Encrypt; redirección de HTTP a HTTPS.
- Panel de administración (`/_/`) protegido con contraseña fuerte y, si es
  posible, lista de IP o Cloudflare Access. Nunca credenciales por defecto.
- Límite de intentos y rate limiting de PocketBase/Caddy.
- Respaldos diarios de `pb_data` (SQLite + archivos), cifrados, fuera del
  servidor; prueba de restauración una vez al mes.
- Actualizaciones de PocketBase y del sistema operativo cada mes.
- Registro de errores y monitorización de disponibilidad gratuita.
- Sin claves secretas en el frontend; el cliente solo usa la API pública.
- El puerto de PostgreSQL (`5432`) sigue cerrado a internet.

## 14. Despliegue y operación

### Desarrollo (Mac)

```bash
# descargar PocketBase y ejecutarlo en local
./pocketbase serve --http=127.0.0.1:8090
```

La app se copia a `pb_public/` y se prueba en `http://127.0.0.1:8090/`.

### Producción

- **Servidor elegido: Oracle Cloud Always Free** (Ampere A1, arm64).
  - Capacidad típica del plan gratuito: hasta 4 OCPU y 24 GB de RAM en ARM,
    más almacenamiento de bloque; sobra para PocketBase con holgura.
  - **Letra pequeña que hay que asumir**:
    - Exige tarjeta para verificar identidad (no cobra si se queda en el plan
      gratuito, pero hay que vigilar que no se activen recursos de pago).
    - La aprobación de la cuenta puede tardar o ser rechazada.
    - Oracle puede reclamar instancias gratuitas que estén inactivas: hay que
      mantener el servicio en uso y **tener respaldos fuera del servidor**.
  - **Plan B**: si Oracle rechaza la cuenta o reclama la instancia, se migra al
    mismo diseño en un VPS de 5–6 USD/mes sin cambiar nada del código. El
    respaldo diario hace la mudanza trivial.
- Sistema: Ubuntu LTS arm64, 1–2 vCPU y 2 GB de RAM reservados a PocketBase.
- PocketBase como servicio `systemd` con reinicio automático.
- Caddy delante para HTTPS y compresión.
- Dominio o subdominio, por ejemplo `app.sosmin.ec`.
- Respaldos diarios a Backblaze B2 (10 GB gratis) o Cloudflare R2, **fuera de
  Oracle**.
- Monitor de disponibilidad gratuito (UptimeRobot o similar) que avise si el
  servidor se cae o lo reclaman.

### Actualizaciones

1. Descargar el binario nuevo.
2. Detener el servicio.
3. Reemplazar el binario y arrancar; las migraciones se aplican solas.
4. Verificar que la app y la API responden.

## 15. Costos

| Concepto | Costo estimado |
|---|---|
| Servidor | 0 USD (Oracle Free) o 5–6 USD/mes (VPS) |
| Dominio | 10–15 USD/año |
| SMTP | 0 USD en el plan gratuito de Brevo/Resend |
| Respaldos | 0 USD hasta 10 GB en Backblaze B2 |
| PocketBase | 0 USD |
| **Total** | **~5–8 USD/mes** |

No hay costo por registro: se paga el servidor, no cada cuenta. Las donaciones
cubren estos gastos.

## 16. Plan de fases

### Fase 1 — MVP de cuentas (este diseño)

**Alcance del respaldo**: diseños **con su foto de configuración**, la
configuración actual del usuario y los disparos reales. Los disparos se suben
con su `diseno_local_id`; si el diseño no está en la nube, el disparo se sube
igual y se muestra como «sin diseño asociado» (no se pierde ni se bloquea).

1. PocketBase local y esquema de colecciones.
2. Registro, login, recuperación de contraseña y cierre de sesión.
3. Consentimientos y páginas de privacidad/términos.
4. Ficha **Mi mina** (opcional) y asociación de diseños.
5. Guardar y restaurar diseños, configuración y disparos en la nube, con la
   regla de restauración de §11.3.
6. Solicitudes de asesoría visibles en el panel, con diseño compartido
   opcional.
7. Enlaces de donación y página de transparencia.
8. Exportar y borrar cuenta.
9. Despliegue con HTTPS, respaldos y prueba de restauración.
10. Pruebas de permisos y aceptación.

### Fase 2 — Después de validar

- Sincronización automática y resolución de conflictos.
- Google OAuth y notificaciones por correo.
- Biblioteca de documentos autorizados.
- Cuentas de equipo por mina y roles.
- Paneles de benchmark anónimo para el sector.

### 16.1 Estrategia de pruebas

- `npm test` **sigue siendo offline, sin red y sin dependencias**: el motor de
  cálculo y la lógica pura no se tocan. Al terminar la fase 1 deben seguir en
  verde los 67 tests actuales.
- Nueva suite `npm run test:nube` (fuera del flujo normal), que levanta un
  PocketBase local temporal, crea dos usuarios y comprueba por API que ninguno
  lee los datos del otro, que la restauración funciona y que el borrado en
  cascada elimina todo. Si PocketBase no está disponible, la suite se salta con
  un mensaje claro, no falla.
- Pruebas unitarias nuevas (sin red) de la lógica de mapeo estado↔nube y de la
  regla «reemplazar o guardar copia».
- Lista de verificación manual en navegador: registro, login, subir, restaurar
  en otro navegador, solicitud de asesoría, borrar cuenta, sin errores de
  consola.

## 17. Criterios de aceptación

- La app sin cuenta sigue funcionando igual y sin internet.
- Registro, login, logout y recuperación de contraseña funcionan.
- Un usuario no puede leer ni modificar datos de otro (probado por API).
- Un diseño guardado en la nube se recupera en otro navegador **con su ficha
  idéntica**, aunque la configuración actual haya cambiado.
- Restaurar un diseño modificado localmente **pregunta** antes de reemplazar.
- Un disparo sin diseño en la nube se sube y no se pierde.
- Una solicitud de asesoría aparece en el panel y se puede cambiar de estado.
- El panel solo muestra un diseño cuando el usuario lo compartió en la
  solicitud.
- Borrar la cuenta elimina sus datos y registros relacionados.
- La exportación de datos entrega un JSON legible.
- HTTPS activo, reinicio del servidor probado y restauración de respaldo
  verificada.
- Sin errores de consola en móvil ni en escritorio.

## 18. Decisiones pendientes del usuario

1. **Servidor**: **Oracle Cloud Always Free** (elegido el 2026-12-09). Si la
   cuenta es rechazada o la instancia es reclamada, se migra a un VPS de
   5–6 USD/mes sin cambios de código.
2. **Dominio o subdominio**: por ejemplo `app.sosmin.ec`.
3. **Donaciones**: Ko-fi, PayPal o Stripe; cuál está disponible en Ecuador.
4. **Alcance de la asesoría**: consulta inicial gratis y detalle pagado, o
   otra combinación.

### 18.1 Resueltas en esta revisión

| Pregunta | Decisión |
|---|---|
| Verificación y recuperación por correo | **Sí desde el día uno**, con SMTP gratuito (Brevo o Resend). Sin correo no hay restablecimiento de contraseña. La verificación **no bloquea calcular ni guardar**; solo se pide para enviar una solicitud de asesoría (frena el spam del registro público). |
| Solicitudes sin cuenta | **No.** Para pedir asesoría hay que registrarse. Es el embudo que sostiene la consultoría y evita formularios anónimos con spam. |
| ¿SOSMIN ve los diseños? | **Solo si el usuario los comparte explícitamente** en la solicitud. |
| ¿Mina obligatoria? | **No.** Ficha opcional «Mi mina». |
| ¿Qué se respalda? | Diseños (con foto de configuración), configuración actual y disparos. |
| Conflictos al restaurar | Preguntar «reemplazar o guardar copia»; nunca sobrescribir en silencio. |
| ¿Se borran las solicitudes al borrar la cuenta? | Sí, con aviso previo. |
| Consentimiento de benchmark | Se elimina de fase 1; no se pide consentimiento para algo que no existe. |

## 19. Lo que queda al constructor

- Migraciones y reglas exactas de PocketBase.
- Capa de API en el frontend (fetch, sin dependencias si es posible).
- Pantallas de cuenta, nube, mi mina, asesoría, donaciones y privacidad.
- Mapeo entre el estado local y `estado_json`/`ficha_json`/`config_json`.
- Pruebas de permisos, respaldo y restauración.
- Scripts de despliegue, respaldo y actualización.

---

## Anexo A — Relación con la app actual

- El motor de cálculo, la ficha, la sección 2D y el diseño vs real **no se
  tocan**.
- Se añade una capa opcional de cuenta y nube alrededor.
- Los 67 tests actuales deben seguir en verde.
- La app se sirve desde `pb_public/` en producción, pero sigue siendo la misma
  PWA offline.
