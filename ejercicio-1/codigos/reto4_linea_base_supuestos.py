"""
Reto 4 - Linea base de SSIM y verificacion de supuestos del ANOVA.

Misma ROI, mismo ruido (salt & pepper 4 %), mismos filtros manuales 3x3 y mismo
SSIM (skimage, data_range=255) que reto_4_anova.py, mas el filtro gaussiano
[[1,2,1],[2,4,2],[1,2,1]]/16 (informe). Anade:
  1) SSIM de la imagen ruidosa sin filtrar (linea base)
  2) Comparacion de cada filtro contra la linea base (pareada por replica)
  3) Shapiro-Wilk (residuos), Levene / Brown-Forsythe (varianzas)
  4) ANOVA clasico, ANOVA de Welch y Games-Howell, Kruskal-Wallis
  5) ANOVA en bloques (replica = bloque), porque los 4 filtros de cada replica
     se aplican a la MISMA imagen ruidosa.
"""
import itertools
import random
import sys

import cv2
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.oneway import anova_oneway
from skimage.metrics import structural_similarity as ssim

RUTA = sys.argv[1] if len(sys.argv) > 1 else "entorno_slam.jpg"
SEMILLA = int(sys.argv[2]) if len(sys.argv) > 2 else 42
REPLICAS = 10
FILTROS = ["media", "moda", "mediana", "gaussiana"]

random.seed(SEMILLA)
img_full = cv2.imread(RUTA, cv2.IMREAD_GRAYSCALE)
img_original = img_full[400:700, 600:900]
alto, ancho = img_original.shape
KG = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=float) / 16


def agregar_ruido_sp(imagen, prob=0.04):
    out = np.copy(imagen)
    for i in range(alto):
        for j in range(ancho):
            r = random.random()
            if r < prob / 2:
                out[i, j] = 0
            elif r > 1 - prob / 2:
                out[i, j] = 255
    return out


def filtro_manual(imagen, tipo):
    out = np.copy(imagen)
    for i in range(1, alto - 1):
        for j in range(1, ancho - 1):
            v = imagen[i - 1:i + 2, j - 1:j + 2]
            if tipo == "media":
                out[i, j] = np.mean(v)
            elif tipo == "moda":
                val, cnt = np.unique(v.flatten(), return_counts=True)
                out[i, j] = val[np.argmax(cnt)]
            elif tipo == "mediana":
                out[i, j] = np.median(v)
            elif tipo == "gaussiana":
                out[i, j] = np.sum(v * KG)
    return out


# ------------------------------------------------------------------ experimento
filas = []
for r in range(1, REPLICAS + 1):
    ruidosa = agregar_ruido_sp(img_original)
    filas.append((r, "ruidosa (sin filtrar)", ssim(img_original, ruidosa, data_range=255)))
    for f in FILTROS:
        filas.append((r, f, ssim(img_original, filtro_manual(ruidosa, f), data_range=255)))
df = pd.DataFrame(filas, columns=["replica", "filtro", "ssim"])
df.to_csv("reto4_ssim_replicas.csv", index=False)

print("=" * 66)
print(f"  RETO 4 - LINEA BASE Y SUPUESTOS  (semilla={SEMILLA}, {REPLICAS} replicas)")
print("=" * 66)
resumen = df.groupby("filtro", sort=False)["ssim"].agg(["mean", "var", "std"])
print(resumen.to_string(float_format=lambda x: f"{x:.6f}"))

# ---- 2) contra linea base (pareada)
print("\n--- Filtro vs. linea base (t pareada, Wilcoxon) ---")
base = df[df.filtro == "ruidosa (sin filtrar)"].sort_values("replica").ssim.values
for f in FILTROS:
    x = df[df.filtro == f].sort_values("replica").ssim.values
    t, p = stats.ttest_rel(x, base)
    w = stats.wilcoxon(x, base)
    print(f"{f:<10} dif. media vs base = {np.mean(x - base):+.4f} | t pareada p = {p:.2e} | Wilcoxon p = {w.pvalue:.4f}")

# ---- 3) supuestos (solo los 4 filtros)
d4 = df[df.filtro.isin(FILTROS)].copy()
grupos = [d4[d4.filtro == f].ssim.values for f in FILTROS]
modelo = smf.ols("ssim ~ C(filtro)", data=d4).fit()
print("\n--- Supuestos del ANOVA ---")
sw = stats.shapiro(modelo.resid)
print(f"Shapiro-Wilk sobre residuos (n={len(modelo.resid)}): W = {sw.statistic:.4f}, p = {sw.pvalue:.4g}")
for f, g in zip(FILTROS, grupos):
    print(f"   Shapiro {f:<10} p = {stats.shapiro(g).pvalue:.4f}")
lm = stats.levene(*grupos, center="mean")
lb = stats.levene(*grupos, center="median")
print(f"Levene (media)            : W = {lm.statistic:.3f}, p = {lm.pvalue:.4g}")
print(f"Brown-Forsythe (mediana)  : W = {lb.statistic:.3f}, p = {lb.pvalue:.4g}")
vmax, vmin = max(g.var(ddof=1) for g in grupos), min(g.var(ddof=1) for g in grupos)
print(f"Razon varianza max/min    : {vmax / vmin:.1f}")

# ---- 4) ANOVA clasico vs. robustos
print("\n--- Efecto del filtro ---")
F, p = stats.f_oneway(*grupos)
print(f"ANOVA clasico    : F = {F:.2f}, p = {p:.3g}")
w = anova_oneway(grupos, use_var="unequal", welch_correction=True)
print(f"ANOVA de Welch   : F = {w.statistic:.2f}, p = {w.pvalue:.3g}")
kw = stats.kruskal(*grupos)
print(f"Kruskal-Wallis   : H = {kw.statistic:.2f}, p = {kw.pvalue:.3g}")

print("\n--- Tukey HSD (supone varianzas iguales) ---")
print(pairwise_tukeyhsd(d4.ssim.values, d4.filtro.values, alpha=0.05))


def games_howell(datos, nombres):
    out = []
    for (i, a), (j, b) in itertools.combinations(list(enumerate(datos)), 2):
        na, nb = len(a), len(b)
        va, vb = a.var(ddof=1), b.var(ddof=1)
        dif = a.mean() - b.mean()
        se = np.sqrt(va / na + vb / nb)
        gl = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
        q = abs(dif) / se * np.sqrt(2)
        padj = stats.studentized_range.sf(q, len(datos), gl)
        out.append((nombres[i], nombres[j], dif, padj))
    return out


print("--- Games-Howell (robusto a varianzas desiguales) ---")
for a, b, dif, padj in games_howell(grupos, FILTROS):
    print(f"{a:<10} vs {b:<10} dif = {dif:+.4f} | p-adj = {padj:.4g}")

# ---- 5) bloques
print("\n--- ANOVA en bloques (replica = bloque) ---")
bl = smf.ols("ssim ~ C(filtro) + C(replica)", data=d4).fit()
print(sm.stats.anova_lm(bl, typ=2).to_string(float_format=lambda x: f"{x:.4g}"))
