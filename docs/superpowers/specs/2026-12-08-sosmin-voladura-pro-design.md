# SOSMIN · Voladura Pro — Diseño (app propia, desde cero)

Fecha: 2026-12-08
Autor: Alejandro · SOSMIN Sostenibilidad Minera
Estado: borrador para aprobación

---

## 1. Intención y porqué

El área técnica de una mina necesita **anticipar el resultado de una voladura
antes de ejecutarla** y, sobre todo, **demostrar técnicamente cómo se consume
el explosivo y cuánto cuesta**. Hoy ese trabajo se hace en Excel disperso, en
memoria del jefe de guardia o copiando hojas de otra mina. El resultado: nadie
puede defender con números por qué se carga lo que se carga.

El objetivo económico es el primero: **costo por metro de avance y por tonelada
de roca, con la distribución de explosivo por zona y tipo, justificada.**

## 2. Lo que el usuario pidió (en sus palabras)

- «Que se dé una idea técnica de cómo va a quedar la voladura antes de
  implementarla en campo.»
- «Lo más importante en una faena es lo económico; es necesario demostrar de
  manera técnica cómo se consume los explosivos.»
- «Que se considere en una columna el tipo de explosivo y el costo en el
  mercado; eso queda a consideración del usuario pero debe influir en la
  consideración de consumo.»

## 3. Objetivos

1. **Predicción previa**: antes de perforar, mostrar el resultado probable del
   disparo (sección, sobreexcavación, avance, fragmentación, PPV) con rango de
   confianza.
2. **Consumo demostrable**: desglose por zona × tipo de explosivo, con kilos,
   factor de carga (kg/m³, kg/t) y razón técnica de cada carga.
3. **Economía real**: catálogo de explosivos y accesorios con **precio de
   mercado editable por el usuario**; costo por metro, por tonelada y por
   disparo.
4. **Cierre del ciclo**: comparar diseño contra consumo real de campo y mostrar
   desviación en kilos y en dinero.
5. **Sin fricción**: funcionar en el teléfono, **sin internet**, en el frente.

## 4. No-objetivos (fase 1)

- **Barrenación larga** (anillos/abanicos de tajo) → fase 2. Decisión del 2026-12-08:
  la fase 1 cubre **solo frentes de desarrollo** (galería, rampa, túnel).
- Cielo abierto (banco, precorte, taludes) → fase 2.
- Modelo de bloques, ley de corte, VPN/TIR → fase 2.
- Estabilidad de taludes, sostenimiento → fase 2.
- Multiusuario en la nube, aprobaciones, ERP → fase 2.
- Normativa por país (DS 023-2017-EM, ARCOM) → fase 2.

## 5. Anti-objetivos (esto sería un fracaso)

- Un número con 4 decimales que nadie puede defender. Debe mostrar rango.
- Repetir el error de una app que no abre sin internet.
- Que cambiar de explosivo solo cambie el precio y no los kilos.
- Volver a copiar y rebrandear código ajeno (riesgo legal).
- Que el técnico tenga que leer 6 pestañas para armar un costo.

## 6. Restricciones

- **Legal**: código propio, sin copiar el de terceros.
- **Offline**: debe abrir y calcular sin red; sincronización opcional.
- **Móvil primero**: pantalla de teléfono, uso con guantes.
- **Datos del usuario**: precios, densidad, RWS y catálogo son editables.
- **Honestidad técnica**: toda predicción empírica debe declarar su confianza.

## 7. Enfoques considerados

| Enfoque | Qué es | Trade-off | Veredicto |
|---|---|---|---|
| **A. PWA offline-first** (HTML+JS, sin backend) | Un solo paquete que se instala en el teléfono y funciona sin red | Sin cuentas ni nube en fase 1; hay que versionar y respaldar | **Elegido** |
| B. PWA + backend en la nube | Igual, más cuentas, multiusuario y sincronización | Depende de red y de un servidor propio; más costo y complejidad | Fase 2 |
| C. App de escritorio (Electron/Tauri) | Instalable en PC | No sirve en el frente, pesada, no es lo que usa un técnico de campo | Descartado |

