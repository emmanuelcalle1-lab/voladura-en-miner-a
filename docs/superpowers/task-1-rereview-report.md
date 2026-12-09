# Segunda revisión independiente — tarjeta SOSMIN negro-oro

**Fecha:** 2026-12-06  
**Alcance:** `marca/tarjeta/negro-oro/` contra el spec, el plan, el informe de implementación actualizado y la revisión anterior.

## Veredicto

# FAIL

Las comprobaciones reproducibles solicitadas pasan completamente (**7/7**), y los artefactos cumplen las restricciones XML, vectoriales, dimensionales y de grosores efectivos. Sin embargo, la revisión visual de las salidas a 300 ppp detecta un problema de producción que las pruebas no modelan: el texto secundario de servicios/contacto usa tamaños y opacidades muy bajos sobre curvas doradas densas, por lo que no conserva una legibilidad robusta a tamaño real. No recomiendo aprobar una tirada física sin ajustar ese contraste/aislamiento y repetir la prueba visual.

## Comprobaciones ejecutadas

### Pruebas del proyecto

Comando ejecutado desde `marca/tarjeta/negro-oro/`:

```sh
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
```

Resultado: **7/7 OK**.

### XML y restricciones vectoriales

Inspección independiente con `xml.etree.ElementTree` y búsqueda textual en los tres SVG:

- `tarjeta-frente.svg`: XML válido.
- `tarjeta-reverso.svg`: XML válido.
- `tarjeta-frente-vertical.svg`: XML válido.
- No aparece `base64`.
- No aparece `<image`.
- No aparece `<filter`.
- No aparece `feGaussianBlur`.
- No aparece `blur`.

**Resultado: PASS.**

### Dimensiones físicas SVG

- `tarjeta-frente.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-reverso.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-frente-vertical.svg`: `width="56.0mm"`, `height="96.0mm"`, `viewBox="0 0 56.0 96.0"`.

**Resultado: PASS.**

### PNG y resolución

Inspección independiente con Pillow:

- `tarjeta-frente-4k.png`: `4096 × 2389 px`.
- `tarjeta-reverso-4k.png`: `4096 × 2389 px`.
- `tarjeta-frente-vertical-4k.png`: `2389 × 4096 px`.
- PNG horizontales a 300 ppp: `1134 × 661 px`, DPI leído `299.9994 × 299.9994`.
- PNG vertical a 300 ppp: `661 × 1134 px`, DPI leído `299.9994 × 299.9994`.

La relación coincide con `96:56` y `56:96` dentro del redondeo entero de píxeles.

**Resultado: PASS.**

### Margen seguro del correo y contactos

La prueba y la inspección XML confirman cuatro cajas de contacto dentro del margen seguro declarado `7.5 ≤ x ≤ 87.5`, `7.5 ≤ y ≤ 48.5`:

- Teléfono: caja `41.10,59.10,39.55,41.30`.
- Correo: caja `41.10,62.10,41.90,43.65`.
- Web: caja `41.10,54.10,44.25,46.00`.
- Ubicación: caja `41.10,59.10,46.60,48.35`.

El correo completo `emanuelcalle1@gmail.com` está presente en una sola línea y su caja termina en `x=62.10`, muy dentro del límite `x=87.50`.

**Resultado geométrico: PASS.**

### Tres grosores efectivos del grabado

Inspección de cada `<g id="grabado">`, multiplicando `stroke-width` local por la escala del grupo:

- Frente: aproximadamente `0.120`, `0.180`, `0.280 mm`.
- Reverso: aproximadamente `0.120`, `0.180`, `0.280 mm`.
- Vertical: aproximadamente `0.120`, `0.180`, `0.280 mm`.

Además, cada path declara `data-effective-stroke="0.12"`, `"0.18"` o `"0.28"`.

**Resultado: PASS.**

### Curvas y marco

En los tres SVG:

- Curvas finas: `0.16 mm`, opacidad `0.38`.
- Curvas directoras: `0.30 mm`, opacidad `0.64`.
- Marco: `0.20 mm`, opacidad `0.64`.

Todos superan los mínimos codificados por `test_tarjeta.py`.

