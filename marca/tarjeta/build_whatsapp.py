#!/usr/bin/env python3
"""
Genera la version de WhatsApp de la tarjeta: imagen cuadrada 1080 x 1080,
pensada para leerse en el celular.

Uso: python3 build_whatsapp.py
Salida: whatsapp.svg
"""
import base64
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
LOGO = HERE.parent / "logo-sosmin-lockup.png"

W = H = 1080
NAVY = "#1E3A5F"
AMBER = "#E89422"
LIGHT = "#C9D5E3"
MUTED = "#8FA6C4"

logo_b64 = base64.b64encode(LOGO.read_bytes()).decode()
LOGO_URI = f"data:image/png;base64,{logo_b64}"
LOGO_W, LOGO_H = 1264, 390

# panel blanco con el logo
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 80, 84, 920, 330
lw = 720
lh = round(lw * LOGO_H / LOGO_W)
lx = (W - lw) / 2
ly = PANEL_Y + (PANEL_H - lh) / 2

contacto = [
    "emanuelcalle1@gmail.com",
    "sosmin.ec",
    "+593 96 298 7527",
    "Azuay · Ecuador",
]
filas = "\n".join(
    f'''  <text x="{W/2}" y="{750 + i*48}" text-anchor="middle"
        font-family="Helvetica Neue, Helvetica, Arial" font-size="33"
        fill="#E8EEF6">{t}</text>'''
    for i, t in enumerate(contacto)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect x="0" y="0" width="{W}" height="{H}" fill="{NAVY}"/>

  <rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="26" fill="#FFFFFF"/>
  <image x="{lx:.0f}" y="{ly:.0f}" width="{lw}" height="{lh}" xlink:href="{LOGO_URI}"/>

  <text x="{W/2}" y="520" text-anchor="middle" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="64" font-weight="bold" letter-spacing="-0.8" fill="#FFFFFF">Emmanuel Calle Romero</text>

  <text x="{W/2}" y="576" text-anchor="middle" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="31" font-weight="600" letter-spacing="5" fill="{AMBER}">MBA · INGENIERO EN MINAS</text>

  <line x1="{W/2-65}" y1="614" x2="{W/2+65}" y2="614"
        stroke="{AMBER}" stroke-width="4" stroke-linecap="round"/>

  <text x="{W/2}" y="670" text-anchor="middle" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="30" fill="{LIGHT}">Consultora en Sostenibilidad Minera SOSMin</text>

{filas}

  <line x1="150" y1="944" x2="{W-150}" y2="944" stroke="#3A5B85" stroke-width="1.8"/>

  <text x="{W/2}" y="998" text-anchor="middle" font-family="Helvetica Neue, Helvetica, Arial"
        font-size="26" font-style="italic" fill="{MUTED}">Atención en todos los distritos mineros del Ecuador</text>
</svg>
'''

if __name__ == "__main__":
    (HERE / "whatsapp.svg").write_text(svg, encoding="utf-8")
    print("OK:", W, "x", H)
