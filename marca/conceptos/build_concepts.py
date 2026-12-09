#!/usr/bin/env python3
"""Genera los tres conceptos de logo para SOSMIN (mono, color y lockup).

  A  Banqueo   S terrazada: tres bancos unidos por dos rampas.
  B  Traza     perfiles de vibración que decaen sobre una línea base.
  C  Testigo   disco de testigo cortado a 30° y desplazado.

El logotipo se convierte a contornos con Inkscape (no queda texto vivo).
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent

NAVY = "#1E3A5F"
AMBER = "#E89422"
BLACK = "#111111"


# --------------------------------------------------------------------------- SVG
def svg(children, w=256, h=256, title="SOSMIN"):
    body = "\n  ".join(children)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-labelledby="t">\n'
        f'  <title id="t">{title}</title>\n  {body}\n</svg>\n'
    )


def poly(points):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in points) + " Z"


def path(d, fill):
    return f'<path fill="{fill}" fill-rule="nonzero" d="{d}"/>'


# --------------------------------------------------------------------------- logotipo
def wordmark_path():
    """d + bbox del logotipo ya convertido a contornos (cacheado)."""
    cache = HERE / "wordmark-d.txt"
    if cache.exists():
        raw = cache.read_text().splitlines()
        x0, y0, w, h = (float(v) for v in raw[0].split())
        return raw[1], x0, y0, w, h

    src = Path("/tmp/sosmin-wm.svg")
    out = Path("/tmp/sosmin-wm-out.svg")
    src.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="260" '
        'viewBox="0 0 1400 260">\n'
        '  <text x="20" y="196" font-family="Avenir Next" font-weight="700" '
        'font-size="168" letter-spacing="7" fill="#000">SOSMIN</text>\n</svg>\n'
    )
    subprocess.run(
        ["inkscape", str(src), "--export-type=svg", "--export-plain-svg",
         f"--export-filename={out}", "--actions=select-all;object-to-path"],
        check=True, capture_output=True,
    )
    text = out.read_text()
    d = max(re.findall(r'\sd="([^"]+)"', text), key=len)
    q = subprocess.run(["/Users/alejandroemmanuelcalleromero/.local/bin/inkscape",
                        str(out), "--query-all"],
                       check=True, capture_output=True, text=True).stdout
    _, bx, by, bw, bh = q.strip().splitlines()[-1].split(",")
    x0, y0, w, h = float(bx), float(by), float(bw), float(bh)
    cache.write_text(f"{x0} {y0} {w} {h}\n{d}\n")
    return d, x0, y0, w, h


def lockup(children, symbol_box, title, ink):
    d, x0, y0, wm_w, wm_h = wordmark_path()
    d = re.sub(r"\s+", " ", d).strip()

    sx0, sy0, sx1, sy1 = symbol_box
    sym_w, sym_h = sx1 - sx0, sy1 - sy0

    cap = 72.0                      # altura de mayúscula del logotipo
    target = 122.0                  # altura del símbolo en el lockup
    k = target / sym_h              # escala del símbolo
    s = cap / wm_h                  # escala del logotipo
    gap, pad = 46.0, 32.0
    total_w = pad + sym_w * k + gap + wm_w * s + pad
    total_h = 256.0

    sym_x = pad - sx0 * k
    sym_y = (total_h - target) / 2 - sy0 * k
    wm_x = pad + sym_w * k + gap
    wm_y = (total_h - cap) / 2 - y0 * s

    return svg(
        [
            f'<g id="simbolo" transform="translate({sym_x:.2f},{sym_y:.2f}) '
            f'scale({k:.5f})">',
            *children,
            "</g>",
            f'<g id="logotipo" transform="translate({wm_x:.2f},{wm_y:.2f}) '
            f'scale({s:.5f})">',
            path(d, ink),
            "</g>",
        ],
        round(total_w, 2), total_h, title,
    )


# --------------------------------------------------------------------------- A
def concept_a(ink, accent):
    """S terrazada: tres bancos y dos rampas de unión, esquinas a 45°."""
    bars = [
        [(40, 40), (194, 40), (216, 62), (216, 78), (40, 78)],       # banco superior
        [(40, 108), (216, 108), (216, 146), (40, 146)],              # banco medio
        [(40, 176), (40, 194), (62, 216), (216, 216), (216, 176)],   # banco inferior
    ]
    legs = [
        [(40, 78), (108, 78), (108, 108), (40, 108)],                # rampa izquierda
        [(148, 146), (216, 146), (216, 176), (148, 176)],            # rampa derecha
    ]
    children = [
        path(poly(bars[0]) + " " + poly(bars[2]), ink),
        path(poly(legs[0]) + " " + poly(legs[1]), ink),
        path(poly(bars[1]), accent),
    ]
    return children, (40, 40, 216, 216)


# --------------------------------------------------------------------------- B
def concept_b(ink, accent):
    """Traza: cuatro perfiles de vibración que decaen sobre una línea base."""
    base = [(40, 188), (216, 188), (216, 206), (40, 206)]
    tops = [50.0, 86.0, 114.0, 134.0]
    bars = []
    for i, (x0, x1) in enumerate([(40, 72), (88, 120), (136, 168), (184, 216)]):
        bars.append([(x0, tops[i]), (x1, tops[i]), (x1, 188), (x0, 188)])
    low = [b for b in bars[-1]]
    children = [
        path(poly(base), ink),
        path(" ".join(poly(b) for b in bars[:3]), ink),
        path(poly(low), accent),
    ]
    return children, (40, 50, 216, 206)


# --------------------------------------------------------------------------- C
def concept_c(ink, accent, seam=None):
    """Testigo: disco cortado a 30° con las dos mitades desplazadas."""
    import math

    r, cx, cy = 92.0, 128.0, 128.0
    gap, offset, ang = 16.0, 12.0, 30.0
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux

    def half(side):
        dist = side * gap / 2
        px, py = cx + dist * nx, cy + dist * ny
        h = math.sqrt(max(r * r - dist * dist, 0))
        ax, ay = px - h * ux, py - h * uy
        bx, by = px + h * ux, py + h * uy
        shift = side * offset / 2
        dx, dy = shift * ux, shift * uy
        sweep = 0 if side > 0 else 1
        return (f"M {ax + dx:.2f},{ay + dy:.2f} "
                f"A {r} {r} 0 1 {sweep} {bx + dx:.2f},{by + dy:.2f} Z")

    children = [path(half(1) + " " + half(-1), ink)]
    if seam:
        half_len, half_w = 66.0, 8.0
        off = -half_w / 2
        p0 = (cx - half_len * ux + off * nx, cy - half_len * uy + off * ny)
        p1 = (cx + half_len * ux + off * nx, cy + half_len * uy + off * ny)
        q0 = (p0[0] + half_w * nx, p0[1] + half_w * ny)
        q1 = (p1[0] + half_w * nx, p1[1] + half_w * ny)
        children.append(path(poly([p0, p1, q1, q0]), accent))
    return children, (32, 32, 224, 224)


# --------------------------------------------------------------------------- salida
CONCEPTS = {
    "a": ("Banqueo: S terrazada", concept_a),
    "b": ("Traza: vibracion que decae", concept_b),
    "c": ("Testigo: disco cortado", concept_c),
}


def emit_static(children, box, title, ink):
    """Los tres conceptos C comparten firma; A y B no usan seam."""
    return children, box


def main():
    for key, (title, fn) in CONCEPTS.items():
        mono = fn(BLACK, BLACK)
        brand = fn(NAVY, AMBER) if key != "c" else fn(NAVY, AMBER, seam=True)

        (HERE / f"concept-{key}.svg").write_text(svg(mono[0], title=title))
        (HERE / f"concept-{key}-color.svg").write_text(svg(brand[0], title=title))
        (HERE / f"concept-{key}-lockup.svg").write_text(
            lockup(mono[0], mono[1], title, BLACK))
        (HERE / f"concept-{key}-lockup-color.svg").write_text(
            lockup(brand[0], brand[1], title, NAVY))

        white = fn("#ffffff", "#ffffff") if key != "c" else fn("#ffffff", "#ffffff", seam=False)
        (HERE / f"concept-{key}-white.svg").write_text(svg(white[0], title=title))
        print(f"concept-{key}: mono, color, lockup, lockup color")


if __name__ == "__main__":
    sys.exit(main())
