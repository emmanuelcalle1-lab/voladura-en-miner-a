#!/usr/bin/env python3
"""Hoja de presentación del logotipo SOSMIN (malla de voladura).

Incrusta los SVG generados por build.py en una sola página HTML autocontenida
para revisarlos en el navegador a tamaño real.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def leer(nombre: str) -> str:
    txt = (HERE / nombre).read_text(encoding="utf-8")
    # quita solo el tamaño del elemento raíz; nunca tocar stroke-width
    return re.sub(r'(<svg[^>]*?)\s(width|height)="[^"]*"', r'\1', txt, count=2)


def tarjeta(titulo: str, nota: str, svg: str, clase: str = "") -> str:
    return (f'<figure class="card {clase}">'
            f'<div class="art">{svg}</div>'
            f'<figcaption><b>{titulo}</b><span>{nota}</span></figcaption>'
            f'</figure>')


def main() -> None:
    sim = leer("simbolo.svg")
    puro = leer("simbolo-puro.svg")
    hueco = leer("simbolo-hueco.svg")
    color = leer("simbolo-color.svg")
    blanco = leer("simbolo-blanco.svg")
    pequeno = leer("simbolo-pequeno.svg")
    horiz = leer("lockup-horizontal.svg")
    horizc = leer("lockup-horizontal-color.svg")
    vert = leer("lockup-vertical.svg")

    escalera = "".join(
        f'<div class="step"><div class="box" style="width:{n}px;height:{n}px">'
        f'{pequeno if n <= 32 else sim}</div><span>{n} px</span></div>'
        for n in (16, 24, 32, 48, 64, 128)
    )

    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>SOSMIN · logotipo malla de voladura</title>
<style>
  :root{{--ink:#16181A;--oro:#C9A24B;--crema:#F3EEE3;--papel:#FAF8F4}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--papel);color:var(--ink);
       font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
  header{{padding:44px 40px 26px;border-bottom:1px solid #e6e1d6}}
  h1{{margin:0 0 6px;font-size:26px;letter-spacing:.14em;font-weight:700}}
  header p{{margin:0;color:#6b6a66;max-width:64ch}}
  main{{padding:34px 40px 70px;max-width:1180px;margin:0 auto}}
  h2{{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#8a8578;
      margin:40px 0 16px;font-weight:600}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}}
  .card{{margin:0;background:#fff;border:1px solid #e6e1d6;border-radius:14px;
        padding:26px 22px 18px;display:flex;flex-direction:column;gap:14px;align-items:center}}
  .art{{flex:1;display:flex;align-items:center;justify-content:center;width:100%}}
  .art svg{{width:100%;height:auto;max-height:230px}}
  figcaption{{text-align:center;display:flex;flex-direction:column;gap:2px}}
  figcaption b{{font-size:13px;letter-spacing:.03em}}
  figcaption span{{font-size:12px;color:#8a8578}}
  .dark{{background:#0B0C0D;border-color:#0B0C0D}}
  .dark figcaption b,.dark figcaption span{{color:#EDE6D6}}
  .dark figcaption span{{color:#9a927f}}
  .wide{{grid-column:1/-1}}
  .wide .art svg{{max-height:150px}}
  .steps{{display:flex;gap:30px;align-items:flex-end;flex-wrap:wrap;padding:8px 0 4px}}
  .step{{display:flex;flex-direction:column;align-items:center;gap:10px;
        font-size:11px;color:#8a8578}}
  .box{{display:block;background:#fff;border:1px solid #e6e1d6;border-radius:6px;
       overflow:hidden;line-height:0}}
  .box svg{{display:block;width:100%;height:100%}}
  .nota{{background:#fff;border-left:3px solid var(--oro);padding:14px 18px;
        border-radius:0 10px 10px 0;font-size:13.5px;color:#4d4a44;margin-top:22px}}
</style></head><body>
<header>
  <h1>SOSMIN</h1>
  <p>Logotipo construido sobre la malla de voladura que enviaste: filas de
  taladros en retícula triangular, con el taladro de iniciación marcado en el
  centro. Todo es geometría; no hay trazos a pulso ni efectos.</p>
</header>
<main>
  <h2>Símbolo · taladro de iniciación con disco mayor</h2>
  <div class="grid">
    {tarjeta("Una tinta", "versión principal, negro de marca", sim)}
    {tarjeta("Iniciación en ámbar", "única concesión de color", color)}
    {tarjeta("Sobre negro", "invertido con iniciación en ámbar", blanco, "dark")}
  </div>

  <h2>Variantes del taladro de iniciación</h2>
  <div class="grid">
    {tarjeta("Disco mayor", "énfasis por peso · propuesta", sim)}
    {tarjeta("Malla pura", "todos iguales · máxima robustez", puro)}
    {tarjeta("Taladro hueco", "convención de plano · se debilita a tamaño pequeño", hueco)}
  </div>

  <h2>Lockups</h2>
  <div class="grid">
    <figure class="card wide"><div class="art">{horiz}</div>
      <figcaption><b>Horizontal</b><span>uso principal: tarjeta, membrete, web</span></figcaption></figure>
    <figure class="card wide"><div class="art">{horizc}</div>
      <figcaption><b>Horizontal con ámbar</b><span>versión de color</span></figcaption></figure>
    <figure class="card wide"><div class="art">{vert}</div>
      <figcaption><b>Vertical</b><span>para formatos cuadrados y sellos</span></figcaption></figure>
  </div>

  <h2>Prueba de tamaño</h2>
  <div class="steps">{escalera}</div>
  <div class="nota"><b>Corte pequeño:</b> por debajo de 32 px se usa una malla
  reducida de tres filas (3·2·3), con taladros más gruesos. Con los 19 taladros
  del símbolo maestro, a 16 px la retícula se convierte en ruido.</div>
</main></body></html>
"""
    (HERE / "presentacion.html").write_text(html, encoding="utf-8")
    print("presentacion.html")


if __name__ == "__main__":
    main()