**Elegido: A.** Porque el uso real es en el frente, sin señal, en el teléfono.
La nube (B) se añade después sin rehacer el motor.

## 8. Decisiones de producto (llamadas mías, corregibles)

| # | Decisión | Razón |
|---|---|---|
| D1 | **Consumo por energía (RWS), no por volumen** | Un kg de ANFO ≠ un kg de emulsión. Al cambiar explosivo se recalculan kilos. |
| D2 | **Explosivo por zona**, no uno global | El contorno lleva carga reducida; el arranque, máxima. |
| D3 | **Precio editable por el usuario** en el catálogo | El mercado cambia por país y por proveedor. |
| D4 | **Una sola ficha de predicción** que reúna avance, sobreexcavación, fragmentación, PPV y costo | Hoy está repartido en 6 pestañas. |
| D5 | **Rango de confianza** en cada predicción | Las fórmulas son empíricas; sin rango es publicidad engañosa. |
| D6 | **Diseño vs real** como módulo de primera clase | Es lo que demuestra ahorro o pérdida. |
| D7 | **Exportación PDF y Excel** de la ficha | Es el documento que se firma y se archiva. |
| D8 | Español primero, estructura lista para otros idiomas | Mercado inicial: Ecuador/Perú/LatAm. |

### 8.1 Decisiones de alcance (2026-12-08)

| # | Decisión | Razón |
|---|---|---|
| D9 | **Fase 1 = solo desarrollo** (galería, rampa, túnel). Barrenación larga en fase 2 | Un solo motor; se valida antes de duplicar |
| D10 | **Patrón auto-generado** desde la sección; el usuario ajusta cantidad por zona, no coloca hueco por hueco | Evita un editor de malla complejo; el cálculo necesita geometría, no dibujo libre |
| D11 | **Corte de cuatro secciones (Langefors) por defecto**, como en la plantilla `Malla_Cuele_4_Secciones.xlsx` del usuario; cuña en V opcional | Es el que ya usa el usuario y coincide con su catálogo de fórmulas |
| D12 | **σt, E, A y c se derivan por correlación** de UCS, densidad y Vp, con opción de sobrescribir | Menos campos que llenar y defendible técnicamente |
| D13 | **PPV: Q = suma de carga en ventana de 8 ms** (caso peor); K y β editables con valores de literatura por defecto | Refleja la práctica real de vibración |
| D14 | **Calibración real**: ajuste por mínimos cuadrados de K, β, A (Kuz–Ram) y avance con las lecturas de la mina | "Calibrado" debe significar algo medible, no un contador |
| D15 | **Android primero**, iOS soportado; respaldo exportable obligatorio | Los teléfonos de campo en LatAm son mayormente Android |
| D16 | **Diseño vs real con historial por frente**: cada disparo es un registro con ciclo diseñado → ejecutado → cerrado, tendencia y desviación acumulada en USD | Es lo que demuestra ahorro en el tiempo |
| D17 | **3D en fase 2**. Fase 1 solo sección 2D | El 3D no aporta a la ficha económica y cuesta mucho |
| D18 | **Excel = CSV** en fase 1 (abre en Excel); `.xlsx` real en fase 2 | Evita escribir un empaquetador ZIP propio ahora |
| D19 | **La "razón técnica" la genera la app** según el cálculo y el usuario puede editarla | El corazón del "demostrar técnicamente" no puede depender de que el usuario escriba |
| D20 | **Reproducir la plantilla `EXCEL mallaCONSUMO_PYVxlsx.xlsx`** del usuario | La adopción real exige que el ingeniero reconozca su formato. Ver sección 9.4 |

### 8.2 Decisiones del 2026-12-08 (segunda ronda)

| # | Decisión | Razón |
|---|---|---|
| D21 | **Todo editable sin tocar código**: zonas, tipos de explosivo, catálogo y precios, fórmulas (con valores por defecto), umbrales, unidades y plantilla de reporte, en archivos JSON de configuración | «Déjalo abierto para poder editarlo a futuro» |
| D22 | **La sección del anillo tipo (barrenación larga) queda en fase 2**, con sus defectos visuales corregidos | Verificado el 2026-12-08: calcula y simula bien, pero tiene etiquetas superpuestas y dibujo descentrado |

