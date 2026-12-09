# SOSMIN · tres conceptos de logo

Fecha: 6 dic 2026. Método: skill `logo-design` (brief → geometría → auditoría → prueba a 16 px).

Todos los SVG son de un solo color, sin degradados, sin texto vivo y con el logotipo
convertido a contornos. Paleta: azul `#1E3A5F`, ámbar `#E89422`.

## Los conceptos

| # | Nombre | Idea | Qué dice del negocio |
|---|---|---|---|
| 01 | **Banqueo** | La inicial S construida como tres bancos unidos por dos rampas; esquinas a 45°. | Minería, sin dibujar una montaña. S y SOSMIN se refuerzan. |
| 02 | **Traza** | Cuatro lecturas que decaen sobre una línea base; la última en ámbar. | Voladura controlada: menos vibración, mejor fragmentación. |
| 03 | **Testigo** | Disco de perforación cortado a 30° con las dos mitades desplazadas. | Ensayo, geotecnia, dato. La más abstracta y la más propia. |

## Archivos

Por concepto (`a`, `b`, `c`):

```
concept-X.svg               símbolo, una tinta (negro)
concept-X-color.svg         símbolo, azul + ámbar
concept-X-white.svg         símbolo, blanco para fondos oscuros
concept-X-lockup.svg        símbolo + SOSMIN, una tinta
concept-X-lockup-color.svg  lockup en color
png/                        rasterizados: 512, 64, 32, 16 y lockup 1600 px
```

- `build_concepts.py` — genera todo (geometría + contornos con Inkscape).
- `conceptos.html` — tablero de presentación (se abre en el navegador).
- `wordmark-d.txt` — caché del logotipo ya convertido a contornos.

## Auditoría

| Archivo | Puntuación | Notas |
|---|---|---|
| `concept-a.svg` | 100/100 | sin hallazgos |
| `concept-b.svg` | 99/100 | centrado óptico revisado |
| `concept-c.svg` | 100/100 | sin hallazgos |

Comparación con el logo anterior (`marca/logo-sosmin-lockup.svg`): 38/100, 13 colores,
3 degradados, texto vivo, blancos pintados sobre color y un detalle que desaparece a 48 px.

## Pendiente al elegir

1. Elegir concepto; los otros dos quedan como reserva.
2. Tipografía definitiva (hoy Avenir Next 700, del sistema).
3. Refinar trazos y huecos a la medida final y congelar el SVG maestro.
4. Entregar el juego completo: símbolo, lockups, una tinta, reverso, favicon y manual.
