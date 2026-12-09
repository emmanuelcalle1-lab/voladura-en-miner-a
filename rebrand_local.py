import re

path = "voladura-pro/index.html"

with open(path, "r", encoding="utf-8") as f:
    html = f.read()

# Rebrand titles and brand
html = html.replace("<title>Structiar · Voladura Pro</title>", "<title>SOSMIN · Voladura Pro (Sostenibilidad Minera)</title>")
html = html.replace("STRUCT<i>IAR</i>", "SOS<i>MIN</i>")
html = html.replace("Voladura Pro · diseño y QA/QC", "Voladura Pro · Precisión técnica y Minería responsable")
html = html.replace("Volver a Structiar Mina", "Volver a SOSMIN Sostenibilidad Minera")

# Asegurar rutas locales de scripts
html = html.replace('src="config.js', 'src="./config.js')
html = html.replace('src="engine.js', 'src="./engine.js')
html = html.replace('src="engine-viz.js', 'src="./engine-viz.js')
html = html.replace('src="../vendor/', 'src="./vendor/')

# Guardar
with open(path, "w", encoding="utf-8") as f:
    f.write(html)

print("Rebrand local completado.")
