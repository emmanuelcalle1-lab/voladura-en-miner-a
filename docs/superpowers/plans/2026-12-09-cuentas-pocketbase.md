# Cuentas opcionales y nube con PocketBase — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Añadir a SOSMIN Voladura Pro cuentas opcionales, respaldo de diseños y disparos en la nube, solicitudes de asesoría y donaciones, usando un PocketBase propio, sin romper el funcionamiento offline.

**Architecture:** PocketBase sirve la PWA estática en `pb_public/` y la API en `/api/` bajo el mismo origen. El frontend sigue siendo HTML + CSS + JS ES modules sin framework ni dependencias; una capa nueva `src/io/nube.js` habla con la API usando `fetch` inyectable, y la interfaz gana pantallas de cuenta, mi mina, nube, asesoría y donaciones. El cálculo, la ficha y la sección 2D no se tocan.

**Tech Stack:** PocketBase (SQLite, auth y panel admin), Caddy para HTTPS, HTML/CSS/JS ES modules, `node:test` para pruebas.

**Spec:** `docs/superpowers/specs/2026-12-09-cuentas-pocketbase-design.md`

## Global Constraints

- La app **sin cuenta** debe seguir calculando y guardando igual, y funcionar sin internet.
- Los **67 tests actuales** de `npm test` deben seguir en verde en todo momento.
- `npm test` sigue siendo **offline, sin red y sin dependencias externas**.
- Cero dependencias npm nuevas en el frontend: solo `fetch` nativo.
- Todos los textos visibles al usuario van en **español**, con el tono actual de la app.
- Todo dato del usuario que se inserte en HTML pasa por `esc()` de `src/ui/seguridad.js`.
- Ningún secreto ni clave en el frontend; el cliente solo usa la API pública.
- Regla de acceso por colección: `user = @request.auth.id` (y en `create`, además `@request.auth.id != ""`).
- Nunca sobrescribir un diseño local en silencio al restaurar.
- Fechas en ISO 8601 (`new Date().toISOString()`).
- Los nombres de identificadores van en español, como el resto del código.

## Review Focus

Estas son las formas en que esta función puede fallar y lastimar a un minero; cada una tiene su prueba en la tarea que le corresponde.

1. **Sin red o con el servidor caído**: abrir la app y calcular debe funcionar; nada de esperas ni pantallas en blanco.
2. **Sesión caducada a mitad de uso**: un guardado en la nube falla con 401; la app debe avisar en español y conservar el trabajo local, sin bucle de reintentos.
3. **Restaurar un diseño que ya existe**: si el local cambió, no se puede sobrescribir sin preguntar.
4. **Diseño sin foto de configuración** (registro antiguo o corrupto): la app no debe romperse; avisa y muestra lo que hay.
5. **Disparo huérfano** (su diseño nunca se subió o se borró): se sube igual y se muestra como «sin diseño asociado».
6. **Texto del usuario con `<`, `>` o comillas** en nombre, mina o mensaje: debe mostrarse escapado, nunca ejecutarse (prueba en Task 8 y pintado con `textContent`; `test/seguridad.test.js` ya cubre `esc`).

---

### Task 1: PocketBase local y colección de usuarios

**Files:**
- Create: `scripts/pb-local.sh`
- Create: `docs/despliegue/pocketbase-local.md`

**Interfaces:**
- Produces: instancia de PocketBase en `http://127.0.0.1:8090` con la colección de autenticación `users` disponible en `/api/collections/users/auth-with-password`.

- [ ] **Step 1: Descargar PocketBase para macOS arm64**

Descargar el binario desde la página oficial de releases y descomprimirlo en `~/Documents/"Proyecto predeterminado"/pocketbase/` (fuera del repo de la app). Verificar que existe `pocketbase/pocketbase` y que responde:

```bash
cd ~/Documents/"Proyecto predeterminado"/pocketbase
./pocketbase --version
```

Esperado: imprime una versión (0.2x o superior).

- [ ] **Step 2: Crear el script de arranque local**

`scripts/pb-local.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
PB_DIR="${PB_DIR:-$HOME/Documents/Proyecto predeterminado/pocketbase}"
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
# pb_public es una copia generada de la app; no contiene datos ni trabajo del usuario.
rm -rf "$PB_DIR/pb_public"
mkdir -p "$PB_DIR/pb_public"
cp -R "$APP_DIR"/index.html "$APP_DIR"/manifest.webmanifest "$APP_DIR"/sw.js \
      "$APP_DIR"/css "$APP_DIR"/icons "$APP_DIR"/src "$PB_DIR/pb_public/"
exec "$PB_DIR/pocketbase" serve --http=127.0.0.1:8090 \
  --dir="$PB_DIR/pb_data" --publicDir="$PB_DIR/pb_public"
```

Hacerlo ejecutable con `chmod +x scripts/pb-local.sh`.

- [ ] **Step 3: Arrancar y comprobar**

```bash
./scripts/pb-local.sh
```

