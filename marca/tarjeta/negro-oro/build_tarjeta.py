#!/usr/bin/env python3
"""Tarjeta de presentación SOSMIN — negro, oro y grabado vectorial.

Medidas de imprenta:
  corte      90 x 50 mm  (horizontal)  ·  50 x 90 mm (vertical)
  sangrado   3 mm por lado  ->  96 x 56 mm  ·  56 x 96 mm

El SVG se dibuja en milímetros (1 unidad = 1 mm), así que sirve tal cual
para imprenta. Los PNG se exportan a 4K (4096 px de lado largo) y a 300 ppp.

El grabado y las curvas de nivel son los mismos vectores de la placa:
cero ráster, cero desenfoque.

Uso:  python3 build_tarjeta.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PLACA = HERE.parent.parent / "placa"
sys.path.insert(0, str(PLACA))

from build_placa import campo, segmentos          # noqa: E402
import esqueleto                                  # noqa: E402

# ---------------------------------------------------------------- medidas (mm)
CORTE_W, CORTE_H = 90.0, 50.0
SANGRADO = 3.0
W, H = CORTE_W + 2 * SANGRADO, CORTE_H + 2 * SANGRADO      # 96 x 56
TRIM_L, TRIM_T = SANGRADO, SANGRADO
TRIM_R, TRIM_B = W - SANGRADO, H - SANGRADO
SEG = 4.5                                   # margen de seguridad dentro del corte
X0, X1 = TRIM_L + SEG, TRIM_R - SEG
Y0, Y1 = TRIM_T + SEG, TRIM_B - SEG

# ---------------------------------------------------------------- paleta
NEGRO = "#0B0C0D"
ORO = "#C9A24B"
ORO_CLARO = "#E4CB93"
CREMA = "#F3EEE3"

# Mínimos prudentes para reproducción en imprenta sobre fondo oscuro.
CURVA_FINA, CURVA_DIR = 0.16, 0.30           # grosores efectivos en mm
GROSORES_EFECTIVOS = (0.12, 0.18, 0.28)      # fino · medio · grueso, en mm
ASPECTO = 368 / 345                          # alto / ancho del grabado


# ---------------------------------------------------------------- piezas
def curvas_svg(w: float, h: float, seed: int) -> str:
    """Curvas de nivel del relieve, en mm, de borde a borde."""
    f = campo(240, 300, seed)
    niveles = np.linspace(0.02, 0.98, 46)
    finas, directoras = [], []
    for i, v in enumerate(niveles):
        d = segmentos(f, float(v), w, h)
        if d:
            (directoras if i % 5 == 2 else finas).append(d)

    def grupo(ds, grosor, opacidad):
        return (f'<g data-role="curvas" fill="none" stroke="{ORO}" stroke-opacity="{opacidad}" '
                f'stroke-width="{grosor}" stroke-linecap="round" '
                f'stroke-linejoin="round">'
                + "".join(f'<path d="{d}"/>' for d in ds) + "</g>")

    return grupo(finas, CURVA_FINA, 0.38) + grupo(directoras, CURVA_DIR, 0.64)


def grabado_svg(x: float, y: float, ancho: float) -> tuple[str, float]:
    """Grabado en líneas doradas, escalado a `ancho` mm y situado en (x, y)."""
    partes, gw, gh, _ = esqueleto.trazar(PLACA / "grabado-original.png", 150)
    alto = ancho * gh / gw
    escala = ancho / gw
    trazos = "".join(
        f'<path data-effective-stroke="{efectivo:.2f}" d="{d}" '
        f'stroke-width="{efectivo / escala:.5f}"/>'
        for efectivo, d in zip(GROSORES_EFECTIVOS, (partes[0], partes[1], partes[2])) if d
    )
    svg = (f'<g id="grabado" transform="translate({x:.2f},{y:.2f}) scale({escala:.5f})" '
           f'fill="none" stroke="{ORO}" stroke-linecap="round" '
           f'stroke-linejoin="round">{trazos}</g>')
    return svg, alto


def halo(cx: float, cy: float, rx: float, ry: float) -> str:
    return (f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
            f'fill="url(#halo)"/>')


def cabecera(titulo: str, w: float, h: float) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm"
     viewBox="0 0 {w} {h}" shape-rendering="geometricPrecision">
<title>{titulo}</title>
<defs>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0.40" stop-color="{NEGRO}" stop-opacity="0.96"/>
    <stop offset="1" stop-color="{NEGRO}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{w}" height="{h}" fill="{NEGRO}"/>'''


def marco(w: float, h: float) -> str:
    """Filete dorado fino dentro del corte, como el de la placa."""
    i = SANGRADO + 2.2
    return (f'<rect x="{i}" y="{i}" width="{w - 2 * i}" height="{h - 2 * i}" '
            f'data-role="marco" fill="none" stroke="{ORO}" stroke-opacity="0.64" stroke-width="0.20"/>')


def fila_contacto(x: float, y: float, etiqueta: str, valor: str, width: float) -> str:
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Avenir Next" '
            f'data-role="texto-secundario" font-size="1.42" letter-spacing="0.02" '
            f'fill="{CREMA}" fill-opacity="0.96" '
            f'data-contact-box="{x:.2f},{x + width:.2f},{y - 1.35:.2f},{y + 0.40:.2f}">'
            f'<tspan fill="{ORO}" font-weight="600">{etiqueta}</tspan>'
            f'<tspan dx="1.6">{valor}</tspan></text>')


# ================================================================ FRENTE
def frente() -> str:
    cy = H / 2
    art_w = 27.0
    art_x = X0 + 0.4
    art_alto = art_w * ASPECTO
    art_y = cy - art_alto / 2 + 0.6
    art, _ = grabado_svg(art_x, art_y, art_w)

    tx = art_x + art_w + 6.2
    ty = cy + 0.4

    # Una columna reserva un ancho medido conservadoramente para el correo:
    # ninguna caja supera X1 = 87.5 mm, incluso con la fuente de sustitución.
    contactos = "".join([
        fila_contacto(tx, 40.9, "T", "+593 96 298 7527", 18.0),
        fila_contacto(tx, 43.25, "E", "emanuelcalle1@gmail.com", 21.0),
        fila_contacto(tx, 45.60, "W", "sosmin.ec", 13.0),
        fila_contacto(tx, 47.95, "A", "Azuay · Ecuador", 18.0),
    ])

    return f'''{cabecera("SOSMIN · tarjeta frente", W, H)}
{curvas_svg(W, H, 11)}
{halo(art_x + art_w / 2, cy, art_w * 0.72, art_alto * 0.60)}
{art}

<text x="{tx:.2f}" y="{ty - 8.4:.2f}" font-family="Avenir Next" font-weight="600"
      font-size="1.95" letter-spacing="0.66" fill="{ORO}">SOSMIN</text>

<text x="{tx:.2f}" y="{ty - 1.5:.2f}" font-family="Avenir Next" font-weight="600"
      font-size="4.30" letter-spacing="0.02" fill="{CREMA}">Emmanuel Calle</text>
<text x="{tx:.2f}" y="{ty + 3.6:.2f}" font-family="Avenir Next" font-weight="600"
      font-size="4.30" letter-spacing="0.02" fill="{CREMA}">Romero</text>

<text x="{tx:.2f}" y="{ty + 7.9:.2f}" font-family="Avenir Next" font-weight="500"
      font-size="1.58" letter-spacing="0.31" fill="{ORO_CLARO}">MBA · INGENIERO EN MINAS</text>

<line x1="{tx:.2f}" y1="{ty + 10.8:.2f}" x2="{tx + 17:.2f}" y2="{ty + 10.8:.2f}"
       stroke="{ORO}" stroke-opacity="0.55" stroke-width="0.18"/>

<rect id="panel-contactos" x="{tx - 1.3:.2f}" y="38.7" width="24.2" height="10.8" rx="1.0"
      fill="{NEGRO}" fill-opacity="0.94"/>
{contactos}
{marco(W, H)}
</svg>
'''


def frente_vertical() -> str:
    w, h = H, W                                   # 56 x 96
    cx = w / 2
    trim_t, trim_b = SANGRADO, h - SANGRADO
    safe_t, safe_b = trim_t + SEG, trim_b - SEG
    art_w = 27.0
    art_alto = art_w * ASPECTO
    art_y = safe_t + 1.5
    art, _ = grabado_svg((w - art_w) / 2, art_y, art_w)

    base = art_y + art_alto
    return f'''{cabecera("SOSMIN · tarjeta vertical", w, h)}
{curvas_svg(w, h, 11)}
{halo(cx, art_y + art_alto / 2, art_w * 0.70, art_alto * 0.58)}
{art}

<text x="{cx:.2f}" y="{base + 7.2:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="600" font-size="2.05" letter-spacing="0.70" fill="{ORO}">SOSMIN</text>
<text x="{cx:.2f}" y="{base + 15.0:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="600" font-size="4.20" letter-spacing="0.02" fill="{CREMA}">Emmanuel Calle</text>
<text x="{cx:.2f}" y="{base + 20.1:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="600" font-size="4.20" letter-spacing="0.02" fill="{CREMA}">Romero</text>
<line x1="{cx - 9:.2f}" y1="{base + 24.2:.2f}" x2="{cx + 9:.2f}" y2="{base + 24.2:.2f}"
       stroke="{ORO}" stroke-opacity="0.55" stroke-width="0.18"/>
<text x="{cx:.2f}" y="{base + 28.5:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="500" font-size="1.46" letter-spacing="0.22" fill="{ORO_CLARO}">MBA · INGENIERO EN MINAS</text>

<rect id="panel-contactos" x="7.5" y="75.0" width="41" height="15.5" rx="1.2"
      fill="{NEGRO}" fill-opacity="0.94"/>
<text x="{cx:.2f}" y="{safe_b - 9.2:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-size="1.60" fill="{CREMA}" fill-opacity="0.96">+593 96 298 7527</text>
<text x="{cx:.2f}" y="{safe_b - 5.4:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-size="1.60" fill="{CREMA}" fill-opacity="0.96">emanuelcalle1@gmail.com</text>
<text x="{cx:.2f}" y="{safe_b - 1.6:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-size="1.60" fill="{CREMA}" fill-opacity="0.96">sosmin.ec · Azuay, Ecuador</text>
{marco(w, h)}
</svg>
'''


# ================================================================ REVERSO
def reverso() -> str:
    cx = W / 2
    art_w = 16.5
    art_alto = art_w * ASPECTO
    art_y = TRIM_T + 1.6
    art, _ = grabado_svg((W - art_w) / 2, art_y, art_w)
    base = art_y + art_alto

    servicios = (
        "PERFORACIÓN Y VOLADURA", "GEOMECÁNICA", "GEOMÁTICA Y LiDAR",
        "REGULARIZACIÓN ARCOM", "AGUA Y CIERRE",
    )

    return f'''{cabecera("SOSMIN · tarjeta reverso", W, H)}
{curvas_svg(W, H, 23)}
{halo(cx, art_y + art_alto / 2, art_w * 0.68, art_alto * 0.58)}
{art}

<rect id="panel-secundario" x="{cx - 29:.2f}" y="{base + 2.4:.2f}" width="58" height="21.2" rx="1.2" fill="{NEGRO}" fill-opacity="0.94"/>
<text x="{cx:.2f}" y="{base + 6.4:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="600" font-size="5.45" letter-spacing="1.05" fill="{CREMA}">SOSMIN</text>
<text x="{cx + 0.55:.2f}" y="{base + 10.1:.2f}" text-anchor="middle" font-family="Avenir Next"
       font-weight="500" font-size="1.34" letter-spacing="0.65" fill="{ORO}">SOSTENIBILIDAD MINERA</text>

<line x1="{cx - 7:.2f}" y1="{base + 12.1:.2f}" x2="{cx + 7:.2f}" y2="{base + 12.1:.2f}"
       stroke="{ORO}" stroke-opacity="0.50" stroke-width="0.18"/>

<text x="{cx:.2f}" y="{base + 14.8:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-weight="600" font-size="1.36" letter-spacing="0.20" fill="{ORO_CLARO}" fill-opacity="0.98">PRECISIÓN TÉCNICA · MINERÍA RESPONSABLE</text>
<text x="{cx:.2f}" y="{base + 17.1:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-weight="500" font-size="1.12" letter-spacing="0.10" fill="{CREMA}" fill-opacity="0.96">{servicios[0]}</text>
<text x="{cx:.2f}" y="{base + 18.9:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-weight="500" font-size="1.12" letter-spacing="0.10" fill="{CREMA}" fill-opacity="0.96">{servicios[1]} · {servicios[2]}</text>
<text x="{cx:.2f}" y="{base + 20.7:.2f}" text-anchor="middle" font-family="Avenir Next"
       data-role="texto-secundario" font-weight="500" font-size="1.12" letter-spacing="0.10" fill="{CREMA}" fill-opacity="0.96">{servicios[3]} · {servicios[4]}</text>
{marco(W, H)}
</svg>
'''


# ================================================================ salida
def exportar(svg: str, nombre: str, w_mm: float, h_mm: float) -> None:
    svg_path = HERE / f"{nombre}.svg"
    svg_path.write_text(svg, encoding="utf-8")
    (HERE / "png").mkdir(exist_ok=True)

    k4 = 4096
    if w_mm >= h_mm:
        medidas = [("4k", k4, round(k4 * h_mm / w_mm))]
    else:
        medidas = [("4k", round(k4 * w_mm / h_mm), k4)]
    medidas.append(("300ppp", round(w_mm / 25.4 * 300), round(h_mm / 25.4 * 300)))

    for etiqueta, ancho, alto in medidas:
        png = HERE / "png" / f"{nombre}-{etiqueta}.png"
        subprocess.run(
            ["inkscape", str(svg_path), "--export-type=png",
             f"--export-filename={png}", "-w", str(ancho), "-h", str(alto)],
             check=True, capture_output=True)
        if etiqueta == "300ppp":
            with Image.open(png) as image:
                image.save(png, dpi=(300, 300))
        print(f"  {png.name}  {png.stat().st_size // 1024} KB  ({ancho}x{alto})")
    print(f"{svg_path.name}  ({svg_path.stat().st_size // 1024} KB)")


def tablero_revision() -> str:
    """HTML local para comparar las tres piezas sin sustituir sus SVG."""
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SOSMIN · revisión de tarjeta</title>
<style>
  :root {{ color-scheme: dark; font-family: Avenir Next, Avenir, sans-serif; }}
  body {{ margin: 0; background: #151718; color: {CREMA}; }}
  main {{ max-width: 1280px; margin: auto; padding: 40px 24px 64px; }}
  h1 {{ color: {ORO_CLARO}; letter-spacing: .08em; font-size: 1.45rem; }}
  .note {{ border-left: 3px solid {ORO}; background: #0B0C0D; padding: 14px 18px; line-height: 1.55; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 28px; margin-top: 30px; }}
  figure {{ margin: 0; }} figcaption {{ color: {ORO_CLARO}; margin: 0 0 10px; font-weight: 600; }}
  object {{ display: block; width: 100%; background: {NEGRO}; box-shadow: 0 12px 36px #0008; }}
  .vertical {{ max-width: 380px; }}
  code {{ color: {ORO}; }}
</style>
</head>
<body><main>
  <h1>SOSMIN · revisión de tarjeta</h1>
  <p class="note"><strong>Producción:</strong> corte 90 × 50 mm, sangrado 3 mm (lienzo 96 × 56 mm). PNG horizontal 4K: 4096 × 2389 px; referencia de imprenta: 1134 × 661 px a 300 ppp. Los SVG permanecen vectoriales: sin imágenes incrustadas, base64, filtros ni desenfoque.</p>
  <section class="grid">
    <figure><figcaption>Frente · horizontal</figcaption><object type="image/svg+xml" data="tarjeta-frente.svg">tarjeta-frente.svg</object></figure>
    <figure><figcaption>Reverso · horizontal</figcaption><object type="image/svg+xml" data="tarjeta-reverso.svg">tarjeta-reverso.svg</object></figure>
    <figure class="vertical"><figcaption>Variante de referencia · vertical</figcaption><object type="image/svg+xml" data="tarjeta-frente-vertical.svg">tarjeta-frente-vertical.svg</object></figure>
  </section>
  <p>Archivos de salida: <code>png/*-4k.png</code> y <code>png/*-300ppp.png</code>.</p>
</main></body></html>'''


def main() -> int:
    piezas = [
        ("tarjeta-frente", frente(), W, H),
        ("tarjeta-reverso", reverso(), W, H),
        ("tarjeta-frente-vertical", frente_vertical(), H, W),
    ]
    for nombre, svg, w, h in piezas:
        exportar(svg, nombre, w, h)
    (HERE / "revision.html").write_text(tablero_revision(), encoding="utf-8")
    print("revision.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
