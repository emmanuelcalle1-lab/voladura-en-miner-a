#!/usr/bin/env python3
"""Vectoriza el grabado a partir de la máscara de tinta.

Recorre las aristas unitarias entre píxel de tinta y píxel de papel: cada
arista es única, así que los lazos cierran siempre y el resultado es la
silueta exacta del dibujo, sin ambigüedad. Después simplifica y suaviza
para que no queden escalones de píxel.
"""
from __future__ import annotations

import numpy as np
from PIL import Image


def _lazos(ink: np.ndarray) -> list[list[tuple[float, float]]]:
    """Aristas dirigidas tinta→papel, encadenadas en lazos cerrados."""
    h, w = ink.shape
    m = np.pad(ink, 1, constant_values=False)

    salidas: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def une(u, v):
        salidas.setdefault(u, []).append(v)

    ys, xs = np.where(ink)
    for y, x in zip(ys.tolist(), xs.tolist()):
        p = (y + 1, x + 1)  # posición en la matriz con margen
        if not m[p[0] - 1, p[1]]:
            une((x, y), (x + 1, y))
        if not m[p[0], p[1] + 1]:
            une((x + 1, y), (x + 1, y + 1))
        if not m[p[0] + 1, p[1]]:
            une((x + 1, y + 1), (x, y + 1))
        if not m[p[0], p[1] - 1]:
            une((x, y + 1), (x, y))

    lazos = []
    for inicio in list(salidas):
        while salidas.get(inicio):
            lazo = [inicio]
            actual = inicio
            while True:
                siguientes = salidas.get(actual)
                if not siguientes:
                    break
                actual = siguientes.pop()
                lazo.append(actual)
                if actual == inicio:
                    break
            if len(lazo) > 3 and lazo[-1] == lazo[0]:
                lazos.append([(float(px), float(py)) for px, py in lazo])
    return lazos


def _dp(puntos, eps: float):
    if len(puntos) < 3:
        return puntos
    pila = [(0, len(puntos) - 1)]
    conservar = [False] * len(puntos)
    conservar[0] = conservar[-1] = True
    while pila:
        i, j = pila.pop()
        x1, y1 = puntos[i]
        x2, y2 = puntos[j]
        dx, dy = x2 - x1, y2 - y1
        norma = (dx * dx + dy * dy) ** 0.5
        mejor, dmax = -1, eps
        for k in range(i + 1, j):
            px, py = puntos[k]
            if norma < 1e-9:
                dist = ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
            else:
                dist = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / norma
            if dist > dmax:
                mejor, dmax = k, dist
        if mejor >= 0:
            conservar[mejor] = True
            pila.append((i, mejor))
            pila.append((mejor, j))
    return [p for p, c in zip(puntos, conservar) if c]


def _chaikin(puntos, vueltas: int = 2):
    """Redondea esquinas: corta cada arista al 25 % y al 75 %."""
    p = puntos[:-1] if puntos[0] == puntos[-1] else puntos
    for _ in range(vueltas):
        nuevo = []
        n = len(p)
        for i in range(n):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % n]
            nuevo.append((0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2))
            nuevo.append((0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2))
        p = nuevo
    return p + [p[0]]


def trazar(ruta_img, umbral: int = 150, eps: float = 0.75,
           suavizado: int = 2, eps_final: float = 0.18):
    """Devuelve (d_svg, ancho, alto) de la silueta vectorial de la tinta."""
    im = Image.open(ruta_img).convert("L")
    arr = np.asarray(im).astype(np.float64)

    ys, xs = np.where(arr < umbral)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    arr = arr[y0:y1, x0:x1]
    alto, ancho = arr.shape

    ink = arr < umbral
    partes = []
    for lazo in _lazos(ink):
        pts = _dp(lazo, eps)
        if len(pts) < 4:
            continue
        if suavizado:
            pts = _dp(_chaikin(pts, suavizado), eps_final)
        if len(pts) < 3:
            continue
        px, py = pts[0]
        partes.append(f"M{px:.2f},{py:.2f}" + "".join(
            f"L{a:.2f},{b:.2f}" for a, b in pts[1:]) + "Z")
    return "".join(partes), ancho, alto


if __name__ == "__main__":
    import sys
    d, w, h = trazar(sys.argv[1] if len(sys.argv) > 1 else "grabado-original.png")
    print(f"{w} x {h}   {len(d) // 1024} KB   {d.count('M')} lazos   {d.count('L')} puntos")
