#!/usr/bin/env python3
"""Quinta ronda: homenaje a la minería del Ecuador.

  A  Boca de mina   cordillera andina con la entrada de la mina en oro.
  B  Veta           la cordillera con la veta de oro cruzando la roca.
  C  Banco          la cordillera con dos bancos de explotación excavados.

Uso: python3 build.py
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
ORO = "#C9A24B"
MARGEN = 16.0

# Cordillera: dos cumbres y el valle interandino entre ellas.
CORDILLERA = [(4, 176), (46.7, 102), (77.9, 120), (116, 54), (160, 98), (238, 176)]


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


def arco(cx, base, ancho, alto_pata):
    """Entrada de mina: dos patas y medio punto."""
    r = ancho / 2
    x0, x1 = cx - r, cx + r
    y = base - alto_pata - r
    return (f"M {x0:.2f},{base:.2f} L {x0:.2f},{y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 1 {x1:.2f},{y:.2f} "
            f"L {x1:.2f},{base:.2f} Z")


def caja(pts_list, extra=0.0):
    xs = [p[0] for pts in pts_list for p in pts]
    ys = [p[1] for pts in pts_list for p in pts]
    return min(xs) - extra, min(ys) - extra, max(xs) + extra, max(ys) + extra


def normalizar(elems, caja_tinta, margen=MARGEN):
    x0, y0, x1, y1 = caja_tinta
    dx, dy = margen - x0, margen - y0

    def mover(m):
        return f"{float(m.group(1)) + dx:.2f},{float(m.group(2)) + dy:.2f}"

    out = [re.sub(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", mover, e) for e in elems]
    return out, (x1 - x0) + 2 * margen, (y1 - y0) + 2 * margen, (x1 - x0, y1 - y0)


def banda(p1, p2, w1, w2):
    vx, vy = p2[0] - p1[0], p2[1] - p1[1]
    n = math.hypot(vx, vy)
    nx, ny = -vy / n, vx / n
    return [(p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
            (p2[0] + nx * w2 / 2, p2[1] + ny * w2 / 2),
            (p2[0] - nx * w2 / 2, p2[1] - ny * w2 / 2),
            (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2)]


# --------------------------------------------------------------------------- A
def boca(color=NEGRO, acento=None):
    """Cordillera con la boca de mina abierta al pie, en oro."""
    a = arco(116, 176, 50, 12)
    elems = []
    if acento:
        elems.append(f'<path fill="{acento}" d="{a}"/>')
    # el resto de la montaña, con el arco recortado
    elems.append(f'<path fill="{color}" d="{poly(CORDILLERA)} {a}" fill-rule="evenodd"/>')
    return normalizar(elems, caja([CORDILLERA]))


# --------------------------------------------------------------------------- B
def veta(color=NEGRO, acento=None):
    """La cordillera con la veta de oro cruzando la roca."""
    v = banda((120.0, 40.0), (188.0, 176.0), 16.0, 26.0)
    elems = []
    if acento:
        elems.append(f'<path fill="{acento}" d="{poly(v)}"/>')
    elems.append(f'<path fill="{color}" fill-rule="evenodd" d="{poly(CORDILLERA)} {poly(v)}"/>')
    return normalizar(elems, caja([CORDILLERA]))


# --------------------------------------------------------------------------- C
def banco(color=NEGRO, acento=None):
    """Cordillera con dos bancos de explotación excavados en el flanco."""
    perfil = [(6, 176), (58, 96), (92, 122), (132, 56),
              (158, 88), (192, 88), (192, 110), (214, 110), (214, 134), (234, 176)]
    elems = [f'<path fill="{color}" d="{poly(perfil)}"/>']
    if acento:
        elems.append(f'<path fill="{acento}" d="{rect(158, 88, 192, 97)}"/>')
        elems.append(f'<path fill="{acento}" d="{rect(192, 110, 214, 119)}"/>')
    return normalizar(elems, caja([perfil]))


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def lockup(elems, iw, ih, color=NEGRO):
    d, wx, wy, ww, wh = wordmark()
    alto_sim = 106.0
    k = alto_sim / ih
    ancho_sim = iw * k
    alto_txt = 41.0
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco, pad = 34.0, 14.0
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
    "a": ("Boca de mina", boca),
    "b": ("Veta", veta),
    "c": ("Banco", banco),
}


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    for clave, (nombre, fn) in DEFS.items():
        elems, w, h, (iw, ih) = fn()
        (HERE / f"concept-{clave}.svg").write_text(
            svg(elems, w, h, f"SOSMIN — {nombre}"), encoding="utf-8")
        elems_c, wc, hc, _ = fn(acento=ORO)
        (HERE / f"concept-{clave}-color.svg").write_text(
            svg(elems_c, wc, hc, f"SOSMIN — {nombre}"), encoding="utf-8")
        (HERE / f"concept-{clave}-lockup.svg").write_text(
            lockup(elems, iw, ih), encoding="utf-8")
        for px in (512, 128, 64, 48, 32, 24, 16):
            subprocess.run(["inkscape", str(HERE / f"concept-{clave}.svg"),
                            "--export-type=png",
                            f"--export-filename={HERE / 'png' / f'concept-{clave}-{px}.png'}",
                            "-w", str(px)], check=True, capture_output=True)
        subprocess.run(["inkscape", str(HERE / f"concept-{clave}-lockup.svg"),
                        "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'concept-{clave}-lockup-1200.png'}",
                        "-w", "1200"], check=True, capture_output=True)
        print(f"  {clave}  {nombre:14s} símbolo {w:.0f}×{h:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
