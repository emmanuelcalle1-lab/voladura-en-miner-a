#!/bin/bash
# Uso: ./render-svg.sh ruta/al/archivo.svg ruta/salida.png
# Rasteriza un SVG a PNG con transparencia real, a su tamano natural (1:1).
set -e
SRC="$1"
OUT="$2"
[ -f "$SRC" ] || { echo "ERROR: no existe $SRC"; exit 1; }

SIZE_W=$(grep -o 'width="[0-9]\+"' "$SRC" | head -1 | tr -dc '0-9')
SIZE_H=$(grep -o 'height="[0-9]\+"' "$SRC" | head -1 | tr -dc '0-9')
[ -z "$SIZE_W" ] && { echo "ERROR: no encuentro width en $SRC"; exit 1; }

HS="$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-mac-arm64/chrome-headless-shell"
[ -x "$HS" ] || { echo "ERROR: falta chrome-headless-shell"; exit 1; }

mkdir -p /tmp/render_svg
cp "$SRC" /tmp/render_svg/in.svg
rm -f "$OUT"

"$HS" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
      --force-color-profile=srgb \
      --default-background-color=00000000 \
      --window-size="$SIZE_W,$SIZE_H" \
      --screenshot="$OUT" \
      "file:///tmp/render_svg/in.svg" >/dev/null 2>&1

[ -f "$OUT" ] && echo "OK: $OUT  ($SIZE_W x $SIZE_H)" || { echo "ERROR: no se genero el PNG"; exit 1; }
