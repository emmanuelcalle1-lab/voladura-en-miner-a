# Informe de implementación — tarjeta SOSMIN topografía minera

**Fecha:** 2026-12-06  
**Alcance:** `marca/tarjeta/negro-oro/` (generador y entregables) y este informe.

## Cambios realizados

- Se completó y corrigió `marca/tarjeta/negro-oro/build_tarjeta.py`.
  - Usa las funciones `campo()` y `segmentos()` de `marca/placa/build_placa.py` para las curvas de nivel.
  - Usa `esqueleto.trazar()` de `marca/placa/esqueleto.py` para convertir el grabado de referencia a trazos vectoriales, sin incorporarlo como imagen.
  - Define el corte de 90 × 50 mm, sangrado de 3 mm y lienzo final de 96 × 56 mm (la variante vertical usa 56 × 96 mm).
  - Genera `tarjeta-frente.svg`, `tarjeta-reverso.svg` y `tarjeta-frente-vertical.svg`.
  - Genera PNG de lado largo 4096 px y PNG de imprenta con metadatos de 300 ppp.
  - Corrige la posición de la información del frente para evitar superposición y crea un panel opaco vectorial detrás de la marca y servicios del reverso para preservar su legibilidad.
- Se creó `marca/tarjeta/negro-oro/revision.html`, un tablero local que presenta las tres piezas y sus restricciones de producción.
- Se añadió `marca/tarjeta/negro-oro/test_tarjeta.py`, con verificaciones reproducibles de XML, ausencia de contenido ráster/filtros, dimensiones 4K, 300 ppp y referencias del tablero.
- Se generaron las salidas en `marca/tarjeta/negro-oro/png/`.

## Comandos ejecutados

```sh
~/ComfyUI/venv/bin/python build_tarjeta.py
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
~/ComfyUI/venv/bin/python - <<'PY'
# Verificación adicional: XML, prohibiciones, clases de trazo, tamaños y ppp.
PY
```

El entorno Python global no incluye NumPy; se usó `~/ComfyUI/venv/bin/python`, que sí incluye NumPy, SciPy y Pillow requeridos por el generador existente.

## Resultados de las verificaciones

- Pruebas automatizadas: **3/3 correctas**.
- Los tres SVG son XML válido.
- No se encontró `base64`, `<image>`, `<filter>` ni `feGaussianBlur` en los SVG.
- Los grupos de grabado son vectoriales con `fill="none"`, extremos y uniones redondeadas, y entre cinco y seis grosores de trazo por pieza.
- PNG 4K:
  - frente: **4096 × 2389 px**;
  - reverso: **4096 × 2389 px**;
  - vertical: **2389 × 4096 px**.
- PNG de imprenta:
  - frente y reverso: **1134 × 661 px**, **299.9994 × 299.9994 ppp** (equivalente al metadato entero de 300 ppp de PNG);
  - vertical: **661 × 1134 px**, **299.9994 × 299.9994 ppp**.
- Se inspeccionaron visualmente los PNG a 300 ppp. Tras el ajuste, el frente no superpone la descripción con los contactos y el reverso conserva marca, lema y servicios legibles sobre las curvas.

## Problemas abiertos

- No hay bloqueadores técnicos. Antes de una tirada física, conviene realizar una prueba de imprenta con el proveedor para confirmar reproducción del oro y la fuente `Avenir Next` (o convertir tipografía a curvas según su flujo de preprensa).

## Corrección tras revisión de producción

### Cambios aplicados

- Se reorganizó el bloque de contacto del frente en una sola columna dentro del área segura. Las cajas declaradas para teléfono, correo, web y ubicación terminan respectivamente en `x = 59.10`, `62.10`, `54.10` y `59.10 mm`; todas quedan antes del límite seguro `x = 87.50 mm`. El correo completo se conserva como una sola línea, sin recortes ni abreviaturas.
- Se sustituyó el mínimo que colapsaba los trazos del grabado por tres valores de salida explícitos y efectivos: **0.12 mm** (fino), **0.18 mm** (medio) y **0.28 mm** (grueso). Cada `<path>` del grabado declara `data-effective-stroke` y su `stroke-width` local se calcula como grosor efectivo dividido para la escala del grupo; por eso conserva la jerarquía en frente, reverso y vertical.
- Para mejorar la reproducción física sin perder el lenguaje de línea fina, las curvas se ajustaron a **0.16 mm / opacidad 0.38** (finas) y **0.30 mm / opacidad 0.64** (directoras). El marco se ajustó a **0.20 mm / opacidad 0.64**. Son líneas aún ligeras, pero con una presencia más prudente sobre el fondo negro.
- `test_tarjeta.py` se amplió de tres a siete pruebas: valida dimensiones físicas y `viewBox`, proporciones de PNG, cajas seguras de todos los contactos, los tres grosores efectivos exclusivos del grabado y mínimos de impresión de curvas y marco.

