# AGENTS.md — Proyecto predeterminado

Espacio de trabajo personal de Alejandro. Tres frentes conviven aquí: **cuento ilustrado**, **material técnico de ingeniería de minas** y **mantenimiento del Mac**.

## Reglas de trabajo

- Responder siempre en español, directo: primero el resultado, luego el detalle.
- Preguntar antes de borrar, sobrescribir o instalar software de terceros.
- No inventar datos ni resultados; si algo no se comprobó, decirlo.
- Seguir las convenciones del proyecto antes de proponer cambios.
- `GEMINI.md` contiene las reglas de **graphify** (grafo de conocimiento). Si existe `graphify-out/graph.json`, consultarlo antes de explorar código a mano.

## Marca del negocio (decidido 2026-11-30)

- **Marca:** SOSMIN (en texto corrido: Sosmin)
- **Descriptor:** Sostenibilidad Minera
- **Lema corporativo:** Precisión técnica. Minería responsable.
- **Lema de servicio (voladura):** Menos vibración, mejor fragmentación.
- **Razón social:** Sosmin Sostenibilidad Minera Cía. Ltda.
- **Dominios:** `sosmin.ec` y `sosminmineria.com` (verificados libres el 2026-11-30)
- **Pendiente:** verificar la denominación en Superintendencia de Compañías y la marca en el IEPI antes de registrar.
- **Descartados:** TechMin (usado por Techmin Ltda, Techmine, TechMinings, Techmine Resource, Tecnimin), Andesite, Alta Ley, Highgrade.

## Estado actual

| Elemento | Qué es | Estado |
|---|---|---|
| `cuento/` | Cuento ilustrado. Página 1 en SVG + pipeline `render.sh` | Funcional, 1 página |
| `cuento/render.sh` | SVG → PNG 1920x2400 con `qlmanage` + recorte con PIL (Python de `~/ComfyUI/venv`) | Funcional |
| `actualizar_apps.py` | Script de actualización de apps | Sin revisar |
| `limpieza.sh` | Script de limpieza | Sin revisar |
| `symbology-style.db` | Estilos de simbología QGIS | En uso |
| `GEMINI.md` | Reglas de graphify para el proyecto | Activo |

### Pipeline del cuento

```
pagina-NN.svg  →  render.sh pagina-NN  →  pagina-NN.png
```

`pagina-NN-texto.svg` y `pagina-NN-dibujo.png` parecen ser capas separadas de la misma página. Confirmar con Alejandro antes de tocar esa estructura.

## Recetario (qué cargar según la tarea)

### 1. Escritura, docencia y contenido
- Trama y estructura: `brainstorming`
- Maquetación de página: `frontend-design` / `impeccable`
- Ilustraciones: `generate_image`; revisar con qwen `read_image`
- Libro final en PDF: `gstack-make-pdf`
- Video corto de una página: `gstack-design-motion`
- Diagramas didácticos: `diagram` / `diagram-design`

### 2. Ingeniería en minas y explosivos / GIS
- Datos y cálculos: Python (`~/ComfyUI/venv/bin/python` o `python3`)
- Figuras técnicas: `diagram-design`
- Normativa y estado del arte: `research` + `websearch`
- Verificar cifras antes de publicar: `santa-method`
- Material QGIS: `symbology-style.db`; mapas y curvas de nivel con la skill `contour-map-creator-utm`

### 3. Diseño y redes sociales
- Punto de entrada: `canva-agent-guide`
- Piezas: `canva-instagram-post`, `canva-create-flyer`, `canva-product-ad`
- Control de marca: `canva-brand-check`
- Adaptar a cada red: `canva-resize-for-social-media`
- Producción masiva desde CSV: `canva-bulk-create` / `canva-autofill`

### 4. Automatizar el Mac
- Tareas programadas y recordatorios: `automation`
- Diagnóstico del sistema (batería, disco, memoria, procesos): MCP `estado-mac`
- Manejar apps sin API (Finder, apps nativas): skill `agent-desktop`
- Scripts: `shell` (bash/zsh), guardar logs junto al script

### 5. Software
- Ciclo: `tdd` → `review` → `verify` → `ship`
- No sobre-ingeniería: `ponytail`
- Auditorías: `ponytail-audit`, `production-audit`, `security-audit`

## Entorno

- **Modelos**: OmniRoute en `http://127.0.0.1:20128/v1` (clave en `~/.config/opencode/opencode.jsonc`). Debe estar abierto.
  - Codex: token válido hasta **2026-12-07** (verificado 2026-11-30).
  - Antigravity: cuotas free con cooldown; los modelos Claude se agotan y se liberan solos.
- **Skills**: 133 en `~/.config/opencode/skills` (no hace falta memorizarlas; se cargan por tarea).
- **MCP**: `estado-mac`, `canva`, `qwen-mm-plugins-core/nifti/mhs`, más `browser` y `automation` integrados.

## Pendientes con fecha

- **Análisis forense iPhone (MVT)**: estaba para el 18-nov-2026; verificar si se hizo. Requiere backup en Finder **sin cifrar** y `mvt-ios check-backup`.
- **PC Windows 11 del hermano**: estaba para el 17-nov-2026; verificar estado. Plan: teclado en pantalla, teclado USB, Hiren's Boot.
- **Token Codex**: revisar antes del **7-dic-2026**.
- **Cuento**: crear plantilla de página reutilizable y renderizar todas las páginas de una vez.
