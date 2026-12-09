#!/usr/bin/env python3
"""
Genera la tarjeta de presentacion de SOSMIN en SVG, lista para imprenta.

Medidas: 90 x 50 mm + 3 mm de sangrado por lado = 96 x 56 mm
Resolucion de trabajo: 300 ppp  ->  1134 x 661 px

Uso:  python3 build.py
Salida: tarjeta-frente.svg, tarjeta-reverso.svg
"""
import base64
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
LOGO = HERE.parent / "logo-sosmin-lockup.png"
ICONO = HERE.parent / "logo-sosmin-icono.png"

# ---------------------------------------------------------------- lienzo
MM = 300 / 25.4          # 11.811 px por mm
W, H = round(96 * MM), round(56 * MM)      # 1134 x 661
BLEED = 3 * MM                              # 35.4 px
TRIM_L, TRIM_T = BLEED, BLEED
TRIM_R, TRIM_B = W - BLEED, H - BLEED
MARGIN = 4.5 * MM                           # margen de seguridad dentro del corte
X0 = TRIM_L + MARGIN                        # 88.5
X1 = TRIM_R - MARGIN                        # 1045.5

# ---------------------------------------------------------------- colores
NAVY = "#1E3A5F"
AMBER = "#E89422"
SLATE = "#3E5A7D"
LIGHT = "#C9D5E3"
MUTED = "#8FA6C4"

# ---------------------------------------------------------------- logo
logo_b64 = base64.b64encode(LOGO.read_bytes()).decode()
LOGO_URI = f"data:image/png;base64,{logo_b64}"
LOGO_W, LOGO_H = 1264, 390

icono_b64 = base64.b64encode(ICONO.read_bytes()).decode()
ICONO_URI = f"data:image/png;base64,{icono_b64}"
ICONO_W, ICONO_H = 616, 433


def cabecera(bg):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect x="0" y="0" width="{W}" height="{H}" fill="{bg}"/>'''


# ================================================================ FRENTE
def contornos(l, t, r, b, margen=18, anillos=8, puntos=64):
    """Curvas de nivel cerradas, ajustadas y centradas en la caja (l, t, r, b).

    Ondas de 3 y 5 lobulos para que no parezcan circulos. El ajuste se calcula
    sobre la caja real de las curvas, asi el margen es igual por los cuatro lados.
    """
    crudas = []
    for k in range(anillos):
        s = 0.18 + k * 0.105
        anillo = []
        for i in range(puntos):
            t_ = i / puntos * math.tau
            ruido = (1 + 0.13 * math.sin(3 * t_ + 0.7 + k * 0.15)
                       + 0.07 * math.sin(5 * t_ + 1.9 - k * 0.1))
            anillo.append((s * ruido * math.cos(t_), s * ruido * math.sin(t_)))
        crudas.append(anillo)

    xs = [x for anillo in crudas for x, _ in anillo]
    ys = [y for anillo in crudas for _, y in anillo]

    sx = (r - l - 2 * margen) / (max(xs) - min(xs))
    sy = (b - t - 2 * margen) / (max(ys) - min(ys))
    ox = (l + r) / 2 - (max(xs) + min(xs)) / 2 * sx
    oy = (t + b) / 2 - (max(ys) + min(ys)) / 2 * sy

    curvas = []
    for anillo in crudas:
        d = []
        for i, (x, y) in enumerate(anillo):
            d.append(("M" if i == 0 else "L") + f"{x * sx + ox:.1f},{y * sy + oy:.1f}")
        curvas.append(" ".join(d) + "Z")
    return curvas


def frente():
    # El panel azul arranca al 63,1% del corte, como en el diseno de Canva
    panel_x = TRIM_L + (TRIM_R - TRIM_L) * 0.631
    franja = (TRIM_R - TRIM_L) * 0.0127

    lw = 560                                  # ancho del logo del lockup
    lh = round(lw * LOGO_H / LOGO_W)
    lx = X0
    ly = TRIM_T + 150
    tag_y = TRIM_T + 430

    curvas = "\n".join(
        f'  <path d="{d}" fill="none" stroke="{MUTED}" stroke-width="2.2" '
        f'stroke-opacity="0.5" stroke-linejoin="round"/>'
        for d in contornos(panel_x + franja, TRIM_T, TRIM_R, TRIM_B)
    )

    return f'''{cabecera("#FFFFFF")}
  <rect x="{panel_x:.0f}" y="0" width="{W-panel_x:.0f}" height="{H}" fill="{NAVY}"/>