En otra terminal:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8090/api/health
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8090/
```

Esperado: `200` y `200`.

- [ ] **Step 4: Crear el superusuario del panel**

```bash
cd ~/Documents/"Proyecto predeterminado"/pocketbase
./pocketbase superuser upsert admin@sosmin.local 'CAMBIAR-ESTA-CLAVE'
```

Esperado: mensaje de superusuario creado o actualizado.

- [ ] **Step 5: Confirmar la colección `users`**

Abrir `http://127.0.0.1:8090/_/`, entrar con el superusuario y verificar que existe la colección de autenticación `users` con los campos `email`, `password` y `verified`. Añadir los campos de negocio con estos tipos: `nombre` (text, requerido), `pais` (text, requerido), `empresa` (text), `telefono` (text), `acepta_privacidad` (bool), `acepta_contacto` (bool).

- [ ] **Step 6: Documentar**

`docs/despliegue/pocketbase-local.md` con los comandos de los pasos 1–5, la ruta de los datos (`pb_data/`) y la advertencia de no usar la clave de ejemplo en producción.

- [ ] **Step 7: Commit**

```bash
git add scripts/pb-local.sh docs/despliegue/pocketbase-local.md
git commit -m "chore: PocketBase local y arranque de la app"
```

---

### Task 2: Colecciones y reglas de acceso

**Files:**
- Create: `pb_migrations/1700000000_crear_colecciones.js`
- Create: `docs/despliegue/colecciones.md`

**Interfaces:**
- Produces: colecciones `minas`, `disenos`, `disparos`, `configuraciones` y `solicitudes`, con sus reglas de acceso aplicadas por migración.

- [ ] **Step 1: Escribir la migración**

`pb_migrations/1700000000_crear_colecciones.js` con una migración de PocketBase (`migrate((app) => { ... }, (app) => { ... })`) que cree las cinco colecciones con estos campos y reglas:

| Colección | Campos | Reglas (list/view/create/update/delete) |
|---|---|---|
| `minas` | `user` (relation users, requerido), `nombre` (text req.), `pais`, `region`, `tipo` (select: subterranea, cielo_abierto, mixta), `mineral`, `capacidad_tpd` (number), `notas` (text) | las cinco: `user = @request.auth.id`; en `create`: `@request.auth.id != "" && user = @request.auth.id` |
| `disenos` | `user` (req.), `mina` (relation minas), `nombre`, `frente`, `local_id` (text, indexado), `estado_json` (json), `ficha_json` (json), `config_json` (json), `version` (number), `actualizado` (date) | igual que `minas` |
| `disparos` | `user` (req.), `mina`, `diseno` (relation disenos), `diseno_local_id` (text, indexado), `fecha` (date), `kg_real`, `usd_real`, `avance_real`, `ppv_real`, `dist_ppv`, `x50_real`, `sobrexcavacion_real` (number), `observacion` (text) | igual que `minas` |
| `configuraciones` | `user` (req., único por usuario), `datos` (json), `actualizado` (date) | igual que `minas` |
| `solicitudes` | `user` (req.), `nombre`, `email`, `telefono`, `mina` (relation), `diseno_compartido` (relation disenos), `tipo` (select: asesoria, donacion, otro), `mensaje` (text req.), `urgencia` (select: baja, media, alta), `estado` (select: nuevo, contactado, cerrado), `created` (date) | list/view: `user = @request.auth.id`; create: `@request.auth.id != "" && @request.auth.verified = true && user = @request.auth.id`; update: `user = @request.auth.id && estado = "nuevo"`; delete: `user = @request.auth.id` |

Añadir en `disenos` un índice único sobre `(user, local_id)` para que el mismo diseño no se duplique.

**Además, reglas de la colección `users`** (sin esto no hay registro público):

| Regla | Valor |
|---|---|
| create | *(vacío = público)* |
| list / view / update / delete | `id = @request.auth.id` |
| manageRule | *(sin valor)* |

`verified` debe quedar como campo de autenticación gestionado por PocketBase, no editable por el usuario.

- [ ] **Step 2: Aplicar la migración**

Parar PocketBase, reiniciarlo y comprobar en el panel que aparecen las cinco colecciones. En la API:

```bash
curl -s http://127.0.0.1:8090/api/collections | grep -o '"name":"[a-z_]*"' | sort
```

Esperado: aparecen `configuraciones`, `disenos`, `disparos`, `minas`, `solicitudes` y `users`.

- [ ] **Step 3: Comprobar que un anónimo no escribe**

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8090/api/collections/minas/records \
  -H 'Content-Type: application/json' -d '{"nombre":"prueba"}'