## 8.3 Verificación de la sección del anillo tipo (2026-12-08)

Se probó en el navegador la vista «SECCIÓN DEL ANILLO TIPO · 15,0 M ENTRE NIVELES»
en la copia SOSMIN y en la original sin tocar. **Resultado idéntico en ambas**:

**Funciona correctamente:**
- Cálculo por taladro: T1 = 29 kg, T2 = 10 kg, T3 = 39 kg.
- Simulación de tiempos: avanza hasta 345 ms sin errores.
- Pestañas Tipo / Tiempo / Carga responden.
- KPIs: 623 t por disparo, 3 anillos, 336 taladros, 233 kg de explosivo.

**Defectos visuales reales (presentes también en el original):**
1. Las etiquetas «Nivel inferior» y «pivote» se dibujan una sobre otra.
2. Las etiquetas de los taladros se superponen: «T1 · 29 kg», «T2 · 10 kg»,
   «T3 · 39 kg» quedan ilegibles al estar juntas.
3. El texto «ELOS 0,33 m» se corta y choca con el abanico.
4. El dibujo queda descentrado: un tercio del lienzo a la izquierda está vacío.
5. El marcador rojo ✕ («punto más lejano a una carga») cae sobre el pivote.

Ninguno afecta al cálculo; todos son de composición. Se corrigen en fase 2.

## 9.4 Correspondencia con la plantilla del usuario

La plantilla `EXCEL mallaCONSUMO_PYVxlsx.xlsx` tiene tres hojas y esta estructura
exacta, que la app reproduce y mejora:

### Hoja «Perforacion»
| Zona | N° taladros | Ø (mm) | Prof. (m) | Burden (m) | Espac. (m) | Ángulo | m perforados |
|---|---|---|---|---|---|---|---|
| Alivio (vacío) | 1 | 76 | 1,55 | — | — | 0° | =N×Prof |
| Cuele | 4 | 45 | 1,55 | 0,15 | 0,21 | 0° | |
| Contracuele | 4 | 45 | 1,55 | 0,35–0,40 | 0,50 | 0° | |
| Destroza (anillo interno) | 8 | 45 | 1,55 | 0,45 | 0,50 | 0° | |
| Destroza (anillo externo) | 8 | 45 | 1,55 | 0,50 | 0,55 | 0° | |
| Corona / bóveda | 10 | 45 | 1,55 | 0,35–0,40 | 0,30–0,35 | 3–5° afuera | |
| Hastiales | 8 | 45 | 1,55 | 0,40–0,45 | 0,45–0,50 | 3–5° afuera | |
| Zapateras | 7 | 45 | 1,60 | 0,35–0,40 | 0,30–0,35 | 8–10° abajo | |

### Hoja «Carga explosiva»
| Zona | N° cargados | Taco (m) | Long. cargada (m) | Tipo de carga | kg/taladro | Total zona (kg) |
|---|---|---|---|---|---|---|
| Cuele | 4 | 0,25 | 1,30 | Emulsión/gelatina alta potencia (acoplada) | 2,15 | =N×kg |
| Contracuele | 4 | 0,25 | 1,30 | Emulsión/gelatina (acoplada) | 1,70 | |
| Destroza | 16 | 0,30 | 1,25 | Emulsión / ANFO pesado (acoplada) | 1,20 | |
| Corona / bóveda | 10 | 0,30 | 1,25 | Desacoplada (cordón / cartuchos bajo gramaje) | 0,45 | |
| Hastiales | 8 | 0,30 | 1,25 | Semi-desacoplada | 0,65 | |
| Zapateras | 7 | 0,25 | 1,35 | Acoplada, alta densidad | 1,30 | |

