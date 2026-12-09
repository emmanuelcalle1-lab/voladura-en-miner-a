#!/usr/bin/env python3
"""Tercera ronda: marca figurativa y minimalista para SOSMIN.

  1  Roca partida     el bloque se abre por una fractura limpia.
  2  Roca taladrada   la piedra con el hueco perforado.
  3  Barreno          la broca con su filo, sobre la superficie.

Todo plano, de una tinta, sin degradados ni contornos. Uso: python3 build.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONCEPTOS = HERE.parent / "conceptos"

NEGRO = "#16181A"
AMBAR = "#E89422"
MARGEN = 16.0

# piedra base: polígono irregular de siete vértices, facetas rectas
ROCA = [(34, 166), (64, 96), (138, 66), (206, 98), (216, 164), (162, 206), (82, 200)]
CORTE = ((170, 52), (108, 218))          # línea de fractura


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


def elipse_path(cx, cy, rx, ry):
    return (f"M {cx - rx:.2f},{cy:.2f} A {rx:.2f} {ry:.2f} 0 1 0 {cx + rx:.2f},{cy:.2f} "
            f"A {rx:.2f} {ry:.2f} 0 1 0 {cx - rx:.2f},{cy:.2f} Z")


def recortar(pts, p1, p2, lado):
    """Recorta el polígono contra la semirrecta p1-p2 (Sutherland-Hodgman)."""
    vx, vy = p2[0] - p1[0], p2[1] - p1[1]

    def dist(p):
        return (vx * (p[1] - p1[1]) - vy * (p[0] - p1[0])) * lado

    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        da, db = dist(a), dist(b)
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def caja(pts_list, extra=0.0):
    xs = [p[0] for pts in pts_list for p in pts]
    ys = [p[1] for pts in pts_list for p in pts]
    return min(xs) - extra, min(ys) - extra, max(xs) + extra, max(ys) + extra


def normalizar(elems, caja_tinta, margen=MARGEN):
    x0, y0, x1, y1 = caja_tinta
    dx, dy = margen - x0, margen - y0

    def mover(m):
        return f"{float(m.group(1)) + dx:.2f},{float(m.group(2)) + dy:.2f}"

    import re
    out = [re.sub(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", mover, e) for e in elems]
    return out, (x1 - x0) + 2 * margen, (y1 - y0) + 2 * margen, (x1 - x0, y1 - y0)


# --------------------------------------------------------------------------- 1
def roca_partida(color=NEGRO, acento=None):
    """La piedra se abre por una fractura; el trozo derecho sale despedido."""
    izq = recortar(ROCA, *CORTE, lado=1)
    der = recortar(ROCA, *CORTE, lado=-1)
    import math
    cx = sum(p[0] for p in der) / len(der)
    cy = sum(p[1] for p in der) / len(der)
    ang = math.radians(11.0)
    der = [((x - cx) * math.cos(ang) - (y - cy) * math.sin(ang) + cx + 24.0,
            (x - cx) * math.sin(ang) + (y - cy) * math.cos(ang) + cy - 6.0)
           for x, y in der]
    elems = [f'<path fill="{color}" d="{poly(izq)}"/>',
             f'<path fill="{acento or color}" d="{poly(der)}"/>']
    return normalizar(elems, caja([izq, der]))


# --------------------------------------------------------------------------- 2
def roca_taladrada(color=NEGRO, acento=None):
    """La piedra con el taladro perforado, en planta."""
    cx, cy, r = 126.0, 130.0, 25.0
    d = poly(ROCA) + " " + elipse_path(cx, cy, r, r)
    elems = [f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>']
    if acento:
        elems.insert(0, f'<path fill="{acento}" d="{elipse_path(cx, cy, r, r)}"/>')
    return normalizar(elems, caja([ROCA]))


# --------------------------------------------------------------------------- 3
def casco(color=NEGRO, acento=None):
    """Casco de minero de perfil: la seguridad como objeto de la faena."""
    base = 156.0
    casquete = (f"M 58,{base:.2f} C 58,86 88,54 128,54 "
                f"C 168,54 198,86 198,{base:.2f} Z")
    ala = "M 34,156 L 222,156 L 222,170 L 34,170 Z"
    elems = [
        f'<path fill="{color}" d="{casquete}"/>',
        f'<path fill="{acento or color}" d="{ala}"/>',
    ]
    return normalizar(elems, caja([[(34, 54), (222, 170)]]))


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
    hueco, pad = 34.0, 16.0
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


DEFS = {
    "1": ("Roca partida", roca_partida),
    "2": ("Roca taladrada", roca_taladrada),
    "3": ("Casco", casco),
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
