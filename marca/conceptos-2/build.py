#!/usr/bin/env python3
"""Segunda ronda de conceptos para SOSMIN (tres tipos de marca distintos).

  1  S·taladro        monograma: la S es la traza entre dos taladros.
  2  Fragmentación    bloque partido por la diagonal, mitad desplazada.
  3  Cara libre       taladro y cara libre separados por el burden.

Todos de una tinta, sin clichés de explosivo. Uso: python3 build.py
"""
from __future__ import annotations

import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONCEPTOS = HERE.parent / "conceptos"

NEGRO = "#16181A"
AMBAR = "#E89422"
MARGEN = 16.0


# --------------------------------------------------------------------------- utilidades
def svg(children, w, h, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">{titulo}</title>\n'
            f'  ' + "\n  ".join(children) + "\n</svg>\n")


def poly(pts):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def circulo(cx, cy, r, color):
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{color}"/>'


def caja_de(elems):
    """Caja de la tinta. Admite circle, path M/L y path con stroke."""
    xs, ys = [], []
    for e in elems:
        if e.startswith("<circle"):
            cx = float(re.search(r'cx="([-\d.]+)"', e).group(1))
            cy = float(re.search(r'cy="([-\d.]+)"', e).group(1))
            r = float(re.search(r'r="([-\d.]+)"', e).group(1))
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
        else:
            d = re.search(r'd="([^"]+)"', e).group(1)
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
            xs += nums[0::2]
            ys += nums[1::2]
            sw = re.search(r'stroke-width="([-\d.]+)"', e)
            if sw:
                h = float(sw.group(1)) / 2
                xs = [x - h for x in xs] + [x + h for x in xs]
                ys = [y - h for y in ys] + [y + h for y in ys]
    return min(xs), min(ys), max(xs), max(ys)


