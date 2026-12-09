#!/usr/bin/env python3
"""Emblema SOSMIN — explosivista en el paisaje andino.

Escena circular de ilustración plana: cielo, siluetas de montaña, sol a la
derecha, luna pequeña a la izquierda, y en primer plano un explosivista con
casco blanco, gafas de seguridad y uniforme rojo, entre hojas verdes.

Todo es vectorial, sin imágenes incrustadas.

Uso: python3 build.py
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

W = H = 600.0
CX = CY = 300.0
R = 288.0

# ---------------------------------------------------------------- paleta
CREMA = "#FBF3E2"
CIELO = "#46D3D8"
NUBE = "#FFFFFF"
SOL = "#F0C24C"
LUNA = "#FFF6DC"

MONTE_LEJOS = "#A6D6D2"
MONTE_MEDIO = "#7BB3AE"
MONTE_CERCA = "#4F8D89"

ROJO = "#CC3218"
ROJO_OSC = "#9E240D"
ROJO_CLARO = "#E2553A"
BLANCO = "#FBFAF6"
BLANCO_SOMBRA = "#E3DFD2"
PIEL = "#F0B489"
PIEL_SOMBRA = "#D9906A"
PELO = "#2B2724"
LENTE = "#EAF7F8"
MARCO = "#33302C"
ACERO = "#E4E8EB"
ACERO_OSC = "#B6BDC3"
ORO = "#C9A24B"

VERDE1 = "#2F6634"
VERDE2 = "#3E8443"
VERDE3 = "#57A24B"
VERDE4 = "#79C25E"


# ---------------------------------------------------------------- piezas
def nube(cx: float, cy: float, w: float, color: str = NUBE) -> str:
    h = w * 0.26
    return (f'<g fill="{color}">'
            f'<rect x="{cx - w / 2:.1f}" y="{cy - h * 0.5:.1f}" width="{w:.1f}" '
            f'height="{h:.1f}" rx="{h / 2:.1f}"/>'
            f'<circle cx="{cx - w * 0.22:.1f}" cy="{cy - h * 0.72:.1f}" r="{h * 0.62:.1f}"/>'
            f'<circle cx="{cx + w * 0.02:.1f}" cy="{cy - h * 0.95:.1f}" r="{h * 0.80:.1f}"/>'
            f'<circle cx="{cx + w * 0.27:.1f}" cy="{cy - h * 0.66:.1f}" r="{h * 0.56:.1f}"/>'
            f'</g>')


def sol(cx: float, cy: float, r: float, color: str = SOL, rayos: int = 8) -> str:
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="{color}"/>']
    for i in range(rayos):
        a = 2 * math.pi * i / rayos
        x1, y1 = cx + math.cos(a) * r * 1.30, cy + math.sin(a) * r * 1.30
        x2, y2 = cx + math.cos(a) * r * 1.66, cy + math.sin(a) * r * 1.66
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{color}" stroke-width="{r * 0.17:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def luna(cx: float, cy: float, r: float, color: str = LUNA, mordida: str = CIELO) -> str:
    """Creciente: círculo de luz con un mordisco del color del cielo."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="{color}"/>'
            f'<circle cx="{cx + r * 0.44:.1f}" cy="{cy - r * 0.24:.1f}" '
            f'r="{r * 0.94:.1f}" fill="{mordida}"/>')


def hoja(x: float, y: float, largo: float, ancho: float, ang: float,
         relleno: str, vena: str | None = None, borde: str | None = None) -> str:
    """Hoja lobulada con el pie en (x, y), creciendo hacia arriba."""
    L, A = largo, ancho
    d = [f"M 0,0",
         f"Q {-A * 0.72:.1f},{-L * 0.10:.1f} {-A * 0.50:.1f},{-L * 0.24:.1f}",
         f"Q {-A * 0.88:.1f},{-L * 0.30:.1f} {-A * 0.48:.1f},{-L * 0.42:.1f}",
         f"Q {-A * 0.84:.1f},{-L * 0.48:.1f} {-A * 0.40:.1f},{-L * 0.60:.1f}",
         f"Q {-A * 0.62:.1f},{-L * 0.67:.1f} {-A * 0.24:.1f},{-L * 0.79:.1f}",
         f"Q {-A * 0.32:.1f},{-L * 0.88:.1f} 0,{-L:.1f}",
         f"Q {A * 0.32:.1f},{-L * 0.88:.1f} {A * 0.24:.1f},{-L * 0.79:.1f}",
         f"Q {A * 0.62:.1f},{-L * 0.67:.1f} {A * 0.40:.1f},{-L * 0.60:.1f}",
         f"Q {A * 0.84:.1f},{-L * 0.48:.1f} {A * 0.48:.1f},{-L * 0.42:.1f}",
         f"Q {A * 0.88:.1f},{-L * 0.30:.1f} {A * 0.50:.1f},{-L * 0.24:.1f}",
         f"Q {A * 0.72:.1f},{-L * 0.10:.1f} 0,0 Z"]
    out = [f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">',
           f'<path d="{" ".join(d)}" fill="{relleno}"'
           + (f' stroke="{borde}" stroke-width="{max(2.0, A * 0.055):.1f}"' if borde else "")
           + '/>']
    if vena:
        out.append(f'<path d="M 0,{-L * 0.06:.1f} L 0,{-L * 0.78:.1f}" fill="none" '
                   f'stroke="{vena}" stroke-width="{max(1.6, A * 0.05):.1f}" '
                   f'stroke-linecap="round" opacity="0.55"/>')
    out.append("</g>")
    return "".join(out)