### Hoja «Resumen»
Área = ancho × alto · Avance = prof × eficiencia · Volumen = área × avance ·
Explosivo total · **Factor de carga = kg / volumen** · Precio explosivo ($/kg) ·
Costo explosivo · Precio detonador ($/u) · Costo detonadores · **Costo total**.

### Lo que la app añade sobre la plantilla (la mejora pedida)
1. **Columna «Tipo de explosivo» por zona** con su **precio de mercado propio**
   (la plantilla usa un único precio global).
2. **Recálculo por energía (RWS)**: cambiar de explosivo cambia los kilos, no
   solo el precio.
3. **Razón técnica automática** por zona (texto generado del cálculo).
4. **Rango de confianza** y comparación **diseño vs real**.
5. **Exportación PDF** con el mismo formato de las tres hojas.

## 9. Cómo funciona (modelo de cálculo)

### 9.1 Entradas
- **Labor**: forma, ancho, alto, longitud de barreno, subperforación.
- **Roca**: RCS/UCS, RMR, Q de Barton, densidad, Vp, familias de estructuras.
- **Malla**: diámetro, burden, espaciamiento, taco, acoplamiento.
- **Explosivo por zona**: tipo, densidad, RWS (potencia relativa), precio/kg.
- **Accesorios**: detonador, cordón, mecha, precio unitario.
- **Mano de obra y equipo**: tarifa horaria, rendimiento de perforación.
- **Secuencia**: retardos entre zonas, dispersión del detonador.

### 9.2 Cálculos (fórmulas de dominio público, implementación propia)

- **Burden de Langefors–Holmberg**: `B = f(c, Ø, ρ_expl, RWS, acoplamiento)`
- **Carga por barreno**: por longitud de columna cargada × densidad efectiva.
- **Equivalencia energética**: `kg_equiv = kg × RWS / RWS_ref` para comparar
  explosivos entre sí y frente a un estándar.
- **Factor de carga**: `kg/m³ = Σkg / volumen_roto`; `kg/t = Σkg / (vol × ρ_roca)`
- **Avance máximo (Holmberg)**: `L = 0,15 + 34,1·Ø_eq − 39,4·Ø_eq²`
- **PPV**: `PPV = K·(D/√Q)^−β`, con `Q` = carga por retardo.
- **PPVc (velocidad crítica)**: `PPVc = σt·Vp/E` para el umbral de daño.
- **Sobreexcavación (Holmberg–Persson)**: PPV por elementos fuera del perfil.
- **Fragmentación (Kuz–Ram)**: `X50 = A·K^−0,8·Q^(1/6)·(115/RWS)^(19/30)`
- **Costo**: `costo/m = (perf + expl + accesorios + MO + equipo) / avance`

### 9.3 Salidas (la ficha)
1. Avance esperado + rango.
2. Sección resultante y sobreexcavación %.
3. Fragmentación X50 / P80.
4. PPV al punto protegido + cumplimiento del límite.
5. **Tabla de consumo por zona × tipo de explosivo** (kilos, precio, subtotal,
   razón técnica).
6. Factor de carga kg/m³ y kg/t.
7. Costo unitario: explosivo, perforación, accesorios, mano de obra, total/m,
   total/t.
8. Confianza del modelo (nº de disparos calibrados).

## 10. Arquitectura técnica (llamadas mías)

| Pieza | Elección | Razón |
|---|---|---|
| Entrega | **PWA** instalable, `manifest` + service worker | Abre sin red, se instala en el teléfono |
| Código | HTML + CSS + **JavaScript ES modules**, sin framework | Cero dependencias, carga instantánea, fácil de auditar |
| Cálculo | Módulos JS puros (`calc/malla.js`, `calc/carga.js`, `calc/costo.js`, …) | Testeables de forma aislada |
| Persistencia | `localStorage` / `IndexedDB` local | Funciona sin red; respaldo exportable |
| Visualización | Canvas 2D para la sección; proyección propia para 3D | Sin librerías externas |
| Documentos | Generación de PDF y CSV propias | Sin dependencias de CDN |
| Pruebas | Pruebas unitarias de las fórmulas con casos conocidos | Evitar errores silenciosos |
| Publicación | Estático (GitHub Pages / Netlify / `sosmin.ec`) | Gratis y sin servidor |

