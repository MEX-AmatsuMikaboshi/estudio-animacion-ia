"""T16 · EXAMEN (intento 1) del nivel 4b: la pelota con su cruz. Criterio fijo en criterio.md (no se baja).
30 pelotas (semilla 1616: 6 por dirección), mano v15 c3 desde la semilla 6000, planeador v2 con repasos 0,85.
Todo en el procesador.

Comando (desde proyectos/02_trazo_natural/nivel_4_3d/pelota/):
  python -I ../../nivel_2_figuras/cpu.py examen.py
Salida en examen/: examen.json, examen_hoja.png (guía gris + mano), examen_hoja_mano.png, hoja_a_ciegas.png,
hoja_rotulada.png y clave.json. La prueba 4 va aparte: juez_pelota.py.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pelota_comun as pc  # noqa: E402
from pelota_comun import cm, e3  # noqa: E402

sys.path.insert(0, str(pc.AQUI.parent / "elipse_caja"))
import examen_intento3 as ex  # noqa: E402  (solo para recorte_disenador y hoja: misma regla que T15)
from comun import tn  # noqa: E402

SEMILLA, SEMILLA_MANO = 1616, 6000
SALIDA = pc.AQUI / "examen"
SALIDA.mkdir(exist_ok=True)
ex.SALIDA = SALIDA
U_FORMA_MEDIA, U_FORMA_PEOR, U_ANG, U_FRAC, U_NAT = 0.02, 0.05, 5.0, 0.90, 80.0   # criterio.md


def frac_ok(v):
    v = np.asarray(v, float)
    return float(np.mean(np.nan_to_num(v, nan=999) <= U_ANG))


def hoja_recortes(hechos, ctl_b, pintor, salida, semilla):
    # prueba 5: hoja a ciegas (12 recortes de la mano + 12 de diseñadores del control), misma regla que T15
    rc = np.random.default_rng(semilla)
    piezas = []
    for k in rc.choice(len(hechos), 12, replace=False):
        r = hechos[int(k)]
        tr = cm.normalizar([d["xy_t"] for d in r["dibujo"]])
        et = [5 if d["tipo"] == "construccion" else 0 for d in r["dibujo"]]
        d_, info = ex.recorte_disenador(dict(trazos=tr, etiquetas=et, tipo="pelota"), rc)
        if d_ is None:
            print("no salió recorte de la mano", int(k))
            continue
        info["dibujo_examen"] = int(k)
        piezas.append(("mano", d_, info))
    orden_b, j = rc.permutation(len(ctl_b)), 0
    while sum(p[0] == "disenador" for p in piezas) < 12 and j < len(orden_b):
        d_, info = ex.recorte_disenador(ctl_b[int(orden_b[j])], rc)
        j += 1
        if d_ is not None:
            piezas.append(("disenador", d_, info))
    piezas = [piezas[int(k)] for k in rc.permutation(len(piezas))]
    pintor([(p[1], None) for p in piezas], [str(i + 1) for i in range(len(piezas))], "hoja_a_ciegas.png", cols=6)
    pintor([(p[1], None) for p in piezas], [f"{i + 1} {'MANO' if p[0] == 'mano' else 'DISEÑADOR'}"
                                             for i, p in enumerate(piezas)], "hoja_rotulada.png", cols=6)
    (salida / "clave.json").write_text(json.dumps(dict(
        _como="examen.py (semilla 1616 + 5)", piezas=[dict(numero=i + 1, quien=p[0], **p[2])
                                                       for i, p in enumerate(piezas)]),
        ensure_ascii=False, indent=1, default=float), encoding="utf-8")



def main(salida=SALIDA, hoja_ciega=hoja_recortes, dibujante=None,
         variante="v2, prob_repaso 0,85", comando="python -I ../../nivel_2_figuras/cpu.py examen.py (desde nivel_4_3d/pelota/)",
         juez="juez_pelota.py"):
    ex.SALIDA = salida
    t0 = time.time()
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ctl_b = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    ref, pausas, md = pc.preparar(ref_b)
    nota_ctl = tn.calificar([b["trazos"] for b in ctl_b], ref, "control_disenadores")
    escenas = pc.escenas_examen(np.random.default_rng(SEMILLA))
    hechos, dib = pc.dibujar_lista(escenas, SEMILLA_MANO, md, dibujante)
    filas = []
    for i, (esc, r) in enumerate(zip(escenas, hechos)):
        f = dict(escena=esc, **cm.medir_forma(r), cruz=pc.medir_cruz(r))
        filas.append(f)
        c = f["cruz"]
        print(i, esc["direccion"], f"forma {f['dist_media_frac'] * 100:.2f} %",
              f"ecuador {c['ecuador']['diferencia']:.1f}° meridiano {c['meridiano']['diferencia']:.1f}° "
              f"eje {c['eje']['angulo']:.1f}°", flush=True)

    formas = np.array([f["dist_media_frac"] for f in filas])
    p1 = dict(media=float(formas.mean()), peor=float(formas.max()), peor_dibujo=int(formas.argmax()))
    p1["estado"] = "APROBADA" if p1["media"] <= U_FORMA_MEDIA and p1["peor"] <= U_FORMA_PEOR else "FALLIDA"
    pr = {}
    for clave, nombre, campo in [("2a_ecuador_pitch", "ecuador", "diferencia"),
                                 ("2b_meridiano_yaw", "meridiano", "diferencia"), ("2c_eje", "eje", "angulo")]:
        v = [f["cruz"][nombre][campo] for f in filas]
        p = dict(frac_ok=frac_ok(v), media=float(np.nanmean(v)), peor=float(np.nanmax(v)), umbral=U_ANG,
                 umbral_frac=U_FRAC)
        p["estado"] = "APROBADA" if p["frac_ok"] >= U_FRAC else "FALLIDA"
        pr[clave] = p
    mano = [cm.normalizar(cm.a_tiempo(r["dibujo"])) for r in hechos]
    nota = tn.calificar(mano, ref, "mano_v15_pelota")
    p3 = dict(total=nota["total"], control_humano=nota_ctl["total"], umbral=U_NAT)
    p3["estado"] = "APROBADA" if p3["total"] >= U_NAT else "FALLIDA"
    print("prueba 1", p1, *[f"\nprueba {k} {v}" for k, v in pr.items()], "\nprueba 3", p3, flush=True)

    txt = [f"{i} {f['escena']['direccion']} {f['dist_media_frac'] * 100:.2f} %" for i, f in enumerate(filas)]
    ex.hoja([(r["dibujo"], r["lineas"]) for r in hechos], txt, "examen_hoja.png", cols=6)
    ex.hoja([(r["dibujo"], None) for r in hechos], txt, "examen_hoja_mano.png", cols=6)

    hoja_ciega(hechos, ctl_b, ex.hoja, salida, SEMILLA + 5)

    out = dict(_como=comando,
               _fecha=time.strftime("%Y-%m-%d %H:%M"), semilla=SEMILLA, semilla_mano=SEMILLA_MANO,
               mano="v15 c3 (" + pc.PT_MANO.name + ")", planeador=variante, pausas_planeador=pausas,
               pruebas={"1_forma": p1, **pr, "3_naturalidad": p3,
                        "4_juez": dict(estado="NO EJECUTADA en este comando", programa=juez),
                        "5_hoja_a_ciegas": dict(estado="hoja hecha; consultar RESULTADO.md")},
               naturalidad=dict(total=nota["total"], por_rasgo={k: (v["nota"] if v else None)
                                                                for k, v in nota["por_rasgo"].items()}),
               mano_info=dib.ultimo, dibujos=filas, segundos=round(time.time() - t0))
    (salida / "examen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(f"listo en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
