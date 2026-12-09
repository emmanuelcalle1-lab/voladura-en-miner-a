#!/usr/bin/env python3
"""Hoja de la cuarta ronda: figurativa, minimalista, geometría controlada."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def leer(nombre: str) -> str:
    txt = (HERE / nombre).read_text(encoding="utf-8")
    return re.sub(r'(<svg[^>]*?)\s(width|height)="[^"]*"', r"\1", txt, count=2)


CONCEPTOS = [
    ("a", "Boca de mina",
     "La cordillera con la entrada de la mina abierta al pie, en oro. Es la "
     "imagen real de Zaruma y Portovelo: la montaña y el hueco por donde se entra.",
     "La única de las tres que dice «mina» sin explicación. El arco es la parte "
     "que se recuerda."),
    ("b", "Veta",
     "La cordillera con la veta de oro cruzando la roca. El oro está dentro de "
     "la montaña, que es de donde sale.",
     "Es la lectura más geológica: la veta que hizo la minería ecuatoriana. "
     "Riesgo: a tamaño pequeño la veta se convierte en una raya."),
    ("c", "Banco",
     "La cordillera con dos bancos de explotación excavados en el flanco: la "
     "montaña trabajada, el oro expuesto en el piso.",
     "Cuenta la escena completa, pero a tamaño pequeño los bancos se pierden y "
     "queda una montaña con el hombro plano."),
]

html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>SOSMIN · figurativa</title>
<style>
  :root{--ink:#16181A;--oro:#C9A24B;--papel:#FAF8F4}
  *{box-sizing:border-box}
  body{margin:0;background:var(--papel);color:var(--ink);
       font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  header{padding:40px 40px 24px;border-bottom:1px solid #e6e1d6}
  h1{margin:0 0 6px;font-size:24px;letter-spacing:.14em}
  header p{margin:0;color:#6b6a66;max-width:66ch}
  main{padding:30px 40px 70px;max-width:1120px;margin:0 auto}
  .concepto{display:grid;grid-template-columns:300px 1fr;gap:34px;
            padding:34px 0;border-top:1px solid #e6e1d6;align-items:start}
  .concepto:first-of-type{border-top:0}
  .marca{background:#fff;border:1px solid #e6e1d6;border-radius:14px;
         padding:26px;display:flex;align-items:center;justify-content:center}
  .marca svg{width:100%;height:auto;max-height:200px}
  .num{font-size:11px;letter-spacing:.2em;color:#a39b8a;text-transform:uppercase}
  h2{margin:4px 0 10px;font-size:20px}
  .idea{margin:0 0 14px;color:#3d3b37}
  .nota{margin:0;font-size:13.5px;color:#6b6a66;border-left:3px solid var(--oro);
        padding-left:14px}
  .fila{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}
  .mini{background:#fff;border:1px solid #e6e1d6;border-radius:10px;padding:14px;
        display:flex;align-items:center;justify-content:center;min-height:86px}
  .mini svg{max-height:62px;width:auto}
  .lock{grid-column:1/-1;background:#fff;border:1px solid #e6e1d6;border-radius:10px;
        padding:18px;display:flex;align-items:center;justify-content:center}
  .lock svg{width:100%;height:auto;max-height:84px}
  .esc{display:flex;gap:20px;align-items:flex-end;margin-top:18px}
  .esc figure{margin:0;display:flex;flex-direction:column;align-items:center;gap:6px;
              font-size:10px;color:#8a8578}
  .esc figure>div svg{display:block;width:100%;height:100%}
  .oscuro{background:#0B0C0D;border-color:#0B0C0D}
</style></head><body>
<header><h1>SOSMIN</h1>
<p>Cuarta ronda. Marca figurativa y minimalista: tres objetos reales de la faena,
dibujados planos, de una tinta y sin contornos. El referente es la cordillera, que es donde está toda la minería del país.</p></header>
<main>
"""

for clave, nombre, idea, nota in CONCEPTOS:
    sim = leer(f"concept-{clave}.svg")
    col = leer(f"concept-{clave}-color.svg")
    lock = leer(f"concept-{clave}-lockup.svg")
    esc = "".join(
        f'<figure><div style="width:{n}px;height:{n}px">{leer(f"concept-{clave}.svg")}</div>'
        f'<figcaption>{n}</figcaption></figure>'
        for n in (16, 24, 32, 48)
    )
    html += f"""
<section class="concepto">
  <div class="marca">{sim}</div>
  <div>
    <div class="num">Concepto {clave.upper()}</div>
    <h2>{nombre}</h2>
    <p class="idea">{idea}</p>
    <p class="nota">{nota}</p>
    <div class="fila">
      <div class="mini">{col}</div>
      <div class="mini oscuro">{leer(f"concept-{clave}.svg").replace('#16181A', '#FFFFFF')}</div>
      <div class="lock">{lock}</div>
    </div>
    <div class="esc">{esc}</div>
  </div>
</section>"""

html += "</main></body></html>\n"
(HERE / "conceptos.html").write_text(html, encoding="utf-8")
print("conceptos.html")