```

Esperado: `400` o `403`, nunca `200`.

- [ ] **Step 4: Documentar el esquema**

`docs/despliegue/colecciones.md` con la tabla de campos y las reglas, para poder recrearlas a mano si hiciera falta.

- [ ] **Step 5: Commit**

```bash
git add pb_migrations docs/despliegue/colecciones.md
git commit -m "feat: colecciones y reglas de acceso de PocketBase"
```

---

### Task 3: Cliente de la nube con fetch inyectable

**Files:**
- Create: `src/io/nube.js`
- Create: `src/config/nube.js`
- Test: `test/nube.test.js`

**Interfaces:**
- Produces: `crearNube({ baseUrl, almacenSesion, fetchImpl })` que devuelve `{ sesionActual, registrar, entrar, salir, recuperar, perfil, actualizarPerfil, borrarCuenta, listar, crear, actualizar, eliminar }`. Todos los métodos de red devuelven `Promise` y lanzan `ErrorNube` con `.estado` (número) y `.message` en español.

- [ ] **Step 1: Escribir las pruebas con un `fetch` falso**

`test/nube.test.js`, usando `node:test` y un almacén en memoria como el de `test/storage.test.js`:

```js
test('entrar guarda el token y devuelve el usuario', async () => {
  const nube = crearNube({ almacenSesion: memoria(), fetchImpl: falso({ token: 't1', record: { id: 'u1', email: 'a@b.c' } }) });
  const u = await nube.entrar({ email: 'a@b.c', password: 'secreto123' });
  assert.equal(u.id, 'u1');
  assert.equal(nube.sesionActual().token, 't1');
});

test('sin token no llama a la red al pedir sesión', () => {
  const nube = crearNube({ almacenSesion: memoria(), fetchImpl: () => { throw new Error('no debe llamarse'); } });
  assert.equal(nube.sesionActual(), null);
});

test('un 401 se convierte en ErrorNube con mensaje en español', async () => {
  const nube = crearNube({ almacenSesion: memoria(), fetchImpl: falso({}, 401) });
  await assert.rejects(() => nube.entrar({ email: 'a@b.c', password: 'x' }), (e) => e.estado === 401 && e.message.includes('sesión'));
});

test('salir borra la sesión guardada', async () => { /* ... assert sesionActual() === null */ });
```

- [ ] **Step 2: Ejecutar y ver que fallan**

Run: `node --test test/nube.test.js`
Esperado: FAIL con "Cannot find module '../src/io/nube.js'".

- [ ] **Step 3: Implementar `crearNube`**

`src/config/nube.js`:

```js
// Mismo origen: en producción PocketBase sirve la app y la API.
export const NUBE_URL = '';
```

`src/io/nube.js`: construir URLs como `${baseUrl}/api/collections/users/auth-with-password`, enviar `Authorization: Bearer <token>`, guardar `{ token, usuario }` en `almacenSesion` bajo la clave `sosmin.sesion`. Cada respuesta no `ok` se traduce a `ErrorNube` con estos mensajes: 400 → «Revisa los datos: hay un campo inválido.», 401 → «Tu sesión caducó. Vuelve a iniciar sesión.», 403 → «No tienes permiso para esta acción.», 404 → «No se encontró en el servidor.», red caída → «No hay conexión con el servidor. Tu trabajo local está a salvo.».

- [ ] **Step 4: Ejecutar y ver que pasan**

Run: `npm test`
Esperado: los 67 tests actuales más los nuevos, todos en verde.

- [ ] **Step 5: Commit**

```bash
git add src/io/nube.js src/config/nube.js test/nube.test.js
git commit -m "feat: cliente de la API de PocketBase con pruebas"
```

---

### Task 4: Mapeo entre el estado local y la nube

**Files:**
- Create: `src/io/mapeo.js`
- Test: `test/mapeo.test.js`

**Interfaces:**
- Consumes: la forma de un diseño guardado por `crearAlmacen` (`{ id, nombre, frente, ficha, entrada, creado }`) y de un disparo real (`{ id, disenoId, frente, kgReal, usdReal, avanceReal, observacion, fecha }`).
- Produces: `aDisenoNube({ diseno, config, usuarioId, minaId })`, `deDisenoNube(registro)`, `aDisparoNube({ real, usuarioId, minaId, disenoNubeId })`, `deDisparoNube(registro)`.

- [ ] **Step 1: Escribir las pruebas**

```js
test('el diseño sube con foto de configuración y vuelve igual', () => {
  const diseno = { id: 'd1', nombre: 'Galería', frente: 'F1', ficha: { consumo: { totalKg: 55.3, totalUsd: 1589 } }, entrada: { nombre: 'Galería' } };
  const config = { zonas: [{ id: 'cuele' }], explosivos: [{ id: 'emul' }] };
  const nube = aDisenoNube({ diseno, config, usuarioId: 'u1', minaId: null });
  assert.equal(nube.local_id, 'd1');
  assert.deepEqual(nube.config_json, config);
  const vuelta = deDisenoNube({ id: 'r1', local_id: 'd1', nombre: 'Galería', frente: 'F1', estado_json: diseno.entrada, ficha_json: diseno.ficha, config_json: config, actualizado: '2026-12-09T10:00:00.000Z' });
  assert.equal(vuelta.id, 'd1');
  assert.equal(vuelta.ficha.consumo.totalKg, 55.3);
  assert.deepEqual(vuelta.config, config);
});

