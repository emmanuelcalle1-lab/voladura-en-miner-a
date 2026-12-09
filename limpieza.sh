#!/bin/bash
# Limpieza de caches y duplicados — 2026-11-24
set -u
export PATH="$HOME/.local/bin:$HOME/.local/node/bin:$PATH"

before=$(df -k /System/Volumes/Data | awk 'NR==2 {print $4}')

echo "1) Cache de uv"
uv cache clean 2>&1 | tail -2

echo "2) Cache de npm"
npm cache clean --force 2>&1 | tail -2

echo "3) Caches de aplicaciones"
for p in \
  "$HOME/Library/Caches/com.moonshot.kimichat.ShipIt" \
  "$HOME/Library/Caches/kimi-desktop-updater" \
  "$HOME/Library/Caches/ai.opencode.desktop.ShipIt" \
  "$HOME/Library/Caches/@opencodedesktop-updater" \
  "$HOME/Library/Caches/Firefox" \
  "$HOME/Library/Caches/icloudmailagent" \
  "$HOME/Library/Caches/electron" \
  "$HOME/Library/Caches/ollama" \
  "$HOME/.cache/codex-runtimes" \
  "$HOME/.cache/mobile-app-building" \
  "$HOME/.cache/cycles" \
  "$HOME/.cache/conda" \
  "$HOME/.claude/cache" \
  "$HOME/.claude/backups" \
  "$HOME/.local/share/opencode/log" \
  "$HOME/.local/share/opencode/shell" \
  "$HOME/.npm/_cacache" ; do
  if [ -e "$p" ]; then
    sz=$(du -sh "$p" 2>/dev/null | cut -f1)
    rm -rf "$p" 2>/dev/null && echo "   borrado: $p ($sz)" || echo "   ERROR: $p"
  fi
done

echo "4) ISO de Ubuntu"
rm -rf "$HOME/Desktop/IA/Ubuntu-24.04-Instalador" && echo "   borrado: ~/Desktop/IA/Ubuntu-24.04-Instalador (5.8 GB)"

echo "5) Copia duplicada de gstack"
rm -rf "$HOME/Documents/Codex/gstack" && echo "   borrado: ~/Documents/Codex/gstack (1.0 GB)"

after=$(df -k /System/Volumes/Data | awk 'NR==2 {print $4}')
freed=$(( (after - before) / 1024 / 1024 ))
echo
echo "Espacio liberado: ${freed} GB"

rmdir "$HOME/Documents/Codex" 2>/dev/null && echo "(carpeta vacía ~/Documents/Codex eliminada)"
