#!/usr/bin/env python3
"""Cuarta ronda: figurativa, minimalista, geometría controlada.

  A  Grieta     una sola roca con la fractura tallada en negativo (ámbar = veta).
  B  Partida    la roca abierta en diagonal; el trozo derecho sale despedido.
  C  Banco      perfil de banco en sección: tres escalones, la mina misma.

Una tinta, sin contornos, sin degradados. Uso: python3 build.py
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

# Silueta de roca: base plana (piso del banco), cinco vértices, asimetría natural.
ROCA = [(12, 168), (26, 92), (74, 34), (150, 20), (206, 78), (214, 168)]
# Eje de la fractura: diagonal, del borde superior al piso.
FRACTURA = ((172.0, 6.0), (98.0, 180.0))
W_ARRIBA, W_PUNTA = 18.0, 3.0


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


def _lado(p, a, b):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def recortar(pts, p1, p2, lado):
    """Recorta el polígono contra la recta p1-p2 (Sutherland-Hodgman)."""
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


def dentro_de(poly_in, contenedor):
    """Recorta poly_in al interior de un contenedor convexo."""
    cx = sum(p[0] for p in contenedor) / len(contenedor)
    cy = sum(p[1] for p in contenedor) / len(contenedor)
    out = list(poly_in)
    for i in range(len(contenedor)):
        a, b = contenedor[i], contenedor[(i + 1) % len(contenedor)]
        s = 1.0 if _lado((cx, cy), a, b) > 0 else -1.0
        out = recortar(out, a, b, s)
        if not out:
            break
    return out


def _cuerda():
    """Los dos puntos donde el eje de fractura corta el contorno de la roca."""
    (ax, ay), (bx, by) = FRACTURA
    vx, vy = bx - ax, by - ay
    ts = []
    for i in range(len(ROCA)):
        p, q = ROCA[i], ROCA[(i + 1) % len(ROCA)]
        ex, ey = q[0] - p[0], q[1] - p[1]
        den = vx * ey - vy * ex
        if abs(den) < 1e-9:
            continue
        t = ((p[0] - ax) * ey - (p[1] - ay) * ex) / den
        u = ((p[0] - ax) * vy - (p[1] - ay) * vx) / den
        if -1e-9 <= u <= 1 + 1e-9:
            ts.append(t)
    ts.sort()
    return ((ax + vx * ts[0], ay + vy * ts[0]), (ax + vx * ts[-1], ay + vy * ts[-1]))


def grieta(t_fin=0.96):
    """Cuña de la fractura, recortada al interior de la roca."""
    (ax, ay), (bx, by) = _cuerda()
    vx, vy = bx - ax, by - ay
    n = math.hypot(vx, vy)
    nx, ny = -vy / n, vx / n
    tx, ty = ax + vx * t_fin, ay + vy * t_fin
    ha, hb = W_ARRIBA / 2, W_PUNTA / 2
    cuña = [(ax + nx * ha, ay + ny * ha), (tx + nx * hb, ty + ny * hb),
            (tx - nx * hb, ty - ny * hb), (ax - nx * ha, ay - ny * ha)]
    return dentro_de(cuña, ROCA)


# --------------------------------------------------------------------------- A
def grieta_concepto(color=NEGRO, acento=None):
    """Una sola roca; la fractura está tallada en negativo y el ámbar la rellena."""
    g = grieta()
    elems = []
    if acento:
        elems.append(f'<path fill="{acento}" d="{poly(g)}"/>')
    elems.append(f'<path fill="{color}" fill-rule="evenodd" d="{poly(ROCA)} {poly(g)}"/>')
    return normalizar(elems, caja([ROCA]))


# --------------------------------------------------------------------------- B
def partida(color=NEGRO, acento=None):
    """La roca abierta: el trozo derecho se desplaza y gira como sale despedido."""
    izq = recortar(ROCA, *FRACTURA, lado=1)
    der = recortar(ROCA, *FRACTURA, lado=-1)
    cx = sum(p[0] for p in der) / len(der)
    cy = sum(p[1] for p in der) / len(der)
    ang = math.radians(7.0)
    der = [((x - cx) * math.cos(ang) - (y - cy) * math.sin(ang) + cx + 24.0,
            (x - cx) * math.sin(ang) + (y - cy) * math.cos(ang) + cy - 8.0)
           for x, y in der]
    elems = [f'<path fill="{color}" d="{poly(izq)}"/>',
             f'<path fill="{acento or color}" d="{poly(der)}"/>']
    return normalizar(elems, caja([izq, der]))


# --------------------------------------------------------------------------- C
def bloque(color=NEGRO, acento=None):
    """Bloque de roca en axonométrica, partido por la mitad vertical."""
    C = (128.0, 24.0)          # vértice superior
    L, R = (56.0, 60.0), (200.0, 60.0)
    B = (128.0, 96.0)          # vértice del rombo
    Lb, Rb = (56.0, 136.0), (200.0, 136.0)
    Bb = (128.0, 172.0)
    izq = [C, L, Lb, Bb, B]
    der = [C, R, Rb, Bb, B]
    dx, dy = 20.0, -6.0
    der = [(x + dx, y + dy) for x, y in der]
    elems = [f'<path fill="{color}" d="{poly(izq)}"/>',
             f'<path fill="{acento or color}" d="{poly(der)}"/>']
    return normalizar(elems, caja([izq, der]))


# --------------------------------------------------------------------------- D
def escombro(color=NEGRO, acento=None):
    """Pila de escombro: cuatro fragmentos angulosos apilados tras la voladura."""
    abajo = [
        [(14, 176), (22, 134), (56, 124), (70, 158), (64, 176)],
        [(74, 176), (80, 128), (114, 120), (126, 152), (122, 176)],
        [(130, 176), (136, 132), (170, 122), (182, 156), (178, 176)],
    ]
    arriba = [(76, 116), (108, 84), (146, 96), (152, 122), (112, 128)]
    piezas = abajo + [arriba]
    elems = [f'<path fill="{color}" d="{poly(p)}"/>' for p in piezas[:-1]]
    elems.append(f'<path fill="{acento or color}" d="{poly(piezas[-1])}"/>')
    return normalizar(elems, caja(piezas))


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def lockup(elems, iw, ih, color=NEGRO):
    d, wx, wy, ww, wh = wordmark()
    alto_sim = 108.0
    k = alto_sim / ih
    ancho_sim = iw * k
    alto_txt = 42.0
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco, pad = 36.0, 14.0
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
    "a": ("Grieta", grieta_concepto),
    "b": ("Partida", partida),
    "c": ("Bloque", bloque),
    "d": ("Escombro", escombro),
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
        for px in (512, 128, 64, 32, 24, 16):
            subprocess.run(["inkscape", str(HERE / f"concept-{clave}.svg"),
                            "--export-type=png",
                            f"--export-filename={HERE / 'png' / f'concept-{clave}-{px}.png'}",
                            "-w", str(px)], check=True, capture_output=True)
        subprocess.run(["inkscape", str(HERE / f"concept-{clave}-lockup.svg"),
                        "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'concept-{clave}-lockup-1200.png'}",
                        "-w", "1200"], check=True, capture_output=True)
        print(f"  {clave}  {nombre:10s} símbolo {w:.0f}×{h:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
