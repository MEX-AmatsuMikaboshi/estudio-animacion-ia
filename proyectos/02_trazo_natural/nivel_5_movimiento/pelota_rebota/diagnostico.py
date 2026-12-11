"""Resume el examen y mide el juez y la naturalidad con los contornos de OpenSketch."""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from animar import FUENTE, Vista, dibujar_contorno, director, guardar, pose, silueta
from examen import GOLPES

import numpy as np
import torch
import trazo_juez as tj

sys.path.insert(0, str(AQUI.parents[1] / "nivel_4_3d" / "elipse_caja"))
import comun as cm

CPU = torch.device("cpu")
SEMILLAS = (27503, 27617, 27793)
EPOCAS, LOTE = 4, 128


def contornos(personas):
    bocetos = cm.cargar_opensketch(personas, con_etiquetas=True)
    return [[t for t, e in zip(b["trazos"], b["etiquetas"], strict=True) if e in cm.GRUPO_CONTORNO] for b in bocetos]


def lista(z, clave):
    p, i = z[clave + "_p"], z[clave + "_i"]
    return [p[a:b] for a, b in zip(i[:-1], i[1:], strict=True)]


def rasgos(trazos):
    # Misma normalización por trazo de juez_cpu.py del nivel 4.
    out = []
    for a in trazos:
        if len(a) >= 3:
            xy = a[:, :2] - a[:, :2].min(0)
            out.append(tj.rasgos_entrada(np.column_stack((xy / max(float(xy.max()), 1e-9), a[:, 2] - a[0, 2]))))
    return out


def nuevos_dibujos():
    taller, pincel = director.Taller(), director.Pincel()
    negativos = []
    for semilla in SEMILLAS:
        rng = np.random.default_rng(semilla)
        for v in "AB":
            for n in map(int, FUENTE):
                vista = Vista(float(rng.uniform(-180, 180)))
                pieza, radios, _ = pose(n, v)
                dibujo, _, _ = dibujar_contorno(taller, pincel, pieza, silueta(pieza.centro, radios, vista), semilla)
                negativos.extend(d["xy_t"] for d in dibujo if d["por_la_mano"])
        print(f"Semilla {semilla}: {len(negativos)} negativos acumulados", flush=True)
    return rasgos(negativos)


def entrenar(humanos):
    torch.manual_seed(27)
    rng = np.random.default_rng(27)
    mano = nuevos_dibujos()
    datos = humanos + mano
    y = np.r_[np.ones(len(humanos)), np.zeros(len(mano))].astype(np.float32)
    largos = np.array([min(len(d), tj.MAX_PASOS) for d in datos])
    red = tj.crear_red()
    optim = torch.optim.AdamW(red.parameters(), 2e-3, weight_decay=1e-4)
    perdida = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(len(mano) / len(humanos)))
    historial = []
    for epoca in range(1, EPOCAS + 1):
        orden = np.argsort(largos + rng.uniform(0, 8, len(largos)))
        lotes = [orden[i:i+LOTE] for i in range(0, len(orden), LOTE)]
        rng.shuffle(lotes)
        red.train()
        perdidas = []
        for i in lotes:
            x, largo = tj.lote(datos, i, rng, True)
            err = perdida(red(x, largo), torch.from_numpy(y[i]))
            optim.zero_grad()
            err.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.)
            optim.step()
            perdidas.append(err.item())
        for grupo in optim.param_groups:
            grupo["lr"] *= .85
        historial.append(dict(epoca=epoca, perdida=float(np.mean(perdidas))))
        print(historial[-1], flush=True)
    torch.save(red.state_dict(), AQUI / "juez_cpu.pt")
    guardar("juez_entrenamiento.json", dict(semillas=SEMILLAS, humanos=len(humanos), mano=len(mano), historial=historial))
    return red


def intervalos(filas):
    visibles = np.array([r["visibles"] > 0 for r in filas])
    cortes = np.flatnonzero(np.diff(np.r_[False, visibles, False]))
    # Incluye las dos exposiciones de cada dibujo, con numeración desde cero.
    return [[int(a * 2), int(b * 2 - 1)] for a, b in zip(cortes[::2], cortes[1::2], strict=True)]


