# SOSMIN · Voladura Pro — Inventario de herramientas

Auditoría hecha revisando el código real de `index.html` y los motores
(`engine.js`, `engine-geo.js`, `engine-lh.js`, `engine-onda.js`, `engine-viz.js`,
`engine-calib.js`, `engine-opt.js`, `engine-ciclo.js`).

---

## 1. Lo que YA funciona (verificado en navegador, 0 errores)

| Módulo | Qué hace | Estado |
|---|---|---|
| Diseño de frente (desarrollo) | Labor, arranque, cuele (quemado / cuña en V / abanico), alivio equivalente | ✅ |
| Macizo rocoso | RMR, UCS, Q de Barton, constante de roca c, familias de estructuras | ✅ |
| Explosivo y carga | Langefors–Holmberg (burden/espaciamiento automático), acoplamiento, carga de contorno, taco | ✅ |
| Tiempos y secuencia | Dispersión de detonadores (pirotécnico/electrónico), esquemas de iniciación, desfase de contorno | ✅ |
| Vibración | PPV = K·(D/√Q)^-β, PPVc = σt·Vp/E, zonas McKenzie, mapa de daño Holmberg–Persson | ✅ |
| Daño y sobreexcavación | Umbral de daño, profundidad, realce del contorno, volumen extra | ✅ |
| Fragmentación | Kuz–Ram (X50 por zona) | ✅ |
| Barrenación larga | Tajo, niveles, veta, Mathews (N'), dilución, anillos, cuña, ascendente/descendente | ✅ |
| Costos | Precios unitarios, perforación, explosivo, accesorios, mano de obra | ✅ |
| Calibración real | Importar CSV de sismógrafo, ley de vibración al 95 %, desviación de perforación | ✅ |
| Onda elemental | Carga de forma de onda del sismógrafo (CSV/TXT), análisis | ✅ |
| Visualización 2D | Frente por zona, tiempo, carga, daño, fragmentación (simulación con destellos y polvo) | ✅ |
| Visualización 3D | Galería excavada orbitable, cara del frente, barrenos en perspectiva (solo modo desarrollo) | ✅ |
| Exportación | PDF, Excel (CSV), DXF R12 (AutoCAD/topografía) | ✅ |
| PWA | Instalable, iconos, manifest, modo offline | ✅ |

---

## 2. Lo que FALTA — por módulo y prioridad

### A. Perforación y voladura (núcleo)

| # | Herramienta | Por qué importa | Prioridad |
|---|---|---|---|
| A1 | **Voladura de banco a cielo abierto** (open pit) | La app solo hace subterráneo. Falta banco, cara libre, burden/espacemiento de banco, pisos | 🔴 Alta |
| A2 | **Precorte / recorte (pre-split, trim)** | Control de taludes en rajo y contorno en subterráneo | 🔴 Alta |
| A3 | **Air decking / cargas desacopladas** | Ahorro de explosivo y reducción de daño | 🟡 Media |
| A4 | **Voladura con emulsión a granel (bulk)** | Costos reales de minas grandes | 🟡 Media |
| A5 | **Sobrepresión aérea (airblast)** | Requisito ambiental y de seguridad | 🟡 Media |
| A6 | **Proyección de roca (flyrock)** | Seguridad del personal y equipos | 🟡 Media |
| A7 | **Frecuencia de vibración / FFT** | Normativa moderna limita por frecuencia, no solo PPV | 🟡 Media |
| A8 | **Swebrec / JKMRC** | Modelo de fragmentación superior a Kuz–Ram | 🟢 Baja |
| A9 | **Simulación de movimiento de roca (rock throw 3D)** | Diseño de malla y secuencia | 🟢 Baja |
| A10 | **Hoja de carguío por barreno imprimible** (completa) | Lo que el operador usa en el frente | 🔴 Alta |
| A11 | **Catálogo de explosivos editable** (VOD, RWS, RBS, densidad, precio) | La biblioteca actual es fija | 🟡 Media |
| A12 | **Detonadores electrónicos** (marca, curva de precisión 0,1 % real) | Ya simula, falta catálogo real | 🟢 Baja |

### B. Geotecnia

| # | Herramienta | Estado |
|---|---|---|
| B1 | GSI, RQD, SMR, MRMR (solo RMR y Q) | 🔴 Falta |
| B2 | **Estabilidad de taludes: análisis cinemático (estereográfico)** | 🔴 Falta |
| B3 | **Equilibrio límite: Bishop, Janbu, Spencer** | 🔴 Falta |
| B4 | **Diseño de sostenimiento** (shotcrete, pernos, malla, cimbras) | 🔴 Falta |
| B5 | Curva convergencia–confinamiento | 🟡 Falta |
| B6 | Modelación numérica (FEM/FDM) | 🟢 Fuera de alcance web |
| B7 | Sismicidad inducida / registro de eventos | 🟡 Falta |

### C. Planificación minera

| # | Herramienta | Estado |
|---|---|---|
| C1 | Métodos de explotación (sublevel stoping, cut & fill, room & pillar…) | 🟡 Parcial (solo LH) |
| C2 | **Ley de corte (cut-off grade) y optimización de pit (Lerchs–Grossmann)** | 🔴 Falta |
| C3 | **Modelo de bloques (block model)** | 🔴 Falta |
| C4 | Secuenciamiento y plan de producción | 🔴 Falta |
| C5 | Reservas y clasificación (JORC / NI 43-101) | 🟡 Falta |
| C6 | Economía: VPN, TIR, payback | 🔴 Falta |
| C7 | Ciclo de mina (perforación–voladura–limpieza–acarreo) | 🟡 Existe `engine-ciclo.js`, falta UI completa |

### D. Topografía y geología

| # | Herramienta | Estado |
|---|---|---|
| D1 | Curvas de nivel / DEM | 🟡 Falta (puedes usar WebODM aparte) |
| D2 | Importar Shapefile / GeoJSON / KML | 🔴 Falta (solo DXF sale) |
| D3 | Importar DXF de topografía (entrada, no solo salida) | 🔴 Falta |
| D4 | Secciones geológicas y mapeo | 🔴 Falta |
| D5 | Interoperabilidad Surpac / Datamine / Leapfrog | 🟢 Baja |
| D6 | Nube de puntos LiDAR / fotogrametría integrada | 🟡 Parcial (pegas contorno XY) |

### E. Operación y gestión

| # | Herramienta | Estado |
|---|---|---|
| E1 | Multiusuario real con backend propio (Supabase propio) | 🔴 Falta (depende de Supabase ajeno) |
| E2 | Sincronización offline → nube | 🔴 Falta |
| E3 | KPIs de avance, disponibilidad, utilización | 🟡 Parcial |
| E4 | Reportes gerenciales y dashboards históricos | 🟡 Falta |
| E5 | Gestión de mantenimiento de equipos | 🟢 Baja |
| E6 | Control de inventario de explosivos (polvorín) | 🔴 Falta |
| E7 | Firma / aprobación digital de diseños | 🟡 Falta |

### F. Seguridad y normativa

| # | Herramienta | Estado |
|---|---|---|
| F1 | Checklist pre-voladura | 🔴 Falta |
| F2 | IPERC / matriz de riesgos | 🔴 Falta |
| F3 | Plan de emergencia y simulacro | 🟡 Falta |
| F4 | Cumplimiento normativo (DS 023-2017-EM Perú, ARCOM Ecuador, SERNAGEOMIN Chile) | 🔴 Falta |
| F5 | Trazabilidad y certificación de explosivos | 🔴 Falta |
| F6 | Registro de incidentes | 🟡 Falta |

### G. Servicios externos a integrar (no hay que clonarlos, hay que conectarlos)

| Servicio | Para qué |
|---|---|
| **Sismógrafos** Instantel / Micromate / Minimate | Importación directa (hoy solo CSV manual) |
| **LiDAR / fotogrametría** (WebODM, ya instalado) | Sobreexcavación y contorno real |
| **Drones** (DJI, etc.) | Levantamiento de bancos y pilas |
| **GPS / GNSS topográfico** | Georreferenciación de mallas |
| **Laboratorio de ensayos** (RCS, densidad, Vp) | Alimentar el modelo de roca |
| **ERP / SAP / Odoo** | Costos reales y almacén |
| **Sensores IoT de campo** | Monitoreo en tiempo real |

---

## 3. Resumen ejecutivo

- **Cobertura actual:** voladura subterránea de desarrollo + barrenación larga, muy
  completa (Holmberg, Langefors, Holmberg–Persson, PPVc, Kuz–Ram, Mathews, costos,
  2D/3D, calibración con sismógrafo).
- **Brecha más grande:** **cielo abierto** (banco, precorte, taludes) y **planificación**
  (ley de corte, modelo de bloques, economía).
- **Brecha de producto:** backend propio multiusuario y normativa/seguridad.

> Ninguna de estas herramientas reemplaza la firma de un ingeniero responsable.
> Todo cálculo debe validarse con datos de campo de cada mina.