test('un disparo sin diseño en la nube se sube igual', () => {
  const n = aDisparoNube({ real: { id: 'r1', disenoId: 'd1', kgReal: 60 }, usuarioId: 'u1', minaId: null, disenoNubeId: null });
  assert.equal(n.diseno, '');
  assert.equal(n.diseno_local_id, 'd1');
  assert.equal(n.kg_real, 60);
});
```

- [ ] **Step 2: Ejecutar y ver que fallan**

Run: `node --test test/mapeo.test.js`
Esperado: FAIL por módulo inexistente.

- [ ] **Step 3: Implementar las cuatro funciones**

Mapear los campos con los nombres de la tabla de la Task 2. `actualizado` se toma de `diseno.actualizado ?? new Date().toISOString()`.

- [ ] **Step 4: Ejecutar y ver que pasan**

Run: `npm test`
Esperado: todo en verde.

- [ ] **Step 5: Commit**

```bash
git add src/io/mapeo.js test/mapeo.test.js
git commit -m "feat: mapeo entre diseño local y registro en la nube"
```

---

### Task 5: Regla de restauración (reemplazar o copia)

**Files:**
- Create: `src/io/conflictos.js`
- Test: `test/conflictos.test.js`

**Interfaces:**
- Produces: `decidirRestauracion({ remoto, local })` → `'nuevo' | 'reemplazar' | 'preguntar'`; `comoCopia(disenoLocal)` → copia sin `id` ni `nube` para que `guardarDiseno` le asigne uno nuevo.

- [ ] **Step 1: Escribir las pruebas**

```js
test('si no existe localmente, se añade', () => {
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local: undefined }), 'nuevo');
});

test('si el local está sincronizado con esa versión, se reemplaza', () => {
  const local = { id: 'd1', nube: { id: 'n1', actualizado: '2026-12-09T10:00:00Z' } };
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local }), 'reemplazar');
});

test('si el local cambió después de sincronizar, se pregunta', () => {
  const local = { id: 'd1', nube: { id: 'n1', actualizado: '2026-12-08T10:00:00Z' } };
  assert.equal(decidirRestauracion({ remoto: r('2026-12-09T10:00:00Z'), local }), 'preguntar');
});

test('la copia pierde el id y el vínculo de nube', () => {
  const c = comoCopia({ id: 'd1', nombre: 'x', nube: { id: 'n1' } });
  assert.equal(c.id, undefined);
  assert.equal(c.nube, undefined);
  assert.equal(c.nombre, 'x');
});
```

Donde `r(actualizado)` devuelve `{ id: 'n1', local_id: 'd1', actualizado }`.

- [ ] **Step 2: Ejecutar y ver que fallan**

Run: `node --test test/conflictos.test.js`
Esperado: FAIL por módulo inexistente.

- [ ] **Step 3: Implementar**

Comparar por cadena ISO (son comparables lexicográficamente). Si `local.nube` no existe, devolver `'preguntar'`.

- [ ] **Step 4: Ejecutar y ver que pasan**

Run: `npm test`
Esperado: todo en verde.

- [ ] **Step 5: Commit**

```bash
git add src/io/conflictos.js test/conflictos.test.js
git commit -m "feat: regla de restauración reemplazar o copia"
```

---

### Task 6: Listar disparos reales desde el almacén local

**Files:**
- Modify: `src/io/storage.js:90`
- Test: `test/storage.test.js`

**Interfaces:**
- Produces: `almacen.listarReales()` → array de disparos reales del dispositivo.

- [ ] **Step 1: Escribir la prueba**

```js
test('lista los disparos reales guardados', () => {
  const a = crearAlmacen(memoria());
  a.guardarReal({ frente: 'F1', kgReal: 60 });
  assert.equal(a.listarReales().length, 1);
  assert.equal(a.listarReales()[0].kgReal, 60);
});
```

- [ ] **Step 2: Ejecutar y ver que falla**

Run: `node --test test/storage.test.js`
Esperado: FAIL con "a.listarReales is not a function".

- [ ] **Step 3: Añadir `listarReales`**

Devolver `leer(backend, K_REALES)` y exponerla en el objeto que retorna `crearAlmacen`.

- [ ] **Step 4: Ejecutar y ver que pasa**

Run: `npm test`
Esperado: todo en verde.

- [ ] **Step 5: Commit**

```bash
git add src/io/storage.js test/storage.test.js
git commit -m "feat: listar disparos reales para respaldo"
```

---

### Task 7: Pantalla de cuenta y sesión

**Files:**
- Create: `src/ui/cuenta.js`
- Modify: `src/ui/app.js` (imports, nav y nueva vista)
- Test: `test/cuenta.test.js`

**Interfaces:**
- Consumes: `crearNube` (Task 3).
- Produces: `CuentaUI.montar(raiz, { nube, alCambiarSesion })`; renderiza registro, login, recuperación y cierre de sesión según `nube.sesionActual()`.

- [ ] **Step 1: Escribir la prueba de la lógica de validación**

Extraer a `src/ui/cuenta.js` una función pura exportada `validarRegistro(datos)` que devuelve un array de mensajes en español:

```js
test('rechaza correo inválido y contraseña corta', () => {
  const errores = validarRegistro({ nombre: 'Ana', email: 'ana', password: '123', pais: 'Ecuador', aceptaPrivacidad: true });
  assert.ok(errores.some((e) => e.includes('correo')));
  assert.ok(errores.some((e) => e.includes('contraseña')));
});

