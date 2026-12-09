import re

path = "voladura-pro/original_src/index.html"

with open(path, "r", encoding="utf-8") as f:
    html = f.read()

# Reemplazos de marca
html = html.replace("Structiar · Voladura Pro", "SOSMIN · Voladura Pro (Sostenibilidad Minera)")
html = html.replace("Structiar Voladura Pro", "SOSMIN Voladura Pro · Sostenibilidad Minera")
html = html.replace("STRUCT<i>IAR</i>", "SOS<i>MIN</i>")
html = html.replace("Voladura Pro · diseño y QA/QC", "Voladura Pro · Precisión técnica y Minería responsable")

# Reemplazar enlaces y rutas si es necesario
html = html.replace("Volver a Structiar Mina", "Volver a SOSMIN Sostenibilidad Minera")

# Agregar nuestro lema de servicio en el header o footer si se desea
html = html.replace(
    '<div class="hact">',
    '<span style="font-size:12px; color:var(--band-mute); font-style:italic; margin-right:10px;" class="noprint">Menos vibración, mejor fragmentación.</span><div class="hact">'
)

# Guardar en la raíz de voladura-pro/index.html para acceso directo
output_path = "voladura-pro/index.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print("¡Rebranding completado con éxito! Archivo guardado en voladura-pro/index.html")
