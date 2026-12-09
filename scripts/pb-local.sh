#!/usr/bin/env bash
set -euo pipefail
PB_DIR="${PB_DIR:-$HOME/Documents/Proyecto predeterminado/pocketbase}"
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
# pb_public es una copia generada de la app; no contiene datos ni trabajo del usuario.
rm -rf "$PB_DIR/pb_public"
mkdir -p "$PB_DIR/pb_public"
cp -R "$APP_DIR"/index.html "$APP_DIR"/manifest.webmanifest "$APP_DIR"/sw.js \
      "$APP_DIR"/css "$APP_DIR"/icons "$APP_DIR"/src "$PB_DIR/pb_public/"
exec "$PB_DIR/pocketbase" serve --http=127.0.0.1:8090 \
  --dir="$PB_DIR/pb_data" --publicDir="$PB_DIR/pb_public" \
  --migrationsDir="$APP_DIR/pb_migrations"
