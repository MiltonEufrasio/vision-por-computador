# Ejercicio 1 - Guía 1: Visión por Computador Avanzada

Código que reproduce los resultados del artículo del Ejercicio 1 (Retos 1, 3 y 4; el Reto 2 se realizó en Excel).

## Estructura

```
ejercicio-1/
├── codigos/          # scripts de Python (este repositorio)
├── informe/          # artículo en LaTeX, figuras y referencias (se sube aparte)
└── requirements.txt
```

## Instalación

```bash
pip install -r requirements.txt
```

## Imagen de entrada

Los retos 3 y 4 usan `entorno_slam.jpg`, una **imagen sintética** (no es una escena real). Copie el archivo en la carpeta `codigos/` o pase su ruta como argumento donde el script lo admite.

## Scripts (`codigos/`)

| Script | Reto | Descripción |
|---|---|---|
| `reto_1.py` | 1 | Matriz 1000x1000 de ruido: estadísticos manuales vs. NumPy, CSV y mapa de ruido |
| `reto1_experimento_datos.py` | 1 | Experimento tamaño de matriz vs. tiempo (genera `reto1_experimento_tamano.csv`) |
| `reto1_experimento_figura.py` | 1 | Figura 2 a partir del CSV anterior, con ajuste log-log |
| `reto_3.py` | 3 | Medias y desviaciones por canal BGR en 6 ROI de 80x80 px |
| `reto_4.py` | 4 | Filtros de media, moda y mediana (manuales y OpenCV) sobre ruido salt & pepper |
| `reto_4_anova.py` | 4 | ANOVA y Tukey HSD con SSIM sobre 10 réplicas y tiempos manual vs. OpenCV |
| `reto4_linea_base_supuestos.py` | 4 | Línea base de SSIM, verificación de supuestos, Welch, Kruskal-Wallis, Games-Howell y ANOVA en bloques |

## Ejecución

```bash
cd codigos
python reto_1.py
python reto1_experimento_datos.py && python reto1_experimento_figura.py
python reto_3.py
python reto_4.py
python reto_4_anova.py
# argumentos: [ruta_imagen] [semilla]
python reto4_linea_base_supuestos.py ../informe/figuras/entorno_slam.jpg 42
```

`reto4_linea_base_supuestos.py` con semilla 42 reproduce las tablas del artículo (genera `reto4_ssim_replicas.csv`).
