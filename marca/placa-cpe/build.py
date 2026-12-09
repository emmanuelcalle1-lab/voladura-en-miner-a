#!/usr/bin/env python3
"""Placa de marca SOSMIN en el lenguaje de la referencia: negro, curvas de
nivel en oro y emblema circular en oro.

El emblema es el paisaje de Camilo Ponce Enríquez (sol, cordillera, río y
batea) que está en ../conceptos-6/emblema.svg. Aquí solo se recolorea a oro
y se compone con la tipografía.

Genera:
  placa-h.svg   1600x1017  lockup horizontal (como la referencia)
  placa-v.svg   1080x1080  lockup vertical
  png/          los PNG exportados

Uso: python3 build.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
EMBLEMA = HERE.parent / "conceptos-6" / "emblema.svg"

NEGRO = "#0B0C0D"
ORO = "#C9A24B"
ORO_CLARO = "#E4CB93"
ORO_MATE = "#8E7A50"


# --------------------------------------------------------------------------- curvas
def campo(w: int, h: int, seed: int = 7) -> np.ndarray:
    gy, gx = 620, 760
    rng = np.random.default_rng(seed)
    n1 = gaussian_filter(rng.standard_normal((gy, gx)), 84)
    n2 = gaussian_filter(rng.standard_normal((gy, gx)), 40)
    f = n1 / np.abs(n1).max() + 0.20 * n2 / np.abs(n2).max()

    yy, xx = np.mgrid[0:gy, 0:gx]
    for cx, cy, s, a in [(0.28, 0.34, 0.17, 1.1), (0.74, 0.62, 0.21, 0.9),
                         (0.55, 0.15, 0.12, 0.6)]:
        f += a * np.exp(-(((xx / gx - cx) ** 2 + (yy / gy - cy) ** 2) / (2 * s * s)))

    f += 0.78 * (0.60 * (xx / gx) + 0.40 * (yy / gy))
    f -= f.min()
    f /= f.max()
    return f


def segmentos(f: np.ndarray, nivel: float, w: float, h: float) -> str:
    gy, gx = f.shape
    sx, sy = w / (gx - 1), h / (gy - 1)
    a, b = f[:-1, :-1], f[:-1, 1:]
    c, d = f[1:, 1:], f[1:, :-1]

    def interp(p, q):
        den = q - p
        t = np.where(np.abs(den) < 1e-12, 0.5, (nivel - p) / np.where(den == 0, 1, den))
        return np.clip(t, 0, 1)

    def edge(pa, pb, x0, y0, dx, dy):
        t = interp(pa, pb)
        return (x0 + dx * t) * sx, (y0 + dy * t) * sy

    out = []
    for (y0, x0) in zip(*np.where(
            ((a > nivel) != (b > nivel)) | ((b > nivel) != (c > nivel)) |
            ((c > nivel) != (d > nivel)) | ((d > nivel) != (a > nivel)))):
        A, B, C, D = a[y0, x0], b[y0, x0], c[y0, x0], d[y0, x0]
        pts = []
        if (A > nivel) != (B > nivel):
            pts.append(edge(A, B, x0, y0, 1, 0))
        if (B > nivel) != (C > nivel):
            pts.append(edge(B, C, x0 + 1, y0, 0, 1))
        if (C > nivel) != (D > nivel):
            pts.append(edge(C, D, x0, y0 + 1, 1, 0))
        if (D > nivel) != (A > nivel):
            pts.append(edge(D, A, x0, y0, 0, 1))
        if len(pts) == 2:
            out.append(pts[0])
            out.append(pts[1])
        elif len(pts) == 4:
            out.extend(pts)

    if not out:
        return ""
    arr = np.array(out)
    return "".join(f"M{p[0]:.1f},{p[1]:.1f}L{p[2]:.1f},{p[3]:.1f}"
                   for p in arr.reshape(-1, 4))


def curvas(w: int, h: int) -> tuple[str, str]:
    f = campo(w, h)
    finas, directoras = [], []
    for i, v in enumerate(np.linspace(0.02, 0.98, 44)):
        d = segmentos(f, float(v), w, h)
        if not d:
            continue
        (directoras if i % 5 == 2 else finas).append(d)
    return "".join(f'<path d="{d}"/>' for d in finas), \
        "".join(f'<path d="{d}"/>' for d in directoras)


# --------------------------------------------------------------------------- emblema
def grupo_emblema() -> str:
    txt = EMBLEMA.read_text(encoding="utf-8")
    i = txt.index("<g ")
    j = txt.index("</g>") + 4
    return (txt[i:j].replace("#8C6B32", ORO).replace("#8c6b32", ORO))


# --------------------------------------------------------------------------- placa
def placa(w: int, h: int, modo: str) -> str:
    finas, directoras = curvas(w, h)
    em = grupo_emblema()

    if modo == "h":
        size = 280
        k = size / 240
        em_x = w * 0.205
        em_y = (h - size) / 2
        tx = em_x + size + 66
        fs_nombre, fs_desc, fs_lema = 128, 22, 13
        y_nombre = h / 2 + fs_nombre * 0.34
        y_desc = y_nombre + 58
        y_lema = h - 78
        ancla = "start"
        tx_lema = w / 2
    else:
        size = 340
        k = size / 240
        em_x = (w - size) / 2
        em_y = 120
        tx = w / 2
        fs_nombre, fs_desc, fs_lema = 112, 19, 12
        y_nombre = em_y + size + 96
        y_desc = y_nombre + 52
        y_lema = h - 70
        ancla = "middle"
        tx_lema = w / 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"
     viewBox="0 0 {w} {h}" shape-rendering="geometricPrecision">
<title>SOSMIN · placa {modo}</title>
<defs>
  <radialGradient id="halo">
    <stop offset="0.45" stop-color="{NEGRO}" stop-opacity="0.94"/>
    <stop offset="1" stop-color="{NEGRO}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="vineta" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NEGRO}" stop-opacity="0.60"/>
    <stop offset="0.20" stop-color="{NEGRO}" stop-opacity="0"/>
    <stop offset="0.72" stop-color="{NEGRO}" stop-opacity="0"/>
    <stop offset="1" stop-color="{NEGRO}" stop-opacity="0.80"/>
  </linearGradient>
</defs>

<rect width="{w}" height="{h}" fill="{NEGRO}"/>

<g fill="none" stroke="{ORO}" stroke-linecap="butt" stroke-linejoin="round">
  <g stroke-opacity="0.20" stroke-width="0.8">{finas}</g>
  <g stroke-opacity="0.55" stroke-width="1.4">{directoras}</g>
</g>

<rect width="{w}" height="{h}" fill="url(#vineta)"/>

<ellipse cx="{em_x + size / 2:.0f}" cy="{em_y + size / 2:.0f}"
         rx="{size * 0.72:.0f}" ry="{size * 0.72:.0f}" fill="url(#halo)"/>

<g transform="translate({em_x:.2f},{em_y:.2f}) scale({k:.5f})">{em}</g>

<text x="{tx + fs_nombre * 0.13 / 2:.1f}" y="{y_nombre:.1f}" text-anchor="{ancla}"
      font-family="Avenir Next" font-weight="600" font-size="{fs_nombre}"
      letter-spacing="{fs_nombre * 0.13:.1f}" fill="{ORO_CLARO}">SOSMIN</text>
<text x="{tx + fs_desc * 0.30 / 2:.1f}" y="{y_desc:.1f}" text-anchor="{ancla}"
      font-family="Avenir Next" font-weight="500" font-size="{fs_desc}"
      letter-spacing="{fs_desc * 0.30:.1f}" fill="{ORO}">SOSTENIBILIDAD MINERA</text>
<text x="{tx_lema + fs_lema * 0.24 / 2:.1f}" y="{y_lema:.1f}" text-anchor="middle"
      font-family="Avenir Next" font-weight="500" font-size="{fs_lema}"
      letter-spacing="{fs_lema * 0.24:.1f}" fill="{ORO_MATE}">PRECISIÓN TÉCNICA · MINERÍA RESPONSABLE</text>

<rect x="44" y="44" width="{w - 88}" height="{h - 88}" fill="none"
      stroke="{ORO}" stroke-opacity="0.40" stroke-width="1"/>
</svg>
"""


def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    for modo, (w, h) in {"h": (1600, 1017), "v": (1080, 1080)}.items():
        out = HERE / f"placa-{modo}.svg"
        out.write_text(placa(w, h, modo), encoding="utf-8")
        for escala in (1, 2):
            png = HERE / "png" / f"placa-{modo}-{w * escala}.png"
            subprocess.run(["inkscape", str(out), "--export-type=png",
                            f"--export-filename={png}",
                            "-w", str(w * escala), "-h", str(h * escala)],
                           check=True, capture_output=True)
        print(f"{out.name}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
