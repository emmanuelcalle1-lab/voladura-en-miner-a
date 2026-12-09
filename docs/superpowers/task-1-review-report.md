# Revisión de implementación — tarjeta SOSMIN topografía minera

**Fecha:** 2026-12-06  
**Alcance:** `marca/tarjeta/negro-oro/` contra:

- `docs/superpowers/specs/2026-12-06-tarjeta-sosmin-topografia-design.md`
- `docs/superpowers/plans/2026-12-06-tarjeta-sosmin-topografia.md`
- `docs/superpowers/task-1-implementation-report.md`

## Veredicto

# FAIL

La entrega cumple las comprobaciones automatizadas básicas de XML, ausencia de ráster/filtros y dimensiones PNG, pero no pasa la revisión de producción: hay texto del frente que rebasa el margen seguro y probablemente se recorta, y el grabado no conserva las clases de línea fina/media/gruesa prometidas, especialmente en el reverso. Además, varias líneas ultrafinas y con baja opacidad tienen riesgo real de perderse en impresión.

## Hallazgos críticos / altos

### [ALTO] El correo del frente rebasa el margen seguro y el lienzo

**Archivo:** `marca/tarjeta/negro-oro/build_tarjeta.py:132-137` y `tarjeta-frente.svg`

El margen seguro horizontal termina en `x = 87.5 mm` (`SEG = 4.5 mm` dentro del corte). La segunda columna de contactos empieza en `x = 68.6 mm` y contiene `emanuelcalle1@gmail.com`. El SVG no limita, ajusta ni envuelve el texto; por tanto, el ancho natural de esa cadena puede terminar aproximadamente en `x > 96 mm`, fuera incluso del lienzo con sangrado. El propio diseño usa `font-size="1.42"`, pero no comprueba las cajas de texto reales.

Esto no es detectado por `test_tarjeta.py`, que solo busca dimensiones y cadenas generales. En una exportación o impresión, el correo puede quedar cortado o invadir el borde derecho.

**Corrección recomendada:** medir el ancho tipográfico real con la fuente de salida o reservar una columna suficientemente ancha; como mínimo, validar cada texto contra `X1` y reducir tamaño/espaciado o cambiar la composición. La prueba debe fallar si la caja estimada del correo sale de `x=87.5 mm`.

### [ALTO] El grabado no mantiene tres clases de trazo en el reverso

**Archivo:** `build_tarjeta.py:48, 73-85`; `tarjeta-reverso.svg`

El plan exige que el grabado conserve trazos finos, medios y gruesos. Sin embargo, el cálculo:

```python
max(g * escala, 0.085) / escala
```

aplica un mínimo de `0.085 mm` al grosor efectivo. En el reverso la escala es `0.04783` y los tres trazos se serializan como `stroke-width="1.78"`; al aplicar la transformación, los tres quedan con un grosor efectivo aproximado de `0.085 mm`. No hay separación visual entre clases fina, media y gruesa.

En el frente solo se conservan efectivamente aproximadamente `0.085 mm` y `0.113 mm`; las dos primeras clases vuelven a colapsar a la misma anchura. Esto contradice el requisito del plan y el informe de implementación, que afirma que existen “entre cinco y seis grosores de trazo por pieza”.

**Corrección recomendada:** conservar escalas de trazo efectivas distintas después de la transformación, por ejemplo definiendo explícitamente grosores de salida por clase y verificándolos con una prueba que multiplique `stroke-width` por la escala del grupo. No contar los grosores de las curvas topográficas como clases del grabado.

## Advertencias de producción

### [MEDIO-ALTO] Líneas topográficas demasiado finas y tenues para una tirada física

**Archivos:** `build_tarjeta.py:48-70`, todos los SVG

Las curvas finas son `0.13 mm` con `stroke-opacity="0.20"`; las directoras son `0.26 mm` con opacidad `0.42`. El marco es `0.15 mm` con opacidad `0.34`, y las líneas separadoras son `0.18 mm` con opacidad `0.50/0.55`.

Aunque `0.13 mm` cumple literalmente el valor indicado en el plan, al combinarlo con una opacidad del 20 % sobre negro se convierte en un detalle extremadamente débil en impresión convencional. El marco de `0.15 mm` también queda por debajo de un umbral prudente para reproducción consistente, especialmente si el proveedor no trabaja con una tinta oro opaca o si hay variación de registro.

**Corrección recomendada:** acordar con la imprenta un mínimo de línea y opacidad; subir las curvas que deban sobrevivir a tamaño real, evitar confiar en transparencia para detalles estructurales y producir una prueba física. Si se requiere oro metálico, especificar tinta/tinta plana o acabado, no solo color RGB/hex.

### [MEDIO] El informe de implementación sobredeclara la variedad de grosores

**Archivo:** `docs/superpowers/task-1-implementation-report.md:36`

El informe dice que hay “entre cinco y seis grosores de trazo por pieza”. La inspección de los grupos del grabado muestra tres `path` por pieza, y los grosores efectivos son dos clases en el frente y una en el reverso por el mínimo aplicado. Las cifras de `0.13`, `0.26` y `0.15/0.18` pertenecen a otros elementos del diseño, no prueban que el grabado tenga cinco o seis clases.

