#!/bin/bash
# Uso: ./svg-a-pdf.sh ruta/al/archivo.svg ruta/salida.pdf
# Convierte un SVG a PDF VECTORIAL al tamano exacto del SVG (sin margenes),
# asumiendo 300 ppp. Es el archivo que se manda a la imprenta.
set -e
SRC="$1"
OUT="$2"
[ -f "$SRC" ] || { echo "ERROR: no existe $SRC"; exit 1; }

PX_W=$(grep -o 'width="[0-9]\+"' "$SRC" | head -1 | tr -dc '0-9')
PX_H=$(grep -o 'height="[0-9]\+"' "$SRC" | head -1 | tr -dc '0-9')

MM_W=$(~/ComfyUI/venv/bin/python -c "print(round($PX_W/300*25.4, 3))")
MM_H=$(~/ComfyUI/venv/bin/python -c "print(round($PX_H/300*25.4, 3))")

HS="$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-mac-arm64/chrome-headless-shell"
[ -x "$HS" ] || { echo "ERROR: falta chrome-headless-shell"; exit 1; }

mkdir -p /tmp/svg2pdf
cp "$SRC" /tmp/svg2pdf/face.svg
cat > /tmp/svg2pdf/face.html <<HTML
<!doctype html><html><head><meta charset="utf-8">
<style>
  @page { size: ${MM_W}mm ${MM_H}mm; margin: 0; }
  html, body { margin: 0; padding: 0; background: #fff; }
  img { display: block; width: ${MM_W}mm; height: ${MM_H}mm; }
</style></head>
<body><img src="face.svg"></body></html>
HTML

rm -f "$OUT"
"$HS" --headless --disable-gpu --hide-scrollbars \
      --virtual-time-budget=4000 \
      --no-pdf-header-footer \
      --print-to-pdf="$OUT" \
      "file:///tmp/svg2pdf/face.html" >/dev/null 2>&1

[ -f "$OUT" ] && echo "OK: $OUT  (${MM_W} x ${MM_H} mm)" || { echo "ERROR: no se genero el PDF"; exit 1; }
