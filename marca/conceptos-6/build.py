#!/usr/bin/env python3
"""Emblema monolínea SOSMIN — minería aurífera del sur del Ecuador.

Distrito minero Camilo Ponce Enríquez (Azuay). Una sola escena grabada a
línea: sol, cordillera, río que baja del valle interandino y batea con oro.
La vegetación cierra el pie. Todo sin relleno, trazo uniforme.

Uso: python3 build.py
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONCEPTOS = HERE.parent / "conceptos"

ORO = "#8C6B32"       # bronce de grabado
TINTA = "#1A1A1A"
GROSOR = 4.2

W = H = 240.0
CX = CY = 120.0
R = 104.0


# --------------------------------------------------------------------------- helpers
def svg(children, w, h, titulo, color):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" role="img" aria-labelledby="t">\n'
            f'  <title id="t">{titulo}</title>\n'
            f'  <g fill="none" stroke="{color}" stroke-width="{GROSOR}" '
            f'stroke-linecap="round" stroke-linejoin="round">\n'
            f'    ' + "\n    ".join(children) + "\n  </g>\n</svg>\n")


def linea(puntos):
    d = f"M {puntos[0][0]:.2f},{puntos[0][1]:.2f} "
    for x, y in puntos[1:]:
        d += f"L {x:.2f},{y:.2f} "
    return f'<path d="{d.strip()}"/>'


def circulo(cx, cy, r):
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/>'


def arco(cx, cy, r, a0, a1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    grande = 1 if abs(a1 - a0) > 180 else 0
    return (f'M {x0:.2f},{y0:.2f} A {r:.2f} {r:.2f} 0 {grande} 1 '
            f'{x1:.2f},{y1:.2f}')


def hoja(punta, base, ancho):
    """Hoja de dos curvas (lente) y nervio central."""
    (px, py), (bx, by) = punta, base
    vx, vy = bx - px, by - py
    n = math.hypot(vx, vy)
    nx, ny = -vy / n, vx / n
    mx, my = (px + bx) / 2, (py + by) / 2
    c1 = (mx + nx * ancho, my + ny * ancho)
    c2 = (mx - nx * ancho, my - ny * ancho)
    contorno = (f'M {px:.2f},{py:.2f} Q {c1[0]:.2f},{c1[1]:.2f} {bx:.2f},{by:.2f} '
                f'Q {c2[0]:.2f},{c2[1]:.2f} {px:.2f},{py:.2f}')
    return contorno


def matojo(x, y, s=1.0):
    """Manojo de pasto: cinco briznas que nacen de un punto."""
    out = []
    for dx, dy in [(-7, -18), (-4, -23), (0, -25), (4, -23), (7, -18)]:
        out.append(f'<path d="M {x:.1f},{y:.1f} Q {x + dx * 0.35 * s:.1f},'
                   f'{y + dy * 0.65 * s:.1f} {x + dx * s:.1f},{y + dy * s:.1f}"/>')
    return out


def helecho(x, y, alto, lado, s=1.0):
    """Helecho: tallo curvo con pares de foliolos."""
    tx, ty = x + lado, y - alto
    out = [f'<path d="M {x:.1f},{y:.1f} Q {x + lado * 0.25:.1f},'
           f'{y - alto * 0.6:.1f} {tx:.1f},{ty:.1f}"/>']
    for t in (0.4, 0.6, 0.78, 0.92):
        px = (1 - t) ** 2 * x + 2 * (1 - t) * t * (x + lado * 0.25) + t ** 2 * tx
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y - alto * 0.6) + t ** 2 * ty
        L = 15 * s * (1 - t * 0.55)
        out.append(f'<path d="M {px:.1f},{py:.1f} Q {px - L * 0.6:.1f},'
                   f'{py - L * 0.15:.1f} {px - L:.1f},{py - L * 0.55:.1f}"/>')
        out.append(f'<path d="M {px:.1f},{py:.1f} Q {px + L * 0.6:.1f},'
                   f'{py - L * 0.15:.1f} {px + L:.1f},{py - L * 0.55:.1f}"/>')
    return out


def rama(x, y, alto, lado):
    """Rama con tres hojas de lente."""
    tx, ty = x + lado, y - alto
    out = [f'<path d="M {x:.1f},{y:.1f} Q {x + lado * 0.2:.1f},'
           f'{y - alto * 0.55:.1f} {tx:.1f},{ty:.1f}"/>']
    for t, signo, L in [(0.4, 1, 12), (0.68, -1, 13), (0.9, 1, 9)]:
        px = (1 - t) ** 2 * x + 2 * (1 - t) * t * (x + lado * 0.2) + t ** 2 * tx
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y - alto * 0.55) + t ** 2 * ty
        lx, ly = px + signo * L * 0.85, py - L * 0.55
        out.append(f'<path d="{hoja((lx, ly), (px, py), L * 0.4)}"/>')
    return out


def ring_pt(y):
    dy = y - CY
    dx = math.sqrt(max(R * R - dy * dy, 0.0))
    return CX - dx, CX + dx


def sol(cx, cy, r, rayos=12, desde=18, hasta=28):
    e = [circulo(cx, cy, r)]
    for i in range(rayos):
        a = i * 360 / rayos - 90
        if 60 <= (i * 360 / rayos) % 360 <= 120:   # sin rayos hacia la montaña
            continue
        rad = math.radians(a)
        e.append(linea([(cx + math.cos(rad) * desde, cy + math.sin(rad) * desde),
                        (cx + math.cos(rad) * hasta, cy + math.sin(rad) * hasta)]))
    return e


# --------------------------------------------------------------------------- emblema
def emblema(pepita=ORO):
    e = []
    e.append(f'<circle cx="{CX}" cy="{CY}" r="{R}"/>')

    # sol
    e += sol(120, 52, 11.0, 12, 18, 28)

    # cordillera: dos cumbres separadas por el valle, que es el río
    x0, x1 = ring_pt(146)
    e.append(linea([(x0, 146), (73, 92), (99, 114)]))
    e.append(linea([(111, 114), (146, 79), (180, 113), (x1, 146)]))

    # río: las laderas se vuelven orillas y bajan hasta la batea
    e.append('<path d="M 99,114 Q 100,148 108,182"/>')
    e.append('<path d="M 111,114 Q 124,148 133,182"/>')

    # batea
    e.append('<ellipse cx="120" cy="190" rx="31" ry="7.2"/>')
    e.append('<path d="M 89,190 A 31 20 0 0 0 151,190"/>')

    # oro en la batea: pila de pepitas
    for nx, ny, nr in [(111, 203, 3.2), (117, 205, 3.6), (123, 205, 3.4),
                       (129, 203, 3.0), (120, 200, 2.7), (126, 200, 2.6)]:
        e.append(f'<circle cx="{nx}" cy="{ny}" r="{nr}" fill="{pepita}" stroke="none"/>')

    # vegetación al pie, apoyada en el anillo
    e += rama(60, 202, 50, 11)
    e += rama(180, 202, 50, -11)

    return e


# --------------------------------------------------------------------------- logotipo
def wordmark():
    raw = (CONCEPTOS / "wordmark-d.txt").read_text().splitlines()
    x0, y0, w, h = (float(v) for v in raw[0].split())
    return raw[1], x0, y0, w, h


def _texto(escala, tx, ty, color):
    d, wx, wy, _, _ = wordmark()
    return (f'<g transform="translate({tx:.2f},{ty:.2f}) scale({escala:.6f}) '
            f'translate({-wx:.2f},0)"><path fill="{color}" d="{d}"/></g>')


def lockup(color=ORO, pepita=ORO, txt=ORO, alto_sim=120.0):
    d, wx, wy, ww, wh = wordmark()
    k = alto_sim / H
    ancho_sim = W * k
    alto_txt = alto_sim * 0.36
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco, pad = alto_sim * 0.30, alto_sim * 0.10
    w = pad * 2 + ancho_sim + hueco + ancho_txt
    h = pad * 2 + alto_sim
    return svg([
        f'<g transform="translate({pad:.2f},{pad:.2f}) scale({k:.6f})">',
        *emblema(pepita), "</g>",
        _texto(s, pad + ancho_sim + hueco, pad + (alto_sim - alto_txt) / 2 - wy * s, txt),
    ], w, h, "SOSMIN", color)


def vertical(color=ORO, pepita=ORO, txt=ORO, alto_sim=150.0):
    d, wx, wy, ww, wh = wordmark()
    k = alto_sim / H
    ancho_sim = W * k
    alto_txt = alto_sim * 0.30
    s = alto_txt / wh
    ancho_txt = ww * s
    hueco = alto_sim * 0.22
    pad = alto_sim * 0.10
    w = max(ancho_sim, ancho_txt) + pad * 2
    h = pad * 2 + alto_sim + hueco + alto_txt
    return svg([
        f'<g transform="translate({(w - ancho_sim) / 2:.2f},{pad:.2f}) scale({k:.6f})">',
        *emblema(pepita), "</g>",
        _texto(s, (w - ancho_txt) / 2, pad + alto_sim + hueco - wy * s, txt),
    ], w, h, "SOSMIN", color)


# --------------------------------------------------------------------------- salida
def main() -> int:
    (HERE / "png").mkdir(exist_ok=True)
    piezas = {
        "emblema": (svg(emblema(), W, H, "SOSMIN", ORO), 640),
        "emblema-tinta": (svg(emblema(TINTA), W, H, "SOSMIN", TINTA), 640),
        "emblema-invertido": (svg(emblema(ORO), W, H, "SOSMIN", "#FFFFFF"), 640),
        "emblema-invertido-tinta": (svg(emblema("#FFFFFF"), W, H, "SOSMIN", "#FFFFFF"), 640),
        "lockup": (lockup(), 1800),
        "lockup-tinta": (lockup(TINTA, TINTA, TINTA), 1800),
        "lockup-invertido": (lockup("#FFFFFF", ORO, "#FFFFFF"), 1800),
        "lockup-vertical": (vertical(), 1000),
    }
    for nombre, (txt, ancho) in piezas.items():
        (HERE / f"{nombre}.svg").write_text(txt, encoding="utf-8")
        subprocess.run(["inkscape", str(HERE / f"{nombre}.svg"), "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'{nombre}.png'}",
                        "-w", str(ancho)], check=True, capture_output=True)
    for px in (512, 256, 128, 64, 48, 32, 24, 16):
        subprocess.run(["inkscape", str(HERE / "emblema.svg"), "--export-type=png",
                        f"--export-filename={HERE / 'png' / f'emblema-{px}.png'}",
                        "-w", str(px)], check=True, capture_output=True)
    print("piezas:", len(piezas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
