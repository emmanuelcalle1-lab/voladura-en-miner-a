# SOSMIN · Voladura Pro

Predicción económica de voladura subterránea de desarrollo. Funciona **sin conexión**,
en el teléfono o en el computador, y guarda los datos solo en el dispositivo.

## Qué hace

- Predice **avance, sobreexcavación, fragmentación y vibración** antes de disparar,
  siempre con **rango de confianza**.
- Calcula el **consumo de explosivo por zona y por tipo**, con precio de mercado
  editable. Cambiar el explosivo recalcula los kilos por equivalencia energética (RWS).
- Entrega el **factor de carga** (kg/m³ y kg/t) y el **costo unitario** completo
  (explosivo, detonadores, perforación y mano de obra) por metro, por tonelada y por m³.
- Compara **diseño contra real** con historial por frente y desviación acumulada en USD.
- Exporta **CSV** (se abre en Excel) e **imprime a PDF** con el formato de la plantilla.
- Todo es **editable sin tocar código** desde la pestaña Configuración: zonas,
  explosivos y precios, accesorios, umbrales y costos.

## Cómo abrirla

```bash
cd sosmin-voladura
python3 -m http.server 8770
```

Luego abre `http://127.0.0.1:8770/`. Para usarla en el teléfono, abre la misma
dirección con la IP de tu computador en la red local. Instálala desde el menú del
navegador («Añadir a pantalla de inicio») y quedará disponible sin internet.

## Cómo correr las pruebas

```bash
cd sosmin-voladura
npm test
```

Sin dependencias: usa `node:test` incluido en Node.js.

## Estructura

```
src/calc/   motores de cálculo puros (roca, malla, carga, vibración, fragmentación, costo)
src/config/ configuración por defecto (todo editable)
src/io/     almacenamiento local, CSV, PDF y configuración
src/ui/     editor, ficha, sección 2D, configuración y diseño vs real
test/       pruebas de cada motor
```

## Aviso técnico

Las fórmulas son empíricas y provienen de la literatura (Langefors–Holmberg,
Holmberg–Persson, Kuz–Ram, Cunningham). Toda predicción se entrega con rango y
debe calibrarse con los disparos reales de la mina. La app no reemplaza el
criterio del ingeniero responsable.