{curvas}

  <rect x="{panel_x:.0f}" y="0" width="{franja:.0f}" height="{H}" fill="{AMBER}"/>

  <image x="{lx:.0f}" y="{ly:.0f}" width="{lw}" height="{lh}" xlink:href="{LOGO_URI}"/>

  <text x="{lx:.0f}" y="{tag_y:.0f}"
        font-family="Helvetica Neue, Helvetica, Arial" font-size="19" font-weight="600"
        letter-spacing="2.8" fill="{SLATE}">PRECISIÓN TÉCNICA. MINERÍA RESPONSABLE.</text>
</svg>
'''


# ================================================================ REVERSO
ICONOS = {
    "mail": '''<rect x="1" y="4.5" width="24" height="17" rx="3"/>
    <path d="M2.5 6.5 L13 14 L23.5 6.5"/>''',
    "web": '''<circle cx="13" cy="13" r="11"/>
    <ellipse cx="13" cy="13" rx="4.6" ry="11"/>
    <path d="M2.4 13 H23.6"/>''',
    "tel": '''<rect x="7.5" y="1" width="11" height="24" rx="3"/>
    <path d="M10.8 20.4 H14.2"/>''',
    "pin": '''<path d="M13 24.5 C13 24.5 23 15.5 23 9.5 A10 10 0 0 0 3 9.5 C3 15.5 13 24.5 13 24.5 Z"/>
    <circle cx="13" cy="9.6" r="3.4"/>''',
}


def fila(y, icono, texto, tam=31):
    return f'''  <g transform="translate({X0:.0f},{y-20})" fill="none" stroke="{MUTED}"
     stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    {ICONOS[icono]}
  </g>
  <text x="{X0+44:.0f}" y="{y}" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="{tam}" fill="#E8EEF6">{texto}</text>'''


def reverso():
    lineas = [
        (348, "mail", "emanuelcalle1@gmail.com"),
        (392, "web", "sosmin.ec"),
        (436, "tel", "+593 96 298 7527"),
        (480, "pin", "Azuay · Ecuador"),
    ]
    filas = "\n".join(fila(y, ic, tx) for y, ic, tx in lineas)

    wm_w = 230
    wm_h = round(wm_w * ICONO_H / ICONO_W)

    return f'''{cabecera(NAVY)}
  <image x="{W-wm_w-78:.0f}" y="{212}" width="{wm_w}" height="{wm_h}"
         opacity="0.13" xlink:href="{ICONO_URI}"/>

  <text x="{X0:.0f}" y="168" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="58" font-weight="bold" letter-spacing="-0.6" fill="#FFFFFF">Emmanuel Calle Romero</text>

  <text x="{X0+2:.0f}" y="212" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="29" font-weight="600" letter-spacing="3.4" fill="{AMBER}">MBA · INGENIERO EN MINAS</text>

  <line x1="{X0:.0f}" y1="236" x2="{X0+330:.0f}" y2="236"
        stroke="{AMBER}" stroke-width="3.5" stroke-linecap="round"/>

  <text x="{X0:.0f}" y="278" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="28" fill="{LIGHT}">Consultora en Sostenibilidad Minera SOSMin</text>

{filas}

  <line x1="{X0:.0f}" y1="516" x2="{X1:.0f}" y2="516"
        stroke="#3A5B85" stroke-width="1.6"/>

  <text x="{X0:.0f}" y="553" font-family="Helvetica Neue, Helvetica, Arial" font-size="23"
        font-style="italic" fill="{MUTED}">Atención en todos los distritos mineros del Ecuador</text>
</svg>
'''


if __name__ == "__main__":
    (HERE / "tarjeta-frente.svg").write_text(frente(), encoding="utf-8")
    (HERE / "tarjeta-reverso.svg").write_text(reverso(), encoding="utf-8")
    print("OK:", W, "x", H, "px  (96 x 56 mm con sangrado)")