**Resultado: PASS en la comprobación nominal de mínimos.**

## Hallazgos

### [CRÍTICO — producción visual] Texto secundario demasiado tenue sobre curvas densas

**Archivos:** `png/tarjeta-frente-300ppp.png`, `png/tarjeta-reverso-300ppp.png`, `png/tarjeta-frente-vertical-300ppp.png`; origen en `build_tarjeta.py:115-120`, `196-201`, `235-242`.

Las imágenes a 300 ppp muestran que los contactos del frente y, con mayor gravedad, las líneas de servicios del reverso están en tamaños aproximados de `0.95–1.50 mm` con opacidades entre `0.58` y `0.78`, encima de una topografía dorada muy activa. El texto pierde separación tonal y visual: en el reverso las tres líneas de servicios se perciben débiles y parcialmente confundidas con las curvas; en el frente el correo y teléfono también requieren esfuerzo para leerse. La variante vertical presenta el mismo riesgo.

Este problema **no lo detectan las 7 pruebas**, porque validan cajas geométricas, metadatos y atributos SVG, pero no contraste, interferencia de fondo ni legibilidad a tamaño físico.

**Corrección recomendada:** aislar todos los bloques de texto con una placa/panel vectorial opaco o semitransparente suficientemente grande, subir el contraste/opacidad del texto secundario y/o simplificar/retirar curvas bajo la información. Después, volver a revisar el PNG a 300 ppp a escala 1:1 y hacer una prueba física.

### [ALTA] Legibilidad del reverso no es suficiente para producción

**Archivo:** `build_tarjeta.py:226-242`.

El panel negro solo cubre el bloque del reverso hasta `base + 19.9`, mientras que el contenido llega hasta `base + 20.7`; además, los servicios se dibujan con `font-size="0.95"` y `fill-opacity="0.58"`. Visualmente, el lema y las tres líneas inferiores quedan mucho menos legibles que la marca. La prueba confirma mínimos de línea, pero no confirma que el panel cubra completamente el texto ni que el contraste sea suficiente.

**Corrección recomendada:** extender el panel para cubrir todo el bloque, aumentar su opacidad y dar a servicios/lema una reserva limpia; comprobar especialmente `AGUA Y CIERRE` y `GEOMÁTICA Y LiDAR` en impresión real.

### [MEDIA] La prueba de margen del correo valida una caja declarada, no el ancho tipográfico real

**Archivo:** `test_tarjeta.py:49-60`.

La caja `data-contact-box` es una reserva manual generada por `fila_contacto`; no se calcula a partir de la métrica real de `Avenir Next` ni de una fuente sustituta. Por eso la prueba demuestra que la reserva declarada termina en `62.10 mm`, pero no demuestra que el glifo final, incluido `letter-spacing`, termine allí. En la exportación actual el correo se ve dentro del lienzo y no aparece recortado, por lo que no es un fallo observado en esta entrega; sigue siendo una limitación de cobertura.

**Corrección recomendada:** validar la geometría con la fuente de producción o convertir el texto a curvas antes de la entrega final; alternativamente, hacer que la caja se derive de una medición tipográfica real.

## Aspectos resueltos respecto de la revisión anterior

- El correo ya no está en la segunda columna desbordada: su caja actual termina en `x=62.10 mm`.
- Los tres grosores efectivos del grabado son ahora distintos y correctos: `0.12/0.18/0.28 mm` en las tres piezas.
- Curvas y marco alcanzan los mínimos nominales codificados.
- La suite pasó de 3 a **7/7 pruebas**.
- Dimensiones SVG, PNG 4K y DPI de imprenta son correctos.
- No hay base64, imágenes incrustadas, filtros ni blur.

## Conclusión

**FAIL para aprobación de producción.** La implementación corregida pasa todos los controles automatizados solicitados, pero la revisión visual independiente a 300 ppp encuentra una deficiencia real de legibilidad en el texto secundario sobre la topografía, especialmente en el reverso. Debe corregirse el aislamiento/contraste del texto y repetirse la revisión visual y, preferiblemente, una prueba física de imprenta antes de marcar la tarjeta como lista.