## 10.1 Configuración abierta (D21)

Nada de lo que el usuario quiera ajustar debe estar escrito dentro del código.
Todo vive en archivos JSON editables con un editor dentro de la propia app:

| Archivo | Qué contiene | Quién lo edita |
|---|---|---|
| `config/zonas.json` | Lista de zonas del frente (nombre, orden, color, si lleva carga) | Usuario |
| `config/explosivos.json` | Catálogo: tipo, densidad, RWS, VOD, precio, unidad | Usuario |
| `config/accesorios.json` | Detonadores, cordón, mecha y sus precios | Usuario |
| `config/formulas.json` | Coeficientes y variantes de cada fórmula, con su valor por defecto | Usuario avanzado |
| `config/umbrales.json` | Límites de PPV, sobreexcavación meta, niveles de confianza | Usuario |
| `config/unidades.json` | Sistema (métrico), decimales, símbolos | Usuario |
| `config/reporte.json` | Campos y orden de la plantilla PDF | Usuario |
| `config/precios.json` | Mano de obra, equipo, rendimiento de perforación | Usuario |

**Reglas de extensibilidad:**
- Si se añade una zona nueva en `zonas.json`, aparece sola en la app y en el PDF.
- Si se añade un explosivo en `explosivos.json`, aparece en el selector de cada zona.
- Toda fórmula muestra su expresión y sus coeficientes en pantalla, y permite
  volver al valor por defecto con un botón.
- Los cálculos leen siempre de la configuración, nunca de constantes internas.
- Exportar e importar la configuración completa en un solo archivo (respaldo).

## 11. Estructura de archivos propuesta

> **Implementado el 2026-12-08** en `sosmin-voladura/` (repo git propio, 52 pruebas en verde).
> La app funciona en `http://127.0.0.1:8770/` y reproduce las tres hojas de la plantilla.

```
sosmin-voladura/
  index.html
  manifest.webmanifest
  sw.js
  css/
    app.css
  calc/
    roca.js         # RMR, Q, c, PPVc
    malla.js        # burden, espaciamiento, avance, alivio
    carga.js        # carga por zona, RWS, factor de carga
    vibracion.js    # PPV, daño Holmberg–Persson
    fragmentacion.js# Kuz–Ram
    costo.js        # costo unitario por metro y tonelada
  ui/
    ficha.js        # ficha de predicción
    editor.js       # entradas
    catalogo.js     # explosivos y precios
  data/
    explosivos.json # catálogo por defecto (editable)
  config/
    zonas.json
    explosivos.json
    accesorios.json
    formulas.json
    umbrales.json
    unidades.json
    reporte.json
    precios.json
  test/
    *.test.js
```

## 12. Fases

- **Fase 1 (MVP, este diseño)**: **solo frentes de desarrollo**, ficha de
  predicción económica, catálogo editable, diseño vs real con historial,
  CSV y PDF, offline, sección 2D.
- **Fase 2**: **barrenación larga**, cielo abierto, geotecnia, planificación,
  seguridad, cuentas, 3D, `.xlsx` real.
- **Fase 3**: integraciones (sismógrafo, LiDAR/WebODM, drones), multiusuario.

## 13. Lo que queda al constructor

- Elegir nombres finales de campos y unidades por defecto.
- Definir el catálogo inicial de explosivos (ANFO, emulsiones, hidrogeles) con
  RWS y densidades de referencia pública.
- Decidir el formato exacto del PDF.
- Fijar los umbrales de confianza del modelo (cuántos disparos calibrados hacen
  falta para pasar de "baja" a "media" a "alta").

## 14. Criterio de éxito

Un ingeniero de guardia, **en el teléfono y sin señal**, carga los datos de su
frente y obtiene en menos de dos minutos una ficha que:
- dice cómo va a quedar la voladura, con rango,
- demuestra cuánto explosivo se consume por zona y tipo,
- y da el costo por metro y por tonelada,

y puede exportarla en PDF para firmarla.
