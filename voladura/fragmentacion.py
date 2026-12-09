# -*- coding: utf-8 -*-
"""Predicción de fragmentación con el modelo Kuz-Ram.

Referencias:
    Cunningham, C.V.B. (1983) "The Kuz-Ram model for prediction of
        fragmentation from blasting". Fragmentation by Blasting, Luleå.
    Cunningham, C.V.B. (1987) "Fragmentation estimations and the Kuz-Ram
        model - four years on". Proc. 2nd Int. Symp. on Rock Fragmentation.

Ecuación de tamaño medio (x50 en cm):
    x50 = A * (V0/Qe)^0.8 * Qe^(1/6) * (115/d)^(19/30)

    A   factor de roca (Lilly / Cunningham)
    V0  volumen de roca por hoyo (m3)
    Qe  masa de explosivo efectiva por hoyo (kg, corregida por RWS)
    d   diámetro de perforación (mm)

Índice de uniformidad (Cunningham, 1987):
    n = (2.2 - 14*B/d) * sqrt((1 + S/B)/2) * (1 - W/B)

    B, S  burden y espaciamiento (m)
    d     diámetro (mm), se usa como B/d en m/mm (convención del autor)
    W     desviación de perforación (m), típico 0,3 a 1,0 m

La distribución se describe con Rosin-Rammler:
    R(x) = exp(-(x/xc)^n)
"""

import math
from typing import List

from .modelos import Diseno, Explosivo, Fragmentacion, Roca

# Límites de validez práctica del índice de uniformidad
_N_MIN = 0.70
_N_MAX = 2.50


def kuz_ram(roca: Roca, explosivo: Explosivo, diseno: Diseno,
            desviacion_perforacion: float = 0.50) -> Fragmentacion:
    """Calcula x50, uniformidad n y la curva de fragmentación.

    desviacion_perforacion : error esperado de la perforación (m).
        Usa 0,3 con control topográfico y jumbos instrumentados;
        0,5 a 1,0 en perforación manual o sin control.
    """
    if diseno.carga_por_hoyo <= 0:
        raise ValueError("La carga por hoyo debe ser > 0 kg")
    if desviacion_perforacion < 0:
        raise ValueError("La desviación de perforación no puede ser negativa")

    factor_roca = roca.factor_roca()
    if factor_roca <= 0:
        raise ValueError("El factor de roca calculado no es válido")

    carga_efectiva = diseno.carga_por_hoyo * explosivo.fuerza_relativa
    diametro = _diametro_desde_diseno(diseno, explosivo)

    x50 = (factor_roca
           * (diseno.volumen_por_hoyo / carga_efectiva) ** 0.8
           * carga_efectiva ** (1.0 / 6.0)
           * (115.0 / diametro) ** (19.0 / 30.0))

    advertencias: List[str] = []

    n_bruto = ((2.2 - 14.0 * diseno.burden / diametro)
               * math.sqrt((1.0 + diseno.espaciamiento / diseno.burden) / 2.0)
               * (1.0 - desviacion_perforacion / diseno.burden))

    n = n_bruto
    if n < _N_MIN:
        advertencias.append(
            "Uniformidad n = %.2f por debajo del rango práctico (0,8-2,2): "
            "revisa burden, diámetro o precisión de perforación." % n_bruto)
        n = _N_MIN
    elif n > _N_MAX:
        advertencias.append(
            "Uniformidad n = %.2f por encima del rango práctico (0,8-2,2)."
            % n_bruto)
        n = _N_MAX

    xc = x50 / (math.log(2.0) ** (1.0 / n))
    p80 = xc * (math.log(5.0) ** (1.0 / n))

    if x50 < 5.0:
        advertencias.append(
            "x50 = %.1f cm es muy fino: verifica el factor de potencia y el "
            "factor de roca." % x50)
    if x50 > 100.0:
        advertencias.append(
            "x50 = %.1f cm es muy grueso: posible burden excesivo o roca muy "
            "masiva." % x50)

    return Fragmentacion(
        x50_cm=x50,
        uniformidad_n=n,
        xc_cm=xc,
        p80_cm=p80,
        factor_roca=factor_roca,
        carga_efectiva_kg=carga_efectiva,
        advertencias=advertencias,
    )


def _diametro_desde_diseno(diseno: Diseno, explosivo: Explosivo) -> float:
    """Recupera el diámetro (mm) a partir de la densidad lineal de carga."""
    area = diseno.densidad_lineal / explosivo.densidad
    diametro_m = math.sqrt(4.0 * area / math.pi)
    return diametro_m * 1000.0


def tabla_granulometrica(fragmentacion: Fragmentacion,
                         bordes_cm: List[float]) -> List[dict]:
    """Tabla por rangos: [{'rango': '10-20 cm', 'retenido_%': x, 'pasa_%': y}]."""
    filas = []
    pasa_anterior = 0.0
    for borde in bordes_cm:
        pasa = fragmentacion.pasa(borde)
        retenido = max(0.0, pasa - pasa_anterior)
        filas.append({
            "hasta_cm": borde,
            "retenido_%": round(retenido, 1),
            "pasa_%": round(pasa, 1),
        })
        pasa_anterior = pasa
    if 100.0 - pasa_anterior >= 0.05:
        filas.append({
            "hasta_cm": None,
            "retenido_%": round(100.0 - pasa_anterior, 1),
            "pasa_%": 100.0,
        })
    return filas
