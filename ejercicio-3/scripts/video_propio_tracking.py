# === Práctica extracurricular: pipeline completo sobre un VIDEO PROPIO ===
# Reutiliza lo ya definido en el notebook: detectar, IoUTracker, SORT, KalmanBoxTracker,
# correr_deepsort y construir_pseudo_gt. Genera (1) la tabla de la sección 7 sobre el video propio
# y (2) la evidencia visual de un ID switch (3 frames anotados: antes, durante y después).
# Nota: la columna "ID switches (pseudo-GT)" de motmetrics suele dar 0 porque el pseudo-GT se fragmenta
# igual que el tracker; por eso se agrega "Cambios de ID (heurística)".
import motmetrics as mm, pandas as pd

def _historial_iou(ruta, sigma=0.3):
    cap = cv2.VideoCapture(ruta); trk = IoUTracker(sigma_iou=sigma); h = []
    while True:
        ret, fr = cap.read()
        if not ret: break
        h.append({t["id"]: t["caja"] for t in trk.actualizar(detectar(fr, score_thresh=0.5))})
    cap.release(); return h

def _historial_sort(ruta):
    KalmanBoxTracker.contador_id = 0
    cap = cv2.VideoCapture(ruta); trk = SORT(max_age=8, min_hits=2, sigma_iou=0.3); h = []
    while True:
        ret, fr = cap.read()
        if not ret: break
        h.append({tid: caja for tid, caja in trk.actualizar(detectar(fr, score_thresh=0.5))})
    cap.release(); return h

def _acumulador(gt, hyp):
    acc = mm.MOTAccumulator(auto_id=True)
    for i in range(min(len(gt), len(hyp))):
        g, h = list(gt[i]), list(hyp[i])
        acc.update(g, h, mm.distances.iou_matrix([gt[i][k] for k in g], [hyp[i][k] for k in h], max_iou=0.7))
    return acc

def analizar_video_propio(ruta, nombre="video propio"):
    hist = {"IoU Tracker": _historial_iou(ruta),
            "SORT": _historial_sort(ruta),
            "DeepSORT": correr_deepsort(ruta)}
    gt = construir_pseudo_gt(ruta, score_thresh=0.8)
    modelo = {"IoU Tracker": "Ninguno",
              "SORT": "Kalman (vel. constante) + húngaro/IoU",
              "DeepSORT": "Kalman + apariencia (coseno) + húngaro"}
    mh = mm.metrics.create(); filas, accs = [], {}
    for k, h in hist.items():
        accs[k] = _acumulador(gt, h)
        r = mh.compute(accs[k], metrics=["mota", "motp", "idf1", "num_switches", "num_fragmentations"], name=k)
        filas.append({"Tracker": k, "Modelo de movimiento": modelo[k],
                      f"IDs totales — {nombre}": len({i for s in h for i in s}),
                      "MOTA (pseudo-GT)": round(float(r["mota"].iloc[0]), 3),
                      "IDF1 (pseudo-GT)": round(float(r["idf1"].iloc[0]), 3),
                      "ID switches (pseudo-GT)": int(r["num_switches"].iloc[0]),
                      "Fragmentaciones": int(r["num_fragmentations"].iloc[0]),
                      "Cambios de ID (heurística)": len(candidatos_id_switch(h))})
    print(f"{nombre}: {len(gt)} frames | objetos en el pseudo-GT: {len({i for s in gt for i in s})}")
    return pd.DataFrame(filas), hist, gt, accs

def candidatos_id_switch(hist, max_gap=15, factor=1.0):
    '''Un ID que deja de aparecer y otro que nace cerca (<= max_gap frames después, a una distancia
    proporcional al tamaño de la caja) se interpretan como el MISMO objeto que cambió de ID.
    No depende del pseudo-GT, que se fragmenta igual que el tracker cuando el detector pierde el objeto.'''
    ini, fin = {}, {}
    for f, snap in enumerate(hist):
        for tid, c in snap.items():
            ini.setdefault(tid, (f, c)); fin[tid] = (f, c)
    usados, cands = set(), []
    for viejo, (f_fin, c) in sorted(fin.items(), key=lambda kv: kv[1][0]):
        if f_fin >= len(hist) - 1:
            continue
        cx, cy, tam = c[0] + c[2] / 2, c[1] + c[3] / 2, max(c[2], c[3])
        mejor = None
        for nuevo, (f_ini, c2) in ini.items():
            if nuevo == viejo or nuevo in usados or not (f_fin < f_ini <= f_fin + max_gap):
                continue
            d = np.hypot(c2[0] + c2[2] / 2 - cx, c2[1] + c2[3] / 2 - cy)
            if d <= factor * tam * (1 + (f_ini - f_fin) / max_gap) and (mejor is None or d < mejor[-1]):
                mejor = (f_fin, f_ini, viejo, nuevo, round(float(d), 1))
        if mejor:
            usados.add(mejor[3]); cands.append(mejor)
    return sorted(cands)

def mostrar_id_switch(ruta, hist, tracker="SORT", n=0):
    '''3 frames anotados: último frame con el ID viejo, frame intermedio (oclusión) y primer frame con el ID nuevo.'''
    cands = candidatos_id_switch(hist[tracker])
    if not cands:
        print(f"{tracker}: no se encontraron cambios de ID. Pruebe otro tracker o un video con más cruces/oclusiones.")
        return []
    f_fin, f_ini, viejo, nuevo, d = cands[n]
    cuadros = [f_fin, (f_fin + f_ini) // 2, f_ini]
    titulos = [f"Frame {f_fin} — último con ID {viejo}", f"Frame {cuadros[1]} — durante", f"Frame {f_ini} — reaparece como ID {nuevo}"]
    cap = cv2.VideoCapture(ruta)
    fig, ax = plt.subplots(1, 3, figsize=(18, 6))
    for a, idx, tit in zip(ax, cuadros, titulos):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx); ok, fr = cap.read()
        if not ok: a.axis("off"); continue
        for tid, (x, y, w, h) in hist[tracker][idx].items():
            dest = tid in (viejo, nuevo)
            col = (0, 0, 255) if dest else (0, 200, 0)
            cv2.rectangle(fr, (int(x), int(y)), (int(x + w), int(y + h)), col, 4 if dest else 2)
            cv2.putText(fr, f"ID {tid}", (int(x), max(int(y) - 8, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.9, col, 2)
        a.imshow(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); a.set_title(tit); a.axis("off")
    cap.release()
    plt.suptitle(f"{tracker} — ID switch: el objeto pasa del ID {viejo} al ID {nuevo} "
                 f"(hueco de {f_ini - f_fin} frames, desplazamiento {d} px)", fontsize=13)
    plt.tight_layout(); plt.show()
    print(f"{tracker}: {len(cands)} cambios de ID candidatos → (último frame viejo, primer frame nuevo, ID viejo, ID nuevo, px):")
    for c in cands[:15]: print("  ", c)
    print("Use n=1, 2, ... para ver otros. Confírmelos a ojo: la regla es heurística.")
    return cands

# ---------------- USO ----------------
VIDEO_PROPIO = "mi_video.mp4"   # <-- suba su video al panel de archivos de Colab y escriba aquí su nombre
tabla_propia, hist_propio, gt_propio, accs_propio = analizar_video_propio(VIDEO_PROPIO, "video propio")
display(tabla_propia)
cambios = mostrar_id_switch(VIDEO_PROPIO, hist_propio, tracker="SORT")   # pruebe también tracker="DeepSORT"