**Corrección recomendada:** actualizar el informe con grosores efectivos reales o corregir la implementación y añadir una prueba específica para las clases del grabado.

### [MEDIO] Las pruebas no comprueban proporción, caja segura ni grosores efectivos

**Archivo:** `test_tarjeta.py`

Las tres pruebas existentes comprueban XML, palabras prohibidas, que el lado largo sea 4096, metadatos de 300 ppp y referencias del tablero. No comprueban:

- `width`, `height` y `viewBox` contra `96 × 56 mm` / `56 × 96 mm`;
- proporción exacta de los PNG frente al SVG;
- que todos los textos del frente y reverso permanezcan dentro del margen seguro;
- que el correo no se recorte;
- que las curvas y el grabado alcancen el sangrado cuando corresponde;
- los grosores efectivos después de aplicar `transform="scale(...)"`;
- mínimos de línea/opacidad para impresión.

**Corrección recomendada:** ampliar las pruebas con validaciones geométricas de elementos, no solo búsquedas textuales.

## Comprobaciones ejecutadas y resultados

### 1. Pruebas existentes

Comando:

```sh
~/ComfyUI/venv/bin/python -m unittest -v marca/tarjeta/negro-oro/test_tarjeta.py
```

Resultado: **3/3 OK**.

Esto demuestra que pasan las comprobaciones implementadas, pero no invalida los hallazgos geométricos anteriores porque esas condiciones no forman parte de las pruebas.

### 2. XML y ausencia de ráster/filtros

Comandos equivalentes ejecutados con `xml.etree.ElementTree`, lectura textual y búsqueda en los tres SVG.

Resultado:

- Los tres SVG son XML válido.
- No se encontró `base64`.
- No se encontró `<image`.
- No se encontró `<filter`.
- No se encontró `feGaussianBlur`.
- No se encontraron imágenes incrustadas.
- El uso de `<radialGradient>` para el halo es vectorial y no constituye un filtro de rasterización.

**Resultado de este requisito: PASS.**

### 3. Dimensiones SVG

Resultado de la lectura de atributos:

- `tarjeta-frente.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-reverso.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-frente-vertical.svg`: `width="56.0mm"`, `height="96.0mm"`, `viewBox="0 0 56.0 96.0"`.

**Resultado de medidas nominales: PASS.**

### 4. Dimensiones PNG y ppp

Comando:

```sh
~/ComfyUI/venv/bin/python - <<'PY'
from PIL import Image
from pathlib import Path
for f in sorted(Path('marca/tarjeta/negro-oro/png').glob('*.png')):
    im = Image.open(f)
    print(f.name, im.size, im.info.get('dpi'))
PY
```

Resultado:

- `tarjeta-frente-4k.png`: `4096 × 2389 px`.
- `tarjeta-reverso-4k.png`: `4096 × 2389 px`.
- `tarjeta-frente-vertical-4k.png`: `2389 × 4096 px`.
- PNG horizontal de imprenta: `1134 × 661 px`, `(299.9994, 299.9994) ppp`.
- PNG vertical de imprenta: `661 × 1134 px`, `(299.9994, 299.9994) ppp`.

La proporción `96:56` se conserva dentro del redondeo de píxeles esperado. **Resultado dimensional: PASS.**

### 5. Comprobación de generación reproducible

Se regeneraron en memoria `frente()`, `reverso()` y `frente_vertical()` y se compararon con los SVG presentes.

Resultado: los tres archivos presentes coinciden con la salida actual del generador.

### 6. Inspección de grosores y transformaciones

Resultado:

- Curvas: `0.13 mm` y `0.26 mm`.
- Frente: grupo del grabado con `scale(0.07826)` y anchos locales `1.09`, `1.09`, `1.45`, equivalentes aproximadamente a `0.085`, `0.085`, `0.113 mm`.
- Reverso: grupo del grabado con `scale(0.04783)` y anchos locales `1.78`, `1.78`, `1.78`, equivalentes aproximadamente a `0.085`, `0.085`, `0.085 mm`.
- Vertical: mismo colapso de las dos primeras clases que el frente.

Este resultado sustenta el hallazgo de pérdida de jerarquía de línea del grabado.

## Nota sobre Git

No fue posible ejecutar `git diff`: la ruta del proyecto no es un repositorio Git (`fatal: not a git repository`). La revisión se realizó directamente sobre los artefactos, el generador, las pruebas y los documentos indicados.

## Conclusión

La implementación está limpia desde el punto de vista de ausencia de ráster y tiene las dimensiones PNG/SVG nominales correctas. No obstante, debe marcarse **FAIL** hasta corregir el desbordamiento del correo del frente, restituir tres grosores efectivos en el grabado y establecer una validación real de margen seguro y mínimos de impresión. La prueba de imprenta recomendada en el informe de implementación sigue siendo necesaria antes de producción.
