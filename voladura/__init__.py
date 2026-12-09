# -*- coding: utf-8 -*-
"""Cálculo de voladuras: diseño de malla, fragmentación (Kuz-Ram) y vibración.

Este paquete es un MODELO PREDICTIVO EMPÍRICO, no una simulación numérica.
Los resultados son estimaciones de ingeniería que deben calibrarse con datos
del sitio (sismógrafo, tamizaje de la pila, fotografía de fragmentos).
"""

from .modelos import Diseno, Explosivo, Fragmentacion, Roca
from .diseno import burden_konya, disenar_malla
from .fragmentacion import kuz_ram, tabla_granulometrica
from .vibracion import (carga_maxima, clasificar, distancia_escalada,
                        distancia_minima, ppv, tabla_distancias)

__all__ = [
    "Roca", "Explosivo", "Diseno", "Fragmentacion",
    "burden_konya", "disenar_malla",
    "kuz_ram", "tabla_granulometrica",
    "ppv", "distancia_escalada", "carga_maxima", "distancia_minima",
    "clasificar", "tabla_distancias",
]

__version__ = "1.0.0"