def montanas() -> str:
    lejos = ("M -20,438 L 52,338 L 108,392 L 172,300 L 236,386 L 300,318 "
             "L 366,398 L 430,336 L 500,404 L 560,352 L 620,412 L 620,620 L -20,620 Z")
    medio = ("M -20,486 L 60,404 L 126,462 L 198,380 L 268,452 L 338,400 "
             "L 408,468 L 480,412 L 548,470 L 620,432 L 620,620 L -20,620 Z")
    cerca = ("M -20,540 L 54,470 L 124,524 L 196,456 L 268,516 L 340,472 "
             "L 412,524 L 486,478 L 556,528 L 620,498 L 620,620 L -20,620 Z")
    return (f'<path d="{lejos}" fill="{MONTE_LEJOS}"/>'
            f'<path d="{medio}" fill="{MONTE_MEDIO}"/>'
            f'<path d="{cerca}" fill="{MONTE_CERCA}"/>')


TORSO = ("M 246,620 C 250,500 276,428 336,400 L 372,388 L 450,388 L 486,400 "
         "C 546,428 572,500 576,620 Z")


def torso() -> str:
    out = [f'<path d="{TORSO}" fill="{ROJO}"/>']

    # camiseta en la abertura
    out.append(f'<path d="M 376,388 L 446,388 L 411,458 Z" fill="#3B3A38"/>')

    # solapas del cuello
    out.append(f'<path d="M 376,388 L 411,458 L 366,404 Z" fill="{ROJO_CLARO}"/>')
    out.append(f'<path d="M 446,388 L 411,458 L 456,404 Z" fill="{ROJO_CLARO}"/>')

    # banda reflectante
    out.append(f'<g clip-path="url(#cuerpo)">'
               f'<path d="M 230,506 Q 411,492 592,506 L 592,532 Q 411,518 230,532 Z" '
               f'fill="{ACERO}"/>'
               f'<path d="M 230,506 Q 411,492 592,506 L 592,512 Q 411,498 230,512 Z" '
               f'fill="{ACERO_OSC}" opacity="0.65"/>'
               f'</g>')

    # cremallera
    out.append(f'<path d="M 411,462 L 411,620" stroke="{ROJO_OSC}" stroke-width="5" '
               f'fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="411" cy="466" r="5" fill="{ORO}"/>')

    # bolsillo
    out.append(f'<path d="M 452,486 h 36 a 5 5 0 0 1 5 5 v 30 a 5 5 0 0 1 -5 5 h -36 '
               f'a 5 5 0 0 1 -5 -5 v -30 a 5 5 0 0 1 5 -5 Z" fill="{ROJO_CLARO}"/>')
    out.append(f'<path d="M 447,498 h 46" stroke="{ROJO_OSC}" stroke-width="3"/>')
    return "".join(out)


