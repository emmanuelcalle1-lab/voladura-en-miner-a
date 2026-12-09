#!/usr/bin/env python3
"""Prueba de formas de hoja para el emblema."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def hoja(x, y, L, A, ang, relleno, vena, d):
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<path d="{d}" fill="{relleno}"/>'
            f'<path d="M 0,{-L * 0.05:.1f} L 0,{-L * 0.80:.1f}" stroke="{vena}" '
            f'stroke-width="{A * 0.05:.1f}" fill="none" opacity="0.55" '
            f'stroke-linecap="round"/></g>')


def v1(L, A):  # cuatro lóbulos, el actual
    return " ".join([
        "M 0,0",
        f"Q {-A * 0.72:.1f},{-L * 0.10:.1f} {-A * 0.50:.1f},{-L * 0.24:.1f}",
        f"Q {-A * 0.88:.1f},{-L * 0.30:.1f} {-A * 0.48:.1f},{-L * 0.42:.1f}",
        f"Q {-A * 0.84:.1f},{-L * 0.48:.1f} {-A * 0.40:.1f},{-L * 0.60:.1f}",
        f"Q {-A * 0.62:.1f},{-L * 0.67:.1f} {-A * 0.24:.1f},{-L * 0.79:.1f}",
        f"Q {-A * 0.32:.1f},{-L * 0.88:.1f} 0,{-L:.1f}",
        f"Q {A * 0.32:.1f},{-L * 0.88:.1f} {A * 0.24:.1f},{-L * 0.79:.1f}",
        f"Q {A * 0.62:.1f},{-L * 0.67:.1f} {A * 0.40:.1f},{-L * 0.60:.1f}",
        f"Q {A * 0.84:.1f},{-L * 0.48:.1f} {A * 0.48:.1f},{-L * 0.42:.1f}",
        f"Q {A * 0.88:.1f},{-L * 0.30:.1f} {A * 0.50:.1f},{-L * 0.24:.1f}",
        f"Q {A * 0.72:.1f},{-L * 0.10:.1f} 0,0 Z"])


def v2(L, A):  # dos lóbulos por lado
    return " ".join([
        "M 0,0",
        f"Q {-A * 0.58:.1f},{-L * 0.14:.1f} {-A * 0.46:.1f},{-L * 0.30:.1f}",
        f"Q {-A * 0.66:.1f},{-L * 0.41:.1f} {-A * 0.34:.1f},{-L * 0.53:.1f}",
        f"Q {-A * 0.50:.1f},{-L * 0.65:.1f} {-A * 0.18:.1f},{-L * 0.80:.1f}",
        f"Q {-A * 0.20:.1f},{-L * 0.90:.1f} 0,{-L:.1f}",
        f"Q {A * 0.20:.1f},{-L * 0.90:.1f} {A * 0.18:.1f},{-L * 0.80:.1f}",
        f"Q {A * 0.50:.1f},{-L * 0.65:.1f} {A * 0.34:.1f},{-L * 0.53:.1f}",
        f"Q {A * 0.66:.1f},{-L * 0.41:.1f} {A * 0.46:.1f},{-L * 0.30:.1f}",
        f"Q {A * 0.58:.1f},{-L * 0.14:.1f} 0,0 Z"])


def v3(L, A):  # almendra limpia
    return (f"M 0,0 C {-A * 0.85:.1f},{-L * 0.22:.1f} {-A * 0.62:.1f},{-L * 0.72:.1f} 0,{-L:.1f} "
            f"C {A * 0.62:.1f},{-L * 0.72:.1f} {A * 0.85:.1f},{-L * 0.22:.1f} 0,0 Z")


L, A = 330.0, 112.0
piezas = []
for i, (f, color, vena) in enumerate([
        (v1, "#3E8443", "#79C25E"),
        (v2, "#3E8443", "#79C25E"),
        (v3, "#3E8443", "#79C25E")]):
    piezas.append(f'<line x1="{i * 320 + 20}" y1="20" x2="{i * 320 + 20}" y2="440" '
                  f'stroke="#ddd" stroke-width="1"/>')
    piezas.append(hoja(i * 320 + 180, 430, L, A, 0, color, vena, f(L, A)))

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 460" width="980" height="460">'
       f'<rect width="980" height="460" fill="#FBF3E2"/>{"".join(piezas)}</svg>')
(HERE / "test-hojas.svg").write_text(svg, encoding="utf-8")
subprocess.run(["inkscape", str(HERE / "test-hojas.svg"), "--export-type=png",
                f"--export-filename={HERE / 'test-hojas.png'}", "-w", "980"], check=True)
print("ok")
