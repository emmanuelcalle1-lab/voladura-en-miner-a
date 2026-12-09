# PocketBase local

Esta guía levanta una instancia de **PocketBase** en tu Mac para probar las cuentas
opcionales y el respaldo en la nube de SOSMIN · Voladura Pro. No hace falta internet
después de la descarga, y nada de esto se sube al repositorio de la app.

El resultado es la app servida en `http://127.0.0.1:8090/` con la API en
`http://127.0.0.1:8090/api/` y el panel en `http://127.0.0.1:8090/_/`.

## Dónde queda todo

| Qué | Ruta |
|---|---|
| Binario de PocketBase | `~/Documents/Proyecto predeterminado/pocketbase/pocketbase` |
| Datos (base SQLite, usuarios, diseños) | `~/Documents/Proyecto predeterminado/pocketbase/pb_data/` |
| Copia generada de la app | `~/Documents/Proyecto predeterminado/pocketbase/pb_public/` |

Nada de esto vive dentro del repositorio de la app, así que el binario y los datos
nunca se confirman en git.

`pb_public/` es una copia desechable: el script la borra y la vuelve a crear cada vez
que arrancas, tomando los archivos desde el repo. `pb_data/` es lo único que hay que
respaldar.

## 1. Descargar y verificar PocketBase

Se descarga **solo** desde la página oficial de versiones:
<https://github.com/pocketbase/pocketbase/releases>. El archivo para Mac con chip
Apple (arm64) es `pocketbase_<versión>_darwin_arm64.zip`.

```bash
mkdir -p ~/Documents/"Proyecto predeterminado"/pocketbase
cd ~/Documents/"Proyecto predeterminado"/pocketbase

VER=0.40.6
curl -fLO "https://github.com/pocketbase/pocketbase/releases/download/v$VER/pocketbase_${VER}_darwin_arm64.zip"
curl -fLO "https://github.com/pocketbase/pocketbase/releases/download/v$VER/checksums.txt"
```

Comprueba el SHA256 contra el que publica la misma versión. Los dos valores deben
coincidir:

```bash
shasum -a 256 "pocketbase_${VER}_darwin_arm64.zip"
grep darwin_arm64.zip checksums.txt
```

Valor verificado para la versión 0.40.6:

```
7f2f7544e9ee5994ab69f84b22a4ab9a3bcfed58c1dad7206d05ebeb753f968b
```

Solo si coinciden, descomprime y confirma que el binario responde:

```bash
unzip -o "pocketbase_${VER}_darwin_arm64.zip"
./pocketbase --version
```

Esperado: `pocketbase version 0.40.6` (o la versión que hayas descargado, 0.2x o
superior).

## 2. Arrancar la app con PocketBase

Desde la carpeta de la app:

```bash
cd ~/Documents/Proyecto\ predeterminado/sosmin-voladura
./scripts/pb-local.sh
```

El script copia `index.html`, `manifest.webmanifest`, `sw.js`, `css/`, `icons/` y
`src/` a `pb_public/` y luego arranca PocketBase escuchando solo en la Mac
(`127.0.0.1:8090`). Usa `--publicDir` para que la app se sirva en la raíz `/`; sin esa
opción la página responde 404.

Si el binario está en otra ruta, pásala en `PB_DIR`:

```bash
PB_DIR=/otra/ruta/pocketbase ./scripts/pb-local.sh
```

## 3. Comprobar que responde

En otra terminal:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8090/api/health
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8090/
```

Esperado: `200` y `200`. Abre `http://127.0.0.1:8090/` en el navegador y la app debe
cargar y calcular igual que con `python3 -m http.server`.

## 4. Crear el superusuario del panel

```bash
cd ~/Documents/"Proyecto predeterminado"/pocketbase
./pocketbase superuser upsert admin@sosmin.local 'CAMBIAR-ESTA-CLAVE'
```

Esperado: `Successfully saved superuser "admin@sosmin.local"!`. Con eso ya puedes
entrar en `http://127.0.0.1:8090/_/`.

> ⚠️ **La clave `CAMBIAR-ESTA-CLAVE` es de ejemplo y sirve solo para desarrollo
> local.** No la uses en un servidor real ni en producción: cámbiala por una clave
> larga y propia antes de publicar la app.

## 5. La colección `users` y sus campos

PocketBase crea la colección de autenticación `users` con los campos `email`,
`password` y `verified`. Eso es lo que usa el inicio de sesión en
`/api/collections/users/auth-with-password`.

Añade los campos de negocio desde el panel (`/_/` → *Collections* → `users`) o con la
API. Con el panel, crea estos campos:

| Campo | Tipo | Requerido |
|---|---|---|
| `nombre` | text | sí |
| `pais` | text | sí |
| `empresa` | text | no |
| `telefono` | text | no |
| `acepta_privacidad` | bool | no |
| `acepta_contacto` | bool | no |

La misma operación por API, para repetirla en otra máquina:

```bash
# Pide un token de superusuario (caduca pronto; se vuelve a pedir si hace falta).
TOKEN=$(curl -s -X POST http://127.0.0.1:8090/api/collections/_superusers/auth-with-password \
  -H 'Content-Type: application/json' \
  -d '{"identity":"admin@sosmin.local","password":"CAMBIAR-ESTA-CLAVE"}' \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['token'])")

# Lee los campos actuales y añade los de negocio sin tocar los que ya existen.
curl -s -H "Authorization: $TOKEN" http://127.0.0.1:8090/api/collections/users \
  | python3 -c "
import json,sys
d=json.load(sys.stdin)
nuevos=[
 {'name':'nombre','type':'text','required':True,'max':120},
 {'name':'pais','type':'text','required':True,'max':80},
 {'name':'empresa','type':'text','max':160},
 {'name':'telefono','type':'text','max':40},
 {'name':'acepta_privacidad','type':'bool'},
 {'name':'acepta_contacto','type':'bool'},
]
existentes={f['name'] for f in d['fields']}
for f in nuevos:
    if f['name'] not in existentes:
        d['fields'].append(f)
json.dump({'fields':d['fields']}, open('/tmp/users-patch.json','w'))
"

curl -s -X PATCH -H "Authorization: $TOKEN" -H 'Content-Type: application/json' \
  --data @/tmp/users-patch.json http://127.0.0.1:8090/api/collections/users \
  | python3 -c "import json,sys; [print(f['name'], f['type']) for f in json.load(sys.stdin)['fields']]"
```

Comprobación rápida de que la autenticación existe (con datos vacíos responde `400`,
que es un error de validación; un `404` significaría que la colección no existe):

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST \
  http://127.0.0.1:8090/api/collections/users/auth-with-password
```

Esperado: `400`.

## 6. Parar el servidor

`Ctrl+C` en la terminal donde corre `./scripts/pb-local.sh`. Los datos quedan en
`pb_data/`. Para empezar de cero, con el servidor detenido, borra `pb_data/` y vuelve
a crear el superusuario y los campos.

## Respaldo

Copia `pb_data/` cuando quieras guardar una copia de usuarios y diseños. Restaurar es
volver a dejar esa carpeta en su sitio con el servidor detenido.
