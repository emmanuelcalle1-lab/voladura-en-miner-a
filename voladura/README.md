# voladura — cálculo de voladuras (modelo empírico)

Módulo en Python puro (sin dependencias externas) para diseño de malla,
predicción de fragmentación y estimación de vibración. No es una simulación
numérica: son modelos empíricos de ingeniería que hay que **calibrar con datos
del sitio**.

## Qué calcula

| Parte | Modelo | Referencia |
|---|---|---|
| Burden | Konya (1995) | `B(pies) = 3,15 · d_e(pulg) · (SGe/SGr)^(1/3)` |
| Espaciamiento, taco, subperforación | práctica ISEE (coeficientes ajustables) | — |
| Fragmentación | Kuz-Ram | Cunningham (1983, 1987) + índice de Lilly (1986) |
| Curva granulométrica | Rosin-Rammler | — |
| Vibración (PPV) | distancia escalada | USBM RI 8507 |

## Uso

```bash
# listar casos base
python3 -m voladura.cli --listar-presets

# informe de texto
python3 -m voladura.cli --preset andesita-porfido --distancia 300

# otro caso, con límite de vibración propio
python3 -m voladura.cli --preset granodiorita-dura --distancia 250 --limite-ppv 12.7

# salida JSON (para pegar en un informe o procesar)
python3 -m voladura.cli --preset toba-volcanica --json

# pruebas
python3 voladura/pruebas.py
```

Opciones: `--preset`, `--distancia` (m), `--limite-ppv` (mm/s),
`--huecos-por-retardo` (hoyos que detonan en el mismo retardo), `--json`.

## Uso como biblioteca

```python
from voladura import Roca, Explosivo, disenar_malla, kuz_ram, ppv

roca = Roca("Pórfido andesítico", densidad=2650,
            resistencia_compresion=120, modulo_young=40,
            rmd=20, jps=20, jpa=30)          # índices de Lilly
explosivo = Explosivo("Emulsión", densidad=1200, fuerza_relativa=1.15)

dis = disenar_malla(roca, explosivo, banco=6.0, diametro_mm=89)
frag = kuz_ram(roca, explosivo, dis)

print(dis.burden, dis.carga_por_hoyo, dis.factor_potencia)
print(frag.x50_cm, frag.p80_cm, frag.pasa(10.0))
print(ppv(distancia_m=300, carga_por_retardo_kg=dis.carga_por_hoyo))
```

## Índices de Lilly (`Roca`)

- `rmd`: 10 friable/pulverulenta · 20 en bloques · 50 masiva
- `jps`: 10 juntas < 0,1 m · 20 entre 0,1 y 1 m · 50 > 1 m
- `jpa`: 20 juntas saliendo del frente · 30 perpendiculares · 40 paralelas

De ahí sale el índice de blastabilidad y el factor de roca `A` (típico 6–13).

## Límites y advertencias

- **Kuz-Ram** es un modelo empírico calibrado en minas: sirve para comparar
  diseños y detectar disparates, no para sustituir el tamizaje de la pila.
- **PPV**: los coeficientes `K=1224`, `n=1,52` son los valores medios del USBM.
  Para un diseño real hay que calibrarlos con sismógrafo del sitio. El límite
  legal lo fija el permiso ambiental de cada proyecto, no este módulo.
- Todo se calcula en **SI**: metros, kg, kg/m³, MPa, GPa, cm.
- Los resultados se guardan sin redondear; el redondeo es solo de presentación.

## Pendientes razonables (no incluidos)

- Calibración con datos reales (sismógrafo, tamizaje, fotogrametría).
- Modelo de proyección de roca (flyrock).
- Diseño de secuencia de encendido y cálculo de la malla completa (número de
  hoyos, metros de perforación totales, costo por m³).
- Exportación a PDF/Excel para entregar al cliente.
