#!/usr/bin/env python3
"""Placa de marca SOSMIN: negro, curvas de nivel doradas, cinta de seguridad.

Todo es vectorial: las curvas de nivel se calculan con marching squares y
el grabado se reduce a sus líneas centrales (esqueleto.py) y se dibuja como
trazo fino. No hay ni un píxel incrustado ni relleno, así que no hay masas
ni bordes de píxel: las líneas son curvas a cualquier tamaño.

Genera:
  placa-4x5.svg      placa vertical 1080x1350
  placa-1x1.svg      placa cuadrada 1080x1080
  png/               los PNG exportados (1x, 2x y 4x)

Uso:  python3 build_placa.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

import esqueleto

HERE = Path(__file__).parent

NEGRO = "#0B0C0D"
ORO = "#C9A24B"
ORO_CLARO = "#E4CB93"
ORO_MATE = "#8E7A50"
AMARILLO = "#F2C200"

# --------------------------------------------------------------------------- grabado


GROSORES = (0.60, 0.95, 1.45)   # fino · medio · grueso, en píxeles del original


def preparar_grabado(umbral: int = 150):
    """Grabado en líneas: trazos centrales agrupados por grosor."""
    return esqueleto.trazar(HERE / "grabado-original.png", umbral)


# --------------------------------------------------------------------------- curvas
def campo(w: int, h: int, seed: int = 7) -> np.ndarray:
    """Relieve suave: ruido de dos octavas, tres lomas y una pendiente diagonal."""
    gy, gx = 300, 240
    rng = np.random.default_rng(seed)
    n1 = gaussian_filter(rng.standard_normal((gy, gx)), 34)
    n2 = gaussian_filter(rng.standard_normal((gy, gx)), 16)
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
    """Marching squares: devuelve la ruta SVG de un nivel (segmentos unidos)."""
    gy, gx = f.shape
    sx, sy = w / (gx - 1), h / (gy - 1)
    a = f[:-1, :-1]
    b = f[:-1, 1:]
    c = f[1:, 1:]
    d = f[1:, :-1]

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
    cmds = [f"M{p[0]:.1f},{p[1]:.1f}L{p[2]:.1f},{p[3]:.1f}"
            for p in arr.reshape(-1, 4)]
    return "".join(cmds)


# --------------------------------------------------------------------------- placa
def placa(W: int, H: int, grabado: dict, gw: int, gh: int,
          layout: dict, titulo: str) -> str:
    f = campo(W, H)
    niveles = np.linspace(0.02, 0.98, 60)

    curvas, directoras = [], []
    for i, v in enumerate(niveles):
        d = segmentos(f, float(v), W, H)
        if not d:
            continue
        (directoras if i % 5 == 2 else curvas).append(d)

    tape = 18
    hair = tape + 10
    art_w = layout["art_w"]
    art_h = art_w * gh / gw
    art_x = (W - art_w) / 2
    art_y = layout["art_y"]
    escala = art_w / gw

    cx = W / 2
    y_nombre = layout["y_nombre"]
    fs_nombre = layout["fs_nombre"]
    fs_desc = layout["fs_desc"]
    y_desc = layout["y_desc"]
    y_lema = layout["y_lema"]

    def borde(x, y, w, h):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#cinta)" '
                f'stroke="{NEGRO}" stroke-width="1"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     shape-rendering="geometricPrecision">
<title>{titulo}</title>
<defs>
  <pattern id="cinta" width="20" height="20" patternUnits="userSpaceOnUse"
           patternTransform="rotate(-45)">
    <rect width="20" height="20" fill="{AMARILLO}"/>
    <rect width="10" height="20" fill="{NEGRO}"/>
  </pattern>
  <radialGradient id="halo">
    <stop offset="0.50" stop-color="{NEGRO}" stop-opacity="0.92"/>
    <stop offset="1" stop-color="{NEGRO}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="vineta" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NEGRO}" stop-opacity="0.55"/>
    <stop offset="0.16" stop-color="{NEGRO}" stop-opacity="0"/>
    <stop offset="0.70" stop-color="{NEGRO}" stop-opacity="0"/>
    <stop offset="1" stop-color="{NEGRO}" stop-opacity="0.72"/>
  </linearGradient>
</defs>

<rect width="{W}" height="{H}" fill="{NEGRO}"/>

<g fill="none" stroke="{ORO}" stroke-linecap="round">
  <g stroke-opacity="0.26" stroke-width="0.8">
    {''.join(f'<path d="{d}"/>' for d in curvas)}
  </g>
  <g stroke-opacity="0.62" stroke-width="1.45">
    {''.join(f'<path d="{d}"/>' for d in directoras)}
  </g>
</g>

<rect width="{W}" height="{H}" fill="url(#vineta)"/>

<ellipse cx="{art_x + art_w/2:.0f}" cy="{art_y + art_h*0.5:.0f}"
         rx="{art_w*0.62:.0f}" ry="{art_h*0.58:.0f}" fill="url(#halo)"/>

<g transform="translate({art_x:.2f},{art_y:.2f}) scale({escala:.5f})"
   fill="none" stroke="{ORO}" stroke-linecap="round" stroke-linejoin="round">
  {''.join(f'<path d="{d}" stroke-width="{max(GROSORES[i]*escala, 0.80)/escala:.2f}"/>'
           for i, d in sorted(grabado.items()) if d)}
</g>

<rect x="{cx-44}" y="{layout['y_regla']}" width="88" height="1" fill="{ORO}"
      fill-opacity="0.5"/>

<text x="{cx + fs_nombre*0.13/2:.1f}" y="{y_nombre}" text-anchor="middle" font-family="Avenir Next"
      font-weight="600" font-size="{fs_nombre}" letter-spacing="{fs_nombre*0.13:.1f}"
      fill="{ORO_CLARO}">SOSMIN</text>
<text x="{cx + fs_desc*0.30/2:.1f}" y="{y_desc}" text-anchor="middle" font-family="Avenir Next"
      font-weight="500" font-size="{fs_desc}" letter-spacing="{fs_desc*0.30:.1f}"
      fill="{ORO}">SOSTENIBILIDAD MINERA</text>
<text x="{cx + layout["fs_lema"]*0.24/2:.1f}" y="{y_lema}" text-anchor="middle" font-family="Avenir Next"
      font-weight="500" font-size="{layout['fs_lema']}"
      letter-spacing="{layout['fs_lema']*0.24:.1f}"
      fill="{ORO_MATE}">{layout['lema']}</text>

<g>
  {''.join(borde(x, y, w, h) for x, y, w, h in (
      (0, 0, W, tape),
      (0, H - tape, W, tape),
      (0, 0, tape, H),
      (W - tape, 0, tape, H)))}
  <rect x="{hair}" y="{hair}" width="{W - 2*hair}" height="{H - 2*hair}"
        fill="none" stroke="{ORO}" stroke-opacity="0.55" stroke-width="1"/>
</g>
</svg>
"""