test('exige aceptar la política de privacidad', () => {
  const errores = validarRegistro({ nombre: 'Ana', email: 'ana@x.ec', password: 'secreto123', pais: 'Ecuador', aceptaPrivacidad: false });
  assert.ok(errores.some((e) => e.includes('privacidad')));
});

test('acepta un registro completo', () => {
  assert.deepEqual(validarRegistro({ nombre: 'Ana', email: 'ana@x.ec', password: 'secreto123', pais: 'Ecuador', aceptaPrivacidad: true }), []);
});
```

- [ ] **Step 2: Ejecutar y ver que fallan**

Run: `node --test test/cuenta.test.js`
Esperado: FAIL por export inexistente.

- [ ] **Step 3: Implementar `validarRegistro` y la interfaz**

Validación: correo con forma `algo@algo.algo`, contraseña de 8+ caracteres, nombre y país no vacíos, privacidad aceptada. La interfaz usa un `fieldset` con `grid-campos` como `real.js`, muestra los errores en la región `#aviso` y, con sesión activa, muestra el correo y un botón **Cerrar sesión**. Incluye **una** casilla opcional, sin marcar: «Pueden contactarme para asesoría».

- [ ] **Step 4: Integrar en la navegación**

En `app.js` crear `const nube = crearNube({ baseUrl: NUBE_URL, almacenSesion: window.localStorage });` y añadir la pestaña `['cuenta', 'Cuenta']`. Al montar, si hay sesión, llamar a `nube.perfil()` dentro de `try/catch`: un fallo de red no debe romper el arranque.

- [ ] **Step 5: Ejecutar y comprobar en el navegador**

Run: `npm test` → todo en verde.
Abrir `http://127.0.0.1:8090/`, registro con datos falsos, verificar que el usuario aparece en el panel de PocketBase y que la app sigue calculando.

- [ ] **Step 6: Commit**

```bash
git add src/ui/cuenta.js src/ui/app.js test/cuenta.test.js
git commit -m "feat: registro, login y sesión opcional"
```

---

### Task 8: Ficha «Mi mina»

**Files:**
- Create: `src/ui/mina.js`
- Modify: `src/ui/app.js` (pestaña)
- Test: `test/mina.test.js`

**Interfaces:**
- Consumes: `nube.listar('minas')`, `nube.crear('minas', datos)`, `nube.actualizar('minas', id, datos)`.
- Produces: `MinaUI.montar(raiz, { nube, minaActual, alGuardar })`; `validarMina(datos)` → array de errores.

- [ ] **Step 1: Escribir la prueba**

```js
test('el nombre de la mina es obligatorio', () => {
  assert.ok(validarMina({ nombre: '   ' }).some((e) => e.includes('nombre')));
});

test('una mina válida no da errores', () => {
  assert.deepEqual(validarMina({ nombre: 'La Esperanza', pais: 'Ecuador', tipo: 'subterranea' }), []);
});

test('un nombre con caracteres especiales no rompe la validación', () => {
  const datos = { nombre: '<script>alert(1)</script> & "Mina"', pais: 'Ecuador', tipo: 'mixta' };
  assert.deepEqual(validarMina(datos), []);
  assert.equal(validarMina(datos).length, 0);
});
```

Ese nombre se pinta con `textContent`, nunca con `innerHTML`: así se ve como texto y no se ejecuta.

- [ ] **Step 2: Ejecutar y ver que falla**

Run: `node --test test/mina.test.js`
Esperado: FAIL por export inexistente.

- [ ] **Step 3: Implementar**

Formulario con nombre, país, región, tipo (select), mineral, capacidad y notas. Sin sesión muestra un aviso de que la mina se guarda solo en el dispositivo, no un error. Con sesión, guarda en la nube y en `localStorage` bajo `sosmin.mina`. Todos los valores se pintan con `esc()`.

- [ ] **Step 4: Integrar y comprobar**

Añadir pestaña `['mina', 'Mi mina']` en `app.js`. `npm test` en verde y comprobar en el navegador que se crea y se vuelve a leer.

- [ ] **Step 5: Commit**

```bash
git add src/ui/mina.js src/ui/app.js test/mina.test.js
git commit -m "feat: ficha opcional Mi mina"
```

---

### Task 9: Guardar y restaurar en la nube

**Files:**
- Create: `src/ui/nube.js`
- Modify: `src/ui/app.js` (pestaña y paso de dependencias)
- Test: `test/nube-ui.test.js`

**Interfaces:**
- Consumes: `aDisenoNube`, `deDisenoNube`, `aDisparoNube`, `decidirRestauracion`, `comoCopia`, `almacen.listarDisenos()`, `almacen.listarReales()`.
- Produces: `NubeUI.montar(raiz, { nube, almacen, config, minaId, alRestaurar })`; `resumirSubida({ disenos, reales })` → `{ disenos, reales }` para el texto de confirmación.

- [ ] **Step 1: Escribir la prueba de la lógica**

El módulo no debe tocar `document` al importarse, para poder probarlo en Node.

```js
test('resume cuántos diseños y disparos se van a subir', () => {
  assert.deepEqual(resumirSubida({ disenos: [{}, {}], reales: [{}] }), { disenos: 2, reales: 1 });
});
```

