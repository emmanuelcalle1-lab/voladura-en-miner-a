# SOSMIN Voladura Pro — Plan de Implementación (MVP)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir una PWA offline, de código propio, que prediga el resultado económico de una voladura de desarrollo antes de ejecutarla, demostrando el consumo de explosivo por zona y tipo.

**Architecture:** Aplicación web estática sin framework. Motores de cálculo en módulos ES puros y testeables de forma aislada; interfaz que solo pinta lo que devuelven los motores; configuración en archivos JS editables desde la propia app. Sin dependencias externas ni red.

**Tech Stack:** HTML, CSS, JavaScript ES modules, `node:test` + `node:assert` para pruebas, Canvas 2D para la sección, `localStorage` para persistencia, impresión del navegador para PDF.

**Spec:** `docs/superpowers/specs/2026-12-08-sosmin-voladura-pro-design.md`

## Global Constraints

- Idioma de toda la interfaz: **español**.
- **Cero dependencias externas**: nada de npm install, CDN, Google Fonts ni frameworks.
- **Cero red en tiempo de ejecución**: la app debe calcular sin conexión.
- Unidades **SI**: m, mm, kg, s, m³, t. Densidad de explosivo en g/cm³.
- Módulos ES (`"type": "module"`). Nada de `require`.
- Ningún cálculo puede leer constantes escritas en el código de la UI: todo sale de `src/config/defaults.js`.
- Toda predicción empírica se devuelve **con rango**, nunca como valor único.
- Punto decimal con coma solo en la presentación; los cálculos usan punto.
- Prohibido copiar código de terceros: las fórmulas son de dominio público, la implementación es propia.

## Review Focus

Entradas que probablemente rompan el programa y que el spec no menciona:

1. **Sección diminuta (1×1 m) o enorme (8×8 m)**: el burden puede superar el ancho de la labor y generar cero o infinitos barrenos. Debe devolver un aviso, no colgarse.
2. **Volumen roto igual a cero** (avance 0 o eficiencia 0): el factor de carga y el costo por metro dividen por él. Debe devolver `null`, no `NaN` ni `Infinity`.
3. **Precio de explosivo vacío, cero o negativo**: el costo por metro debe marcar el dato faltante, no producir `NaN`.
4. **Ventana de retardo sin barrenos cargados** (todos alivio): `Q = 0` hace que PPV divida por cero. Debe devolver 0.
5. **Diámetro de alivio menor que el de producción, o cero barrenos de alivio**: el avance máximo y el corte deben avisar que la geometría es inválida.

---

## Task 1: Proyecto, control de versiones y suite de pruebas

**Files:**
- Create: `sosmin-voladura/package.json`
- Create: `sosmin-voladura/README.md`
- Create: `sosmin-voladura/test/smoke.test.js`

**Interfaces:**
- Consumes: nada.
- Produces: el comando `node --test test/` como suite del proyecto.

- [ ] **Step 1: Crear la carpeta e inicializar git**

```bash
mkdir -p sosmin-voladura && cd sosmin-voladura && git init
```

- [ ] **Step 2: Crear `package.json`**

```json
{
  "name": "sosmin-voladura",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "description": "SOSMIN Voladura Pro — predicción económica de voladura subterránea",
  "scripts": {
    "test": "node --test test/"
  }
}
```

- [ ] **Step 3: Escribir la prueba de humo**

`test/smoke.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';

test('la suite corre', () => {
  assert.equal(1 + 1, 2);
});
```

- [ ] **Step 4: Ejecutar la suite**

Run: `cd sosmin-voladura && npm test`
Expected: `pass 1`, `fail 0`.

- [ ] **Step 5: Crear `README.md`**

Debe explicar: qué es, que funciona sin internet, cómo se abre
(`python3 -m http.server` desde la carpeta), y cómo se corren las pruebas
(`npm test`).

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -m "chore: scaffold del proyecto y suite de pruebas"
```

---

## Task 2: Utilidades numéricas y configuración por defecto

**Files:**
- Create: `sosmin-voladura/src/calc/util.js`
- Create: `sosmin-voladura/src/config/defaults.js`
- Test: `sosmin-voladura/test/util.test.js`
- Test: `sosmin-voladura/test/config.test.js`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `clamp(x: number, a: number, b: number): number`
  - `redondear(x: number, paso: number): number` — redondea al múltiplo de `paso` más cercano.
  - `CONFIG: object` — configuración por defecto con las claves `zonas`, `explosivos`, `accesorios`, `formulas`, `umbrales`, `unidades`, `precios`.

- [ ] **Step 1: Escribir las pruebas de utilidades**

`test/util.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { clamp, redondear } from '../src/calc/util.js';

test('clamp acota por abajo y por arriba', () => {
  assert.equal(clamp(5, 0, 10), 5);
  assert.equal(clamp(-1, 0, 10), 0);
  assert.equal(clamp(99, 0, 10), 10);
});

