#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Actualiza 'Apps instaladas.xlsx': celeste = instalado, rojo = eliminado,
verde = elemento nuevo pendiente de activacion manual."""

import copy
import os
import shutil
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

PATH = os.path.expanduser("~/Desktop/IA/Apps instaladas.xlsx")
BAK = os.path.expanduser("~/Desktop/IA/Apps instaladas_backup_2026-11-24.xlsx")

shutil.copy2(PATH, BAK)
wb = openpyxl.load_workbook(PATH)

CELESTE = PatternFill("solid", fgColor="FFCCE5FF")
ROJO = PatternFill("solid", fgColor="FFFFC7CE")
VERDE = PatternFill("solid", fgColor="FFC6EFCE")

THIN = Side(style="thin", color="FFBFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ALIGN = Alignment(vertical="top", wrap_text=True)

FONT_OK = Font(name="Calibri", size=11, bold=False, color="FF000000")
FONT_RED = Font(name="Calibri", size=11, bold=True, color="FF9C0006")
FONT_GREEN = Font(name="Calibri", size=11, bold=True, color="FF006100")

HEADERS = [
    "Nombre", "Descripción (qué hace)", "Fuente / Origen", "Categoría",
    "Fecha de instalación", "Ubicación", "Notas", "Estado", "Observación",
]


def paint(ws, r, fill, font):
    for c in range(1, 10):
        cell = ws.cell(r, c)
        cell.fill = copy.copy(fill)
        cell.font = copy.copy(font)
        cell.border = copy.copy(BORDER)
        cell.alignment = copy.copy(ALIGN)


def paint_obs_green(ws, r):
    cell = ws.cell(r, 9)
    cell.fill = copy.copy(VERDE)
    cell.font = copy.copy(FONT_GREEN)
    cell.border = copy.copy(BORDER)
    cell.alignment = copy.copy(ALIGN)


def repaint_all(wb):
    """Recolorea toda fila existente segun su estado."""
    for name in wb.sheetnames:
        ws = wb[name]
        for r in range(4, ws.max_row + 1):
            if not ws.cell(r, 1).value:
                continue
            estado = str(ws.cell(r, 8).value or "").strip().lower()
            if "eliminad" in estado or "desinstalad" in estado:
                paint(ws, r, ROJO, FONT_RED)
            else:
                paint(ws, r, CELESTE, FONT_OK)


def find_row(ws, nombre):
    for r in range(4, ws.max_row + 1):
        if str(ws.cell(r, 1).value or "").strip().lower() == nombre.strip().lower():
            return r
    return None


# ---------------------------------------------------------------- 1) Correcciones
correcciones = {
    # OrbStack sigue instalado (reinstalado el 17-nov): pasa de rojo a celeste
    "OrbStack": {
        "estado": "Instalado",
        "ubicacion": "/Applications/OrbStack.app",
        "notas": "Motor de contenedores Docker nativo arm64. Comandos en ~/.orbstack/bin enlazados en ~/.local/bin. Reinstalado el 2026-11-17 (servicio detenido, arranca al abrir la app).",
        "obs": "",
    },
    # Motivos de eliminación (columna Observación)
    "WebODM / OpenDroneMap": {
        "obs": "Eliminado por el usuario: ya no se usa fotogrametría local y se liberó espacio.",
    },
    "Organic Maps — build/ (compilación)": {
        "obs": "Eliminado para liberar espacio; nunca se llegó a compilar la app.",
    },
    "Organic Maps — fronteras de 1.157 países": {
        "obs": "Eliminadas; el proyecto se limitó solo a Ecuador para reducir tamaño.",
    },
    "Organic Maps — historial .git": {
        "obs": "Eliminado para reducir el tamaño del proyecto (antes superaba 1.3 GB).",
    },
    "GeoLibre": {
        "obs": "Desinstalado: no se usa.",
    },
    "WebODM (Docker containers)": {
        "obs": "Eliminado: contenedores borrados al quitar Docker/OrbStack; ya no se usa.",
    },
}

for hoja in wb.sheetnames:
    ws = wb[hoja]
    for nombre, cambios in correcciones.items():
        r = find_row(ws, nombre)
        if r:
            ws.cell(r, 8).value = cambios.get("estado", ws.cell(r, 8).value)
            if "ubicacion" in cambios:
                ws.cell(r, 6).value = cambios["ubicacion"]
            if "notas" in cambios:
                ws.cell(r, 7).value = cambios["notas"]
            if "obs" in cambios:
                ws.cell(r, 9).value = cambios["obs"]

# ---------------------------------------------------------------- 2) Filas nuevas
nuevos = [
    # --- Repos de GitHub instalados con otra IA ---
    ("ComfyUI",
     "Motor de creación de contenido con IA basado en nodos (imágenes, vídeo y audio).",
     "github.com/Comfy-Org/ComfyUI.git",
     "Audio y Multimedia", "2026-11-19", "~/ComfyUI",
     "Instalado con otra IA: repositorio clonado. Requiere Python y modelos descargados.",
     "Instalado", "✓ Activación manual"),
    ("TwinDesk",
     "Comparte teclado, ratón y portapapeles entre Mac, PC, Linux y móviles como un solo escritorio.",
     "github.com/InukaAsith/TwinDesk.git",
     "Automatización y Agentes", "2026-11-13", "~/TwinDesk + /Applications/TwinDesk.app",
     "Instalado con otra IA; incluye app de escritorio.",
     "Instalado", "✓ Activación manual"),
    ("maptoposter",
     "Generador de pósters minimalistas de mapas de cualquier ciudad del mundo.",
     "github.com/originalankur/maptoposter.git",
     "Geomodelado y Mapas", "2026-11-17", "~/Documents/maptoposter",
     "Instalado con otra IA: repositorio clonado.",
     "Instalado", "✓ Activación manual"),
    ("Composio (plugin para Claude Code)",
     "Plugin y CLI que conecta Claude con más de 500 apps y servicios; incluye la skill composio-cli.",
     "github.com/ComposioHQ/composio-plugin-cc.git",
     "Automatización y Agentes", "2026-11-23",
     "~/.claude/plugins/cache/composio/ + skills composio-cli",
     "Instalado v0.2.4 en Claude Code; la skill composio-cli también está en OpenCode.",
     "Instalado", "✓ Activación manual"),
    # --- Herramientas uv / npm ---
    ("notebooklm-py",
     "Cliente de línea de comandos y servidor MCP para NotebookLM (Google). v0.8.6.",
     "PyPI (instalado con uv)",
     "Conocimiento y Análisis", "2026-11",
     "~/.local/bin/notebooklm, notebooklm-mcp, notebooklm-server",
     "Herramienta instalada con uv.",
     "Instalado", "✓ Activación manual"),
    ("yt-dlp",
     "Descargador de vídeo y audio de miles de sitios (YouTube, etc.). v2026.10.26.",
     "github.com/yt-dlp/yt-dlp (instalado con uv)",
     "Audio y Multimedia", "2026-11", "~/.local/bin/yt-dlp",
     "Herramienta instalada con uv.",
     "Instalado", "✓ Activación manual"),
    ("summarize (@steipete/summarize)",
     "Resume páginas web, PDFs y vídeos desde la terminal. v0.26.1.",
     "npm: @steipete/summarize",
     "Conocimiento y Análisis", "2026-11", "~/.local/node/bin/summarize",
     "Instalado globalmente con npm.",
     "Instalado", "✓ Activación manual"),
    ("@21st-dev/cli",
     "CLI oficial de 21st.dev para componentes de interfaz y conexión con Magic MCP. v1.18.0.",
     "npm: @21st-dev/cli (21st.dev)",
     "Desarrollo y Editores", "2026-11", "~/.local/node/bin/21st",
     "Instalado globalmente con npm.",
     "Instalado", "✓ Activación manual"),
    # --- Aplicaciones de macOS ---
    ("Hex",
     "Dictado por voz con IA para macOS (transcripción a texto). v3.4.0.",
     "anomaly.hex (Hex.dmg en Desktop/IA/DICTADO VOZ)",
     "Audio y Multimedia", "2026-11-10", "/Applications/Hex.app",
     "Instalado desde el DMG.",
     "Instalado", "✓ Activación manual"),
    ("Sill",
     "Utilidad que muestra las ventanas del Mac en el iPhone y iPad por la red local. v0.6.2.",
     "me.saffer.sill.mac",
     "Automatización y Agentes", "2026-11-18", "/Applications/Sill.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("Blender",
     "Suite de creación 3D: modelado, animación, render y edición de vídeo. v5.1.1.",
     "blender.org",
     "Audio y Multimedia", "2026-04-13", "/Applications/Blender.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("Ollama",
     "Ejecuta modelos de lenguaje (LLM) localmente en el Mac. v0.40.17.",
     "ollama.com",
     "Automatización y Agentes", "2026-11-21", "/Applications/Ollama.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("QGIS 4.2.3",
     "Sistema de Información Geográfica de escritorio (SIG). v4.2.3.",
     "qgis.org",
     "Geomodelado y Mapas", "2026-09-28",
     "/Applications/QGIS-final-4_2_3.app (también QGIS.app v3.44.15)",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("PostgreSQL (Postgres.app)",
     "Servidor de base de datos PostgreSQL para macOS. v2.9.7.",
     "postgresapp.com",
     "Infraestructura y Contenedores", "2026-11-14", "/Applications/Postgres.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("Tailscale",
     "VPN mesh basada en WireGuard para acceso remoto seguro. v1.104.7.",
     "tailscale.com",
     "Infraestructura y Contenedores", "2026-11-20", "/Applications/Tailscale.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("Kimi",
     "App de escritorio del asistente de IA Kimi (Moonshot AI). v3.2.25.",
     "moonshot.cn / kimi.com",
     "Automatización y Agentes", "2026-11-05", "/Applications/Kimi.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("ChatGPT",
     "App de escritorio de ChatGPT (incluye Codex). v26.1111.71704.",
     "openai.com",
     "Automatización y Agentes", "2026-11-19", "/Applications/ChatGPT.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
    ("Claude (app de escritorio)",
     "Aplicación de escritorio de Claude (Anthropic). v6.28899.6.",
     "anthropic.com",
     "Desarrollo y Editores", "2026-11", "/Applications/Claude.app",
     "Instalado en macOS.",
     "Instalado", "✓ Activación manual"),
]


def append_item(wb, item):
    nombre = item[0]
    # Resumen siempre
    hojas = ["Resumen"]
    cat = item[3]
    if cat in wb.sheetnames:
        hojas.append(cat)
    for hoja in hojas:
        ws = wb[hoja]
        if find_row(ws, nombre):
            continue  # ya existe
        r = ws.max_row + 1
        # si la ultima fila esta vacia, reutilizarla
        if not any(ws.cell(r, c).value for c in range(1, 10)) and r > 4:
            pass
        for c, val in enumerate(item, start=1):
            ws.cell(r, c).value = val
        paint(ws, r, CELESTE, FONT_OK)
        paint_obs_green(ws, r)


for item in nuevos:
    append_item(wb, item)

# ---------------------------------------------------------------- 3) Repintado final
repaint_all(wb)

# La columna Observacion verde solo para los nuevos (marca de activacion manual)
for item in nuevos:
    for hoja in ["Resumen", item[3]]:
        if hoja not in wb.sheetnames:
            continue
        ws = wb[hoja]
        r = find_row(ws, item[0])
        if r:
            ws.cell(r, 9).value = "✓ Activación manual"
            paint_obs_green(ws, r)

wb.save(PATH)
print("Guardado:", PATH)
print("Respaldo:", BAK)