- [ ] **Step 2: Ejecutar y ver que falla**

Run: `node --test test/nube-ui.test.js`
Esperado: FAIL por export inexistente.

- [ ] **Step 3: Implementar el guardado**

Botón **Guardar en la nube**: por cada diseño, buscar en la nube por `local_id`; crear o actualizar; al terminar, escribir en el registro local `nube = { id, actualizado }` y volver a guardarlo con `almacen.guardarDiseno`. Después, subir los disparos reales con `aDisparoNube`; si el diseño no está en la nube, enviar `diseno: ''` y `diseno_local_id`. Por último, guardar la configuración actual en `configuraciones`: listar con filtro `user = "<id>"`; si existe una fila, actualizarla con `{ datos: config, actualizado }`; si no, crearla. Mostrar en `#aviso`: «Guardado en la nube: N diseños, M disparos y tu configuración.» Si no hay sesión, mostrar el botón deshabilitado con el texto «Inicia sesión para respaldar».

- [ ] **Step 4: Implementar la restauración con la regla del Task 5**

Lista **Mis diseños** con nombre, frente y fecha. Al pulsar **Restaurar**: `decidirRestauracion`. Si es `'nuevo'` o `'reemplazar'`, aplicar y guardar; el registro local conserva el campo `config` que trae `deDisenoNube`, para poder reproducir la ficha más adelante. Si es `'preguntar'`, mostrar dos botones, **Reemplazar** y **Guardar como copia**; copia usa `comoCopia`. Si `config_json` falta o no es objeto, avisar «Este diseño no trae su configuración; se restaura el diseño pero la ficha puede no coincidir» y continuar sin romperse.

Añadir un botón **Restaurar mi configuración** que trae la fila de `configuraciones` y la aplica con `guardarConfig` + `reconciliarZonas`, después de confirmar que se reemplazará la configuración actual del dispositivo.

- [ ] **Step 5: Integrar y comprobar**

Añadir pestaña `['nube', 'Nube']`. `npm test` en verde. Prueba manual: guardar en un navegador, borrar datos del sitio, iniciar sesión y restaurar; comprobar que kg y USD son idénticos.

- [ ] **Step 6: Commit**

```bash
git add src/ui/nube.js src/ui/app.js test/nube-ui.test.js
git commit -m "feat: respaldo y restauración en la nube"
```

---

### Task 10: Solicitud de asesoría

**Files:**
- Create: `src/ui/asesoria.js`
- Modify: `src/ui/app.js` (pestaña)
- Test: `test/asesoria.test.js`

**Interfaces:**
- Consumes: `nube.crear('solicitudes', datos)`, `nube.listar('disenos')`, `nube.sesionActual()`.
- Produces: `AsesoriaUI.montar(raiz, { nube, disenos })`; `validarSolicitud(datos)` → array de errores.

- [ ] **Step 1: Escribir la prueba**

```js
test('la solicitud exige mensaje', () => {
  assert.ok(validarSolicitud({ mensaje: ' ' }).some((e) => e.includes('mensaje')));
});

test('una solicitud válida no da errores', () => {
  assert.deepEqual(validarSolicitud({ mensaje: 'Necesito revisar el arranque.', urgencia: 'alta' }), []);
});
```

- [ ] **Step 2: Ejecutar y ver que falla**

Run: `node --test test/asesoria.test.js`
Esperado: FAIL por export inexistente.

- [ ] **Step 3: Implementar**

Formulario con mensaje, urgencia y una casilla **«Compartir este diseño con SOSMIN para que lo revise»** que, al marcarse, muestra un selector con los diseños del usuario. Sin sesión: solo un texto y un botón que lleva a la pestaña Cuenta. Si el correo no está verificado (`usuario.verified === false`), avisar «Verifica tu correo para enviar la solicitud» y no enviar.

- [ ] **Step 4: Integrar y comprobar**

Añadir pestaña `['asesoria', 'Asesoría']`. `npm test` en verde. Prueba manual: enviar una solicitud y verla en el panel de PocketBase con su estado `nuevo`.

- [ ] **Step 5: Commit**

```bash
git add src/ui/asesoria.js src/ui/app.js test/asesoria.test.js
git commit -m "feat: solicitudes de asesoría con diseño compartido"
```

---

### Task 11: Donaciones y páginas legales

**Files:**
- Create: `src/ui/donaciones.js`
- Create: `src/ui/privacidad.js`
- Modify: `src/ui/app.js` (pestaña y enlace en Cuenta)
- Modify: `index.html` (texto del pie)

**Interfaces:**
- Produces: `DonacionesUI.montar(raiz)` y `PrivacidadUI.montar(raiz)`; ambos sin red.

- [ ] **Step 1: Implementar donaciones**

Añadir en `src/config/nube.js`: `export const DONACIONES_URL = '';` (vacío hasta que se elija la plataforma). Si está vacío, la sección muestra «Estamos habilitando las donaciones. Escríbenos si quieres apoyar el proyecto» en vez de un enlace roto.

