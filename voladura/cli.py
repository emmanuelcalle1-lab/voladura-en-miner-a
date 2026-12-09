# -*- coding: utf-8 -*-
"""Interfaz de línea de comandos del cálculo de voladuras.

Ejemplos:
    python3 -m voladura.cli
    python3 -m voladura.cli --preset granodiorita-dura --distancia 250
    python3 -m voladura.cli --json
    python3 -m voladura.cli --preset andesita-porfido --listar-presets
"""

import argparse
import json
import sys
from typing import Dict

from .diseno import disenar_malla
from .fragmentacion import kuz_ram, tabla_granulometrica
from .modelos import Explosivo, Roca
from .vibracion import (carga_maxima, distancia_minima, ppv,
                        tabla_distancias)


def _presets() -> Dict[str, dict]:
    """Casos base pensados para la realidad geológica del Ecuador."""
    return {
        "andesita-porfido": {
            "descripcion": "Pórfido andesítico, dureza media (típico de la "
                           "Sierra y estribaciones)",
            "roca": Roca("Pórfido andesítico", densidad=2650,
                         resistencia_compresion=120, modulo_young=40,
                         rmd=20, jps=20, jpa=30),
            "explosivo": Explosivo("Emulsión encartuchada", densidad=1200,
                                   fuerza_relativa=1.15,
                                   velocidad_detonacion=4500),
            "banco": 6.0,
            "diametro_mm": 89.0,
        },
        "toba-volcanica": {
            "descripcion": "Toba volcánica blanda, muy fracturada",
            "roca": Roca("Toba volcánica", densidad=2200,
                         resistencia_compresion=50, modulo_young=20,
                         rmd=10, jps=10, jpa=20),
            "explosivo": Explosivo("ANFO", densidad=850,
                                   fuerza_relativa=1.0,
                                   velocidad_detonacion=3200),
            "banco": 4.0,
            "diametro_mm": 76.0,
        },
        "granodiorita-dura": {
            "descripcion": "Granodiorita masiva y competente",
            "roca": Roca("Granodiorita", densidad=2750,
                         resistencia_compresion=180, modulo_young=60,
                         rmd=50, jps=50, jpa=40),
            "explosivo": Explosivo("Emulsión a granel", densidad=1250,
                                   fuerza_relativa=1.20,
                                   velocidad_detonacion=5200),
            "banco": 10.0,
            "diametro_mm": 115.0,
        },
    }


def _informe(preset: dict, distancia_m: float, limite_ppv: float,
             huecos_por_retardo: int, bordes_cm) -> dict:
    roca = preset["roca"]
    explosivo = preset["explosivo"]
    diseno = disenar_malla(roca, explosivo, preset["banco"],
                           preset["diametro_mm"])
    frag = kuz_ram(roca, explosivo, diseno)
    carga_retardo = diseno.carga_por_hoyo * huecos_por_retardo

    return {
        "preset": preset["descripcion"],
        "roca": {
            "nombre": roca.nombre,
            "densidad_kg_m3": roca.densidad,
            "resistencia_mpa": roca.resistencia_compresion,
            "indice_blastabilidad": round(roca.indice_blastabilidad(), 1),
            "factor_roca_A": round(roca.factor_roca(), 2),
        },
        "explosivo": {
            "nombre": explosivo.nombre,
            "densidad_kg_m3": explosivo.densidad,
            "fuerza_relativa": explosivo.fuerza_relativa,
        },
        "malla": {k: (round(v, 3) if isinstance(v, float) else v)
                  for k, v in diseno.como_dict().items()},
        "fragmentacion": {
            "x50_cm": round(frag.x50_cm, 1),
            "n_uniformidad": round(frag.uniformidad_n, 2),
            "p80_cm": round(frag.p80_cm, 1),
            "curva": tabla_granulometrica(frag, bordes_cm),
            "advertencias": frag.advertencias,
        },
        "vibracion": {
            "carga_por_retardo_kg": round(carga_retardo, 1),
            "distancia_m": distancia_m,
            "ppv_mm_s": round(ppv(distancia_m, carga_retardo), 1),
            "carga_maxima_para_limite_kg": round(
                carga_maxima(distancia_m, limite_ppv), 1),
            "distancia_minima_para_limite_m": round(
                distancia_minima(carga_retardo, limite_ppv), 1),
            "tabla": tabla_distancias(
                carga_retardo,
                sorted({distancia_m, 100, 200, 300, 500, 1000})),
        },
    }


