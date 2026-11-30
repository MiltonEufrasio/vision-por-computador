"""
Reto 1 - Figura 2: datos del experimento "tamano de la matriz vs. tiempo".

Factor:     tamano de la matriz N  (matriz N x N)  -> N in {100, 300, 500, 800, 1000}
Respuesta:  tiempo de ejecucion (s) del proceso manual (Python puro):
            generar matriz + estadisticos manuales + guardar CSV.
Replicas:   5 por nivel.

Salida:     reto1_experimento_tamano.csv  (una fila por corrida: N, repeticion, tiempo_s)
            Este archivo es la entrada de reto1_experimento_figura.py

Uso:        python reto1_experimento_datos.py
"""
import csv
import math
import os
import random
import statistics
import time

# ---------------------------------------------------------------- parametros
TAMANOS = [100, 300, 500, 800, 1000]   # niveles del factor N
REPETICIONES = 5                        # replicas por nivel
SEMILLA = 42                            # reproducibilidad de los valores de la matriz
ARCHIVO_TEMPORAL = "_tmp_experimento.csv"
ARCHIVO_SALIDA = "reto1_experimento_tamano.csv"


# ------------------------------------------------- proceso manual (= reto_1.py)
def calcular_estadisticas(mat):
    """Minimo, maximo, media y desviacion estandar calculados a mano."""
    vector = [val for fila in mat for val in fila]
    n = len(vector)
    mini, maxi, suma = vector[0], vector[0], 0
    for v in vector:
        if v < mini:
            mini = v
        if v > maxi:
            maxi = v
        suma += v
    media = suma / n
    desv = math.sqrt(sum((v - media) ** 2 for v in vector) / n)
    return mini, maxi, media, desv, vector


def proceso_manual(n):
    """Ejecuta el proceso completo para una matriz n x n y devuelve el tiempo (s)."""
    t0 = time.perf_counter()
    matriz = [[random.randint(0, 255) for _ in range(n)] for _ in range(n)]
    _, _, _, _, vector = calcular_estadisticas(matriz)
    with open(ARCHIVO_TEMPORAL, "w", newline="") as f:
        csv.writer(f).writerow(vector)
    return time.perf_counter() - t0


# ------------------------------------------------------------------ experimento
def main():
    random.seed(SEMILLA)

    print("=" * 62)
    print("  RETO 1 - EXPERIMENTO: TAMANO DE LA MATRIZ vs. TIEMPO")
    print("=" * 62)
    print(f"Niveles de N : {TAMANOS}")
    print(f"Repeticiones : {REPETICIONES} por nivel  ({len(TAMANOS) * REPETICIONES} corridas)")
    print(f"Semilla      : {SEMILLA}")
    print("-" * 62)

    filas = []
    for n in TAMANOS:
        tiempos = []
        for rep in range(1, REPETICIONES + 1):
            t = proceso_manual(n)
            tiempos.append(t)
            filas.append((n, rep, t))
            print(f"N = {n:4d} | repeticion {rep} | tiempo = {t:8.4f} s")
        media = statistics.mean(tiempos)
        desv = statistics.stdev(tiempos)
        print(f"   -> N = {n:4d} | media = {media:.4f} s | desv. est. = {desv:.4f} s")
        print("-" * 62)

    if os.path.exists(ARCHIVO_TEMPORAL):
        os.remove(ARCHIVO_TEMPORAL)

    with open(ARCHIVO_SALIDA, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["N", "repeticion", "tiempo_s"])
        w.writerows((n, rep, f"{t:.6f}") for n, rep, t in filas)

    print(f"Datos guardados en '{ARCHIVO_SALIDA}' ({len(filas)} filas).")
    print("Siguiente paso: python reto1_experimento_figura.py")


if __name__ == "__main__":
    main()