Sección **Apoyar el proyecto** con el enlace de la plataforma elegida (Ko-fi, PayPal o Stripe), abierto con `rel="noopener noreferrer"` y `target="_blank"`, y un párrafo de transparencia: «Tu aporte paga servidor, dominio, respaldos y tiempo de mantenimiento. La app y las guías siguen siendo gratuitas.» Sin datos de tarjeta.

- [ ] **Step 2: Implementar privacidad y términos**

Dos bloques de texto en español con: qué datos se guardan, para qué, cuánto tiempo, cómo exportarlos y cómo borrarlos, y el descargo técnico («las predicciones son indicativas y no sustituyen el criterio del ingeniero responsable»). Un enlace **Descargar mis datos** y un botón **Borrar mi cuenta** con confirmación escribiendo el correo.

- [ ] **Step 3: Actualizar el pie de página**

En `index.html`, cambiar «Los datos se guardan solo en este dispositivo.» por «Funciona sin conexión. Con una cuenta opcional puedes respaldar en la nube.»

- [ ] **Step 4: Comprobar en el navegador**

Abrir las tres pantallas, revisar que no hay errores de consola y que los enlaces abren en pestaña nueva.

- [ ] **Step 5: Commit**

```bash
git add src/ui/donaciones.js src/ui/privacidad.js src/ui/app.js index.html
git commit -m "feat: donaciones, privacidad y borrado de cuenta"
```

---

### Task 12: Exportar y borrar cuenta

**Files:**
- Create: `src/io/exportar.js`
- Modify: `src/ui/privacidad.js` (botones)
- Test: `test/exportar.test.js`

**Interfaces:**
- Consumes: `nube.listar(...)`, `nube.borrarCuenta()`.
- Produces: `exportarCuenta({ usuario, minas, disenos, disparos, configuraciones, solicitudes })` → objeto JSON serializable; `nombreArchivoExport(usuario)` → `sosmin-datos-<email>.json`.

- [ ] **Step 1: Escribir las pruebas**

```js
test('la exportación incluye todas las colecciones del usuario', () => {
  const datos = exportarCuenta({ usuario: { id: 'u1' }, minas: [{}], disenos: [{}, {}], disparos: [], configuraciones: [], solicitudes: [{}] });
  assert.equal(datos.disenos.length, 2);
  assert.equal(datos.minas.length, 1);
  assert.equal(datos.usuario.id, 'u1');
});

test('el nombre del archivo no contiene caracteres peligrosos', () => {
  const n = nombreArchivoExport({ email: '../../a b@c.ec' });
  assert.ok(!n.includes('/'));
  assert.ok(!n.includes(' '));
});
```

- [ ] **Step 2: Ejecutar y ver que fallan**

Run: `node --test test/exportar.test.js`
Esperado: FAIL por módulo inexistente.

- [ ] **Step 3: Implementar**

Exportar con `JSON.stringify(datos, null, 2)` y descargar con el mismo patrón `descargar()` de `app.js`. Sanear el nombre del archivo sustituyendo todo lo que no sea letra, número, punto o guion.

- [ ] **Step 4: Conectar los botones**

**Descargar mis datos** recoge las cinco colecciones, llama a `exportarCuenta` y descarga. **Borrar mi cuenta** pide escribir el correo, avisa «Si tienes una asesoría en curso, escríbenos antes de borrar la cuenta», llama a `nube.borrarCuenta()` y deja la app sin sesión.

- [ ] **Step 5: Ejecutar y comprobar**

Run: `npm test` → todo en verde.
Manual: exportar, abrir el JSON, borrar la cuenta y comprobar en el panel que desaparecieron sus registros.

- [ ] **Step 6: Commit**

```bash
git add src/io/exportar.js src/ui/privacidad.js test/exportar.test.js
git commit -m "feat: exportar datos y borrar cuenta"
```

---

### Task 13: Service worker, manifiesto y regresión offline

**Files:**
- Modify: `sw.js:1-30`
- Modify: `manifest.webmanifest` (si el nombre cambia)

**Interfaces:**
- Produces: caché `sosmin-voladura-v8` con todos los módulos nuevos.

- [ ] **Step 1: Añadir los archivos nuevos a la lista**

En `ARCHIVOS` de `sw.js` añadir `./src/io/nube.js`, `./src/io/mapeo.js`, `./src/io/conflictos.js`, `./src/io/exportar.js`, `./src/config/nube.js`, `./src/ui/cuenta.js`, `./src/ui/mina.js`, `./src/ui/nube.js`, `./src/ui/asesoria.js`, `./src/ui/donaciones.js`, `./src/ui/privacidad.js`. Subir `CACHE` a `'sosmin-voladura-v8'`.

- [ ] **Step 2: Comprobar que la app sigue arrancando sin red**

Con la app abierta una vez (para llenar la caché), parar PocketBase y recargar. Esperado: la app abre, calcula y las pestañas de nube muestran «No hay conexión con el servidor. Tu trabajo local está a salvo.» Sin pantalla en blanco ni errores de consola.

- [ ] **Step 3: Comprobar que la app con red no se queda con caché vieja**

Reiniciar PocketBase, recargar y confirmar que aparece la versión nueva (pestañas nuevas visibles).

