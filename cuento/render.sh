#!/bin/bash
# Uso: ./render.sh pagina-01
# Convierte pagina-01.svg a pagina-01.png (1920x2400) usando Quick Look de macOS.
set -e
NAME="$1"
DIR="$(cd "$(dirname "$0")" && pwd)"
TMP=/tmp/render_cuento
mkdir -p "$TMP"

# Lienzo cuadrado de 2000x2000 con la pagina centrada, para que qlmanage no recorte
sed -e 's/width="1600" height="2000"/width="2000" height="2000"/' \
    -e 's/viewBox="0 0 1600 2000"/viewBox="-200 0 2000 2000"/' \
    "$DIR/$NAME.svg" > "$TMP/$NAME.svg"

rm -f "$TMP/$NAME.svg.png"
qlmanage -t -s 2400 -o "$TMP" "$TMP/$NAME.svg" >/dev/null 2>&1

~/ComfyUI/venv/bin/python - "$TMP/$NAME.svg.png" "$DIR/$NAME.png" <<'PY'
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
w, h = im.size
left = round(w * 0.10)
right = round(w * 0.90)
im.crop((left, 0, right, h)).save(dst)
print("OK:", dst, Image.open(dst).size)
PY
