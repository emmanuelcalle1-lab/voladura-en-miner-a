#!/usr/bin/env python3
"""Propuesta de símbolo SOSMIN: la roca partida.

Geometría única para todas las piezas. Uso: python3 build.py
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
ORO = "#C9A24B"
BLANCO = "#FFFFFF"
MARGEN = 16.0

# Silueta: base plana (piso del banco), cinco vértices, asimetría natural.
ROCA = [(12, 168), (26, 92), (74, 34), (150, 20), (208, 78), (214, 168)]
# Corte vertical, ligeramente descentrado.
CORTE = ((122.0, 6.0), (122.0, 182.0))
DX, DY, ANG = 22.0, -14.0, 0.0


# --------------------------------------------------------------------------- geometría
def poly(pts):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def _lado(p, a, b):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def recortar(pts, p1, p2, lado):
    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        da = _lado(a, p1, p2) * lado
        db = _lado(b, p1, p2) * lado
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def piezas():
    izq = recortar(ROCA, *CORTE, lado=1)
    der = recortar(ROCA, *CORTE, lado=-1)
    cx = sum(p[0] for p in der) / len(der)
    cy = sum(p[1] for p in der) / len(der)
    a = math.radians(ANG)
    der = [((x - cx) * math.cos(a) - (y - cy) * math.sin(a) + cx + DX,
            (x - cx) * math.sin(a) + (y - cy) * math.cos(a) + cy + DY)
           for x, y in der]
    return izq, der


IZQ, DER = piezas()
X0 = min(p[0] for q in (IZQ, DER) for p in q) - MARGEN
Y0 = min(p[1] for q in (IZQ, DER) for p in q) - MARGEN
ANCHO = max(p[0] for q in (IZQ, DER) for p in q) + MARGEN - X0
ALTO = max(p[1] for q in (IZQ, DER) for p in q) + MARGEN - Y0

D_IZQ = poly([(x - X0, y - Y0) for x, y in IZQ])
D_DER = poly([(x - X0, y - Y0) for x, y in DER])


def svg(children, w, h, titulo, fondo=None):
    fondo_tag = f'\n  <rect width="{w:.2f}" height="{h:.2f}" fill="{fondo}"/>' if fondo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">{titulo}</title>{fondo_tag}\n'
            f'  ' + "\n  ".join(children) + "\n</svg>\n")


# --------------------------------------------------------------------------- símbolo
def simbolo(c1=NEGRO, c2=AMBAR):
    return svg([f'<path fill="{c1}" d="{D_IZQ}"/>',
                f'<path fill="{c2}" d="{D_DER}"/>'],
               ANCHO, ALTO, "SOSMIN")


def simbolo_tinta(color=NEGRO):
    return svg([f'<path fill="{color}" d="{D_IZQ}"/>',
                f'<path fill="{color}" d="{D_DER}"/>'],
               ANCHO, ALTO, "SOSMIN")


def simbolo_invertido():
    return svg([f'<path fill="{BLANCO}" d="{D_IZQ}"/>',
                f'<path fill="{AMBAR}" d="{D_DER}"/>'],
               ANCHO, ALTO, "SOSMIN")


def simbolo_invertido_tinta():
    return svg([f'<path fill="{BLANCO}" d="{D_IZQ}"/>',
                f'<path fill="{BLANCO}" d="{D_DER}"/>'],
               ANCHO, ALTO, "SOSMIN")


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def _texto(escala, tx, ty, color):
    d, wx, wy, _, _ = wordmark()
    return (f'<g transform="translate({tx:.2f},{ty:.2f}) scale({escala:.6f}) '
            f'translate({-wx:.2f},0)"><path fill="{color}" d="{d}"/></g>')


def _simbolo(escala, tx, ty, c1, c2):
    return (f'<g transform="translate({tx:.2f},{ty:.2f}) scale({escala:.6f})">'
            f'<path fill="{c1}" d="{D_IZQ}"/><path fill="{c2}" d="{D_DER}"/></g>')


def horizontal(c1=NEGRO, c2=AMBAR, txt=NEGRO, alto_sim=108.0):
    d, wx, wy, ww, wh = wordmark()
    k = alto_sim / ALTO
    ancho_sim = ANCHO * k
    alto_txt = alto_sim * 0.39
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco, pad = alto_sim * 0.33, alto_sim * 0.13
    w = pad * 2 + ancho_sim + hueco + ancho_txt
    h = pad * 2 + alto_sim
    return svg([
        _simbolo(k, pad, pad, c1, c2),
        _texto(s, pad + ancho_sim + hueco, pad + (alto_sim - alto_txt) / 2 - wy * s, txt),
    ], w, h, "SOSMIN")


def vertical(c1=NEGRO, c2=AMBAR, txt=NEGRO, alto_sim=120.0):
    d, wx, wy, ww, wh = wordmark()
    k = alto_sim / ALTO
    ancho_sim = ANCHO * k
    alto_txt = alto_sim * 0.30
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco = alto_sim * 0.30
    pad = alto_sim * 0.13
    w = max(ancho_sim, ancho_txt) + pad * 2
    h = pad * 2 + alto_sim + hueco + alto_txt
    return svg([
        _simbolo(k, (w - ancho_sim) / 2, pad, c1, c2),
        _texto(s, (w - ancho_txt) / 2, pad + alto_sim + hueco - wy * s, txt),
    ], w, h, "SOSMIN")


# --------------------------------------------------------------------------- salida
def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    piezas_svg = {
        "simbolo": (simbolo(), 640),
        "simbolo-oro": (simbolo(NEGRO, ORO), 640),
        "simbolo-tinta": (simbolo_tinta(), 640),
        "simbolo-invertido": (simbolo_invertido(), 640),
        "simbolo-invertido-tinta": (simbolo_invertido_tinta(), 640),
        "lockup": (horizontal(), 1600),
        "lockup-oro": (horizontal(NEGRO, ORO), 1600),
        "lockup-tinta": (horizontal(NEGRO, NEGRO, NEGRO), 1600),
        "lockup-invertido": (horizontal(BLANCO, AMBAR, BLANCO), 1600),
        "lockup-invertido-tinta": (horizontal(BLANCO, BLANCO, BLANCO), 1600),
        "lockup-vertical": (vertical(), 900),
    }
    for nombre, (txt, ancho) in piezas_svg.items():
        (HERE / f"{nombre}.svg").write_text(txt, encoding="utf-8")
        subprocess.run(["inkscape", str(HERE / f"{nombre}.svg"),
                        "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'{nombre}.png'}",
                        "-w", str(ancho)], check=True, capture_output=True)

    for px in (256, 128, 64, 48, 32, 24, 16):
        subprocess.run(["inkscape", str(HERE / "simbolo.svg"),
                        "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'simbolo-{px}.png'}",
                        "-w", str(px)], check=True, capture_output=True)

    print(f"símbolo {ANCHO:.0f}×{ALTO:.0f}   piezas: {len(piezas_svg)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
