# Tarjeta SOSMIN Topografía Minera Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir una tarjeta SOSMIN horizontal de 90 × 50 mm con sangrado, inspirada en la referencia negra y dorada, con curvas topográficas y grabado minero vectoriales, además de exportaciones 4K y 300 ppp.

**Architecture:** Un generador Python independiente en `marca/tarjeta/negro-oro/` reutilizará el campo topográfico y el trazador de líneas existentes en `marca/placa/`. El generador producirá SVG con unidades físicas en milímetros y usará Inkscape únicamente para rasterizar copias PNG verificables.

**Tech Stack:** Python 3, NumPy, SciPy, Inkscape, SVG, PNG.

**Spec:** `docs/superpowers/specs/2026-12-06-tarjeta-sosmin-topografia-design.md`

## Global Constraints

- Corte: **90 × 50 mm**.
- Sangrado: **3 mm por lado**.
- Lienzo con sangrado: **96 × 56 mm**.
- PNG 4K: 4096 px en el lado largo.
- PNG de referencia para imprenta: 300 ppp.
- SVG sin imágenes incrustadas, sin desenfoque y sin filtros de rasterización.
- Paleta: negro `#0B0C0D`, oro `#C9A24B`, oro claro `#E4CB93`, crema `#F3EEE3`.
- No copiar la marca, textos ni composición exacta de la referencia.
- No introducir datos de contacto no confirmados.

## Review Focus

- **Contenido fuera del corte:** el sangrado debe extender el fondo y las curvas, pero el marco y el texto deben permanecer dentro del margen seguro; comprobarlo en el SVG.
- **Legibilidad a tamaño real:** el nombre, correo y teléfono deben conservar separación y no mezclarse con las curvas; comprobarlo en el PNG de 300 ppp.
- **Nítidez vectorial:** el SVG no debe contener `base64`, `<image>`, `feGaussianBlur` ni filtros; comprobarlo con XML y búsqueda textual.
- **Proporción 4K:** las exportaciones deben conservar exactamente la relación 96:56 y tener 4096 px en el lado largo; comprobar dimensiones con Pillow.
- **Reutilización del grabado:** el grabado debe conservar trazos finos, medios y gruesos sin convertirse en una masa rellena; comprobar que el SVG use `fill="none"` y varios `stroke-width`.

---

### Task 1: Generador vectorial de la tarjeta

**Files:**
- Create: `marca/tarjeta/negro-oro/build_tarjeta.py`
- Read-only dependencies: `marca/placa/build_placa.py`, `marca/placa/esqueleto.py`, `marca/placa/grabado-original.png`

**Interfaces:**
- Consumes: `campo()` y `segmentos()` de `marca/placa/build_placa.py`; `esqueleto.trazar()` de `marca/placa/esqueleto.py`.
- Produces: `frente() -> str`, `reverso() -> str`, `frente_vertical() -> str` y una función de exportación de SVG a PNG.

- [ ] **Step 1: Implementar las constantes de producción**

  Definir corte `90 × 50 mm`, sangrado `3 mm`, lienzo `96 × 56 mm`, margen seguro y la paleta exacta de la especificación. No usar píxeles como unidad geométrica del SVG.

- [ ] **Step 2: Implementar las curvas topográficas**

  Crear una función que genere niveles finos y líneas directoras sobre el lienzo completo, con trazos dorados de `0.13 mm` y `0.26 mm`, sin rellenos ni filtros.

- [ ] **Step 3: Integrar el grabado vectorial**

  Usar `esqueleto.trazar()` y colocar sus tres clases de trazos dentro de un `<g>` con `fill="none"`, `stroke-linecap="round"` y `stroke-linejoin="round"`. El trazado debe poder cambiar de escala sin incrustar el PNG original.

- [ ] **Step 4: Implementar el frente**

  Componer las curvas y el grabado hacia el lateral izquierdo; ubicar a la derecha SOSMIN, Emmanuel Calle Romero, cargo y los datos de contacto confirmados. Mantener texto y marco dentro del margen seguro.

- [ ] **Step 5: Implementar el reverso**

  Componer una variante con el grabado, SOSMIN, “SOSTENIBILIDAD MINERA”, el lema corporativo y las cinco líneas de servicio ya aprobadas.

- [ ] **Step 6: Implementar la variante vertical de referencia**

  Generar una versión 50 × 90 mm únicamente como exploración adicional, sin sustituir el formato horizontal regular elegido.

### Task 2: Exportación y tablero de revisión

**Files:**
- Modify: `marca/tarjeta/negro-oro/build_tarjeta.py`
- Create: `marca/tarjeta/negro-oro/revision.html`
- Create: `marca/tarjeta/negro-oro/png/`

**Interfaces:**
- Consumes: los SVG producidos por Task 1.
- Produces: SVG finales, PNG 4K, PNG 300 ppp y una página local de comparación.

- [ ] **Step 1: Exportar SVG y PNG**

  Crear `tarjeta-frente.svg`, `tarjeta-reverso.svg` y `tarjeta-frente-vertical.svg`; exportar el horizontal a `4096 × 2389 px` aproximadamente para conservar 96:56 y a `1063 × 661 px` a 300 ppp.

- [ ] **Step 2: Crear el tablero de revisión**

  Mostrar frente, reverso, variante vertical y una nota visible con medidas, resolución y restricciones vectoriales. La vista no debe redimensionar de forma que oculte problemas de legibilidad.

### Task 3: Verificación de producción

**Files:**
- Verify: `marca/tarjeta/negro-oro/tarjeta-*.svg`
- Verify: `marca/tarjeta/negro-oro/png/*.png`

**Interfaces:**
- Consumes: todos los artefactos generados por Task 2.
- Produces: comprobación reproducible de dimensiones, XML y ausencia de ráster.

- [ ] **Step 1: Validar XML y ausencia de ráster**

  Parsear los SVG con `xml.etree.ElementTree`; comprobar que sean XML válidos y que no contengan `base64`, `<image>`, `feGaussianBlur` ni `<filter>`.

- [ ] **Step 2: Validar dimensiones y resolución**

  Leer los PNG con Pillow y comprobar que los 4K tengan 4096 px en el lado largo, que los PNG de imprenta sean 300 ppp por su tamaño calculado y que las proporciones sean correctas.

- [ ] **Step 3: Revisar el contenido textual y el margen**

  Buscar en los SVG el nombre, correo, teléfono, dominio, medidas y lema; comprobar que sus coordenadas estén dentro del corte y margen seguro cuando corresponda.

- [ ] **Step 4: Abrir el tablero para revisión visual**

  Abrir `revision.html` y revisar frente, reverso y detalle del grabado. Si una línea queda demasiado tenue o un texto pierde legibilidad, ajustar los valores y repetir la exportación.

