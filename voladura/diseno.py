# -*- coding: utf-8 -*-
"""Diseño geométrico de la malla de perforación (burden, espaciamiento, carga).

Fórmula de burden de Konya (1995), en unidades originales:
    B(pies) = 3.15 * d_e(pulg) * (SGe / SGr)^(1/3)
donde d_e es el diámetro de la carga, SGe y SGr las gravedades específicas
del explosivo y de la roca. Aquí se convierte a metros.

Las relaciones espaciamiento/burden, taco/burden y subperforación/burden son
valores de práctica (ISEE); se exponen como parámetros para poder ajustarlas
con datos del sitio.
"""

import math
from typing import List

from .modelos import Diseno, Explosivo, Roca

COEF_KONYA = 3.15          # coeficiente empírico de Konya (B en pies, d en pulgadas)
PULGADA_M = 0.0254
PIE_M = 0.3048


def burden_konya(diametro_mm: float, densidad_explosivo: float,
                 densidad_roca: float) -> float:
    """Burden máximo recomendado (m) para un diámetro de carga dado."""
    if diametro_mm <= 0:
        raise ValueError("El diámetro debe ser > 0 mm")
    sge = densidad_explosivo / 1000.0
    sgr = densidad_roca / 1000.0
    burden_pies = COEF_KONYA * (diametro_mm / 25.4) * (sge / sgr) ** (1.0 / 3.0)
    return burden_pies * PIE_M


def disenar_malla(roca: Roca, explosivo: Explosivo, banco: float,
                  diametro_mm: float, ks: float = 1.25, kt: float = 0.70,
                  kj: float = 0.30) -> Diseno:
    """Calcula la geometría de la malla y la carga por hoyo.

    Parámetros
    ----------
    roca, explosivo : propiedades del sitio.
    banco : altura de banco (m).
    diametro_mm : diámetro de perforación (m).
    ks : espaciamiento / burden (típico 1,15 a 1,40).
    kt : taco / burden (típico 0,7 a 1,0).
    kj : subperforación / burden (típico 0,2 a 0,5).
    """
    if banco <= 0:
        raise ValueError("La altura de banco debe ser > 0 m")
    if ks <= 0 or kt <= 0 or kj < 0:
        raise ValueError("Los coeficientes de malla deben ser positivos")

    burden = burden_konya(diametro_mm, explosivo.densidad, roca.densidad)
    espaciamiento = ks * burden
    taco = kt * burden
    subperforacion = kj * burden

    longitud_hoyo = banco + subperforacion
    longitud_carga = longitud_hoyo - taco

    diametro_m = diametro_mm / 1000.0
    area_hoyo = math.pi * diametro_m ** 2 / 4.0
    carga_por_hoyo = explosivo.densidad * area_hoyo * longitud_carga
    densidad_lineal = explosivo.densidad * area_hoyo

    volumen_por_hoyo = burden * espaciamiento * banco
    factor_potencia = carga_por_hoyo / volumen_por_hoyo
    perforacion_especifica = longitud_hoyo / volumen_por_hoyo

    advertencias: List[str] = []

    if longitud_carga <= 0.5:
        advertencias.append(
            "La columna de carga queda muy corta (%.2f m): revisa taco y banco."
            % longitud_carga)
    relacion_banco = banco / burden
    if relacion_banco < 2.0:
        advertencias.append(
            "Banco/burden = %.1f (< 2): riesgo de sobrevoladura y proyección."
            % relacion_banco)
    if relacion_banco > 4.5:
        advertencias.append(
            "Banco/burden = %.1f (> 4,5): posible confinamiento pobre en el "
            "extremo superior del hoyo." % relacion_banco)
    if factor_potencia > 1.2:
        advertencias.append(
            "Factor de potencia alto (%.2f kg/m3): revisa burden o carga."
            % factor_potencia)
    if factor_potencia < 0.20:
        advertencias.append(
            "Factor de potencia bajo (%.2f kg/m3): puede no fragmentar bien."
            % factor_potencia)

    # Se guardan valores sin redondear: el redondeo es cosa de la presentación.
    return Diseno(
        burden=burden,
        espaciamiento=espaciamiento,
        taco=taco,
        subperforacion=subperforacion,
        longitud_hoyo=longitud_hoyo,
        longitud_carga=longitud_carga,
        carga_por_hoyo=carga_por_hoyo,
        volumen_por_hoyo=volumen_por_hoyo,
        factor_potencia=factor_potencia,
        perforacion_especifica=perforacion_especifica,
        densidad_lineal=densidad_lineal,
        advertencias=advertencias,
    )
