# -*- coding: utf-8 -*-
"""Modelos de datos para el cálculo de voladuras (unidades SI).

Convenciones:
    longitudes en metros, masas en kg, densidades en kg/m3,
    resistencias en MPa, módulos en GPa, granulometría en cm.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Roca:
    """Propiedades de la roca necesarias para el modelo de fragmentación.

    rmd (Rock Mass Description), jps (espaciamiento de juntas) y
    jpa (ángulo de juntas) son los índices de Lilly (1986):

        rmd: 10 = friable/pulverulenta, 20 = en bloques, 50 = masiva
        jps: 10 = juntas < 0,1 m, 20 = 0,1 a 1 m, 50 = juntas > 1 m
        jpa: 20 = juntas saliendo del frente, 30 = perpendiculares,
             40 = paralelas al frente
    """

    nombre: str
    densidad: float                     # kg/m3
    resistencia_compresion: float       # MPa
    modulo_young: float                 # GPa
    rmd: float = 20.0
    jps: float = 20.0
    jpa: float = 30.0

    def __post_init__(self) -> None:
        if self.densidad <= 0:
            raise ValueError("La densidad de la roca debe ser > 0 kg/m3")
        if self.resistencia_compresion <= 0:
            raise ValueError("La resistencia a compresión debe ser > 0 MPa")
        if self.modulo_young <= 0:
            raise ValueError("El módulo de Young debe ser > 0 GPa")

    @property
    def gravedad_especifica(self) -> float:
        return self.densidad / 1000.0

    def indice_blastabilidad(self) -> float:
        """Índice de blastabilidad BI de Lilly (1986), adimensional."""
        jf = self.jps + self.jpa
        rdi = 25.0 * self.gravedad_especifica - 50.0
        if self.modulo_young < 50.0:
            hf = self.modulo_young / 3.0
        else:
            hf = self.resistencia_compresion / 10.0
        return 0.5 * (self.rmd + jf + rdi + hf)

    def factor_roca(self) -> float:
        """Factor de roca A de Kuz-Ram (Cunningham, 1983). Típico 6 a 13."""
        return 0.12 * self.indice_blastabilidad()


@dataclass(frozen=True)
class Explosivo:
    """Explosivo comercial.

    fuerza_relativa es la fuerza en peso (RWS) referida a ANFO:
    ANFO = 1,00; emulsión encartuchada ≈ 1,10 a 1,25; heavy ANFO ≈ 1,15.
    """

    nombre: str
    densidad: float                     # kg/m3
    fuerza_relativa: float = 1.0
    velocidad_detonacion: Optional[float] = None   # m/s, informativo

    def __post_init__(self) -> None:
        if self.densidad <= 0:
            raise ValueError("La densidad del explosivo debe ser > 0 kg/m3")
        if self.fuerza_relativa <= 0:
            raise ValueError("La fuerza relativa debe ser > 0")


@dataclass
class Diseno:
    """Resultado del diseño geométrico de la malla."""

    burden: float                    # m
    espaciamiento: float             # m
    taco: float                      # m
    subperforacion: float            # m
    longitud_hoyo: float             # m
    longitud_carga: float            # m
    carga_por_hoyo: float            # kg
    volumen_por_hoyo: float          # m3
    factor_potencia: float           # kg/m3
    perforacion_especifica: float    # m de perforación por m3
    densidad_lineal: float           # kg/m de carga
    advertencias: List[str] = field(default_factory=list)

    def como_dict(self) -> Dict[str, object]:
        d = self.__dict__.copy()
        return d


@dataclass
class Fragmentacion:
    """Resultado del modelo Kuz-Ram."""

    x50_cm: float
    uniformidad_n: float
    xc_cm: float                     # parámetro de escala de Rosin-Rammler
    p80_cm: float
    factor_roca: float
    carga_efectiva_kg: float
    advertencias: List[str] = field(default_factory=list)

    def pasa(self, tamano_cm: float) -> float:
        """Porcentaje que pasa por un tamiz dado (curva de Rosin-Rammler)."""
        if tamano_cm <= 0:
            return 0.0
        return 100.0 * (1.0 - _exp_neg((tamano_cm / self.xc_cm) ** self.uniformidad_n))

    def curva(self, bordes_cm: List[float]) -> List[tuple]:
        """[(borde_cm, % acumulado que pasa), ...]"""
        return [(b, round(self.pasa(b), 1)) for b in bordes_cm]


def _exp_neg(x: float) -> float:
    """exp(-x) robusto para x grande."""
    import math
    try:
        return math.exp(-x)
    except OverflowError:
        return 0.0