def geometria(datos):
    a, b = [datos[v]["dibujos"] for v in "AB"]
    cambios = []
    for r, s in zip(a, b, strict=True):
        assert r["cuadro"] == s["cuadro"] and r["ojo"] == s["ojo"] and r["giro_rad"] == s["giro_rad"]
        cambios.append(abs(s["area_rel_focal"] / r["area_rel_focal"] - 1) * 100)
    variantes = {}
    for v, filas in zip("AB", (a, b), strict=True):
        pisos = [r["altura_inferior_D"] for r in filas]
        contactos = [r["cuadro"] for r in filas if r["contacto"]]
        muestras = sum(r["muestras"] for r in filas)
        desacuerdos = sum(r["desacuerdos"] for r in filas)
        variantes[v] = dict(error_centro_max_D=max(r["error_centro_D"] for r in filas),
                            error_volumen_rel_max=max(abs(r["volumen_relativo"] - 1) for r in filas),
                            error_forma_medio_pct=float(np.mean([r["forma_media_pct"] for r in filas])),
                            peor_error_medio_forma_pct=max(r["forma_media_pct"] for r in filas),
                            contactos=contactos, alturas_minima_D=min(pisos),
                            distancia_minima_fuera_contactos_D=min(h for h in pisos if h > 1e-9),
                            contacto_pasa=tuple(contactos) == GOLPES and min(pisos) >= -1e-9,
                            diferencia_tinta_piso_px=[r["diferencia_tinta_piso_px"] for r in filas if r["contacto"]],
                            video_pasa=datos[v]["video"]["pasa"], muestras=muestras, desacuerdos=desacuerdos,
                            cruces=sum(r["cruces"] for r in filas), marca_visible_en=intervalos(filas),
                            marca_diferencias_tinta=[r["cuadro"] for r in filas if (r["visibles"] > 0) != (r["pixeles_marca"] > 0)],
                            trazos=sum(r["trazos"] for r in filas), de_la_mano=sum(r["de_la_mano"] for r in filas))
    mayor = max(cambios)
    pasa = mayor <= 5 and all(v["error_centro_max_D"] <= .02 and v["error_volumen_rel_max"] <= 1e-9
                              and v["contacto_pasa"] and v["video_pasa"] and not v["desacuerdos"]
                              and not v["marca_diferencias_tinta"]
                              for v in variantes.values())
    return dict(deformacion_area_max_pct=mayor, cuadro_mayor_cambio=a[cambios.index(mayor)]["cuadro"],
                variantes=variantes, pruebas_automaticas_pasan=pasa)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--entrenar", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(5)
    referencia, control = contornos(cm.REFERENCIA), contornos(cm.CONTROL)
    ref = cm.RefOS(referencia)
    if args.entrenar:
        red = entrenar(rasgos([t for b in referencia for t in b]))
    else:
        red = tj.crear_red()
        red.load_state_dict(torch.load(AQUI / "juez_cpu.pt", weights_only=True, map_location=CPU))
    h = tj.predecir(red, rasgos([t for b in control for t in b]), CPU, tam=256)
    acierto_h = float(np.mean(h > .5))
    salida = dict(personas_entrenamiento=cm.REFERENCIA, personas_prueba=cm.CONTROL,
                  etiquetas_humanas=sorted(cm.GRUPO_CONTORNO), bocetos_referencia=len(referencia),
                  bocetos_control=len(control), juez_entrenamiento=json.loads((AQUI / "juez_entrenamiento.json").read_text(encoding="utf-8")),
                  naturalidad_control=cm.tn.calificar(control, ref, "OpenSketch control"), prueba={})
    for camara in ("fija", "orbita"):
        ruta = AQUI / f"mediciones_{camara}.json"
        if ruta.exists():
            datos = json.loads(ruta.read_text(encoding="utf-8"))["variantes"]
            medidas = geometria(datos)
            with np.load(AQUI / f"trazos_{camara}.npz") as juez, np.load(AQUI / f"movimiento_{camara}.npz") as movimiento:
                for v in "AB":
                    m = tj.predecir(red, rasgos(lista(juez, v)), CPU, tam=256)
                    acierto_m = float(np.mean(m <= .5))
                    medidas["variantes"][v].update(
                        juez=dict(humanos=len(h), mano=len(m), acierto_humanos=acierto_h, acierto_mano=acierto_m,
                                  exactitud_equilibrada=(acierto_h + acierto_m) / 2),
                        naturalidad=cm.tn.calificar([lista(movimiento, f"{v}{i}") for i in range(len(FUENTE))], ref, v))
            salida["prueba"][camara] = medidas
            for v, d in medidas["variantes"].items():
                print(camara, v, f"juez {d['juez']['exactitud_equilibrada']:.1%}; naturalidad {d['naturalidad']['total']}", flush=True)
    guardar("examen.json", salida)


if __name__ == "__main__":
    main()
