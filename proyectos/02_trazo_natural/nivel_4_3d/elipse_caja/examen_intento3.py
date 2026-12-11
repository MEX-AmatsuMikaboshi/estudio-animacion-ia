"""T15 · EXAMEN, INTENTO 3, del nivel 4a (la elipse y la caja). Criterio fijo en criterio.md (no se baja).
Cambia contra el intento 2 (examen_intento2.py): (a) la MANO v14 (herramientas/trazo_mano_v14.py: la v13 c2 que
siguió aprendiendo con los trazos de diseñador SIN borrar los puntos de hora repetida, al ritmo de la tableta);
(b) repasos del contorno MEDIDOS: comun.V2["prob_repaso"] = 0,85, porque medir_repasos.py da que el 45,8 % de los
trazos de contorno de un diseñador repasa uno anterior (3 px) y 0,458 / (1 − 0,458) ≈ 0,85 repasos por trazo.
Igual que el intento 2: planeador v2, hoja a ciegas justa (mismo recorte), semilla 1515 y semillas de mano 5000.
Variable de entorno MANO_PT (por omisión mano_v14_c2.pt).

Semilla del examen 1515: 24 elipses + 12 cajas de 1 punto + 12 de 2 puntos. Mano fija v13 c2 (mano_v13_c2.pt),
con las pausas y duraciones de diseñador. Semillas de la mano desde 5000 (5000 + 10000·i por dibujo; el desarrollo
usó 15 y 1500+i). Todo en el procesador (no usa la gráfica).

Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento2.py
Salida en examen_intento2/: examen.json, examen_hoja.png (guía gris + mano), examen_hoja_mano.png, y la prueba 5:
hoja_a_ciegas.png (24 dibujos mezclados sin rótulo), hoja_rotulada.png y clave.json.
"""
import json
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import comun as cm
from comun import e3, tn

SEMILLA = 1515
N_ELIPSES, N_CAJAS_1, N_CAJAS_2 = 24, 12, 12
SEMILLA_MANO = 5000
import os  # noqa: E402
PT = cm.CARPETA / os.environ.get("MANO_PT", "mano_v14_c3.pt")   # c3: la mejor en desarrollo (diagnostico_v14_*.json)
SALIDA = cm.CARPETA / "examen_intento3"
SALIDA.mkdir(exist_ok=True)
cm.usar_planeador_v2()
cm.V2["prob_repaso"] = 0.85        # [MEDIDO] con medir_repasos.py (ver arriba)
# umbrales de criterio.md [DECISIÓN DE DISEÑO]
U_FORMA_MEDIA, U_FORMA_PEOR = 0.02, 0.05
U_ARISTA = 2.0
U_FUGA, U_FUGA_FRAC = 5.0, 0.90
U_ELIPSE, U_ELIPSE_FRAC = 5.0, 0.90
U_NATURALIDAD = 80.0


def fuente(t):
    try:
        return ImageFont.truetype("arial.ttf", t)
    except OSError:
        return ImageFont.load_default()


def recorte_disenador(b, rng, intentos=200):
    """Una zona cuadrada de un boceto (diseñador del control o mano, con lado mayor = 1), pasada a píxeles de la
    celda. Se quedan los trazos con ≥ 70 % de sus puntos dentro; hacen falta ≥ 6 [DECISIÓN DE DISEÑO]."""
    tr, et = b["trazos"], b["etiquetas"]
    for _ in range(intentos):
        W = float(rng.uniform(0.35, 0.6))
        k = int(rng.integers(len(tr)))
        c = tr[k][int(rng.integers(len(tr[k]))), :2]
        lo = c - W / 2
        dentro = []
        for a, e in zip(tr, et):
            ok = np.all((a[:, :2] >= lo) & (a[:, :2] <= lo + W), axis=1)
            if ok.mean() >= 0.7:
                dentro.append((a, e))
        if len(dentro) < 6:
            continue
        esc = cm.CELDA * (1 - 2 * 0.12) / W
        out = []
        for a, e in dentro:
            tipo = "construccion" if e in cm.GRUPO_CONSTR else ("oculta" if e in cm.GRUPO_OCULTAS else "contorno")
            xy = (a[:, :2] - lo) * esc + cm.CELDA * 0.12
            out.append(dict(xy_t=np.column_stack([xy, a[:, 2] - a[0, 2]]), tipo=tipo, pausa_ms=0.0,
                            presion=e3.HABITOS["presion_construccion" if tipo == "construccion" else "presion_contorno"]))
        return out, dict(persona=b.get("persona", "mano"), tipo=b.get("tipo", ""), objeto=b.get("objeto", ""), vista=b.get("vista", ""), zona=[*lo.tolist(), W])
    return None, None


