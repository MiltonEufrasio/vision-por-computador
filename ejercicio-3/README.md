# Ejercicio 3 — Detección de objetos, métricas y tracking multiobjeto

Solución de los cuatro retos de la Guía Práctica 3 (Unidad 3) y de la práctica extracurricular del Colab 3:

1. **Del sliding window a YOLO:** IoU a mano y con código, NMS con tres umbrales, YOLOv8 con dos umbrales de confianza y comparación de DETR (Hugging Face), Faster R-CNN (Detectron2) y YOLOv8n en tiempo y detecciones.
2. **Métricas de detectores:** TP, FP y FN, Precision, Recall, F1, matriz de confusión, balance según el umbral de confianza, AP y mAP@[.5:.95].
3. **Tracking multiobjeto:** IoU Tracker, filtro de Kalman, SORT y DeepSORT; análisis de un cambio de identidad (ID switch), métricas con pseudo-ground truth (MOTA, IDF1) y costo computacional por cuadro.
4. **Síntesis y conexión con la tesis:** uso de detección y tracking para filtrar objetos dinámicos en SLAM visual-inercial.

Además se documentan dos hallazgos: la brecha de dominio del detector en escenas cenitales y la verificación visual de los ID switches sobre la secuencia TUM RGB-D fr3/walking_xyz.

## Contenido

| Carpeta / archivo | Descripción |
|---|---|
| `articulo_guia3.tex`, `articulo_guia3.pdf` | Artículo (plantilla IEEEtran; compilar con pdfLaTeX) |
| `notebooks/Colab0_Wheel_Detectron2.ipynb` | Compila Detectron2 una sola vez y guarda el *wheel* en Drive |
| `notebooks/Colab1_Deteccion.ipynb` | Reto 1, ejecutado |
| `notebooks/Colab2_Metricas.ipynb` | Reto 2, ejecutado |
| `notebooks/Colab3_Tracking.ipynb` | Reto 3 y práctica extracurricular, ejecutado |
| `scripts/video_propio_tracking.py` | Celda que aplica IoU Tracker, SORT y DeepSORT a cualquier video, arma la tabla de la sección 7 y busca candidatos a ID switch |
| `resultados/figuras/` | Figuras del artículo |

El artículo lee las figuras de `resultados/figuras/`, por lo que debe compilarse desde esta carpeta.

## Cómo ejecutar

Los notebooks son versiones optimizadas de los Colabs del curso; los cambios están marcados con `[OPT]`:

- **Detectron2:** `Colab0` lo compila una vez (unos 10–15 min) y guarda el *wheel* en `MyDrive/VPC_Guia3/wheels/torch-<versión>/`. Los Colabs 1 y 3 lo instalan desde allí en segundos y, si no existe o no corresponde a la versión de PyTorch, lo compilan.
- **Caché de detecciones (Colab 3):** cada cuadro pasa por Faster R-CNN una sola vez y las detecciones se guardan en Drive (`cache_detecciones.pkl`); las re-ejecuciones son idénticas y mucho más rápidas.
- **Celdas duplicadas:** cada cambio de parámetro que pide la guía (conf, `sigma_iou`, `R`) queda en una celda propia, para que el notebook muestre ambas salidas.

Fije la misma "Versión de entorno de ejecución" de Colab en todas las sesiones: el *wheel* solo sirve para la versión de PyTorch con la que se compiló.

**Hardware usado:** Colab 1 y 3 en GPU NVIDIA T4 (Colab); Colab 2 en CPU. Versiones: PyTorch 2.14.1 + CUDA 13.0, Detectron2 0.6.

## Datos

Los videos y conjuntos de datos no se incluyen en el repositorio; los notebooks los descargan de sus fuentes:

- **Videos del curso** (DronMoto, Bulerias, Noche, TBogota): desde los enlaces de Google Drive del profesor incluidos en los notebooks.
- **TUM RGB-D fr3/walking_xyz** ([Sturm et al., 2012](https://cvg.cit.tum.de/data/datasets/rgbd-dataset), CC BY 4.0): la celda de la práctica extracurricular la descarga y la convierte a mp4.
- **VisDrone-MOT** (sección 6.2, opcional): subconjunto de validación del [repositorio oficial](https://github.com/VisDrone/VisDrone-Dataset), empaquetado como `visdrone_seq.zip`.

Los notebooks ejecutados muestran algunos cuadros de estos videos como parte de sus salidas.