def normalizar(elems, caja, margen=MARGEN):
    x0, y0, x1, y1 = caja
    dx, dy = margen - x0, margen - y0

    def mover(m):
        return f"{float(m.group(1)) + dx:.2f},{float(m.group(2)) + dy:.2f}"

    out = []
    for e in elems:
        if e.startswith("<circle"):
            e = re.sub(r'cx="([-\d.]+)"', lambda m: f'cx="{float(m.group(1)) + dx:.2f}"', e)
            e = re.sub(r'cy="([-\d.]+)"', lambda m: f'cy="{float(m.group(1)) + dy:.2f}"', e)
            out.append(e)
        else:
            out.append(re.sub(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", mover, e))
    return out, (x1 - x0) + 2 * margen, (y1 - y0) + 2 * margen, (x1 - x0, y1 - y0)


# --------------------------------------------------------------------------- 1
def concepto_s(color=NEGRO, acento=None):
    """Monograma: una S trazada entre dos taladros."""
    cx, cy = 128.0, 128.0
    rx, ry = 52.0, 46.0
    grosor = 24.0
    r_taladro = 18.0
    d = (f"M {cx + rx:.2f},{cy - ry:.2f} "
         f"A {rx:.2f} {ry:.2f} 0 1 0 {cx:.2f},{cy:.2f} "
         f"A {rx:.2f} {ry:.2f} 0 1 1 {cx - rx:.2f},{cy + ry:.2f}")
    elems = [
        f'<path fill="none" stroke="{color}" stroke-width="{grosor:.2f}" '
        f'stroke-linecap="round" d="{d}"/>',
        circulo(cx + rx, cy - ry, r_taladro, acento or color),
        circulo(cx - rx, cy + ry, r_taladro, acento or color),
    ]
    caja = (cx - rx - r_taladro, cy - 2 * ry - grosor / 2,
            cx + rx + r_taladro, cy + 2 * ry + grosor / 2)
    return normalizar(elems, caja)


# --------------------------------------------------------------------------- 2
def concepto_frag(color=NEGRO, acento=None):
    """Bloque partido: la mitad superior se separa del resto."""
    x0, y0, lado = 44.0, 44.0, 168.0
    x1, y1 = x0 + lado, y0 + lado
    dx, dy = 22.0, -22.0
    bajo = poly([(x0, y0), (x1, y1), (x0, y1)])
    alto = poly([(x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy)])
    return normalizar([f'<path fill="{color}" d="{bajo}"/>',
                       f'<path fill="{acento or color}" d="{alto}"/>'],
                      (x0, y0 + dy, x1 + dx, y1))


# --------------------------------------------------------------------------- 3
def concepto_bloque(color=NEGRO, acento=None):
    """Bloque taladrado en axonométrica: la roca con el taladro perforado."""
    T, R, B, L = (128.0, 34.0), (208.0, 74.0), (128.0, 114.0), (48.0, 74.0)
    B2, R2, L2 = (128.0, 186.0), (208.0, 146.0), (48.0, 146.0)
    silueta = poly([T, R, R2, B2, L2, L])

    def hueco(p, q, ancho):
        vx, vy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(vx, vy)
        nx, ny = -vy / n * ancho / 2, vx / n * ancho / 2
        return poly([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny),
                     (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)])

    rx, ry = 34.0, 17.0
    elipse = (f"M {B[0] - rx:.2f},{B[1] - 40:.2f} "
              f"A {rx:.2f} {ry:.2f} 0 1 0 {B[0] + rx:.2f},{B[1] - 40:.2f} "
              f"A {rx:.2f} {ry:.2f} 0 1 0 {B[0] - rx:.2f},{B[1] - 40:.2f} Z")

    d = " ".join([silueta, hueco(B, L, 7), hueco(B, R, 7), hueco(B, B2, 7), elipse])
    elems = []
    if acento:
        elems.append(f'<path fill="{acento}" d="{elipse}"/>')
    elems.append(f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>')
    return normalizar(elems, (48.0, 34.0, 208.0, 186.0))


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def lockup(elems, iw, ih, color=NEGRO):
    d, wx, wy, ww, wh = wordmark()
    alto_sim = 112.0
    k = alto_sim / ih
    ancho_sim = iw * k
    alto_txt = 44.0
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco, pad = 32.0, 16.0
    w = pad * 2 + ancho_sim + hueco + ancho_txt
    h = pad * 2 + alto_sim
    off = MARGEN * k
    return svg([
        f'<g transform="translate({pad - off:.2f},{pad - off:.2f}) scale({k:.6f})">',
        *elems, "</g>",
        f'<g transform="translate({pad + ancho_sim + hueco:.2f},'
        f'{pad + (alto_sim - alto_txt) / 2 - wy * s:.2f}) scale({s:.6f}) '
        f'translate({-wx:.2f},0)"><path fill="{color}" d="{d}"/></g>',
    ], w, h, "SOSMIN")


# --------------------------------------------------------------------------- salida
DEFS = {
    "1": ("S taladro", concepto_s),
    "2": ("Fragmentacion", concepto_frag),
    "3": ("Bloque taladrado", concepto_bloque),
}


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    for clave, (nombre, fn) in DEFS.items():
        elems, w, h, (iw, ih) = fn()
        (HERE / f"concept-{clave}.svg").write_text(
            svg(elems, w, h, f"SOSMIN — {nombre}"), encoding="utf-8")
        elems_c, wc, hc, _ = fn(acento=AMBAR)
        (HERE / f"concept-{clave}-color.svg").write_text(
            svg(elems_c, wc, hc, f"SOSMIN — {nombre}"), encoding="utf-8")
        (HERE / f"concept-{clave}-lockup.svg").write_text(
            lockup(elems, iw, ih), encoding="utf-8")
        for px in (512, 128, 64, 32, 16):
            subprocess.run(["inkscape", str(HERE / f"concept-{clave}.svg"),
                            "--export-type=png",
                            f"--export-filename={HERE / 'png' / f'concept-{clave}-{px}.png'}",
                            "-w", str(px)], check=True, capture_output=True)
        subprocess.run(["inkscape", str(HERE / f"concept-{clave}-lockup.svg"),
                        "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'concept-{clave}-lockup-1200.png'}",
                        "-w", "1200"], check=True, capture_output=True)
        print(f"  {clave}  {nombre:16s} símbolo {w:.0f}×{h:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