- [ ] **Step 4: Commit**

```bash
git add sw.js manifest.webmanifest
git commit -m "chore: cachear módulos nuevos y subir versión del service worker"
```

---

### Task 14: Suite de integración contra PocketBase

**Files:**
- Create: `test-nube/integracion.test.js`
- Modify: `package.json` (script `test:nube`)

**Interfaces:**
- Consumes: `crearNube` y la instancia local de PocketBase.
- Produces: `npm run test:nube`, que se salta con mensaje claro si `SOSMIN_PB_URL` no está definida.

- [ ] **Step 1: Escribir la suite**

Cada prueba crea dos usuarios con correos únicos (`test+${Date.now()}@sosmin.local`), y comprueba:

```js
test('un usuario no puede leer los diseños de otro', async () => {
  // u1 crea un diseño; u2 intenta listar y obtenerlo por id
  // assert: la lista de u2 no lo contiene y el GET por id da 403 o 404
});

test('el mismo local_id no se duplica al guardar dos veces', async () => {
  // assert: listar con filtro local_id devuelve 1
});

test('borrar la cuenta elimina sus minas, diseños y disparos', async () => {
  // assert: tras borrar, el admin ya no los encuentra
});

test('una solicitud sin correo verificado es rechazada', async () => {
  // assert: estado 400/403
});
```

- [ ] **Step 2: Añadir el script**

En `package.json`: `"test:nube": "node --test test-nube/"`.

- [ ] **Step 3: Ejecutar sin servidor y comprobar que se salta**

Run: `npm run test:nube`
Esperado: todas las pruebas reportadas como `skipped` con el mensaje «Define SOSMIN_PB_URL para probar contra PocketBase», y código de salida 0.

- [ ] **Step 4: Ejecutar contra el servidor local**

Run: `SOSMIN_PB_URL=http://127.0.0.1:8090 npm run test:nube`
Esperado: todas en verde.

- [ ] **Step 5: Confirmar que `npm test` no se contaminó**

Run: `npm test`
Esperado: los 67 tests originales más los unitarios nuevos, **sin** ejecutar los de integración.

- [ ] **Step 6: Commit**

```bash
git add test-nube package.json
git commit -m "test: integración de permisos y respaldo contra PocketBase"
```

---

### Task 15: Despliegue en Oracle Cloud y respaldos

**Files:**
- Create: `scripts/respaldo.sh`
- Create: `docs/despliegue/oracle.md`
- Create: `docs/despliegue/respaldo-y-restauracion.md`

**Interfaces:**
- Produces: procedimiento reproducible para publicar en Oracle Always Free y recuperar el servicio desde un respaldo.

- [ ] **Step 1: Escribir el script de respaldo**

`scripts/respaldo.sh`: copia `pb_data` a un `.tar.gz` con fecha, y lo sube a Backblaze B2 o Cloudflare R2 con `rclone` si está configurado; si no, deja el archivo local y avisa. Borra respaldos de más de 30 días.

- [ ] **Step 2: Escribir el runbook de Oracle**

`docs/despliegue/oracle.md` con: crear cuenta y verificar identidad, crear instancia Ampere A1 Ubuntu arm64, abrir solo 80/443 en la lista de seguridad, instalar Caddy y PocketBase como servicio `systemd`, configurar el dominio en Caddy, **proteger el panel `/_/` con contraseña fuerte y, si es posible, restringir el acceso por IP en Caddy**, y la advertencia de que Oracle puede reclamar instancias inactivas.

- [ ] **Step 3: Escribir el runbook de respaldo y restauración**

`docs/despliegue/respaldo-y-restauracion.md` con el respaldo diario por `cron`, la prueba mensual de restauración en una máquina aparte y el plan B de migrar a un VPS sin cambios de código.

- [ ] **Step 4: Verificar el respaldo de verdad**

Ejecutar `scripts/respaldo.sh` en local, descomprimir en una carpeta temporal, arrancar PocketBase contra ese `pb_data` y comprobar que los usuarios y diseños siguen ahí. Documentar el resultado con la fecha.

- [ ] **Step 5: Commit**

```bash
git add scripts/respaldo.sh docs/despliegue
git commit -m "docs: despliegue en Oracle Cloud y respaldos"
```

---

## Verificación final

- [ ] `npm test` en verde (67 originales + nuevos unitarios).
- [ ] `SOSMIN_PB_URL=http://127.0.0.1:8090 npm run test:nube` en verde.
- [ ] App sin sesión: calcula, guarda local y funciona con PocketBase apagado.
- [ ] Registro, login, recuperación y logout funcionan.
- [ ] Un usuario no ve datos de otro (probado por API en Task 14).
- [ ] Restaurar un diseño modificado pregunta antes de reemplazar.
- [ ] Un disparo sin diseño en la nube se sube y no se pierde.
- [ ] Solicitud de asesoría visible en el panel con su diseño compartido.
- [ ] Exportar datos entrega un JSON legible; borrar cuenta elimina todo.
- [ ] Sin errores de consola en móvil ni escritorio.
- [ ] Respaldo restaurado en una máquina aparte.
