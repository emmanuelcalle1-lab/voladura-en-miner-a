#!/usr/bin/env python3
"""Hoja de propuesta: la boca de mina."""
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
  :root{{--ink:#16181A;--oro:#C9A24B;--papel:#FAF8F4;--linea:#e6e1d6}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--papel);color:var(--ink);
       font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
  header{{padding:56px 40px 30px;border-bottom:1px solid var(--linea)}}
  h1{{margin:0 0 8px;font-size:26px;letter-spacing:.16em}}
  header p{{margin:0;color:#6b6a66;max-width:62ch}}
  main{{padding:0 40px 80px;max-width:1080px;margin:0 auto}}
  h2{{font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:#a39b8a;
      margin:44px 0 14px;font-weight:600}}
  .hero{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:34px}}
  .caja{{background:#fff;border:1px solid var(--linea);border-radius:16px;
        padding:44px;display:flex;align-items:center;justify-content:center;min-height:280px}}
  .caja svg{{width:100%;height:auto;max-height:180px}}
  .oscuro{{background:#0B0C0D;border-color:#0B0C0D}}
  .fila{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
  .fila3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
  .mini{{background:#fff;border:1px solid var(--linea);border-radius:12px;padding:26px;
        display:flex;align-items:center;justify-content:center;min-height:150px}}
  .mini svg{{max-height:96px;width:auto}}
  .mini.oscuro,.lock.oscuro,.caja.oscuro{{background:#0B0C0D;border-color:#0B0C0D}}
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
        max-width:64ch}}
  .nota p{{margin:0 0 10px}}
</style></head><body>
<header>
  <h1>SOSMIN</h1>
  <p>Propuesta de símbolo. La cordillera y la boca de mina: el paisaje donde está
  toda la minería del Ecuador y el hueco por donde se entra.</p>
</header>
<main>

<div class="hero">
  <div class="caja">{svg("simbolo")}</div>
  <div class="caja oscuro">{svg("simbolo-invertido")}</div>
</div>

<h2>El homenaje</h2>
<div class="texto">
  <p>La minería ecuatoriana nació en la cordillera. Zaruma y Portovelo llevan
  cinco siglos sacando oro de estas montañas, y la entrada de la mina —el arco
  abierto en la roca— es la imagen que cualquiera de la sierra reconoce.</p>
  <p>El símbolo es esa escena reducida a lo mínimo: la cordillera con sus dos
  cumbres y el valle interandino, y la boca de mina abierta al pie. El arco va
  en oro porque es la veta la que se busca, no la montaña.</p>
</div>

<h2>Aplicaciones</h2>
<div class="fila">
  <div><div class="mini">{svg("simbolo")}</div><div class="etiqueta">Color</div></div>
  <div><div class="mini">{svg("simbolo-tinta")}</div><div class="etiqueta">Una tinta</div></div>
  <div><div class="mini oscuro">{svg("simbolo-invertido")}</div><div class="etiqueta">Invertido</div></div>
  <div><div class="mini oscuro">{svg("simbolo-invertido-tinta")}</div><div class="etiqueta">Invertido, 1 tinta</div></div>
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
  <p>El arco es lo único que sostiene la lectura de «mina». Si se pierde a 16 px,
  conviene una versión de favicon con el arco más ancho.</p>
  <p>Falta confirmar la tipografía del logotipo: ahora va en Avenir Next.</p>
</div>

</main></body></html>
"""

(HERE / "propuesta.html").write_text(html, encoding="utf-8")
print("propuesta.html")