def hoja(dibujos, textos, nombre, cols=6):
    filas_h = int(np.ceil(len(dibujos) / cols))
    im = Image.new("RGB", (cm.CELDA * cols, (cm.CELDA + 20) * filas_h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for i, (dib, guia) in enumerate(dibujos):
        c = Image.new("RGB", (cm.CELDA, cm.CELDA), (255, 255, 255))
        dc = ImageDraw.Draw(c)
        if guia is not None:
            e3.pintar_guia(dc, guia)
        e3.pintar(dc, dib)
        x, y = (i % cols) * cm.CELDA, (i // cols) * (cm.CELDA + 20)
        im.paste(c, (x, y))
        d.rectangle([x, y, x + cm.CELDA - 1, y + cm.CELDA - 1], outline=(225, 225, 225))
        d.text((x + 4, y + cm.CELDA + 3), textos[i], fill=(80, 80, 80), font=fuente(12))
    im.save(SALIDA / nombre)


def main():
    t0 = time.time()
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ref = cm.RefOS([b["trazos"] for b in ref_b])
    ctl_b = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    nota_ctl = tn.calificar([b["trazos"] for b in ctl_b], ref, "control_disenadores")
    print("control (diseñadores):", nota_ctl["total"], flush=True)
    pausas = cm.usar_pausas_disenadores(ref)
    modelo_dur = cm.modelo_duracion(ref_b)

    rng = np.random.default_rng(SEMILLA)
    escenas = [cm.escena_elipse(rng) for _ in range(N_ELIPSES)] + \
              [cm.escena_caja(rng, 1) for _ in range(N_CAJAS_1)] + [cm.escena_caja(rng, 2) for _ in range(N_CAJAS_2)]
    dib = e3.Dibujante(semilla=SEMILLA_MANO)
    from trazo_mano_v14 import ManoV14
    dib.mano = ManoV14(ruta=PT)
    filas, hechos = [], []
    for i, esc in enumerate(escenas):
        dib.semilla = SEMILLA_MANO + 10000 * i
        r = cm.dibujar(esc, SEMILLA_MANO + i, dib, modelo_dur)
        f = dict(escena=esc, **cm.medir_forma(r), mano=dict(dib.ultimo))
        if esc["tipo"] == "caja":
            f["perspectiva"] = cm.medir_perspectiva(r)
        else:
            f["elipse"] = cm.medir_elipse(r)
        filas.append(f)
        hechos.append(r)
        print(i, esc["tipo"], round(f["dist_media_frac"] * 100, 2), "%", f.get("perspectiva", f.get("elipse")),
              flush=True)

    # ---------------- pruebas 1, 2 y 3
    formas = np.array([f["dist_media_frac"] for f in filas])
    p1 = dict(media=float(formas.mean()), peor=float(formas.max()), peor_dibujo=int(formas.argmax()),
              umbral_media=U_FORMA_MEDIA, umbral_peor=U_FORMA_PEOR)
    p1["estado"] = "APROBADA" if p1["media"] <= U_FORMA_MEDIA and p1["peor"] <= U_FORMA_PEOR else "FALLIDA"
    cajas = [f for f in filas if f["escena"]["tipo"] == "caja"]
    # 2a: ángulo medio de todas las aristas (promedio pesado por arista)
    tot = sum(f["perspectiva"]["angulo_arista_medio"] * f["perspectiva"]["n_aristas"] for f in cajas)
    n_ar = sum(f["perspectiva"]["n_aristas"] for f in cajas)
    p2a = dict(angulo_medio=tot / n_ar, n_aristas=n_ar,
               peor_caja=max(f["perspectiva"]["angulo_arista_medio"] for f in cajas), umbral=U_ARISTA)
    p2a["estado"] = "APROBADA" if p2a["angulo_medio"] <= U_ARISTA else "FALLIDA"
    fam = np.array([a for f in cajas for a in f["perspectiva"]["familias"]])
    p2b = dict(n_familias=int(len(fam)), frac_ok=float((fam <= U_FUGA).mean()), peor=float(fam.max()),
               mediana=float(np.median(fam)), umbral=U_FUGA, umbral_frac=U_FUGA_FRAC)
    p2b["estado"] = "APROBADA" if p2b["frac_ok"] >= U_FUGA_FRAC else "FALLIDA"
    el = np.array([f["elipse"]["diferencia"] for f in filas if f["escena"]["tipo"] == "elipse"])
    p2c = dict(n=int(len(el)), frac_ok=float((el <= U_ELIPSE).mean()), peor=float(el.max()),
               media=float(el.mean()), umbral=U_ELIPSE, umbral_frac=U_ELIPSE_FRAC)
    p2c["estado"] = "APROBADA" if p2c["frac_ok"] >= U_ELIPSE_FRAC else "FALLIDA"

    mano = [cm.normalizar(cm.a_tiempo(r["dibujo"])) for r in hechos]
    nota = tn.calificar(mano, ref, "mano_v13_examen")
    nota_el = tn.calificar(mano[:N_ELIPSES], ref, "mano_v13_examen_elipses")
    nota_cj = tn.calificar(mano[N_ELIPSES:], ref, "mano_v13_examen_cajas")
    p3 = dict(total=nota["total"], elipses=nota_el["total"], cajas=nota_cj["total"], control_humano=nota_ctl["total"],
              umbral=U_NATURALIDAD)
    p3["estado"] = "APROBADA" if p3["total"] >= U_NATURALIDAD else "FALLIDA"
    print("prueba 1", p1, "\nprueba 2a", p2a, "\nprueba 2b", p2b, "\nprueba 2c", p2c, "\nprueba 3", p3, flush=True)

    # ---------------- hojas del examen
    txt = [f"{i} {f['escena']['tipo']} forma {f['dist_media_frac'] * 100:.2f} %" for i, f in enumerate(filas)]
    hoja([(r["dibujo"], r["lineas"]) for r in hechos], txt, "examen_hoja.png", cols=8)
    hoja([(r["dibujo"], None) for r in hechos], txt, "examen_hoja_mano.png", cols=8)

    # ---------------- prueba 5 (parte 1): hoja a ciegas, 12 de la mano + 12 recortes de diseñadores del control
    rc = np.random.default_rng(SEMILLA + 5)
    idx_m = list(rc.choice(N_ELIPSES, 6, replace=False)) + list(N_ELIPSES + rc.choice(N_CAJAS_1 + N_CAJAS_2, 6,
                                                                                         replace=False))
    piezas = []
    for k in idx_m:     # la mano se recorta con la MISMA regla que los diseñadores
        r = hechos[int(k)]
        tr = cm.normalizar([d["xy_t"] for d in r["dibujo"]])
        et = [5 if d["tipo"] == "construccion" else (3 if d["tipo"] == "oculta" else 0) for d in r["dibujo"]]
        d_, info = recorte_disenador(dict(trazos=tr, etiquetas=et, tipo=filas[int(k)]["escena"]["tipo"]), rc)
        if d_ is None:
            print("no salió recorte de la mano", int(k))
            continue
        info["dibujo_examen"] = int(k)
        piezas.append(("mano", d_, info))
    orden_b = rc.permutation(len(ctl_b))
    j = 0
    while sum(p[0] == "disenador" for p in piezas) < 12 and j < len(orden_b):
        d_, info = recorte_disenador(ctl_b[int(orden_b[j])], rc)
        j += 1
        if d_ is not None:
            piezas.append(("disenador", d_, info))
    perm = rc.permutation(len(piezas))
    piezas = [piezas[int(k)] for k in perm]
    hoja([(p[1], None) for p in piezas], [str(i + 1) for i in range(len(piezas))], "hoja_a_ciegas.png", cols=6)
    hoja([(p[1], None) for p in piezas],
         [f"{i + 1} {'MANO' if p[0] == 'mano' else 'DISEÑADOR'} {p[2].get('tipo', p[2].get('persona', ''))}"
          for i, p in enumerate(piezas)], "hoja_rotulada.png", cols=6)
    clave = dict(_como="examen_intento3.py (semilla 1515 + 5)", nota="Recortes (mano y diseñadores) = zona cuadrada "
                 "de 35–60 % del dibujo con los trazos que caen ≥ 70 % dentro (≥ 6); mismo pintor.",
                 piezas=[dict(numero=i + 1, quien=p[0], **p[2]) for i, p in enumerate(piezas)])
    (SALIDA / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=1, default=float),
                                           encoding="utf-8")

    def corto(n):
        return dict(total=n["total"], por_rasgo={k: (v["nota"] if v else None) for k, v in n["por_rasgo"].items()},
                    medianas={k: ((v["mediana"], v["mediana_humana"]) if v else None) for k, v in n["por_rasgo"].items()})
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento3.py",
               _fecha=time.strftime("%Y-%m-%d %H:%M"), semilla=SEMILLA, semilla_mano=SEMILLA_MANO,
               mano="v14 (" + PT.name + ")", prob_repaso_medido="medir_repasos.json", planeador="v2", planeador_v2=cm.V2, pausas_planeador=pausas, modelo_duracion=modelo_dur,
               pruebas={"1_forma": p1, "2a_aristas": p2a, "2b_fugas": p2b, "2c_elipses": p2c, "3_naturalidad": p3,
                        "4_juez": dict(estado="aparte: juez_cpu.py --planeador v2 --mano v14 --prob-repaso 0.85 (juez_cpu_intento3*.json)"),
                        "5_hoja_a_ciegas": dict(estado="hoja hecha; revisión externa pendiente")},
               naturalidad=dict(todo=corto(nota), elipses=corto(nota_el), cajas=corto(nota_cj),
                                control=corto(nota_ctl)),
               dibujos=filas, segundos=round(time.time() - t0))
    (SALIDA / "examen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float),
                                            encoding="utf-8")
    print(f"listo en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
