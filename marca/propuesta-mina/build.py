#!/usr/bin/env python3
"""Propuesta de símbolo SOSMIN: la boca de mina.

Geometría única para todas las piezas. Uso: python3 build.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONCEPTOS = HERE.parent / "conceptos"

NEGRO = "#16181A"
ORO = "#C9A24B"
BLANCO = "#FFFFFF"
MARGEN = 16.0

# Cordillera: dos cumbres y el valle interandino. Ángulos limpios.
CORDILLERA = [(4, 176), (46.7, 102), (77.9, 120), (116, 54), (160, 98), (238, 176)]
# Boca de mina: arco de medio punto apoyado en la base.
ARCO_CX, ARCO_BASE, ARCO_ANCHO, ARCO_PATA = 116, 176, 50, 12


def poly(pts):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def arco(cx, base, ancho, pata):
    r = ancho / 2
    x0, x1 = cx - r, cx + r
    y = base - pata - r
    return (f"M {x0:.2f},{base:.2f} L {x0:.2f},{y:.2f} "
            f"A {r:.2f} {r:.2f} 0 0 1 {x1:.2f},{y:.2f} "
            f"L {x1:.2f},{base:.2f} Z")


def mover(d, dx, dy):
    return re.sub(r"(-?\d+\.?\d*),(-?\d+\.?\d*)",
                  lambda m: f"{float(m.group(1)) + dx:.2f},{float(m.group(2)) + dy:.2f}", d)


X0 = min(p[0] for p in CORDILLERA) - MARGEN
Y0 = min(p[1] for p in CORDILLERA) - MARGEN
ANCHO = max(p[0] for p in CORDILLERA) + MARGEN - X0
ALTO = max(p[1] for p in CORDILLERA) + MARGEN - Y0
DX, DY = MARGEN - min(p[0] for p in CORDILLERA), MARGEN - min(p[1] for p in CORDILLERA)

D_MONTE = mover(poly(CORDILLERA), DX, DY)
D_ARCO = mover(arco(ARCO_CX, ARCO_BASE, ARCO_ANCHO, ARCO_PATA), DX, DY)


def svg(children, w, h, titulo, fondo=None):
    fondo_tag = f'\n  <rect width="{w:.2f}" height="{h:.2f}" fill="{fondo}"/>' if fondo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">{titulo}</title>{fondo_tag}\n'
            f'  ' + "\n  ".join(children) + "\n</svg>\n")


# --------------------------------------------------------------------------- símbolo
def simbolo(c1=NEGRO, c2=ORO):
    return svg([f'<path fill="{c2}" d="{D_ARCO}"/>',
                f'<path fill="{c1}" fill-rule="evenodd" d="{D_MONTE} {D_ARCO}"/>'],
               ANCHO, ALTO, "SOSMIN")


def simbolo_tinta(color=NEGRO):
    return svg([f'<path fill="{color}" fill-rule="evenodd" d="{D_MONTE} {D_ARCO}"/>'],
               ANCHO, ALTO, "SOSMIN")


def simbolo_invertido():
    return simbolo(BLANCO, ORO)


def simbolo_invertido_tinta():
    return simbolo_tinta(BLANCO)


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def _simbolo(escala, tx, ty, c1, c2):
    return (f'<g transform="translate({tx:.2f},{ty:.2f}) scale({escala:.6f})">'
            f'<path fill="{c2}" d="{D_ARCO}"/>'
            f'<path fill="{c1}" fill-rule="evenodd" d="{D_MONTE} {D_ARCO}"/></g>')


def _texto(escala, tx, ty, color):
    d, wx, wy, _, _ = wordmark()
    return (f'<g transform="translate({tx:.2f},{ty:.2f}) scale({escala:.6f}) '
            f'translate({-wx:.2f},0)"><path fill="{color}" d="{d}"/></g>')


def horizontal(c1=NEGRO, c2=ORO, txt=NEGRO, alto_sim=108.0):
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


def vertical(c1=NEGRO, c2=ORO, txt=NEGRO, alto_sim=120.0):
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
    piezas = {
        "simbolo": (simbolo(), 640),
        "simbolo-tinta": (simbolo_tinta(), 640),
        "simbolo-invertido": (simbolo_invertido(), 640),
        "simbolo-invertido-tinta": (simbolo_invertido_tinta(), 640),
        "lockup": (horizontal(), 1600),
        "lockup-tinta": (horizontal(NEGRO, NEGRO, NEGRO), 1600),
        "lockup-invertido": (horizontal(BLANCO, ORO, BLANCO), 1600),
        "lockup-invertido-tinta": (horizontal(BLANCO, BLANCO, BLANCO), 1600),
        "lockup-vertical": (vertical(), 900),
    }
    for nombre, (txt, ancho) in piezas.items():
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

    print(f"símbolo {ANCHO:.0f}×{ALTO:.0f}   piezas: {len(piezas)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