test('redondear lleva al múltiplo de paso más cercano', () => {
  assert.equal(redondear(0.968, 0.05), 0.95);
  assert.equal(redondear(1.0922, 0.05), 1.1);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/util.test.js`
Expected: FAIL con `Cannot find module '../src/calc/util.js'`.

- [ ] **Step 3: Implementar `src/calc/util.js`**

```js
export function clamp(x, a, b) {
  return Math.min(b, Math.max(a, x));
}

export function redondear(x, paso) {
  return Math.round(x / paso) * paso;
}
```

Usar `Math.round(x / paso)` para que `0.968 / 0.05 = 19.36` → `19` → `0.95`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/util.test.js`
Expected: `pass 2`.

- [ ] **Step 5: Escribir la prueba de configuración**

`test/config.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { CONFIG } from '../src/config/defaults.js';

test('la configuración trae las ocho zonas de la plantilla', () => {
  const ids = CONFIG.zonas.map(z => z.id);
  assert.deepEqual(ids, [
    'alivio', 'cuele', 'contracuele', 'destroza_int',
    'destroza_ext', 'corona', 'hastiales', 'zapateras'
  ]);
});

test('cada zona declara si lleva carga y su ratio S/B', () => {
  const alivio = CONFIG.zonas.find(z => z.id === 'alivio');
  assert.equal(alivio.carga, false);
  const corona = CONFIG.zonas.find(z => z.id === 'corona');
  assert.equal(corona.carga, true);
  assert.equal(typeof corona.sb, 'number');
});

test('el catálogo trae ANFO y emulsión con precio y RWS', () => {
  const anfo = CONFIG.explosivos.find(e => e.id === 'anfo');
  assert.equal(anfo.rho, 0.85);
  assert.equal(anfo.rws, 100);
  assert.ok(anfo.precio > 0);
});
```

- [ ] **Step 6: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/config.test.js`
Expected: FAIL con `Cannot find module '../src/config/defaults.js'`.

- [ ] **Step 7: Implementar `src/config/defaults.js`**

Debe exportar `CONFIG` con estas claves y valores (los de la plantilla del usuario):

```js
export const CONFIG = {
  unidades: { sistema: 'SI', decimales: 2 },
  zonas: [
    { id: 'alivio',       nombre: 'Alivio (vacío)',            orden: 1, color: '#111111', carga: false, sb: null },
    { id: 'cuele',        nombre: 'Cuele',                     orden: 2, color: '#E07B22', carga: true,  sb: 1.0 },
    { id: 'contracuele',  nombre: 'Contracuele',               orden: 3, color: '#D9A21B', carga: true,  sb: 1.15 },
    { id: 'destroza_int', nombre: 'Destroza (anillo interno)', orden: 4, color: '#16A09A', carga: true,  sb: 1.25 },
    { id: 'destroza_ext', nombre: 'Destroza (anillo externo)', orden: 5, color: '#16A09A', carga: true,  sb: 1.25 },
    { id: 'corona',       nombre: 'Corona / bóveda',           orden: 6, color: '#2F6FD6', carga: true,  sb: 1.25 },
    { id: 'hastiales',    nombre: 'Hastiales',                 orden: 7, color: '#2F6FD6', carga: true,  sb: 1.25 },
    { id: 'zapateras',    nombre: 'Zapateras',                 orden: 8, color: '#8A4FD1', carga: true,  sb: 1.25 }
  ],
  explosivos: [
    { id: 'anfo',        nombre: 'ANFO',                 rho: 0.85, rws: 100, vod: 4500, precio: 2.80, unidad: 'kg' },
    { id: 'emul-32',     nombre: 'Emulsión 32 mm',       rho: 1.15, rws: 115, vod: 5800, precio: 4.10, unidad: 'kg' },
    { id: 'emul-granel', nombre: 'Emulsión a granel',    rho: 1.20, rws: 105, vod: 5500, precio: 3.30, unidad: 'kg' },
    { id: 'hidrogel',    nombre: 'Hidrogel',             rho: 1.20, rws: 95,  vod: 6100, precio: 3.60, unidad: 'kg' }
  ],
  accesorios: [
    { id: 'detonador', nombre: 'Detonador', precio: 4.00, unidad: 'u' },
    { id: 'cordón',    nombre: 'Cordón detonante', precio: 0.90, unidad: 'm' }
  ],
  formulas: {
    fijacion: 1.45,
    relacionEB: 1.15,
    factorTaco: 0.5,
    factorSigmaT: 0.1,
    factorModulo: 0.4,
    kRoca: { base: 0.75, porRmr: 0.005, exponenteUcs: 0.08 },
    constantesC: { auto: 0.4, qrcsA: 0.635, qrcsQ: 0.08, qrcsRcs: 0.20 }
  },
  umbrales: {
    ppvLimite: 25,
    sobreexcavacionMeta: 15,
    confianza: { baja: 0, media: 3, alta: 10 }
  },
  precios: {
    perforacionPorM: 14.5,
    manoObraPorHora: 8.0,
    rendimientoPerforacionMPorHora: 20
  }
};
```

- [ ] **Step 8: Ejecutar y verificar**

Run: `cd sosmin-voladura && npm test`
Expected: `pass 5`, `fail 0`.

- [ ] **Step 9: Commit**

```bash
git add -A && git commit -m "feat: utilidades numéricas y configuración por defecto"
```

---

## Task 3: Núcleo de roca

**Files:**
- Create: `sosmin-voladura/src/calc/roca.js`
- Test: `sosmin-voladura/test/roca.test.js`

**Interfaces:**
- Consumes: `clamp` de `src/calc/util.js`.
- Produces:
  - `kRoca({ rmr, ucs, estructura }): number`
  - `constanteRoca({ modo, kr, q, ucs, c }): { modo: string, c: number, cbar: number, texto: string }`
  - `ppvCritica({ ucs, st, vp, ei, q }): { ppvc, st, ei, vp, zonas } | null`
  - `factorA({ rmr, ucs, estructura }): number`

- [ ] **Step 1: Escribir las pruebas**

`test/roca.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { kRoca, constanteRoca, ppvCritica, factorA } from '../src/calc/roca.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('kRoca con RMR 65, UCS 120 y estructura moderada', () => {
  cerca(kRoca({ rmr: 65, ucs: 120, estructura: 'moderada' }), 1.0908);
});

test('kRoca nunca sale de 0,6–1,3', () => {
  assert.equal(kRoca({ rmr: 10, ucs: 20, estructura: 'muy' }), 0.6);
  assert.equal(kRoca({ rmr: 95, ucs: 300, estructura: 'masiva' }), 1.3);
});

test('constanteRoca auto: c = 0,4·Kr² y c̄ = c + 0,05', () => {
  const r = constanteRoca({ modo: 'auto', kr: 1.0908 });
  cerca(r.c, 0.4759);
  cerca(r.cbar, 0.5259);
});

test('constanteRoca con Q y RCS acota entre 0,20 y 1,00', () => {
  const r = constanteRoca({ modo: 'qrcs', q: 15, ucs: 120 });
  cerca(r.cbar, 0.635 * Math.pow(1.5, 0.08) * Math.pow(120 / 90, 0.2));
  assert.ok(r.cbar >= 0.2 && r.cbar <= 1);
});

test('ppvCritica con UCS 120 y Q 15', () => {
  const r = ppvCritica({ ucs: 120, q: 15 });
  cerca(r.vp, 4676.09, 0.1);
  cerca(r.st, 12);
  cerca(r.ei, 48);
  cerca(r.ppvc, 1169.02, 0.1);
});

test('ppvCritica devuelve null sin velocidad ni Q', () => {
  assert.equal(ppvCritica({ ucs: 120 }), null);
});

