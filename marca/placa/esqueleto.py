#!/usr/bin/env python3
"""Convierte el grabado en líneas centrales vectoriales.

Cada trazo de tinta se reduce a una línea de un píxel de grosor (Zhang-Suen)
y esa línea se traza como polilínea, se simplifica y se suaviza. El
resultado se dibuja como trazo fino: no hay relleno, así que no hay masas
ni bordes de píxel, y a cualquier tamaño las líneas siguen siendo curvas.
"""
from __future__ import annotations

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

VECINDAD = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def esqueletonizar(ink: np.ndarray) -> np.ndarray:
    """Zhang-Suen: adelgaza hasta líneas de 1 píxel."""
    P = ink.copy()
    for _ in range(80):
        cambiado = False
        for paso in (0, 1):
            n = np.pad(P, 1)
            P2 = n[0:-2, 1:-1]
            P3 = n[0:-2, 2:]
            P4 = n[1:-1, 2:]
            P5 = n[2:, 2:]
            P6 = n[2:, 1:-1]
            P7 = n[2:, 0:-2]
            P8 = n[1:-1, 0:-2]
            P9 = n[0:-2, 0:-2]
            centro = n[1:-1, 1:-1]
            seq = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(s.astype(np.uint8) for s in seq)
            A = sum(((~seq[i]) & seq[(i + 1) % 8]).astype(np.uint8) for i in range(8))
            cond = centro & (B >= 2) & (B <= 6) & (A == 1)
            if paso == 0:
                cond &= ~(P2 & P4 & P6) & ~(P4 & P6 & P8)
            else:
                cond &= ~(P2 & P4 & P8) & ~(P2 & P6 & P8)
            if cond.any():
                P[cond] = False
                cambiado = True
        if not cambiado:
            break
    return P


def _polilineas(sk: np.ndarray) -> list[list[tuple[int, int]]]:
    """Recorre el esqueleto y devuelve polilíneas (sin repetir aristas)."""
    alto, ancho = sk.shape
    puntos = set(zip(*np.where(sk)))
    vecinos: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for (y, x) in puntos:
        v = []
        for dy, dx in VECINDAD:
            p = (y + dy, x + dx)
            if p in puntos:
                v.append(p)
        vecinos[(y, x)] = v

    usadas: set[tuple[tuple[int, int], tuple[int, int]]] = set()

    def libre(a, b):
        return (a, b) not in usadas and (b, a) not in usadas

    def marcar(a, b):
        usadas.add((a, b))
        usadas.add((b, a))

    # primero los extremos y cruces, luego los lazos que queden
    orden = [p for p in puntos if len(vecinos[p]) != 2] + list(puntos)
    lineas = []
    for s in orden:
        for n in vecinos[s]:
            if not libre(s, n):
                continue
            camino = [s]
            actual, siguiente = s, n
            while True:
                marcar(actual, siguiente)
                camino.append(siguiente)
                if siguiente == s:
                    break
                candidatos = [m for m in vecinos[siguiente] if libre(siguiente, m)]
                if not candidatos:
                    break
                actual, siguiente = siguiente, candidatos[0]
            if len(camino) >= 3:
                lineas.append(camino)
    return lineas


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


def _chaikin_abierto(puntos, vueltas: int = 2):
    """Suaviza una polilínea abierta conservando los extremos."""
    p = list(puntos)
    for _ in range(vueltas):
        if len(p) < 3:
            break
        nuevo = [p[0]]
        for i in range(len(p) - 1):
            x1, y1 = p[i]
            x2, y2 = p[i + 1]
            nuevo.append((0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2))
            nuevo.append((0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2))
        nuevo.append(p[-1])
        p = nuevo
    return p


# clases de grosor: se eligen por el ancho real del trazo en el original
CORTES = (3.0, 6.5)


def trazar(ruta_img, umbral: int = 150, eps: float = 0.9,
           suavizado: int = 2, minimo: float = 2.5):
    """Devuelve ({clase: d_svg}, ancho, alto, nº de trazos).

    La clase 0 son los trazos finos, la 1 los medios y la 2 los gruesos;
    así el dibujo conserva su jerarquía sin volver a rellenar nada.
    """
    im = Image.open(ruta_img).convert("L")
    arr = np.asarray(im).astype(np.float64)

    ys, xs = np.where(arr < umbral)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    arr = arr[y0:y1, x0:x1]
    alto, ancho = arr.shape

    ink = arr < umbral
    ancho_trazo = 2.0 * distance_transform_edt(ink)
    sk = esqueletonizar(ink)

    partes: dict[int, list[str]] = {0: [], 1: [], 2: []}
    n = 0
    for camino in _polilineas(sk):
        pts = [(float(x), float(y)) for y, x in camino]
        if len(pts) < 2:
            continue
        largo = sum(((pts[i + 1][0] - pts[i][0]) ** 2 +
                     (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5
                    for i in range(len(pts) - 1))
        if largo < minimo:
            continue
        pts = _dp(pts, eps)
        if suavizado:
            pts = _chaikin_abierto(pts, suavizado)
            pts = _dp(pts, eps * 0.25)
        if len(pts) < 2:
            continue
        xs_i = [int(round(x)) for x, _ in pts]
        ys_i = [int(round(y)) for _, y in pts]
        xs_i = np.clip(xs_i, 0, ancho - 1)
        ys_i = np.clip(ys_i, 0, alto - 1)
        w = float(ancho_trazo[ys_i, xs_i].mean())
        clase = 0 if w < CORTES[0] else (1 if w < CORTES[1] else 2)
        px, py = pts[0]
        partes[clase].append(f"M{px:.2f},{py:.2f}" + "".join(
            f"L{a:.2f},{b:.2f}" for a, b in pts[1:]))
        n += 1
    return {k: "".join(v) for k, v in partes.items()}, ancho, alto, n


if __name__ == "__main__":
    import sys
    partes, w, h, n = trazar(sys.argv[1] if len(sys.argv) > 1 else "grabado-original.png")
    total = sum(len(v) for v in partes.values())
    print(f"{w} x {h}   {total // 1024} KB   {n} trazos   {total and sum(v.count('L') for v in partes.values())} puntos")
    for k, v in partes.items():
        print(f"   clase {k}: {v.count('M')} trazos  {len(v)//1024} KB")
