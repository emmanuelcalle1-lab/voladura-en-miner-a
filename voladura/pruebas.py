# -*- coding: utf-8 -*-
"""Pruebas del paquete voladura (sin dependencias externas).

Ejecutar:
    python3 voladura/pruebas.py
"""

import json
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voladura import (Explosivo, Roca, burden_konya, carga_maxima,  # noqa: E402
                      clasificar, disenar_malla, distancia_minima, kuz_ram,
                      ppv, tabla_granulometrica)
from voladura.cli import _informe, _presets  # noqa: E402

_fallos = []


def revisar(nombre, condicion, detalle=""):
    if condicion:
        print("  ok   %s" % nombre)
    else:
        print("  FALLA %s %s" % (nombre, detalle))
        _fallos.append(nombre)


def cerca(a, b, tol):
    return abs(a - b) <= tol


def main():
    print("1. Factor de roca (Lilly)")
    roca = Roca("Pórfido andesítico", 2650, 120, 40, rmd=20, jps=20, jpa=30)
    # RDI = 25*2,65 - 50 = 16,25 ; HF = 40/3 = 13,333 ; JF = 50
    esperado_bi = 0.5 * (20 + 50 + 16.25 + 40 / 3.0)
    revisar("índice de blastabilidad",
            cerca(roca.indice_blastabilidad(), esperado_bi, 1e-9),
            "%.4f vs %.4f" % (roca.indice_blastabilidad(), esperado_bi))
    revisar("factor de roca A = 0,12*BI",
            cerca(roca.factor_roca(), 0.12 * esperado_bi, 1e-9))

    print("2. Burden de Konya (cálculo a mano)")
    # B(pies) = 3,15 * 4,52756 * (1,2/2,65)^(1/3) = 10,958 pies = 3,340 m
    b = burden_konya(115, 1200, 2650)
    revisar("burden 115 mm / emulsión 1,20 / roca 2,65",
            cerca(b, 3.34, 0.02), "obtenido %.3f m" % b)

    print("3. Geometría y carga de la malla")
    explosivo = Explosivo("Emulsión a granel", 1250, 1.20, 5200)
    dis = disenar_malla(roca, explosivo, banco=10.0, diametro_mm=115)
    area = math.pi * 0.115 ** 2 / 4.0
    revisar("espaciamiento = 1,25 B",
            cerca(dis.espaciamiento, 1.25 * dis.burden, 0.011))
    revisar("taco = 0,70 B", cerca(dis.taco, 0.70 * dis.burden, 0.011))
    revisar("longitud de carga",
            cerca(dis.longitud_carga, 10.0 + dis.subperforacion - dis.taco, 0.011))
    revisar("carga por hoyo = rho*area*Lc",
            cerca(dis.carga_por_hoyo, 1250 * area * dis.longitud_carga, 1e-6),
            "obtenido %.2f kg" % dis.carga_por_hoyo)
    revisar("volumen por hoyo = B*S*H",
            cerca(dis.volumen_por_hoyo, dis.burden * dis.espaciamiento * 10.0, 1e-6))
    revisar("factor de potencia coherente",
            cerca(dis.factor_potencia, dis.carga_por_hoyo / dis.volumen_por_hoyo, 1e-3))

    print("4. Fragmentación Kuz-Ram")
    frag = kuz_ram(roca, explosivo, dis)
    revisar("x50 positivo y finito", 0 < frag.x50_cm < 200, "x50=%.1f" % frag.x50_cm)
    revisar("P80 > x50", frag.p80_cm > frag.x50_cm,
            "P80=%.1f x50=%.1f" % (frag.p80_cm, frag.x50_cm))
    revisar("pasa(x50) = 50 %", cerca(frag.pasa(frag.x50_cm), 50.0, 0.2),
            "obtenido %.2f %%" % frag.pasa(frag.x50_cm))
    revisar("pasa(P80) = 80 %", cerca(frag.pasa(frag.p80_cm), 80.0, 0.2),
            "obtenido %.2f %%" % frag.pasa(frag.p80_cm))
    revisar("uniformidad dentro de límites", 0.69 <= frag.uniformidad_n <= 2.51,
            "n=%.2f" % frag.uniformidad_n)
    curva = frag.curva([1, 5, 10, 20, 50, 100])
    valores = [v for _, v in curva]
    revisar("curva monótona creciente",
            all(valores[i] <= valores[i + 1] for i in range(len(valores) - 1)))
    revisar("curva llega a 100 % en 200 cm",
            frag.pasa(200) > 99.0, "%.2f %%" % frag.pasa(200))

    print("5. Tabla granulométrica")
    tabla = tabla_granulometrica(frag, [1, 5, 10, 20, 50])
    suma = sum(f["retenido_%"] for f in tabla)
    revisar("los retenidos suman 100 %", cerca(suma, 100.0, 0.2),
            "suma %.1f" % suma)
    revisar("la tabla termina en 100 %", tabla[-1]["pasa_%"] == 100.0,
            "último %.1f %%" % tabla[-1]["pasa_%"])

    print("6. Vibración: ley de atenuación")
    v100 = ppv(100, 40)
    v200 = ppv(200, 40)
    v_carga_doble = ppv(100, 80)
    revisar("PPV disminuye con la distancia", v200 < v100,
            "%.1f vs %.1f" % (v200, v100))
    revisar("PPV aumenta con la carga", v_carga_doble > v100)
    # Comprobado por la vía imperial: D=328,08 pie, W=88,18 lb,
    # v = 160,8*(34,94)^-1,52 = 0,725 pulg/s = 18,4 mm/s
    revisar("PPV conocido (USBM): 100 m / 40 kg ≈ 18,4 mm/s",
            cerca(v100, 18.4, 0.1), "obtenido %.2f mm/s" % v100)
    q_max = carga_maxima(300, 12.7)
    revisar("ida y vuelta carga máxima",
            cerca(ppv(300, q_max), 12.7, 0.05),
            "obtenido %.2f mm/s" % ppv(300, q_max))
    d_min = distancia_minima(80, 12.7)
    revisar("ida y vuelta distancia mínima",
            cerca(ppv(d_min, 80), 12.7, 0.05),
            "obtenido %.2f mm/s" % ppv(d_min, 80))
    revisar("umbral vivienda 12,7 mm/s",
            clasificar(10)[0] == "bajo" and clasificar(20)[0] == "moderado"
            and clasificar(40)[0] == "alto" and clasificar(80)[0] == "muy alto")

    print("7. Validación de errores")
    for nombre, fn in (
        ("distancia negativa", lambda: ppv(-1, 10)),
        ("carga cero", lambda: ppv(100, 0)),
        ("densidad de roca inválida", lambda: Roca("x", 0, 100, 30)),
        ("banco cero", lambda: disenar_malla(roca, explosivo, 0, 115)),
        ("diámetro cero", lambda: burden_konya(0, 1200, 2650)),
    ):
        try:
            fn()
            revisar("rechaza " + nombre, False)
        except ValueError:
            revisar("rechaza " + nombre, True)

    print("8. Informe completo y JSON")
    presets = _presets()
    revisar("tres presets disponibles", len(presets) == 3)
    for nombre, preset in presets.items():
        inf = _informe(preset, 300.0, 12.7, 1, [1, 5, 10, 20, 50])
        try:
            json.dumps(inf)
            ok = True
        except TypeError:
            ok = False
        revisar("informe '%s' serializable" % nombre, ok)
        revisar("informe '%s' con x50 plausible" % nombre,
                1.0 < inf["fragmentacion"]["x50_cm"] < 120.0,
                "x50=%.1f" % inf["fragmentacion"]["x50_cm"])
        revisar("informe '%s' con factor de potencia plausible" % nombre,
                0.15 < inf["malla"]["factor_potencia"] < 1.3,
                "FP=%.2f" % inf["malla"]["factor_potencia"])

    print()
    if _fallos:
        print("RESULTADO: %d prueba(s) fallida(s): %s"
              % (len(_fallos), ", ".join(_fallos)))
        return 1
    print("RESULTADO: todas las pruebas pasaron")
    return 0


if __name__ == "__main__":
    sys.exit(main())