# --------------------------------------------------------------------------- salida
FORMATOS = {
    "4x5": dict(W=1080, H=1350,
                layout=dict(art_w=470, art_y=150, y_nombre=822, fs_nombre=108,
                            y_desc=882, fs_desc=21, y_regla=986, y_lema=1056,
                            fs_lema=14,
                            lema="PRECISIÓN TÉCNICA · MINERÍA RESPONSABLE")),
    "1x1": dict(W=1080, H=1080,
                layout=dict(art_w=390, art_y=110, y_nombre=700, fs_nombre=104,
                            y_desc=758, fs_desc=19, y_regla=846, y_lema=908,
                            fs_lema=13,
                            lema="PRECISIÓN TÉCNICA · MINERÍA RESPONSABLE")),
}


def main() -> int:
    grabado, gw, gh, n = preparar_grabado()
    kb = sum(len(v) for v in grabado.values()) // 1024
    print(f"grabado en líneas: {kb} KB, {n} trazos, origen {gw}x{gh}")
    (HERE / "png").mkdir(exist_ok=True)

    for nombre, cfg in FORMATOS.items():
        svg = placa(cfg["W"], cfg["H"], grabado, gw, gh,
                    cfg["layout"], f"SOSMIN · placa {nombre}")
        out = HERE / f"placa-{nombre}.svg"
        out.write_text(svg)
        print(f"{out.name}  ({out.stat().st_size // 1024} KB)")
        for escala in (1, 2, 4):
            png = HERE / "png" / f"placa-{nombre}-{cfg['W']*escala}.png"
            subprocess.run(
                ["inkscape", str(out), "--export-type=png",
                 f"--export-filename={png}",
                 "-w", str(cfg["W"] * escala), "-h", str(cfg["H"] * escala)],
                check=True, capture_output=True)
            print(f"  {png.name}  ({png.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
