# Auditoría del logotipo SOSMIN — malla de voladura

Fecha: 2026-12-06 · Archivos auditados con `svg_audit.py` (skill `logo-design`).

## Geometría final

| Parámetro | Valor |
|---|---|
| Retícula | triangular equilátera (burden = 0.866 · espaciamiento) |
| Espaciamiento horizontal | 54 u |
| Burden (entre filas) | 46.77 u |
| Radio del taladro | 13 u |
| Filas (arriba → abajo) | 4 · 3 · 5 · 3 · 4 |
| Taladro de iniciación | fila central, índice 2 (centro exacto) |
| Diámetro del taladro de iniciación | 39 u (1.5 ×) |
| Margen de la tinta al lienzo | 14 u en los cuatro lados |
| viewBox del símbolo | 269.00 × 240.06 |

La malla es exactamente la del boceto del cliente. La única decisión añadida es
el taladro de iniciación: el mismo patrón con un taladro marcado, que es como se
señala el punto de encendido en un plan de perforación.

## Resultado de la auditoría

| Archivo | Colores | Anclas | Puntuación | Hallazgos |
|---|---|---|---|---|
| `simbolo.svg` | 1 | 57 | **99/100** | INFO: viewBox fraccionario |
| `simbolo-color.svg` | 2 | 57 | **99/100** | INFO: viewBox fraccionario |
| `simbolo-blanco.svg` | 2 | 57 | **99/100** | INFO: viewBox fraccionario |
| `simbolo-pequeno.svg` | 1 | 24 | **99/100** | INFO: viewBox fraccionario |
| `lockup-horizontal.svg` | 1 | 212 | 89/100 | WARN: 6 ángulos del logotipo a 0.5° de 90°/60° · INFO: complejidad |
| `lockup-vertical.svg` | 1 | 212 | 89/100 | ídem |

### Sobre los avisos

- **viewBox fraccionario (INFO).** La altura sale de 4 × 46.765… + 2 × 13 + 28 =
  240.06. Redondear el burden rompería la retícula equilátera exacta, que es
  justamente el argumento técnico de la marca. Se mantiene la geometría exacta;
  el viewBox fraccionario no es un defecto de producción.
- **Ángulos casi limpios en el lockup (WARN).** Provienen del trazado del
  logotipo (Avenir Next 700 convertido a curvas), no del símbolo. Son los
  remates de la S; el propio auditor los marca como esperables en tipografía.
- **Complejidad 212 anclas.** Es el logotipo en curvas. El símbolo solo tiene 57.

## Comprobaciones manuales

| Prueba | Resultado |
|---|---|
| Texto vivo (`<text>`) | 0 en todos los archivos |
| Ráster (`<image>`) | 0 |
| Filtros, degradados, sombras | 0 |
| Una tinta | Sí: `#16181A` |
| Invertido | Sí: blanco `#FFFFFF` + ámbar |
| Contraste del ámbar sobre negro | correcto (naranja `#E89422` sobre `#0B0C0D`) |
| Márgenes del lockup horizontal | L61 R61 T61 B61 px a 1600 px de ancho — simétrico |
| Márgenes del lockup vertical | L60 R60 T60 B60 px a 800 px de ancho — simétrico |
| Legible a 16 px con el símbolo maestro | **No** — 19 taladros se convierten en ruido |
| Legible a 16 px con el corte pequeño | Sí, 3 · 2 · 3 con taladros de r 19.5 |

## Decisión sobre el tamaño pequeño

El símbolo maestro se usa desde 40 px. Por debajo se usa `simbolo-pequeno.svg`,
una malla reducida de tres filas (3 · 2 · 3) con taladros más gruesos. Es una
práctica estándar: el dibujo se simplifica para conservar la lectura, no para
cambiar la marca.

## Pendiente

- Elegir la variante del taladro de iniciación: disco mayor, malla pura o
  taladro hueco.
- Una vez elegida: generar favicon `.ico`, PDF de imprenta y manual de uso.
