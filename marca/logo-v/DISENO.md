# Diseño: logotipo SOSMIN — malla de voladura en V

## Intención

Sustituir los tres conceptos anteriores por un símbolo que un ingeniero de
voladura reconozca de inmediato y que un cliente no técnico lea como una marca
seria. La dirección elegida es la **malla de voladura en V**: la vista en planta
de una voladura en banco, con los taladros en filas alternadas y la secuencia de
encendido abriéndose desde el vértice hacia la cara libre.

Se descartan la dinamita con mecha, la bomba, la llama y la estrella de
explosión por ser clichés y por confundirse con el pictograma normativo de
peligro GHS.

## Qué debe comunicar

- Voladura y explosivos, sin dibujar explosivos.
- Precisión de ingeniería: todo construido con geometría, no a pulso.
- Control y método, no potencia ni riesgo.
- Solidez suficiente para competir con consultoras grandes.

## Público

Pequeña y mediana minería y canteras de Ecuador. Se verá en tarjeta, membretes,
informes técnicos, casco, vehículo y pantalla de móvil.

## Construcción

- Lienzo del símbolo: ajustado a la tinta más 14 u de margen en los cuatro
  lados (269.00 × 240.06).
- Retícula de taladros: círculos perfectos de radio 13 u.
- Filas alternadas sobre retícula triangular equilátera (espaciamiento 54 u,
  burden 46,77 u), como una malla real.
- Distribución de filas tomada del boceto del cliente: 4 · 3 · 5 · 3 · 4.
- Un solo taladro marcado como punto de iniciación: disco de 1,5 × el radio en
  el centro geométrico de la malla.
- Sin trazos a pulso, sin degradados, sin sombras.
- El hueco entre taladros es de 28 u, más de un diámetro: sobrevive a 32 px.

## Variantes obligatorias

- Símbolo maestro en una tinta.
- Símbolo con el taladro de iniciación en ámbar (única concesión de color).
- Símbolo invertido para fondo oscuro.
- Corte reducido para 16–24 px (menos filas).
- Lockup horizontal y vertical con el logotipo SOSMIN en curvas.

## Color y tipografía

Propuesta, revisable:

- Negro de marca `#16181A`.
- Ámbar de iniciación `#E89422`.
- Tipografía Avenir Next 700 con tracking amplio, convertida a curvas.

## No objetivos

- No representar cartuchos, mechas, llamas ni humo.
- No usar degradados ni efectos.
- No reutilizar la geometría de Banqueo, Traza o Testigo.
- No depender de una fuente viva en el archivo final.

## Entregables

```
marca/logo-v/build.py            generador (geometría + variantes)
marca/logo-v/simbolo.svg         símbolo maestro, una tinta
marca/logo-v/simbolo-color.svg   iniciación en ámbar
marca/logo-v/simbolo-blanco.svg  invertido
marca/logo-v/simbolo-puro.svg    sin énfasis
marca/logo-v/simbolo-hueco.svg   taladro hueco (alternativa)
marca/logo-v/simbolo-pequeno.svg corte 3·2·3 para 16–32 px
marca/logo-v/lockup-*.svg        horizontal y vertical, negro y color
marca/logo-v/png/                512, 64, 32 y 16 px
marca/logo-v/presentacion.html   hoja de revisión
marca/logo-v/AUDITORIA.md        resultado de svg_audit y pruebas
```

## Criterios de aceptación

1. `svg_audit.py` sin hallazgos críticos.
2. Legible a 16 px sin perder la lectura de malla.
3. Funciona en una tinta y sobre negro.
4. Sin texto vivo, sin ráster, sin filtros.
5. Símbolo reconocible sin el nombre al lado.