test('factorA queda entre 3 y 16', () => {
  const a = factorA({ rmr: 65, ucs: 120, estructura: 'moderada' });
  assert.ok(a >= 3 && a <= 16);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/roca.test.js`
Expected: FAIL con `Cannot find module '../src/calc/roca.js'`.

- [ ] **Step 3: Implementar `src/calc/roca.js`**

Reglas exactas:

- `kRoca`: `e = { masiva: 1.08, moderada: 1.0, fracturada: 0.9, muy: 0.82 }[estructura] ?? 1`;
  `kr = clamp((0.75 + 0.005·rmr) · (ucs/100)^0.08 · e, 0.6, 1.3)`.
- `constanteRoca`:
  - `auto`: `c = 0.4·kr²`, `cbar = c + 0.05`.
  - `qrcs`: `cbar = clamp(0.635·(q/10)^0.08·(ucs/90)^0.20, 0.2, 1)`, `c = cbar − 0.05`.
  - `manual`: `c = valor`, `cbar = c + 0.05`.
- `ppvCritica`: `vp = vp > 0 ? vp : (q > 0 ? 3500 + 1000·log10(q) : null)`; si `vp` es `null` devuelve `null`.
  `st = st > 0 ? st : ucs/10`; `ei = ei > 0 ? ei : 0.4·ucs`; `ppvc = st·vp/ei`.
  `zonas` = `[{n:'Dilatación de fracturas', f:0.25, v:ppvc/4}, {n:'Nuevas fracturas', f:1, v:ppvc}, {n:'Daño notorio', f:4, v:4·ppvc}, {n:'Trituración', f:8, v:8·ppvc}]`.
- `factorA`: `clamp(0.06·(20 + (rmr<40?10:rmr<60?30:50) + (ucs/5)·0.2·25/5 + (estructura==='masiva'?50:estructura==='moderada'?25:10)), 3, 16)`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/roca.test.js`
Expected: `pass 7`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: núcleo de roca (Kr, constante c, PPVc, factor A)"
```

---

## Task 4: Malla, carga lineal y corte de cuatro secciones

**Files:**
- Create: `sosmin-voladura/src/calc/malla.js`
- Test: `sosmin-voladura/test/malla.test.js`

**Interfaces:**
- Consumes: `clamp`, `redondear` de `src/calc/util.js`.
- Produces:
  - `cargaLineal({ d, acopl, rho }): number` — kg/m.
  - `corteAvance({ dAlivMM, n }): { phiEq, Lmax, fueraRango }`.
  - `burdenSugerido({ q, rws, c, f, EB }): number`.
  - `mallaAutomatica({ Bsug, errP }): { B, E }`.
  - `seccionesCorte({ D1, L, eff, factores }): { secciones, cumple, nTaladros, avance }`.
  - `errorPerforacion(L): number` — `0.05 + 0.03·L`.

- [ ] **Step 1: Escribir las pruebas**

`test/malla.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  cargaLineal, corteAvance, burdenSugerido, mallaAutomatica,
  seccionesCorte, errorPerforacion
} from '../src/calc/malla.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('cargaLineal de Ø45 con acoplamiento 0,85 y emulsión 1,15', () => {
  cerca(cargaLineal({ d: 45, acopl: 0.85, rho: 1.15 }), 1.32133);
});

test('corteAvance con alivio de 76 mm y un hueco', () => {
  const r = corteAvance({ dAlivMM: 76, n: 1 });
  cerca(r.phiEq, 0.076);
  cerca(r.Lmax, 2.51403);
  assert.equal(r.fueraRango, false);
});

test('corteAvance marca fuera de rango un alivio de 400 mm', () => {
  assert.equal(corteAvance({ dAlivMM: 400, n: 1 }).fueraRango, true);
});

test('burdenSugerido itera y converge con ANFO', () => {
  const B = burdenSugerido({ q: 1.32133, rws: 100, c: 0.4759, f: 1.45, EB: 1.15 });
  cerca(B, 1.0901, 1e-3);
});

test('mallaAutomatica baja a múltiplo de 5 cm y E = 1,15·B', () => {
  const r = mallaAutomatica({ Bsug: 0.9681, errP: 0.122 });
  cerca(r.B, 0.95);
  cerca(r.E, 1.1);
});

test('errorPerforacion crece con la longitud', () => {
  cerca(errorPerforacion(2.4), 0.122);
});

test('seccionesCorte reproduce la hoja del usuario', () => {
  const r = seccionesCorte({ D1: 0.075, L: 2.4, eff: 0.9 });
  cerca(r.secciones[0].B, 0.1125);
  cerca(r.secciones[0].lado, 0.15910);
  cerca(r.secciones[1].B, 0.15910);
  cerca(r.secciones[2].lado, 0.71599);
  cerca(r.secciones[3].lado, 1.51871);
  assert.equal(r.nTaladros, 17);
  assert.equal(r.cumple, true);
});

