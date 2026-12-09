#!/usr/bin/env python3
"""Logotipo SOSMIN — malla de voladura.

La malla reproduce una voladura en banco vista en planta, tal como se dibuja en
un plan de perforación: filas de taladros sobre retícula triangular (espaciado
horizontal S y burden 0,866·S, la separación real de una malla equilátera).
Un taladro va marcado como punto de iniciación.

Distribución de filas (de arriba a abajo), tomada del boceto del cliente:

    4
     3
    5   ◉
     3
    4

Variantes del taladro de iniciación:
  puro   todos los taladros iguales (versión de una tinta, máxima robustez)
  anillo anillo grueso alrededor del taladro central (lectura de plano)
  lleno  disco mayor, sin anillo

Uso:  python3 build.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONCEPTOS = HERE.parent / "conceptos"

NEGRO = "#16181A"
AMBAR = "#E89422"
BLANCO = "#FFFFFF"

# ------------------------------------------------------------------ geometría
FILAS = (4, 3, 5, 3, 4)
INICIO = (2, 2)                 # fila 2 (la de 5), taladro central
S = 54.0                        # espaciamiento horizontal
R = 13.0                        # radio del taladro
BURDEN = S * 0.8660254          # separación entre filas
MARGEN = 14.0                   # margen uniforme alrededor de la tinta
ANILLO = 4.0                    # grosor del anillo de iniciación


def puntos(filas=FILAS, s=S, inicio=INICIO):
    """[(x, y, es_inicio)] con la tinta normalizada a 0,0."""
    ancho_max = (max(filas) - 1) * s
    pts = []
    for f, n in enumerate(filas):
        y = f * s * 0.8660254
        x0 = (ancho_max - (n - 1) * s) / 2
        for i in range(n):
            pts.append((x0 + i * s, y, (f, i) == inicio))
    return pts


def caja(pts, r):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r


# ------------------------------------------------------------------ símbolo
def _circulo(x, y, r, color):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}"/>'


def _anillo(x, y, r, grosor, color):
    """Anillo por diferencia de subcaminos (sin falso knock-out blanco)."""
    ri = r - grosor
    d = (f"M {x - r:.2f},{y:.2f} a {r:.2f},{r:.2f} 0 1,0 {2 * r:.2f},0 "
         f"a {r:.2f},{r:.2f} 0 1,0 {-2 * r:.2f},0 Z "
         f"M {x - ri:.2f},{y:.2f} a {ri:.2f},{ri:.2f} 0 1,0 {2 * ri:.2f},0 "
         f"a {ri:.2f},{ri:.2f} 0 1,0 {-2 * ri:.2f},0 Z")
    return f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>'


def simbolo(color=NEGRO, acento=None, variante="anillo",
            filas=FILAS, inicio=INICIO, r=R, s=S):
    """Devuelve (svg, ancho, alto, caja_util)."""
    pts = puntos(filas, s, inicio)
    x0, y0, x1, y1 = caja(pts, r)
    w = (x1 - x0) + 2 * MARGEN
    h = (y1 - y0) + 2 * MARGEN
    dx = MARGEN - x0
    dy = MARGEN - y0

    cuerpo = []
    for (px, py, es) in pts:
        x, y = px + dx, py + dy
        if es and variante == "anillo":
            # diana: anillo + disco interior separados por un hueco
            cuerpo.append(_anillo(x, y, r, 0.40 * r, acento or color))
            cuerpo.append(_circulo(x, y, 0.34 * r, acento or color))
        elif es and variante == "hueco":
            # taladro hueco, convención de plano de perforación
            cuerpo.append(_anillo(x, y, r, 0.42 * r, acento or color))
        elif es and variante == "lleno":
            cuerpo.append(_circulo(x, y, 1.50 * r, acento or color))
        else:
            cuerpo.append(_circulo(x, y, r, color))

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
           f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
           f'  <title id="t">SOSMIN — malla de voladura</title>\n'
           f'  ' + "\n  ".join(cuerpo) + "\n</svg>\n")
    return svg, w, h, (x1 - x0, y1 - y0)


# ------------------------------------------------------------------ logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def _cuerpo(svg):
    """Extrae los elementos de dibujo de un SVG del propio generador."""
    ini = svg.index("</title>") + len("</title>")
    return svg[ini:svg.rindex("</svg>")].strip()


def lockup_horizontal(color=NEGRO, acento=None, variante="lleno"):
    d, wx, wy, ww, wh = wordmark()
    sim, sw, sh, (iw, ih) = simbolo(color, acento, variante)
    alto_sim = 126.0                      # altura de la tinta del símbolo
    esc_sim = alto_sim / ih
    ancho_sim = iw * esc_sim
    alto_txt = 52.0                       # altura de la tinta del logotipo
    esc_txt = alto_txt / wh
    ancho_txt = ww * esc_txt
    hueco = 42.0
    pad = 20.0
    w = pad * 2 + ancho_sim + hueco + ancho_txt
    h = pad * 2 + alto_sim
    # el margen interno del símbolo se cancela para alinear tinta con tinta
    off = MARGEN * esc_sim

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">SOSMIN</title>\n'
            f'  <g transform="translate({pad - off:.2f},{pad - off:.2f}) '
            f'scale({esc_sim:.6f})">{_cuerpo(sim)}</g>\n'
            f'  <g transform="translate({pad + ancho_sim + hueco:.2f},'
            f'{pad + (alto_sim - alto_txt) / 2 - wy * esc_txt:.2f}) '
            f'scale({esc_txt:.6f}) translate({-wx:.2f},0)">'
            f'<path fill="{color}" d="{d}"/></g>\n'
            f'</svg>\n')


def lockup_vertical(color=NEGRO, acento=None, variante="lleno"):
    d, wx, wy, ww, wh = wordmark()
    sim, sw, sh, (iw, ih) = simbolo(color, acento, variante)
    alto_sim = 116.0
    esc_sim = alto_sim / ih
    ancho_sim = iw * esc_sim
    alto_txt = 36.0
    esc_txt = alto_txt / wh
    ancho_txt = ww * esc_txt
    hueco = 24.0
    pad = 18.0
    w = pad * 2 + max(ancho_sim, ancho_txt)
    h = pad * 2 + alto_sim + hueco + alto_txt
    off = MARGEN * esc_sim

    tx = (w - ancho_txt) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">SOSMIN</title>\n'
            f'  <g transform="translate({(w - ancho_sim) / 2 - off:.2f},'
            f'{pad - off:.2f}) scale({esc_sim:.6f})">{_cuerpo(sim)}</g>\n'
            f'  <g transform="translate({tx:.2f},'
            f'{pad + alto_sim + hueco - wy * esc_txt:.2f}) scale({esc_txt:.6f}) '
            f'translate({-wx:.2f},0)"><path fill="{color}" d="{d}"/></g>\n'
            f'</svg>\n')


# ------------------------------------------------------------------ corte pequeño
def simbolo_pequeno(color=NEGRO, acento=None, variante="puro"):
    """Corte de 3 filas para 16–24 px: menos taladros y más gruesos."""
    return simbolo(color=color, acento=acento, variante=variante,
                   filas=(3, 2, 3), inicio=(1, 0), r=19.5, s=62.0)[0]


# ------------------------------------------------------------------ salida
def guardar(nombre, contenido):
    (HERE / nombre).write_text(contenido, encoding="utf-8")
    print(f"  {nombre}  ({len(contenido) // 1024} KB)")


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)

    guardar("simbolo.svg", simbolo(variante="lleno")[0])
    guardar("simbolo-puro.svg", simbolo(variante="puro")[0])
    guardar("simbolo-hueco.svg", simbolo(variante="hueco")[0])
    guardar("simbolo-lleno.svg", simbolo(variante="lleno")[0])
    guardar("simbolo-color.svg", simbolo(acento=AMBAR, variante="lleno")[0])
    guardar("simbolo-blanco.svg", simbolo(color=BLANCO, acento=AMBAR, variante="lleno")[0])
    guardar("simbolo-pequeno.svg", simbolo_pequeno())
    guardar("lockup-horizontal.svg", lockup_horizontal())
    guardar("lockup-horizontal-color.svg", lockup_horizontal(acento=AMBAR))
    guardar("lockup-vertical.svg", lockup_vertical())
    guardar("lockup-vertical-color.svg", lockup_vertical(acento=AMBAR))

    for nombre, lados in (("simbolo", (512, 64)),
                          ("simbolo-puro", (512,)),
                          ("simbolo-hueco", (512,)),
                          ("simbolo-lleno", (512,)),
                          ("simbolo-pequeno", (32, 16)),
                          ("lockup-horizontal", (1600,)),
                          ("lockup-vertical", (800,))):
        for px in lados:
            dst = HERE / "png" / f"{nombre}-{px}.png"
            subprocess.run(["inkscape", str(HERE / f"{nombre}.svg"),
                            "--export-type=png", f"--export-filename={dst}",
                            "-w", str(px)], check=True, capture_output=True)
            print(f"  png/{dst.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
