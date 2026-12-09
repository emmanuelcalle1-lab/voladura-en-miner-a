# Revisión final independiente — tarjeta SOSMIN negro-oro

**Fecha:** 2026-12-06  
**Alcance:** `marca/tarjeta/negro-oro/` y artefactos regenerados.  
**Fuentes revisadas:** spec, plan, informe de implementación actualizado, revisión anterior y la sección **“Corrección final — aislamiento de texto secundario”** del informe de implementación.

## Veredicto

# PASS

La entrega final cumple los requisitos técnicos revisados. Los ocho tests del proyecto pasan, los tres SVG son XML válido y vectoriales, los tamaños físicos y metadatos de los PNG son correctos, el grabado conserva los tres grosores efectivos solicitados y los paneles aíslan los textos secundarios sin cubrir el grabado ni la marca.

Solo queda como recomendación de producción —no como fallo técnico de esta entrega— realizar una prueba física de imprenta con el papel, tinta/acabado dorado y flujo tipográfico definitivos.

## Evidencia ejecutada

### 1. Suite del proyecto

Comando ejecutado desde `marca/tarjeta/negro-oro/`:

```sh
~/ComfyUI/venv/bin/python -m unittest -v test_tarjeta.py
```

Resultado: **8/8 OK**.

Se verificaron XML/prohibiciones, PNG 4K y 300 ppp, lienzos SVG, cajas de contacto, grosores efectivos, mínimos estructurales, paneles de reserva y referencias de `revision.html`.

### 2. Corte, sangrado y lienzos

El generador declara:

- Corte: **90 × 50 mm**.
- Sangrado: **3 mm por lado**.
- Lienzo horizontal: **96 × 56 mm**.
- Lienzo vertical: **56 × 96 mm**.

Atributos inspeccionados:

- `tarjeta-frente.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-reverso.svg`: `width="96.0mm"`, `height="56.0mm"`, `viewBox="0 0 96.0 56.0"`.
- `tarjeta-frente-vertical.svg`: `width="56.0mm"`, `height="96.0mm"`, `viewBox="0 0 56.0 96.0"`.

**Resultado: PASS.**

### 3. SVG vectorial y restricciones de contenido

Los tres SVG fueron parseados con `xml.etree.ElementTree` y la fuente se inspeccionó textualmente.

- XML válido en las tres piezas.
- `base64`: ausente.
- `<image`: ausente.
- `<filter`: ausente.
- `feGaussianBlur`: ausente.
- `blur`: ausente.

El `radialGradient` usado para el halo es vectorial y no constituye una imagen, filtro ni desenfoque.

**Resultado: PASS.**

### 4. PNG 4K y PNG de imprenta

Inspección independiente con Pillow:

| Archivo | Dimensiones | Resolución |
|---|---:|---:|
| `tarjeta-frente-4k.png` | 4096 × 2389 px | — |
| `tarjeta-reverso-4k.png` | 4096 × 2389 px | — |
| `tarjeta-frente-vertical-4k.png` | 2389 × 4096 px | — |
| `tarjeta-frente-300ppp.png` | 1134 × 661 px | 299.9994 × 299.9994 ppp |
| `tarjeta-reverso-300ppp.png` | 1134 × 661 px | 299.9994 × 299.9994 ppp |
| `tarjeta-frente-vertical-300ppp.png` | 661 × 1134 px | 299.9994 × 299.9994 ppp |

Las proporciones corresponden a 96:56 y 56:96 dentro del redondeo entero de píxeles.

**Resultado: PASS.**

### 5. Grabado y grosores efectivos

En cada `<g id="grabado">` se multiplicó el `stroke-width` local por la escala declarada en `transform="... scale(...)"`.

| Pieza | Grosores efectivos comprobados |
|---|---|
| Frente | **0.12, 0.18, 0.28 mm** |
| Reverso | **0.12, 0.18, 0.28 mm** |
| Vertical | **0.12, 0.18, 0.28 mm** |

Los paths declaran además `data-effective-stroke="0.12"`, `"0.18"` y `"0.28"`; el grupo usa `fill="none"`, `stroke-linecap="round"` y `stroke-linejoin="round"`.

**Resultado: PASS.**

### 6. Paneles, contraste y separación del grabado

Inspección XML y raster independiente:

- Frente horizontal: `panel-contactos` cubre `x=39.8–64.0`, `y=38.7–49.5`, opacidad `0.94`; cubre las cuatro líneas de contacto.
- Frente vertical: `panel-contactos` cubre `x=7.5–48.5`, `y=75.0–90.5`, opacidad `0.94`; cubre las tres líneas de contacto.
- Reverso: `panel-secundario` cubre `x=19.0–77.0`, `y=24.6–45.8`, opacidad `0.94`; cubre descriptor, lema y las tres líneas de servicios, incluido `AGUA Y CIERRE`.

Todos los textos con `data-role="texto-secundario"` tienen opacidad mínima `0.96`, salvo el lema, que tiene `0.98`.

La comprobación raster sobre los PNG de 300 ppp encontró regiones de panel predominantemente negras:

- Frente horizontal: fracción oscura aproximada **0.927**.
- Reverso: fracción oscura aproximada **0.925**.
- Frente vertical: fracción oscura aproximada **0.967**.

Las cajas aproximadas del grabado no intersectan ningún panel:

- Frente: grabado aproximadamente `x=8.06–34.59`, `y=14.36–42.76`.
- Reverso: grabado aproximadamente `x=39.85–56.06`, `y=4.70–22.06`.
- Vertical: grabado aproximadamente `x=14.66–41.19`, `y=9.16–37.56`.

Por tanto, los paneles no cubren ni el grabado ni la marca principal.

**Resultado: PASS.**

### 7. Margen seguro y textos

El margen seguro declarado es `7.5 ≤ x ≤ 87.5` y `7.5 ≤ y ≤ 48.5` para el formato horizontal.

Las cajas declaradas de contacto del frente son:

- Teléfono: `41.10, 59.10, 39.55, 41.30`.
- Correo: `41.10, 62.10, 41.90, 43.65`.
- Web: `41.10, 54.10, 44.25, 46.00`.
- Ubicación: `41.10, 59.10, 46.60, 48.35`.

El correo completo `emanuelcalle1@gmail.com` está presente en una sola línea y su reserva termina en `x=62.10`, muy dentro del límite seguro. Los demás textos están compuestos dentro del área segura; el fondo, curvas y paneles pueden extenderse al sangrado como corresponde.

**Resultado: PASS.**

### 8. Reproducción y tablero

Se regeneraron en memoria `frente()`, `reverso()` y `frente_vertical()` y se compararon byte a byte con los SVG entregados: **coinciden**.

`revision.html` existe y referencia las tres piezas:

- `tarjeta-frente.svg`.
- `tarjeta-reverso.svg`.
- `tarjeta-frente-vertical.svg`.

También están presentes las seis exportaciones PNG esperadas en `png/`.

**Resultado: PASS.**

## Recomendación final

No quedan fallos técnicos bloqueantes en los requisitos revisados. Antes de una tirada comercial, conviene pedir una **prueba física de imprenta** para confirmar la reproducción del oro, el contraste sobre el sustrato, el registro y la fuente `Avenir Next` (o convertir la tipografía a curvas según el flujo de preprensa). Esto es una recomendación de producción, no un FAIL de la entrega digital.