test('seccionesCorte avisa cuando la última sección es pequeña', () => {
  const r = seccionesCorte({ D1: 0.075, L: 4.0, eff: 0.95 });
  assert.equal(r.cumple, false);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/malla.test.js`
Expected: FAIL con `Cannot find module '../src/calc/malla.js'`.

- [ ] **Step 3: Implementar `src/calc/malla.js`**

Reglas exactas:

- `cargaLineal`: `π/4 · (d/1000·acopl)² · rho · 1000`.
- `corteAvance`: `phi = dAlivMM/1000 · √max(1,n)`; `pc = clamp(phi, 0.02, 0.25)`;
  `Lmax = 0.15 + 34.1·pc − 39.4·pc²`; `fueraRango = phi > 0.25 || phi < 0.05`.
- `burdenSugerido`: `s = rws/100`; `cB(B) = c + (B >= 1.4 ? 0.05 : 0.07/max(0.3,B))`;
  arrancar `B = 0.9·√(q·s/((c+0.05)·f·EB))` y repetir 4 veces `B = 0.9·√(q·s/(cB(B)·f·EB))`.
- `mallaAutomatica`: `B = max(0.3, floor((Bsug − errP)·20)/20)`; `E = max(0.3, round(B·1.15·20)/20)`
  (redondeo hacia abajo del burden y al más cercano del espaciamiento).
- `errorPerforacion`: `0.05 + 0.03·L`.
- `seccionesCorte`: factores por defecto `a = [1.5, 1, 1.5, 1.5]`, `b = [1, 1.5, 1.5, 1.5]`.
  `B1 = a0·D1`; `lado_i = b_i·B_i·√2`; `B_{i+1} = a_{i+1}·B_i·√2`.
  `avance = L·eff`; `cumple = lado4 >= √avance`; `nTaladros = 4·4 + 1`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/malla.test.js`
Expected: `pass 8`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: malla, carga lineal y corte de cuatro secciones"
```

---

## Task 5: Carga, consumo por zona y equivalencia energética

**Files:**
- Create: `sosmin-voladura/src/calc/carga.js`
- Test: `sosmin-voladura/test/carga.test.js`

**Interfaces:**
- Consumes: `cargaLineal` de `src/calc/malla.js`.
- Produces:
  - `kgPorTaladro({ q, longCargada }): number`
  - `equivalenciaEnergetica({ kg, rws, rwsRef }): number`
  - `factorCarga({ kgTotal, volumen, densidad }): { kgM3: number|null, kgT: number|null }`
  - `consumoPorZona(zonas, explosivos): { filas, totalKg, totalUsd }` — cada fila:
    `{ zonaId, zona, n, explosivo, precio, kgTaladro, kgZona, usdZona, razon }`.

- [ ] **Step 1: Escribir las pruebas**

`test/carga.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  kgPorTaladro, equivalenciaEnergetica, factorCarga, consumoPorZona
} from '../src/calc/carga.js';

const cerca = (a, b, tol = 1e-6) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('kgPorTaladro multiplica carga lineal por longitud cargada', () => {
  cerca(kgPorTaladro({ q: 1.32133, longCargada: 1.3 }), 1.71773, 1e-4);
});

test('equivalencia energética lleva a RWS de referencia', () => {
  cerca(equivalenciaEnergetica({ kg: 10, rws: 85, rwsRef: 100 }), 8.5);
});

test('factorCarga con volumen válido', () => {
  const r = factorCarga({ kgTotal: 41.7, volumen: 18, densidad: 2.7 });
  cerca(r.kgM3, 2.316667, 1e-5);
  cerca(r.kgT, 0.858025, 1e-5);
});

test('factorCarga devuelve null con volumen cero', () => {
  const r = factorCarga({ kgTotal: 41.7, volumen: 0, densidad: 2.7 });
  assert.equal(r.kgM3, null);
  assert.equal(r.kgT, null);
});

test('consumoPorZona suma kilos y dinero y deja razón técnica', () => {
  const zonas = [
    { id: 'cuele', nombre: 'Cuele', n: 4, longCargada: 1.3, q: 1.5, explosivoId: 'emul-32' },
    { id: 'alivio', nombre: 'Alivio', n: 1, longCargada: 0, q: 0, explosivoId: 'anfo', carga: false }
  ];
  const explosivos = [
    { id: 'emul-32', nombre: 'Emulsión 32 mm', precio: 4.1, rws: 115 },
    { id: 'anfo', nombre: 'ANFO', precio: 2.8, rws: 100 }
  ];
  const r = consumoPorZona(zonas, explosivos);
  cerca(r.totalKg, 7.8);
  cerca(r.totalUsd, 31.98);
  assert.equal(r.filas[1].kgZona, 0);
  assert.ok(r.filas[0].razon.length > 10);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/carga.test.js`
Expected: FAIL con `Cannot find module '../src/calc/carga.js'`.

- [ ] **Step 3: Implementar `src/calc/carga.js`**

Reglas:

- `kgPorTaladro = q · longCargada`.
- `equivalenciaEnergetica = kg · rws / rwsRef`.
- `factorCarga`: si `volumen <= 0` devuelve `{kgM3: null, kgT: null}`; si no,
  `kgM3 = kgTotal/volumen`, `kgT = kgTotal/(volumen·densidad)`.
- `consumoPorZona`: por cada zona busca su explosivo en `explosivos` por `id`;
  calcula `kgTaladro`, `kgZona = n·kgTaladro`, `usdZona = kgZona·precio`.
  La `razon` se genera así:
  - zona sin carga → `'Sin carga: hueco libre que crea cara libre'`;
  - zona `cuele` → `'Máxima concentración por máximo confinamiento'`;
  - zona `contorno`/`corona`/`hastiales` → `'Carga reducida para no sobrepasar el PPVc del contorno'`;
  - resto → `'Carga según burden de la zona'`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/carga.test.js`
Expected: `pass 5`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: carga, consumo por zona y equivalencia energética"
```

---

## Task 6: Vibración y ventana de retardo

**Files:**
- Create: `sosmin-voladura/src/calc/vibracion.js`
- Test: `sosmin-voladura/test/vibracion.test.js`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `ppv({ K, beta, D, Q }): number` — mm/s.
  - `kgPorVentana(taladros, ventanaMs): number` — máxima suma de kg en la ventana.
  - `distanciaMinima({ K, beta, Q, limite }): number`.

- [ ] **Step 1: Escribir las pruebas**

`test/vibracion.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { ppv, kgPorVentana, distanciaMinima } from '../src/calc/vibracion.js';

const cerca = (a, b, tol = 1e-2) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('ppv con K 800, beta 1,6, 15 m y 10 kg', () => {
  cerca(ppv({ K: 800, beta: 1.6, D: 15, Q: 10 }), 66.20, 0.05);
});

test('ppv devuelve 0 cuando no hay carga', () => {
  assert.equal(ppv({ K: 800, beta: 1.6, D: 15, Q: 0 }), 0);
});

test('kgPorVentana toma la mayor suma dentro de 8 ms', () => {
  const taladros = [
    { ms: 0, kg: 2 }, { ms: 3, kg: 3 }, { ms: 7, kg: 4 }, { ms: 20, kg: 5 }
  ];
  assert.equal(kgPorVentana(taladros, 8), 9);
});

test('kgPorVentana sin taladros cargados devuelve 0', () => {
  assert.equal(kgPorVentana([], 8), 0);
});

test('distanciaMinima crece al bajar el límite', () => {
  const a = distanciaMinima({ K: 800, beta: 1.6, Q: 10, limite: 25 });
  const b = distanciaMinima({ K: 800, beta: 1.6, Q: 10, limite: 10 });
  assert.ok(b > a);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/vibracion.test.js`
Expected: FAIL con `Cannot find module '../src/calc/vibracion.js'`.

- [ ] **Step 3: Implementar `src/calc/vibracion.js`**

- `ppv = Q > 0 ? K·(D/√Q)^(−beta) : 0`.
- `kgPorVentana`: ordenar por `ms`, ventana deslizante que acumula `kg` y descuenta
  lo que queda fuera de `ventanaMs`; devolver el máximo. Sin taladros → `0`.
- `distanciaMinima = √Q · (limite/K)^(−1/beta)`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/vibracion.test.js`
Expected: `pass 5`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: vibración, ventana de retardo y distancia mínima"
```

---

## Task 7: Fragmentación Kuz–Ram

**Files:**
- Create: `sosmin-voladura/src/calc/fragmentacion.js`
- Test: `sosmin-voladura/test/fragmentacion.test.js`

**Interfaces:**
- Consumes: `clamp` de `src/calc/util.js`.
- Produces:
  - `kuzRam({ A, K, Q, rws, B, d, E, L, H }): { X50, n, P80, bolones, curva }`

- [ ] **Step 1: Escribir las pruebas**

`test/fragmentacion.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { kuzRam } from '../src/calc/fragmentacion.js';

const cerca = (a, b, tol = 1e-3) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

test('X50 con A 8, K 1,5, Q 2 y RWS 100', () => {
  const r = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  cerca(r.X50, 7.09203);
});

test('n queda acotado entre 0,6 y 2,2', () => {
  const alto = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 0.1, d: 200, E: 5, L: 2.4, H: 2.4 });
  const bajo = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 5, d: 30, E: 0.1, L: 0.1, H: 8 });
  assert.ok(alto.n >= 0.6 && alto.n <= 2.2);
  assert.ok(bajo.n >= 0.6 && bajo.n <= 2.2);
});

test('P80 es mayor que X50', () => {
  const r = kuzRam({ A: 8, K: 1.5, Q: 2, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  assert.ok(r.P80 > r.X50);
});

test('con K y Q cero no produce NaN', () => {
  const r = kuzRam({ A: 8, K: 0, Q: 0, rws: 100, B: 1, d: 45, E: 1.15, L: 2.4, H: 2.4 });
  assert.ok(Number.isFinite(r.X50));
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/fragmentacion.test.js`
Expected: FAIL con `Cannot find module '../src/calc/fragmentacion.js'`.

- [ ] **Step 3: Implementar `src/calc/fragmentacion.js`**

Reglas exactas:

- `X50 = A · max(K,0.1)^(−0.8) · max(Q,0.1)^(1/6) · (115/rws)^(19/30)` en cm.
- `n = clamp((2.2 − 14·B/d)·√((1 + E/B)/2)·(1 − (0.05·B)/B)·(L/H), 0.6, 2.2)`.
- `pas(x) = 1 − exp(−0.693·(x/X50)^n)`.
- `P80 = X50·(ln5/ln2)^(1/n)`; `bolones = (1 − pas(50))·100`;
  `curva = [1,2,5,10,20,50,100].map(x => [x, pas(x)*100])`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/fragmentacion.test.js`
Expected: `pass 4`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: fragmentación Kuz-Ram"
```

---

## Task 8: Costos unitarios

**Files:**
- Create: `sosmin-voladura/src/calc/costo.js`
- Test: `sosmin-voladura/test/costo.test.js`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `costoDisparo(entrada): { items, totalUsd, porM, porT, porM3, faltantes }`
    donde `entrada = { zonas, accesorios, precios, metrosPerforados, avance, volumen, densidad, nCargados }`
    e `items` es `[{ concepto, cantidad, unidad, precioUnitario, subtotal }]`.

- [ ] **Step 1: Escribir las pruebas**

`test/costo.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { costoDisparo } from '../src/calc/costo.js';

const cerca = (a, b, tol = 1e-2) => assert.ok(Math.abs(a - b) < tol, `${a} ≠ ${b}`);

const base = {
  zonas: [{ kgZona: 39, usdZona: 129.4 }],
  accesorios: [{ id: 'detonador', precio: 4 }],
  precios: { perforacionPorM: 14.5, manoObraPorHora: 8, rendimientoPerforacionMPorHora: 20 },
  metrosPerforados: 48,
  nCargados: 32,
  avance: 2.4,
  volumen: 17.28,
  densidad: 2.7
};

test('suma explosivo, detonadores, perforación y mano de obra', () => {
  const r = costoDisparo(base);
  cerca(r.totalUsd, 129.4 + 128 + 696 + 19.2, 0.05);
  cerca(r.porM, r.totalUsd / 2.4, 0.05);
  cerca(r.porT, r.totalUsd / (17.28 * 2.7), 0.05);
  assert.equal(r.faltantes.length, 0);
});

test('sin volumen no inventa costo por tonelada', () => {
  const r = costoDisparo({ ...base, volumen: 0, avance: 0 });
  assert.equal(r.porT, null);
  assert.equal(r.porM, null);
});

test('precio de explosivo en cero se reporta como faltante', () => {
  const r = costoDisparo({ ...base, zonas: [{ kgZona: 39, usdZona: null }] });
  assert.ok(r.faltantes.includes('precio de explosivo'));
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/costo.test.js`
Expected: FAIL con `Cannot find module '../src/calc/costo.js'`.

- [ ] **Step 3: Implementar `src/calc/costo.js`**

Reglas:

- `items` en este orden: `Explosivo` (Σ `usdZona`), `Detonadores`
  (`nCargados · precio detonador`), `Perforación` (`metrosPerforados · perforacionPorM`),
  `Mano de obra` (`metrosPerforados / rendimientoPerforacionMPorHora · manoObraPorHora`).
- `totalUsd` = suma de subtotales.
- `porM = avance > 0 ? totalUsd/avance : null`; `porT = volumen > 0 ? totalUsd/(volumen·densidad) : null`;
  `porM3 = volumen > 0 ? totalUsd/volumen : null`.
- `faltantes`: si algún `usdZona` es `null` o `<= 0`, añadir `'precio de explosivo'`;
  si `metrosPerforados <= 0`, añadir `'metros perforados'`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/costo.test.js`
Expected: `pass 3`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: costo unitario por metro, tonelada y m3"
```

---

## Task 9: Predicción (orquestador de la ficha)

**Files:**
- Create: `sosmin-voladura/src/calc/prediccion.js`
- Test: `sosmin-voladura/test/prediccion.test.js`

**Interfaces:**
- Consumes: `kRoca`, `constanteRoca`, `ppvCritica`, `factorA` (Task 3);
  `cargaLineal`, `corteAvance`, `burdenSugerido`, `mallaAutomatica`, `seccionesCorte`, `errorPerforacion` (Task 4);
  `kgPorTaladro`, `factorCarga`, `consumoPorZona` (Task 5);
  `ppv`, `kgPorVentana` (Task 6); `kuzRam` (Task 7); `costoDisparo` (Task 8).
- Produces:
  - `predecir(entrada, config): Ficha`
  - `Ficha = { avance, seccion, sobreExcavacion, fragmentacion, vibracion, consumo, factorCarga, costo, confianza, avisos }`
    con `avance = { valor, min, max }` y `confianza = 'baja'|'media'|'alta'`.

- [ ] **Step 1: Escribir las pruebas**

`test/prediccion.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { predecir } from '../src/calc/prediccion.js';
import { CONFIG } from '../src/config/defaults.js';

const entrada = {
  labor: { forma: 'herradura', ancho: 3, alto: 3, longitud: 2.4, eficiencia: 90 },
  roca: { rmr: 65, ucs: 120, q: 15, densidad: 2.7, estructura: 'moderada', vp: 0 },
  malla: { d: 45, B: 0, E: 0, taco: 0.3, acopl: 0.85, alivioMM: 76, nAlivio: 1 },
  zonas: [
    { id: 'cuele', n: 4, longCargada: 1.3, explosivoId: 'emul-32' },
    { id: 'corona', n: 10, longCargada: 1.25, explosivoId: 'emul-32' }
  ],
  vibracion: { K: 800, beta: 1.6, dist: 15, limite: 25 },
  retardos: [{ ms: 0, kg: 7 }, { ms: 10, kg: 6 }],
  historial: []
};

test('devuelve una ficha completa con todas las claves', () => {
  const f = predecir(entrada, CONFIG);
  for (const k of ['avance', 'seccion', 'sobreExcavacion', 'fragmentacion', 'vibracion', 'consumo', 'factorCarga', 'costo', 'confianza', 'avisos']) {
    assert.ok(k in f, `falta ${k}`);
  }
});

test('el avance trae rango, no un valor solo', () => {
  const f = predecir(entrada, CONFIG);
  assert.ok(f.avance.min < f.avance.valor);
  assert.ok(f.avance.max > f.avance.valor);
});

test('sin historial la confianza es baja', () => {
  assert.equal(predecir(entrada, CONFIG).confianza, 'baja');
});

test('el consumo suma lo que dicen las zonas', () => {
  const f = predecir(entrada, CONFIG);
  assert.ok(f.consumo.totalKg > 0);
  assert.equal(f.consumo.filas.length, 2);
});

test('avisa si el burden supera el ancho de la labor', () => {
  const f = predecir({ ...entrada, labor: { ...entrada.labor, ancho: 0.8 } }, CONFIG);
  assert.ok(f.avisos.some(a => /burden/i.test(a)));
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/prediccion.test.js`
Expected: FAIL con `Cannot find module '../src/calc/prediccion.js'`.

- [ ] **Step 3: Implementar `src/calc/prediccion.js`**

Orden de cálculo (exacto):

1. Área de la sección según `forma` (`herradura` = rectángulo + semicírculo de diámetro `ancho`;
   `rect` = `ancho·alto`). `avance = longitud·eficiencia/100`. `volumen = area·avance`.
2. `kr = kRoca(roca)`; `cr = constanteRoca({modo:'auto', kr})`; `c = cr.c`.
3. `q = cargaLineal({d, acopl, rho})` usando el explosivo de la primera zona cargada.
4. `errP = errorPerforacion(longitud)`; `Bmax = burdenSugerido({q, rws, c, f, EB})`;
   `{B, E} = mallaAutomatica({Bsug: Bmax - errP, errP})`; si el usuario trae `B` o `E`
   mayores que cero, se respetan.
5. `corte = corteAvance({dAlivMM: alivioMM, n: nAlivio})`.
6. `consumo = consumoPorZona(zonas con q = cargaLineal por zona, explosivos)`.
   Nota: cada zona calcula su `q` con el explosivo que tenga asignado.
7. `factorCarga = factorCarga({kgTotal, volumen, densidad})`.
8. `Q = kgPorVentana(retardos, 8)`; `ppvResultado = ppv({K, beta, D: dist, Q})`.
9. `ppvc = ppvCritica(roca)`; `umbral = ppvc ? ppvc.ppvc : 900`.
10. `frag = kuzRam({A: factorA(roca), K: factorCarga.kgM3 ?? 1, Q: kgTotal/nCargados, rws, B, d, E, L: longitud, H: alto})`.
11. `costo = costoDisparo({...})`.
12. `confianza` según `config.umbrales.confianza` y `historial.length`.
13. `avance = { valor: avance, min: avance·0.9, max: Math.min(longitud, avance·1.08) }`.
14. `avisos`: array de strings; incluir `'El burden sugerido (X m) supera el ancho de la labor'`
    si `B > ancho·0.5`; `'Geometría de alivio fuera de rango'` si `corte.fueraRango`;
    `'Faltan precios para calcular el costo'` si `costo.faltantes.length`;
    `'El PPV estimado supera el límite'` si `ppvResultado > limite`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/prediccion.test.js`
Expected: `pass 5`.

- [ ] **Step 5: Ejecutar toda la suite**

Run: `cd sosmin-voladura && npm test`
Expected: `fail 0`.

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -m "feat: predicción completa con rangos, avisos y confianza"
```

---

## Task 10: Persistencia y diseño contra real

**Files:**
- Create: `sosmin-voladura/src/io/storage.js`
- Test: `sosmin-voladura/test/storage.test.js`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `crearAlmacen(backend): Almacen` donde `backend` cumple `getItem/setItem/removeItem`.
  - `Almacen.guardarDiseno(diseno): string` (devuelve id)
  - `Almacen.listarDisenos(): Diseno[]`
  - `Almacen.guardarReal(registro): string`
  - `Almacen.comparar(frenteId): { disparos, desviacionKg, desviacionUsd, tendencia }`

- [ ] **Step 1: Escribir las pruebas**

`test/storage.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { crearAlmacen } from '../src/io/storage.js';

function memoria() {
  const m = new Map();
  return {
    getItem: k => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: k => m.delete(k)
  };
}

test('guarda y lista diseños', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ nombre: 'Galería 3x3', frente: 'F1', ficha: { consumo: { totalKg: 40 } } });
  const l = a.listarDisenos();
  assert.equal(l.length, 1);
  assert.equal(l[0].nombre, 'Galería 3x3');
});

test('compara diseño contra real en kilos y dólares', () => {
  const a = crearAlmacen(memoria());
  a.guardarDiseno({ id: 'd1', frente: 'F1', ficha: { consumo: { totalKg: 40, totalUsd: 120 }, costo: { porM: 400 } } });
  a.guardarReal({ disenoId: 'd1', frente: 'F1', kgReal: 44, usdReal: 132, avanceReal: 2.2 });
  const c = a.comparar('F1');
  assert.equal(c.disparos, 1);
  assert.ok(Math.abs(c.desviacionKg - 10) < 1e-6);
  assert.ok(Math.abs(c.desviacionUsd - 10) < 1e-6);
});

test('sin disparos reales la comparación es cero', () => {
  const a = crearAlmacen(memoria());
  const c = a.comparar('F1');
  assert.equal(c.disparos, 0);
  assert.equal(c.desviacionKg, 0);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/storage.test.js`
Expected: FAIL con `Cannot find module '../src/io/storage.js'`.

- [ ] **Step 3: Implementar `src/io/storage.js`**

Claves: `sosmin.disenos` y `sosmin.reales`, ambas con JSON de array.
`guardarDiseno` asigna `id` (`crypto.randomUUID()` si existe; si no, `Date.now()-aleatorio`).
`comparar` calcula la desviación porcentual media de kg y USD entre diseño y real del frente.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/storage.test.js`
Expected: `pass 3`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: almacenamiento local y comparación diseño-real"
```

---

## Task 11: Exportación CSV

**Files:**
- Create: `sosmin-voladura/src/io/csv.js`
- Test: `sosmin-voladura/test/csv.test.js`

**Interfaces:**
- Consumes: la forma de `Ficha` de Task 9.
- Produces:
  - `fichaACSV(ficha): string` — tres bloques separados por línea en blanco, imitando las tres hojas del usuario.
  - `escaparCampo(valor): string`

- [ ] **Step 1: Escribir las pruebas**

`test/csv.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { fichaACSV, escaparCampo } from '../src/io/csv.js';

const ficha = {
  avance: { valor: 2.4, min: 2.16, max: 2.6 },
  consumo: { filas: [{ zona: 'Cuele', n: 4, kgTaladro: 1.5, kgZona: 6, precio: 4.1, usdZona: 24.6 }], totalKg: 6, totalUsd: 24.6 },
  factorCarga: { kgM3: 1.8, kgT: 0.66 },
  costo: { totalUsd: 100, porM: 41.6, porT: 2.3 }
};

test('el CSV trae los tres bloques de la plantilla', () => {
  const csv = fichaACSV(ficha);
  assert.ok(csv.includes('PERFORACION') || csv.includes('CONSUMO'));
  assert.ok(csv.includes('RESUMEN'));
  assert.ok(csv.includes('Cuele'));
});

test('escapa comas y comillas', () => {
  assert.equal(escaparCampo('a,b'), '"a,b"');
  assert.equal(escaparCampo('di "x"'), '"di ""x"""');
  assert.equal(escaparCampo(1.5), '1.5');
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/csv.test.js`
Expected: FAIL con `Cannot find module '../src/io/csv.js'`.

- [ ] **Step 3: Implementar `src/io/csv.js`**

`escaparCampo`: si el texto contiene `,`, `"` o salto de línea, envolver en comillas y
duplicar las comillas internas. Números se devuelven tal cual.
`fichaACSV`: separador `;` (Excel en español) y `\r\n`. Bloques:
`CONSUMO`, `RESUMEN`, `COSTO`, separados por una línea vacía.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/csv.test.js`
Expected: `pass 2`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: exportación CSV con los tres bloques de la plantilla"
```

---

## Task 12: Documento imprimible (PDF por impresión)

**Files:**
- Create: `sosmin-voladura/src/io/pdf.js`
- Create: `sosmin-voladura/src/io/pdf.css`
- Test: `sosmin-voladura/test/pdf.test.js`

**Interfaces:**
- Consumes: `Ficha` (Task 9).
- Produces:
  - `htmlFicha(ficha, meta): string` — HTML completo y escapado, sin scripts.
  - `imprimir(html, win): void` — escribe el HTML en `win` y llama `print()`.

- [ ] **Step 1: Escribir las pruebas**

`test/pdf.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { htmlFicha, imprimir } from '../src/io/pdf.js';

const ficha = {
  avance: { valor: 2.4, min: 2.16, max: 2.6 },
  consumo: { filas: [{ zona: 'Cuele', n: 4, kgZona: 6, precio: 4.1, usdZona: 24.6, razon: 'Máxima concentración' }], totalKg: 6, totalUsd: 24.6 },
  factorCarga: { kgM3: 1.8, kgT: 0.66 },
  costo: { totalUsd: 100, porM: 41.6, porT: 2.3 },
  confianza: 'media',
  avisos: []
};

test('el HTML trae la marca y los datos clave', () => {
  const h = htmlFicha(ficha, { nombre: 'Galería 3x3', responsable: 'Ing. X' });
  assert.ok(h.includes('SOSMIN'));
  assert.ok(h.includes('Galería 3x3'));
  assert.ok(h.includes('2.4') || h.includes('2,4'));
  assert.ok(!h.includes('<script'));
});

test('escapa el contenido del usuario', () => {
  const h = htmlFicha(ficha, { nombre: '<img src=x onerror=alert(1)>', responsable: '' });
  assert.ok(!h.includes('<img src=x'));
});

test('imprimir escribe en la ventana y llama print', () => {
  let escrito = '', impreso = false;
  const win = { document: { write: s => { escrito += s; }, close() {} }, print: () => { impreso = true; }, focus() {} };
  imprimir('<p>hola</p>', win);
  assert.ok(escrito.includes('hola'));
  assert.equal(impreso, true);
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/pdf.test.js`
Expected: FAIL con `Cannot find module '../src/io/pdf.js'`.

- [ ] **Step 3: Implementar `src/io/pdf.js`**

`htmlFicha` debe: escapar todo texto de usuario, incluir `@media print` con
`size: A4; margin: 12mm`, la marca `SOSMIN · Voladura Pro`, cabecera con nombre y
responsable, la tabla de consumo con su columna de razón técnica, el resumen de
factor de carga y costo, y la etiqueta de confianza. Sin `<script>` ni recursos externos.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/pdf.test.js`
Expected: `pass 3`.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: ficha imprimible en PDF con escape de contenido"
```

---

## Task 13: Interfaz base y editor de entradas

**Files:**
- Create: `sosmin-voladura/index.html`
- Create: `sosmin-voladura/css/app.css`
- Create: `sosmin-voladura/src/ui/app.js`
- Create: `sosmin-voladura/src/ui/editor.js`

**Interfaces:**
- Consumes: `CONFIG` (Task 2), `predecir` (Task 9).
- Produces:
  - `Editor.montar(raiz, { config, estado, alCambiar }): void`
  - `estadoEntradaInicial(config): Entrada` — la misma forma `entrada` de Task 9.

- [ ] **Step 1: Crear `index.html`**

Debe tener: `<meta charset>`, `<meta name="viewport" content="width=device-width,initial-scale=1">`,
título `SOSMIN · Voladura Pro`, cabecera con la marca y el lema
`Precisión técnica. Minería responsable.`, el contenedor `<main id="app">`, y
`<script type="module" src="./src/ui/app.js"></script>`. Sin CDN, sin fuentes externas.

- [ ] **Step 2: Implementar `estadoEntradaInicial` y `Editor.montar`**

El editor genera los campos desde `config.zonas` (una fila por zona con
`n`, `longCargada`, `explosivoId`) y los campos fijos de labor, roca y malla.
Cada cambio de campo llama `alCambiar(estado)`.

- [ ] **Step 3: Verificar en el navegador**

Run: `cd sosmin-voladura && python3 -m http.server 8770`
Abrir `http://127.0.0.1:8770/`.
Expected: se ven la cabecera SOSMIN y el formulario; al cambiar un valor no hay
errores en la consola.

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -m "feat: shell de la app y editor de entradas desde configuración"
```

---

## Task 14: Ficha de predicción con sección 2D

**Files:**
- Create: `sosmin-voladura/src/ui/ficha.js`
- Create: `sosmin-voladura/src/ui/seccion.js`
- Modify: `sosmin-voladura/src/ui/app.js`

**Interfaces:**
- Consumes: `Ficha` (Task 9), `CONFIG`.
- Produces:
  - `FichaUI.pintar(contenedor, ficha, meta): void`
  - `dibujarSeccion(canvas, { ancho, alto, forma, zonas }, escala): void`

- [ ] **Step 1: Implementar la tabla de consumo**

Columnas exactas: `Zona | N° | Tipo de explosivo | Precio $/kg | kg/taladro | Total kg | Costo USD | Razón técnica`.
Debe leer `ficha.consumo.filas` y `config.explosivos` para el nombre y el precio.

- [ ] **Step 2: Implementar la sección 2D**

`dibujarSeccion` pinta el contorno según `forma` (`herradura` o `rect`), el centro
del cuele y un punto por zona en su posición aproximada, con el color de la zona.
Sin texto superpuesto: las etiquetas van en una leyenda HTML debajo del canvas.

- [ ] **Step 3: Mostrar rango, no valor único**

La tarjeta de avance debe mostrar `valor` y, debajo, `min – max`.
La tarjeta de confianza debe mostrar `baja`, `media` o `alta` con su número de
disparos calibrados.

- [ ] **Step 4: Verificar en el navegador**

Run: `cd sosmin-voladura && python3 -m http.server 8770`
Expected: al cargar, la ficha muestra totales no nulos, la tabla con la columna
«Razón técnica» completa, y el canvas con el contorno dibujado. Consola sin errores.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: ficha de predicción con tabla de consumo y sección 2D"
```

---

## Task 15: Editor de configuración abierta

**Files:**
- Create: `sosmin-voladura/src/ui/config-editor.js`
- Create: `sosmin-voladura/src/io/config-io.js`
- Test: `sosmin-voladura/test/config-io.test.js`
- Modify: `sosmin-voladura/src/ui/app.js`

**Interfaces:**
- Consumes: `CONFIG`.
- Produces:
  - `exportarConfig(config): string` — JSON con `version: 1`.
  - `importarConfig(texto, base): object` — fusiona sobre `base` y valida.
  - `ConfigEditor.montar(raiz, { config, alGuardar }): void`

- [ ] **Step 1: Escribir las pruebas**

`test/config-io.test.js`:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { exportarConfig, importarConfig } from '../src/io/config-io.js';
import { CONFIG } from '../src/config/defaults.js';

test('exportar produce JSON válido con versión', () => {
  const t = exportarConfig(CONFIG);
  const o = JSON.parse(t);
  assert.equal(o.version, 1);
  assert.ok(Array.isArray(o.config.zonas));
});

test('importar fusiona y conserva lo no enviado', () => {
  const t = JSON.stringify({ version: 1, config: { umbrales: { ppvLimite: 30 } } });
  const c = importarConfig(t, CONFIG);
  assert.equal(c.umbrales.ppvLimite, 30);
  assert.equal(c.umbrales.sobreexcavacionMeta, CONFIG.umbrales.sobreexcavacionMeta);
});

test('importar rechaza JSON inválido con mensaje claro', () => {
  assert.throws(() => importarConfig('{no es json', CONFIG), /no es un JSON válido/i);
});

test('añadir una zona nueva la deja disponible sin tocar código', () => {
  const t = JSON.stringify({ version: 1, config: { zonas: [
    ...CONFIG.zonas,
    { id: 'zapatera_aux', nombre: 'Zapatera auxiliar', orden: 9, color: '#888', carga: true, sb: 1.2 }
  ] } });
  const c = importarConfig(t, CONFIG);
  assert.ok(c.zonas.some(z => z.id === 'zapatera_aux'));
});
```

- [ ] **Step 2: Ejecutar para ver el fallo**

Run: `cd sosmin-voladura && node --test test/config-io.test.js`
Expected: FAIL con `Cannot find module '../src/io/config-io.js'`.

- [ ] **Step 3: Implementar `src/io/config-io.js`**

`importarConfig` hace `JSON.parse` dentro de `try/catch` y lanza
`new Error('El archivo no es un JSON válido')`; luego fusiona profundo
(objetos) y reemplaza (arrays) sobre `base`.

- [ ] **Step 4: Ejecutar y verificar**

Run: `cd sosmin-voladura && node --test test/config-io.test.js`
Expected: `pass 4`.

- [ ] **Step 5: Implementar el editor visual**

`ConfigEditor.montar` pinta tablas editables para zonas, explosivos, accesorios,
umbrales y precios, con botones «Añadir», «Eliminar», «Exportar configuración» e
«Importar configuración». Al guardar, persiste en `localStorage` bajo `sosmin.config`
y vuelve a pintar la ficha.

- [ ] **Step 6: Verificar en el navegador**

Expected: añadir un explosivo nuevo y recargar la página lo conserva; exportar
descarga un JSON; importar uno anterior restaura.

- [ ] **Step 7: Commit**

```bash
git add -A && git commit -m "feat: configuración editable y exportación/importación"
```

---

## Task 16: Registro real y comparación diseño vs real

**Files:**
- Create: `sosmin-voladura/src/ui/real.js`
- Modify: `sosmin-voladura/src/ui/app.js`

**Interfaces:**
- Consumes: `crearAlmacen` (Task 10).
- Produces:
  - `RealUI.montar(raiz, { almacen, frenteId, alCambiar }): void`

- [ ] **Step 1: Implementar el formulario de disparo real**

Campos: `kg reales cargados`, `USD reales`, `avance real (m)`, fecha y observación.
Al guardar, llama `almacen.guardarReal`.

- [ ] **Step 2: Implementar la tabla de desviación**

Columnas: `Fecha | kg diseño | kg real | Δ kg % | USD diseño | USD real | Δ USD % | Avance m`.
Debajo, una línea de tendencia con la desviación media acumulada en USD.

- [ ] **Step 3: Verificar en el navegador**

Expected: guardar un disparo real actualiza la tabla y la tendencia sin recargar;
al recargar la página los registros siguen ahí.

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -m "feat: registro real y comparación diseño vs real con historial"
```

---

## Task 17: PWA offline instalable

**Files:**
- Create: `sosmin-voladura/manifest.webmanifest`
- Create: `sosmin-voladura/sw.js`
- Create: `sosmin-voladura/icons/icon-192.png`, `icon-512.png`
- Modify: `sosmin-voladura/index.html`
- Modify: `sosmin-voladura/src/ui/app.js`

**Interfaces:**
- Consumes: nada.
- Produces: app instalable que abre sin red.

- [ ] **Step 1: Crear el manifest**

`name: "SOSMIN · Voladura Pro"`, `short_name: "SOSMIN"`, `start_url: "./"`,
`display: "standalone"`, `background_color: "#0b1014"`, `theme_color: "#0b1014"`,
`lang: "es"`, iconos 192 y 512.

- [ ] **Step 2: Crear el service worker**

Precaché de `index.html`, `css/app.css`, `manifest.webmanifest` y **todos** los
archivos de `src/`. Estrategia: *cache-first* para el precaché y *network-first*
con respaldo en caché para el resto. Al activarse, borrar cachés con versión distinta.

- [ ] **Step 3: Registrar el service worker**

En `app.js`, al cargar: `navigator.serviceWorker.register('./sw.js')` solo si
`location.protocol` es `http:` o `https:`.

- [ ] **Step 4: Verificar offline**

Run: `cd sosmin-voladura && python3 -m http.server 8770`
Abrir la app, esperar la instalación, luego en DevTools activar «Offline» y recargar.
Expected: la app carga y calcula sin red; el ícono de instalar aparece en la barra.

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: PWA offline instalable con service worker"
```

---

## Self-Review

**Cobertura del spec:**
- Predicción previa (objetivo 1) → Tasks 9 y 14.
- Consumo demostrable por zona y tipo (objetivo 2) → Tasks 5 y 14.
- Economía real con precios editables (objetivo 3) → Tasks 8 y 15.
- Diseño vs real (objetivo 4) → Tasks 10 y 16.
- Offline en teléfono (objetivo 5) → Task 17.
- Configuración abierta D21 → Tasks 2 y 15.
- Plantilla del usuario D20 → Tasks 2 (zonas), 5 (carga), 11 (CSV), 12 (PDF).
- Rango de confianza D5 → Task 9 y Task 14.
- Fórmulas D12, D13 → Tasks 3, 4, 6, 7.
- Anillo tipo (D22) → fuera de este plan, fase 2, por decisión del usuario.

**Tipos:** `Ficha` se define en Task 9 y se consume igual en Tasks 11, 12 y 14.
`Entrada` se define en Task 13 con la forma de la `entrada` de Task 9.

**Review Focus:** los cinco casos peligrosos tienen prueba en su tarea dueña:
1. Sección extrema → Task 9 (`avisa si el burden supera el ancho`).
2. Volumen cero → Task 5 y Task 8 (`devuelve null con volumen cero`).
3. Precio cero → Task 8 (`se reporta como faltante`).
4. Ventana sin carga → Task 6 (`devuelve 0`).
5. Alivio inválido → Task 4 (`fuera de rango`).
