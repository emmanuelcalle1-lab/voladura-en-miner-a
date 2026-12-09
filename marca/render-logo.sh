#!/bin/bash
# Uso: ./render-logo.sh logo-sosmin-lockup
# Convierte marca/<nombre>.svg a marca/<nombre>.png con fondo TRANSPARENTE real.
# Usa Chromium headless (Playwright). El SVG debe tener lienzo cuadrado:
# se captura 1:1 con --window-size = ancho del SVG.
set -e
NAME="$1"
DIR="$(cd "$(dirname "$0")" && pwd)"
TMP=/tmp/render_logo
mkdir -p "$TMP"

SIZE=$(grep -o 'width="[0-9]\+"' "$DIR/$NAME.svg" | head -1 | tr -dc '0-9')
[ -z "$SIZE" ] && { echo "ERROR: no encuentro width en $NAME.svg"; exit 1; }

cp "$DIR/$NAME.svg" "$TMP/$NAME.svg"
rm -f "$TMP/$NAME.raw.png"

HS="$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-mac-arm64/chrome-headless-shell"
[ -x "$HS" ] || { echo "ERROR: no encuentro chrome-headless-shell en $HS"; exit 1; }

"$HS" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
      --default-background-color=00000000 \
      --window-size="$SIZE,$SIZE" \
      --screenshot="$TMP/$NAME.raw.png" \
      "file://$TMP/$NAME.svg" >/dev/null 2>&1

~/ComfyUI/venv/bin/python - "$TMP/$NAME.raw.png" "$DIR/$NAME.png" <<'PY'
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
bbox = im.getbbox()
if bbox:
    im = im.crop(bbox)
im.save(dst)
print("OK:", dst, im.size)
PY