def _imprimir(informe: dict) -> None:
    malla = informe["malla"]
    frag = informe["fragmentacion"]
    vib = informe["vibracion"]

    print()
    print("=" * 62)
    print("  CÁLCULO DE VOLADURA — modelo empírico (Kuz-Ram / Konya)")
    print("=" * 62)
    print("Caso: %s" % informe["preset"])
    print("Roca: %s | %.0f kg/m3 | %.0f MPa | A = %.2f" % (
        informe["roca"]["nombre"], informe["roca"]["densidad_kg_m3"],
        informe["roca"]["resistencia_mpa"],
        informe["roca"]["factor_roca_A"]))

    print("\n-- MALLA DE PERFORACIÓN --------------------------------")
    print("  Burden (B) ................ %5.2f m" % malla["burden"])
    print("  Espaciamiento (S) ......... %5.2f m" % malla["espaciamiento"])
    print("  Taco ...................... %5.2f m" % malla["taco"])
    print("  Subperforación ............ %5.2f m" % malla["subperforacion"])
    print("  Longitud del hoyo ......... %5.2f m" % malla["longitud_hoyo"])
    print("  Longitud de carga ......... %5.2f m" % malla["longitud_carga"])
    print("  Carga por hoyo ............ %5.2f kg" % malla["carga_por_hoyo"])
    print("  Densidad lineal ........... %5.2f kg/m" % malla["densidad_lineal"])
    print("  Factor de potencia ........ %5.3f kg/m3" % malla["factor_potencia"])
    print("  Perforación específica .... %5.3f m/m3" % malla["perforacion_especifica"])

    print("\n-- FRAGMENTACIÓN PREDICHA (Kuz-Ram) --------------------")
    print("  x50 (tamaño medio) ........ %5.1f cm" % frag["x50_cm"])
    print("  P80 ....................... %5.1f cm" % frag["p80_cm"])
    print("  Uniformidad n ............. %5.2f" % frag["n_uniformidad"])
    print("  Curva granulométrica:")
    for fila in frag["curva"]:
        if fila["hasta_cm"] is None:
            print("    resto                retenido %5.1f %%   pasa 100,0 %%"
                  % fila["retenido_%"])
        else:
            print("    hasta %6.1f cm       retenido %5.1f %%   pasa %5.1f %%"
                  % (fila["hasta_cm"], fila["retenido_%"], fila["pasa_%"]))
    for aviso in frag["advertencias"]:
        print("  ! %s" % aviso)

    print("\n-- VIBRACIÓN -------------------------------------------")
    print("  Carga por retardo ......... %5.1f kg" % vib["carga_por_retardo_kg"])
    print("  A %5.0f m ................. PPV = %5.1f mm/s"
          % (vib["distancia_m"], vib["ppv_mm_s"]))
    print("  Carga máxima para el límite: %5.1f kg" %
          vib["carga_maxima_para_limite_kg"])
    print("  Distancia mínima para el límite: %5.1f m" %
          vib["distancia_minima_para_limite_m"])
    print("  Atenuación con la distancia:")
    for fila in vib["tabla"]:
        print("    %6.0f m  ->  %7.1f mm/s  (%s)"
              % (fila["distancia_m"], fila["ppv_mm_s"], fila["nivel"]))

    for aviso in malla["advertencias"]:
        print("  ! %s" % aviso)
    print()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Cálculo de voladuras: malla, fragmentación y vibración.")
    parser.add_argument("--preset", default="andesita-porfido",
                        help="caso base a calcular (ver --listar-presets)")
    parser.add_argument("--distancia", type=float, default=300.0,
                        help="distancia al punto de interés en metros (300)")
    parser.add_argument("--limite-ppv", type=float, default=12.7,
                        help="PPV límite en mm/s (12.7)")
    parser.add_argument("--huecos-por-retardo", type=int, default=1,
                        help="hoyos detonados en el mismo retardo (1)")
    parser.add_argument("--listar-presets", action="store_true",
                        help="muestra los casos disponibles y sale")
    parser.add_argument("--json", action="store_true",
                        help="salida en JSON en lugar de informe de texto")
    args = parser.parse_args(argv)

    presets = _presets()
    if args.listar_presets:
        for nombre, p in presets.items():
            print("%-20s %s" % (nombre, p["descripcion"]))
        return 0

    if args.preset not in presets:
        print("Preset desconocido: %s" % args.preset)
        print("Disponibles: %s" % ", ".join(sorted(presets)))
        return 2
    if args.distancia <= 0:
        print("La distancia debe ser > 0 m")
        return 2
    if args.huecos_por_retardo < 1:
        print("Los hoyos por retardo deben ser >= 1")
        return 2

    bordes = [1, 2, 5, 10, 20, 30, 50, 80, 120, 200]
    informe = _informe(presets[args.preset], args.distancia,
                       args.limite_ppv, args.huecos_por_retardo, bordes)

    if args.json:
        print(json.dumps(informe, indent=2, ensure_ascii=False))
    else:
        _imprimir(informe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
