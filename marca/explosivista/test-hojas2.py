#!/usr/bin/env python3
"""Prueba de contorno de hoja: lóbulos profundos vs. el contorno actual."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent

VERDE, VENA = "#3E8443", "#79C25E"


def cuerpo(d, x, y, L, A, ang, relleno, vena):
    v = (f'<path d="M 0,{-L * 0.05:.1f} L 0,{-L * 0.78:.1f}" stroke="{vena}" '
         f'stroke-width="{A * 0.05:.1f}" fill="none" opacity="0.55" stroke-linecap="round"/>')
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<path d="{d}" fill="{relleno}"/>{v}</g>')


def poligono(L, A):
    pts = [(0, 0), (-0.50, 0.13), (-0.24, 0.22), (-0.74, 0.35), (-0.32, 0.45),
           (-0.54, 0.59), (-0.22, 0.67), (-0.30, 0.79), (0, 1.0),
           (0.30, 0.79), (0.22, 0.67), (0.54, 0.59), (0.32, 0.45),
           (0.74, 0.35), (0.24, 0.22), (0.50, 0.13), (0, 0)]
    return "M " + " L ".join(f"{x * A:.1f},{-y * L:.1f}" for x, y in pts) + " Z"


def suave(L, A):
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


L, A = 330.0, 105.0
piezas = ['<rect width="980" height="460" fill="#FBF3E2"/>']
for i, f in enumerate((poligono, suave)):
    piezas.append(f'<line x1="{i * 490 + 245}" y1="20" x2="{i * 490 + 245}" y2="440" '
                  f'stroke="#ddd" stroke-width="1"/>')
    piezas.append(cuerpo(f(L, A), i * 490 + 245, 430, L, A, 0, VERDE, VENA))

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 460" width="980" height="460">'
       f'{"".join(piezas)}</svg>')
(HERE / "test-hojas2.svg").write_text(svg, encoding="utf-8")
subprocess.run(["inkscape", str(HERE / "test-hojas2.svg"), "--export-type=png",
                f"--export-filename={HERE / 'test-hojas2.png'}", "-w", "980"], check=True)
print("ok")
