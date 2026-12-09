#!/usr/bin/env python3
"""Hoja de propuesta del símbolo elegido."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def svg(nombre: str) -> str:
    txt = (HERE / f"{nombre}.svg").read_text(encoding="utf-8")
    return re.sub(r'(<svg[^>]*?)\s(width|height)="[^"]*"', r"\1", txt, count=2)


TAM = (256, 128, 64, 48, 32, 24, 16)

html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>SOSMIN · propuesta de símbolo</title>
<style>
  :root{{--ink:#16181A;--ambar:#E89422;--oro:#C9A24B;--papel:#FAF8F4;--linea:#e6e1d6}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--papel);color:var(--ink);
       font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
  header{{padding:56px 40px 30px;border-bottom:1px solid var(--linea)}}
  h1{{margin:0 0 8px;font-size:26px;letter-spacing:.16em}}
  header p{{margin:0;color:#6b6a66;max-width:60ch}}
  main{{padding:0 40px 80px;max-width:1080px;margin:0 auto}}
  h2{{font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:#a39b8a;
      margin:44px 0 14px;font-weight:600}}
  .hero{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:34px}}
  .caja{{background:#fff;border:1px solid var(--linea);border-radius:16px;
        padding:44px;display:flex;align-items:center;justify-content:center;min-height:280px}}
  .caja svg{{width:100%;height:auto;max-height:190px}}
  .mini.oscuro,.lock.oscuro,.caja.oscuro{{background:#0B0C0D;border-color:#0B0C0D}}
  .fila{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
  .fila3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
  .mini{{background:#fff;border:1px solid var(--linea);border-radius:12px;padding:26px;
        display:flex;align-items:center;justify-content:center;min-height:150px}}
  .mini svg{{max-height:100px;width:auto}}
  .mini .et{{font-size:11px;color:#a39b8a;letter-spacing:.08em;text-transform:uppercase}}
  .etiqueta{{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#a39b8a;
            margin-top:10px;text-align:center}}
  .lock{{background:#fff;border:1px solid var(--linea);border-radius:12px;padding:30px;
        display:flex;align-items:center;justify-content:center}}
  .lock svg{{width:100%;height:auto}}
  .esc{{display:flex;gap:26px;align-items:flex-end;background:#fff;border:1px solid var(--linea);
       border-radius:12px;padding:26px 30px}}
  .esc figure{{margin:0;display:flex;flex-direction:column;align-items:center;gap:8px;
              font-size:10px;color:#8a8578}}
  .esc figure>div svg{{display:block;width:100%;height:100%}}
  .texto{{max-width:64ch;color:#3d3b37}}
  .texto p{{margin:0 0 12px}}
  .nota{{border-left:3px solid var(--oro);padding-left:16px;color:#6b6a66;font-size:14px;
        max-width:62ch}}
</style></head><body>
<header>
  <h1>SOSMIN</h1>
  <p>Propuesta de símbolo. Una roca partida en dos: la mitad oscura es la roca,
  la mitad ámbar es lo que se desprende. Ese es el trabajo.</p>
</header>
<main>

<div class="hero">
  <div class="caja">{svg("simbolo")}</div>
  <div class="caja oscuro">{svg("simbolo-invertido")}</div>
</div>

<h2>La idea</h2>
<div class="texto">
  <p>El símbolo es una roca en sección, con base plana —el piso del banco— y
  cinco vértices irregulares. El corte la divide en dos y la mitad derecha sube y se
  desplaza: no está rota, está cediendo.</p>
  <p>El ámbar no decora. Marca la parte que se desprende, que es exactamente lo
  que se paga en una voladura: fragmentar bien. En una tinta, el hueco entre las
  dos mitades hace el mismo trabajo.</p>
</div>

<h2>Aplicaciones</h2>
<div class="fila">
  <div><div class="mini">{svg("simbolo")}</div><div class="etiqueta">Color</div></div>
  <div><div class="mini">{svg("simbolo-tinta")}</div><div class="etiqueta">Una tinta</div></div>
  <div><div class="mini oscuro">{svg("simbolo-invertido")}</div><div class="etiqueta">Invertido</div></div>
  <div><div class="mini oscuro">{svg("simbolo-invertido-tinta")}</div><div class="etiqueta">Invertido, 1 tinta</div></div>
</div>

<h2>Paleta: ámbar o dorado</h2>
<div class="fila" style="grid-template-columns:1fr 1fr">
  <div><div class="mini">{svg("simbolo")}</div><div class="etiqueta">Ámbar #E89422 · más visible</div></div>
  <div><div class="mini">{svg("simbolo-oro")}</div><div class="etiqueta">Oro #C9A24B · más sobrio</div></div>
</div>

<h2>Logotipo</h2>
<div class="lock">{svg("lockup")}</div>
<div class="fila3" style="margin-top:18px">
  <div class="lock">{svg("lockup-tinta")}</div>
  <div class="lock oscuro">{svg("lockup-invertido")}</div>
  <div class="lock">{svg("lockup-vertical")}</div>
</div>

<h2>Tamaños</h2>
<div class="esc">
  {"".join(f'<figure><div style="width:{n}px;height:{n}px">{svg("simbolo")}</div><figcaption>{n} px</figcaption></figure>' for n in TAM)}
</div>

<h2>Lo que falta decidir</h2>
<div class="nota">
  <p>Dos cosas antes de cerrar el kit: si el acento es ámbar o el oro de la
  tarjeta, y si la tipografía del logotipo se queda en Avenir Next o se compra
  una licencia.</p>
</div>

</main></body></html>
"""

(HERE / "propuesta.html").write_text(html, encoding="utf-8")
print("propuesta.html")