def cabeza() -> str:
    out = []

    # cuello
    out.append(f'<path d="M 389,344 h 44 v 56 h -44 Z" fill="{PIEL_SOMBRA}"/>')

    # orejas
    out.append(f'<ellipse cx="352" cy="308" rx="9" ry="13" fill="{PIEL}"/>')
    out.append(f'<ellipse cx="470" cy="308" rx="9" ry="13" fill="{PIEL}"/>')

    # cara
    out.append(f'<ellipse cx="411" cy="304" rx="57" ry="64" fill="{PIEL}"/>')

    # cejas
    out.append(f'<path d="M 366,283 q 16,-7 33,-1" stroke="{PELO}" stroke-width="6" '
               f'fill="none" stroke-linecap="round"/>')
    out.append(f'<path d="M 456,283 q -16,-7 -33,-1" stroke="{PELO}" stroke-width="6" '
               f'fill="none" stroke-linecap="round"/>')

    # ojos
    out.append(f'<ellipse cx="384" cy="303" rx="5" ry="6.4" fill="{PELO}"/>')
    out.append(f'<ellipse cx="438" cy="303" rx="5" ry="6.4" fill="{PELO}"/>')

    # nariz
    out.append(f'<path d="M 411,312 q -6,10 3,12" stroke="{PIEL_SOMBRA}" stroke-width="4" '
               f'fill="none" stroke-linecap="round"/>')

    # boca
    out.append(f'<path d="M 396,338 q 15,10 30,0" stroke="#8E4A33" stroke-width="4.5" '
               f'fill="none" stroke-linecap="round"/>')

    # gafas de seguridad: montura fina, lente claro, brillo diagonal
    out.append(f'<g fill="{LENTE}" fill-opacity="0.30" stroke="#4A4A46" stroke-width="2.8">'
               f'<rect x="360" y="288" width="45" height="31" rx="11"/>'
               f'<rect x="417" y="288" width="45" height="31" rx="11"/>'
               f'</g>')
    out.append(f'<path d="M 405,302 h 12" stroke="#4A4A46" stroke-width="2.8"/>')
    out.append(f'<path d="M 360,300 l -11,4 M 462,300 l 11,4" stroke="#4A4A46" stroke-width="2.8"/>')
    out.append(f'<path d="M 368,312 l 11,-13 M 425,312 l 11,-13" stroke="{BLANCO}" '
               f'stroke-width="3" stroke-linecap="round" opacity="0.75"/>')

    # casco: cúpula baja, ala recta y lámpara frontal
    out.append(f'<path d="M 342,258 C 344,206 374,182 411,182 C 448,182 478,206 480,258 Z" '
               f'fill="{BLANCO}"/>')
    out.append(f'<path d="M 378,190 C 372,212 368,236 368,258" stroke="{BLANCO_SOMBRA}" '
               f'stroke-width="2.4" fill="none" opacity="0.85"/>')
    out.append(f'<path d="M 444,190 C 450,212 454,236 454,258" stroke="{BLANCO_SOMBRA}" '
               f'stroke-width="2.4" fill="none" opacity="0.85"/>')
    out.append(f'<rect x="332" y="254" width="158" height="24" rx="12" fill="{BLANCO}"/>')
    out.append(f'<path d="M 336,274 h 150" stroke="{BLANCO_SOMBRA}" stroke-width="3" '
               f'opacity="0.85"/>')
    # lámpara frontal
    out.append(f'<circle cx="411" cy="238" r="14" fill="#F4D478"/>')
    out.append(f'<circle cx="411" cy="238" r="8.5" fill="{ORO}"/>')
    out.append(f'<circle cx="407.8" cy="234.8" r="2.8" fill="{BLANCO}" opacity="0.9"/>')

    return "".join(out)


def escena() -> str:
    out = [f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="{CIELO}"/>']
    out.append(sol(486, 138, 34))
    out.append(luna(112, 132, 30))
    out.append(nube(168, 214, 96))
    out.append(nube(292, 156, 74))
    out.append(nube(96, 300, 66))
    out.append(montanas())
    out.append(torso())
    out.append(cabeza())

    # vegetación al pie: ramillete bajo, sin tapar el uniforme
    out.append(hoja(150, 664, 196, 66, -30, VERDE1, VERDE3, "#24512B"))
    out.append(hoja(206, 672, 222, 74, -12, VERDE2, VERDE4, "#24512B"))
    out.append(hoja(262, 676, 236, 78, 4, VERDE3, VERDE4, "#24512B"))
    out.append(hoja(316, 668, 200, 68, 20, VERDE3, VERDE2, "#24512B"))
    out.append(hoja(588, 678, 164, 54, 36, VERDE2, VERDE3, "#24512B"))
    return "".join(out)


def svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}"
     width="{W:.0f}" height="{H:.0f}" shape-rendering="geometricPrecision">
<title>SOSMIN — explosivista</title>
<defs>
  <clipPath id="circulo"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath>
  <clipPath id="cuerpo"><path d="{TORSO}"/></clipPath>
</defs>
<rect width="{W:.0f}" height="{H:.0f}" fill="{CREMA}"/>
<g clip-path="url(#circulo)">
{escena()}
</g>
</svg>
"""


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    archivo = HERE / "emblema.svg"
    archivo.write_text(svg(), encoding="utf-8")
    for px in (1024, 512, 256, 128):
        subprocess.run(["inkscape", str(archivo), "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'emblema-{px}.png'}",
                        "-w", str(px)], check=True, capture_output=True)
    print(f"emblema.svg {archivo.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
