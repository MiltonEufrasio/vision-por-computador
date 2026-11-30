"""
Reto 1 - Figura 2: grafica "tamano de la matriz vs. tiempo".

Lee reto1_experimento_tamano.csv (generado por reto1_experimento_datos.py),
imprime el resumen por nivel (media y desviacion estandar), verifica el
crecimiento cuadratico O(N^2) con un ajuste log-log, y guarda la figura.

Uso:  python reto1_experimento_figura.py
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")  # quitar esta linea si se quiere ver la ventana con plt.show()
import matplotlib.pyplot as plt

ARCHIVO_DATOS = "reto1_experimento_tamano.csv"
ARCHIVO_FIGURA = "reto1_experimento_tamano.png"

# ------------------------------------------------------------------ lectura
datos = np.genfromtxt(ARCHIVO_DATOS, delimiter=",", names=True)
N_all = datos["N"].astype(int)
t_all = datos["tiempo_s"]

niveles = np.unique(N_all)
medias = np.array([t_all[N_all == n].mean() for n in niveles])
desvs = np.array([t_all[N_all == n].std(ddof=1) for n in niveles])
reps = np.array([(N_all == n).sum() for n in niveles])

# ------------------------------------------------------------ salida por consola
print("=" * 62)
print("  RETO 1 - RESUMEN DEL EXPERIMENTO (Figura 2)")
print("=" * 62)
print(f"Archivo de datos: {ARCHIVO_DATOS}  ({len(t_all)} corridas)")
print("-" * 62)
print(f"{'N':>6} | {'Repeticiones':>12} | {'Media (s)':>10} | {'Desv. est. (s)':>14}")
print("-" * 62)
for n, r, m, s in zip(niveles, reps, medias, desvs):
    print(f"{n:6d} | {r:12d} | {m:10.4f} | {s:14.4f}")
print("-" * 62)

# Ajuste log-log: t = c * N^k  ->  log t = log c + k log N.  k ~ 2 => O(N^2)
k, log_c = np.polyfit(np.log(niveles), np.log(medias), 1)
print(f"Ajuste log-log t = c * N^k:  k = {k:.3f}  (k = 2 corresponde a O(N^2))")

# Cociente entre niveles extremos: si t ~ N^2, deberia acercarse a (1000/100)^2 = 100
razon_t = medias[-1] / medias[0]
razon_n2 = (niveles[-1] / niveles[0]) ** 2
print(f"t(N={niveles[-1]}) / t(N={niveles[0]}) = {razon_t:.1f}  (referencia N^2: {razon_n2:.0f})")
print("=" * 62)

# ------------------------------------------------------------------ figura
fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
ax.errorbar(niveles, medias, yerr=desvs, fmt="o-", color="tab:blue",
            linewidth=1.8, markersize=7, capsize=4)
ax.set_xlabel("Tamano de la matriz N (N x N)")
ax.set_ylabel("Tiempo de ejecucion (s)")
ax.set_title("Efecto del tamano de la matriz sobre el tiempo\n"
             f"(proceso Python puro, {reps[0]} repeticiones por nivel)")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(ARCHIVO_FIGURA)
print(f"Figura guardada en '{ARCHIVO_FIGURA}'")
# plt.show()  # descomentar para verla en pantalla (y quitar matplotlib.use("Agg"))