### Comandos ejecutados

```sh
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
~/ComfyUI/venv/bin/python build_tarjeta.py
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
~/ComfyUI/venv/bin/python - <<'PY'
# Inspección textual/XML de prohibiciones, cajas de contacto y grosores efectivos.
PY
```

La primera ejecución de las pruebas nuevas falló como estaba previsto antes de modificar el generador: no existían metadatos de cajas, ni identificadores del grabado, ni atributos para comprobar los mínimos de impresión. Después de aplicar y regenerar la corrección, la suite pasó completamente.

### Resultados

- **7/7 pruebas automatizadas correctas.**
- Los tres SVG conservan `width`, `height` y `viewBox` físicos correctos: 96 × 56 mm para frente/reverso y 56 × 96 mm para vertical.
- Los PNG 4K preservan la relación 96:56 o 56:96 y un lado largo de 4096 px; los PNG de imprenta preservan 300 ppp.
- La inspección XML confirmó que no hay `base64`, `<image>`, `<filter>` ni `feGaussianBlur`.
- La inspección de las transformaciones confirmó grosores efectivos del grabado de `[0.12, 0.18, 0.28] mm` en las tres piezas.
- Se regeneraron `tarjeta-*.svg`, todos los PNG de `png/` y `revision.html`.

### Limitaciones

- Las cajas de contacto usan reservas geométricas declaradas para el diseño y una fuente `Avenir Next`; una imprenta que sustituya la fuente puede variar el ancho. Para producción final se recomienda empaquetar la fuente o convertir el texto a curvas después de aprobar el contenido.
- Los valores de opacidad y mínimo de línea mejoran el riesgo de pérdida, pero no sustituyen una prueba física ni la especificación de tinta plana/acabado metálico con el proveedor de impresión.

## Corrección final — aislamiento de texto secundario

### Cambios aplicados

- Se añadió `panel-contactos` vectorial negro, con opacidad `0.94`, detrás de las cuatro líneas de contacto del frente. El panel cubre por completo el bloque `y=38.7–49.5 mm` sin cubrir el grabado ni el nombre.
- La variante vertical recibió un `panel-contactos` negro con opacidad `0.94`, que cubre sus tres líneas de contacto entre `y=75.0–90.5 mm`.
- El reverso ahora usa `panel-secundario` negro con opacidad `0.94` y altura ampliada (`21.2 mm`): cubre el descriptor, lema y todas las líneas de servicio, incluido el último renglón que antes sobrepasaba el panel.
- Los textos secundarios se declararon como `data-role="texto-secundario"`, se subieron a opacidad `0.96` (lema `0.98`) y se incrementaron moderadamente sus tamaños y pesos para lectura a 300 ppp.
- Se añadió una octava prueba que exige paneles, cobertura vertical de sus bloques, opacidad mínima del panel y contraste mínimo de los textos secundarios. La suite sigue comprobando la ausencia de filtros, imágenes incrustadas y base64.

### Comandos y resultados

```sh
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
~/ComfyUI/venv/bin/python build_tarjeta.py
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
```

- La prueba nueva falló inicialmente por ausencia de `panel-contactos`; después de implementar los paneles y regenerar, **8/8 pruebas** pasaron.
- Se revisaron visualmente los tres PNG a 300 ppp. Contactos, lema y servicios quedan sobre reservas negras limpias; no se superponen con curvas densas. El grabado permanece fuera de los paneles y conserva los grosores efectivos `0.12/0.18/0.28 mm`.
- Se regeneraron los SVG, las seis exportaciones PNG y `revision.html`.

### Limitaciones

- La mejora de contraste se verificó en el PNG de referencia a 300 ppp. Aún debe realizarse una prueba física con la tinta, papel y método de acabado seleccionados por la imprenta.
