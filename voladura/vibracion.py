# -*- coding: utf-8 -*-
"""Vibración inducida por voladura: velocidad de partícula (PPV).

Ley de atenuación (distancia escalada):

    PPV = K * (D / sqrt(Q)) ** (-n)

    PPV  velocidad de partícula pico (mm/s)
    D    distancia horizontal al punto de interés (m)
    Q    carga por retardo (kg)
    K, n constantes del sitio

Valores por defecto derivados de la ecuación media del USBM (RI 8507):

    v(pulg/s) = 160.8 * (D/√W)^-1.52      D en pies, W en libras

que en unidades SI equivale a:

    PPV(mm/s) = 1224 * (D/√Q)^-1.52       D en metros, Q en kg

Son valores MEDIOS de una base de datos estadounidense: para un diseño
real hay que calibrarlos con sismógrafos del sitio. Los umbrales de
referencia son los del USBM/OSMRE; el límite aplicable lo fija el permiso
ambiental de cada proyecto.
"""

import math
from typing import List, Tuple

K_USBM = 1224.0
N_USBM = 1.52

UMBRAL_VIVIENDA_MM_S = 12.7      # 0,5 pulg/s, referencia USBM/OSMRE


def distancia_escalada(distancia_m: float, carga_kg: float) -> float:
    """Distancia escalada D/√Q en m/√kg."""
    if distancia_m <= 0:
        raise ValueError("La distancia debe ser > 0 m")
    if carga_kg <= 0:
        raise ValueError("La carga por retardo debe ser > 0 kg")
    return distancia_m / math.sqrt(carga_kg)


def ppv(distancia_m: float, carga_por_retardo_kg: float,
        k: float = K_USBM, n: float = N_USBM) -> float:
    """Velocidad de partícula pico estimada (mm/s)."""
    sd = distancia_escalada(distancia_m, carga_por_retardo_kg)
    return k * sd ** (-n)


def carga_maxima(distancia_m: float, ppv_limite_mm_s: float,
                 k: float = K_USBM, n: float = N_USBM) -> float:
    """Carga por retardo (kg) que produce exactamente el PPV límite."""
    if ppv_limite_mm_s <= 0:
        raise ValueError("El PPV límite debe ser > 0 mm/s")
    sd_limite = (k / ppv_limite_mm_s) ** (1.0 / n)
    return (distancia_m / sd_limite) ** 2


def distancia_minima(carga_por_retardo_kg: float, ppv_limite_mm_s: float,
                     k: float = K_USBM, n: float = N_USBM) -> float:
    """Distancia mínima (m) para no superar el PPV límite."""
    sd_limite = (k / ppv_limite_mm_s) ** (1.0 / n)
    return sd_limite * math.sqrt(carga_por_retardo_kg)


def clasificar(ppv_mm_s: float) -> Tuple[str, str]:
    """Clasificación orientativa del nivel de vibración."""
    if ppv_mm_s <= UMBRAL_VIVIENDA_MM_S:
        return ("bajo", "por debajo de 12,7 mm/s (0,5 pulg/s, referencia USBM)")
    if ppv_mm_s <= 25.0:
        return ("moderado", "entre 12,7 y 25 mm/s: revisar estructuras cercanas")
    if ppv_mm_s <= 50.0:
        return ("alto", "entre 25 y 50 mm/s: fuera del criterio para vivienda")
    return ("muy alto", "por encima de 50 mm/s: riesgo de daño en estructuras")


def tabla_distancias(carga_por_retardo_kg: float, distancias_m: List[float],
                     k: float = K_USBM, n: float = N_USBM) -> List[dict]:
    filas = []
    for d in distancias_m:
        valor = ppv(d, carga_por_retardo_kg, k, n)
        nivel, nota = clasificar(valor)
        filas.append({
            "distancia_m": d,
            "ppv_mm_s": round(valor, 1),
            "nivel": nivel,
            "nota": nota,
        })
    return filas
