#!/usr/bin/env python3
"""Emblema SOSMIN — monolínea de grabado con cuatro acentos de color plano.

Una sola escena circular: sol, luna, cordilleras, el explosivista con casco
y uniforme, y un árbol de cacao al pie. Se genera dos veces:

  emblema.svg        una tinta (verde grabado), todo a línea
  emblema-color.svg  igual, con relleno plano en sol, piel, uniforme,
                     hojas y mazorcas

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
R = 282.0

CREMA = "#FAF8F4"
TINTA = "#1E3A2E"
ORO = "#C9A24B"
ROJO = "#CC3218"
PIEL = "#EFB189"
VERDE = "#3E8443"
NARANJA = "#D98324"

G = 6.4


def st(fill: str | None = None, w: float = G) -> str:
    return (f'fill="{fill or "none"}" stroke="{TINTA}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"')


# ----------------------------------------------------------------- cielo
def sol(color: bool) -> str:
    c = f'<circle cx="482" cy="138" r="28" fill="{ORO if color else "none"}" stroke="{TINTA}" stroke-width="{G}"/>'
    rayos = []
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        x1, y1 = 482 + math.cos(a) * 40, 138 + math.sin(a) * 40
        x2, y2 = 482 + math.cos(a) * 54, 138 + math.sin(a) * 54
        rayos.append(f'<path d="M {x1:.1f},{y1:.1f} L {x2:.1f},{y2:.1f}" {st()}/>')
    return c + "".join(rayos)


def luna() -> str:
    cx, cy, r1, r2 = 132.0, 150.0, 27.0, 24.0
    dx, dy = 12.0, -8.0
    d = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(r1 * r1 - a * a, 0.0))
    px, py = cx + a * dx / d, cy + a * dy / d
    ux, uy = -dy / d, dx / d
    x1, y1 = px + h * ux, py + h * uy
    x2, y2 = px - h * ux, py - h * uy
    return (f'<path d="M {x1:.1f},{y1:.1f} A {r1} {r1} 0 1 0 {x2:.1f},{y2:.1f} '
            f'A {r2} {r2} 0 0 1 {x1:.1f},{y1:.1f} Z" {st()}/>')


def nube() -> str:
    return (f'<path d="M 214,214 q -4,-24 20,-26 q 6,-22 30,-16 q 22,-2 24,18 '
            f'q 20,2 18,24 z" {st()}/>')


def montanas() -> str:
    xs = (-10, 70, 130, 200, 262, 330, 400, 468, 540, 610)
    atras_y = (384, 306, 356, 290, 348, 300, 352, 306, 358, 320)
    frente_y = (456, 386, 430, 372, 424, 380, 428, 386, 434, 400)
    atras = " ".join(f"{'M' if i == 0 else 'L'} {x},{y}"
                     for i, (x, y) in enumerate(zip(xs, atras_y)))
    frente = " ".join(f"{'M' if i == 0 else 'L'} {x},{y}"
                      for i, (x, y) in enumerate(zip(xs, frente_y)))
    return f'<path d="{atras}" {st()}/><path d="{frente}" {st()}/>'


# ----------------------------------------------------------------- figura
TORSO = ("M 244,610 C 248,514 284,458 352,428 L 366,404 L 434,404 L 448,428 "
         "C 516,458 552,514 556,610 Z")

CABEZA = ("M 326,258 A 74,74 0 0 1 474,258 C 474,342 462,400 436,406 "
          "L 436,434 L 364,434 L 364,406 C 338,400 326,342 326,258 Z")


def busto(color: bool) -> str:
    o = [f'<path d="{TORSO}" {st(ROJO if color else CREMA)}/>',
         f'<path d="{CABEZA}" {st(PIEL if color else CREMA)}/>']

    # ala del casco
    o.append(f'<path d="M 310,258 Q 400,274 490,258" {st()}/>')
    # nervios
    o.append(f'<path d="M 370,192 C 364,216 360,238 360,258" {st(w=G * 0.72)}/>')
    o.append(f'<path d="M 430,192 C 436,216 440,238 440,258" {st(w=G * 0.72)}/>')
    # lámpara
    o.append(f'<circle cx="400" cy="214" r="15" {st()}/>')
    o.append(f'<circle cx="400" cy="214" r="6" {st(w=G * 0.72)}/>')

    # orejas
    o.append(f'<path d="M 327,316 q -13,4 -11,18 q 2,14 14,14" {st(w=G * 0.78)}/>')
    o.append(f'<path d="M 473,316 q 13,4 11,18 q -2,14 -14,14" {st(w=G * 0.78)}/>')

    # cejas
    o.append(f'<path d="M 350,280 q 21,-11 42,-2" {st(w=G * 0.85)}/>')
    o.append(f'<path d="M 408,278 q 21,-9 42,2" {st(w=G * 0.85)}/>')

    # ojos
    o.append(f'<circle cx="371" cy="304" r="6.4" fill="{TINTA}"/>')
    o.append(f'<circle cx="429" cy="304" r="6.4" fill="{TINTA}"/>')

    # gafas de seguridad
    o.append(f'<rect x="343" y="286" width="53" height="38" rx="13" {st(w=G * 0.78)}/>')
    o.append(f'<rect x="404" y="286" width="53" height="38" rx="13" {st(w=G * 0.78)}/>')
    o.append(f'<path d="M 396,304 L 404,304" {st(w=G * 0.78)}/>')
    o.append(f'<path d="M 343,302 L 327,306 M 457,302 L 473,306" {st(w=G * 0.78)}/>')

    # nariz y boca
    o.append(f'<path d="M 400,318 q -8,11 2,14" {st(w=G * 0.78)}/>')
    o.append(f'<path d="M 379,356 q 21,13 42,0" {st(w=G * 0.85)}/>')

    # cuello y escote
    o.append(f'<path d="M 364,406 L 364,432 M 436,406 L 436,432" {st(w=G * 0.8)}/>')
    o.append(f'<path d="M 352,430 Q 400,414 448,430" {st()}/>')
    o.append(f'<path d="M 356,428 L 400,482 L 444,428" {st()}/>')
    o.append(f'<path d="M 400,486 L 400,600" {st()}/>')

    # banda reflectante
    if color:
        o.append(f'<path d="M 256,554 Q 400,538 544,554 L 544,584 Q 400,568 256,584 Z" '
                 f'fill="#EDE7D9" stroke="none"/>')
    o.append(f'<path d="M 258,556 Q 400,540 542,556" {st(w=G * 0.7)}/>')
    o.append(f'<path d="M 258,582 Q 400,566 542,582" {st(w=G * 0.7)}/>')

    # bolsillo
    o.append(f'<rect x="452" y="494" width="48" height="40" rx="7" {st(w=G * 0.78)}/>')
    return "".join(o)


# ----------------------------------------------------------------- cacao
def hoja_cacao(x, y, L, A, ang, color):
    d = (f"M 0,0 C {A:.1f},{-L * 0.30:.1f} {A:.1f},{-L * 0.74:.1f} 0,{-L:.1f} "
         f"C {-A:.1f},{-L * 0.74:.1f} {-A:.1f},{-L * 0.30:.1f} 0,0 Z")
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<path d="{d}" {st(VERDE if color else CREMA)}/>'
            f'<path d="M 0,{-L * 0.10:.1f} L 0,{-L * 0.82:.1f}" {st(w=G * 0.62)}/></g>')


def mazorca(x, y, rx, ry, ang, color):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'{st(NARANJA if color else CREMA)}/>'
            f'<path d="M {-rx * 0.38:.1f},{-ry * 0.86:.1f} Q {-rx * 0.66:.1f},0 '
            f'{-rx * 0.38:.1f},{ry * 0.86:.1f}" {st(w=G * 0.55)}/>'
            f'<path d="M {rx * 0.38:.1f},{-ry * 0.86:.1f} Q {rx * 0.66:.1f},0 '
            f'{rx * 0.38:.1f},{ry * 0.86:.1f}" {st(w=G * 0.55)}/>'
            f'</g>')


def cacao(color: bool) -> str:
    o = []
    # tronco
    o.append(f'<path d="M 196,624 C 199,570 202,516 205,466" {st()}/>')
    o.append(f'<path d="M 214,624 C 211,570 208,516 205,466" {st()}/>')
    # copa: tallos cortos y hojas grandes
    for ang, L, A in ((-156, 58, 22), (-112, 72, 28), (-66, 78, 30),
                      (-20, 64, 25), (26, 50, 20)):
        rad = math.radians(ang)
        bx = 205 + math.sin(rad) * 16
        by = 466 - math.cos(rad) * 16
        o.append(f'<path d="M 205,470 L {bx:.1f},{by:.1f}" {st(w=G * 0.66)}/>')
        o.append(hoja_cacao(bx, by, L, A, ang, color))
    # rama baja
    o.append(f'<path d="M 207,500 L 230,490" {st(w=G * 0.66)}/>')
    o.append(hoja_cacao(232, 488, 40, 16, 150, color))
    # mazorcas pegadas al tronco
    o.append(mazorca(183, 514, 18, 34, -16, color))
    o.append(mazorca(226, 552, 15, 28, 15, color))
    return "".join(o)


# ----------------------------------------------------------------- salida
def svg(color: bool) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}"
     width="{W:.0f}" height="{H:.0f}" shape-rendering="geometricPrecision">
<title>SOSMIN — explosivista y cacao</title>
<defs><clipPath id="c"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath></defs>
<rect width="{W:.0f}" height="{H:.0f}" fill="{CREMA}"/>
<g clip-path="url(#c)">
{montanas()}
{sol(color)}
{luna()}
{nube()}
{busto(color)}
{cacao(color)}
</g>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{TINTA}" stroke-width="{G * 1.4:.1f}"/>
</svg>
"""


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    for nombre, color in (("emblema", False), ("emblema-color", True)):
        archivo = HERE / f"{nombre}.svg"
        archivo.write_text(svg(color), encoding="utf-8")
        for px in (1024, 512, 256, 128, 64, 48):
            subprocess.run(["inkscape", str(archivo), "--export-type=png",
                            f"--export-filename={HERE / 'png' / f'{nombre}-{px}.png'}",
                            "-w", str(px)], check=True, capture_output=True)
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
