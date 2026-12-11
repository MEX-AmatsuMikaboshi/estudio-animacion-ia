"""Mide la naturalidad, entrena el juez de T28 en CPU y arma su hoja a ciegas."""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rodar import AQUI, FUENTE, contorno, director, escena, guardar, pose, vista_de

import numpy as np
import torch
import trazo_datos
import trazo_hoja

sys.path.insert(0, str(AQUI.parent / "pelota_rebota"))
from diagnostico import CPU, EPOCAS, LOTE, cm, contornos, rasgos, tj

SEMILLAS = (28193, 28231)


def negativos(taller):
    pincel = director.Pincel()
    piezas, _ = escena(taller)
    out = []
    for semilla in SEMILLAS:
        rng = np.random.default_rng(semilla)
        for n in FUENTE:
            fig, _ = pose(n)
            vista, _ = vista_de(fig, float(rng.uniform(0., 360.)))
            _, dibujo, _ = contorno(taller, pincel, piezas, vista, semilla)
            out.extend(d["xy_t"] for d in dibujo if d["por_la_mano"])
        print(f"Semilla {semilla}: {len(out)} trazos de entrenamiento acumulados", flush=True)
    return rasgos(out)


def entrenar(humanos):
    mano = negativos(director.Taller())
    torch.manual_seed(28)
    rng = np.random.default_rng(28)
    datos = humanos + mano
    etiquetas = np.r_[np.ones(len(humanos)), np.zeros(len(mano))].astype(np.float32)
    largos = np.array([min(len(d), tj.MAX_PASOS) for d in datos])
    red = tj.crear_red()
    optim = torch.optim.AdamW(red.parameters(), 2e-3, weight_decay=1e-4)
    perdida = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(len(mano) / len(humanos)))
    historial = []
    for epoca in range(1, EPOCAS + 1):
        orden = np.argsort(largos + rng.uniform(0, 8, len(largos)))
        lotes = [orden[i:i + LOTE] for i in range(0, len(orden), LOTE)]
        rng.shuffle(lotes)
        red.train()
        perdidas = []
        for i in lotes:
            x, largo = tj.lote(datos, i, rng, True)
            err = perdida(red(x, largo), torch.from_numpy(etiquetas[i]))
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


def cargar_dibujos(camara):
    with np.load(AQUI / f"trazos_{camara}.npz") as z:
        p, t, d = z["puntos"], z["trazos"], z["dibujos"]
    trazos = [p[a:b] for a, b in zip(t[:-1], t[1:], strict=True)]
    return [trazos[a:b] for a, b in zip(d[:-1], d[1:], strict=True)]


def orientar(trazo, angulo):
    xy = trazo[:, :2] - trazo[0, :2]
    cuerda = xy[-1]
    largo = np.linalg.norm(cuerda)
    if len(xy) < 5 or largo <= .15:
        return None
    eje = cuerda / largo
    alineado = xy @ np.column_stack((eje, [-eje[1], eje[0]])) / largo
    recorrido = np.linalg.norm(np.diff(alineado, axis=0), axis=1).sum()
    if recorrido > 1.16 or np.abs(alineado[:, 1]).max() > .08:
        return None
    c, s = np.cos(angulo), np.sin(angulo)
    return np.column_stack((alineado @ [[c, s], [-s, c]], trazo[:, 2]))


def hoja_a_ciegas(dibujos):
    """Cada par comparte orientación y se dibuja con la misma tinta y escala."""
    rng = np.random.default_rng(28159)
    candidatos = [(i, j, trazo) for i, d in enumerate(dibujos) for j, trazo in enumerate(d)]
    largos_mano, largos_hum, escogidos = [], [], []
    usados = set()
    for k in rng.permutation(len(candidatos)):
        i, j, trazo = candidatos[k]
        if i not in usados and orientar(trazo, 0.) is not None:
            largos_mano.append((trazo, dict(origen="Mano", cuadro=FUENTE[i], trazo=j)))
            usados.add(i)
        if len(largos_mano) == 12:
            break
    cuadrados = trazo_datos.Conjunto("square")
    usados.clear()
    for k in rng.choice(cuadrados.n_trazos, min(cuadrados.n_trazos, 4000), replace=False):
        trazo = cuadrados.trazo(int(k))
        d = int(cuadrados.trazo_dibujo[k])
        if d not in usados and orientar(trazo, 0.) is not None:
            largos_hum.append((trazo, dict(origen="Quick, Draw!", categoria="square", trazo=int(k), dibujo=d)))
            usados.add(d)
        if len(largos_hum) == 12:
            break
    if len(largos_mano) != 12 or len(largos_hum) != 12:
        raise RuntimeError("Faltan trazos casi rectos para la hoja a ciegas.")
    for par in zip(largos_mano, largos_hum, strict=True):
        angulo = float(rng.uniform(-.72, .72))
        escogidos.extend((orientar(t, angulo), datos) for t, datos in par)
    mezcla = [escogidos[k] for k in rng.permutation(len(escogidos))]
    dibujos = [[t] for t, _ in mezcla]
    clave = [dict(celda=i, **datos) for i, (_, datos) in enumerate(mezcla, start=1)]
    trazo_hoja.hoja(dibujos, AQUI / "hoja_a_ciegas.png", columnas=6, tam=166, punto_inicio=False)
    trazo_hoja.hoja(dibujos, AQUI / "hoja_rotulada.png", columnas=6, tam=166, punto_inicio=False,
                     rotulos=[f"{d['celda']:02}   {d['origen']}" for d in clave],
                     titulo="Trazos de Quick, Draw! (Google Creative Lab, CC BY 4.0) y de la mano de T28")
    guardar("clave.json", clave)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--entrenar", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(5)
    referencia, control = contornos(cm.REFERENCIA), contornos(cm.CONTROL)
    ref = cm.RefOS(referencia)
    if args.entrenar:
        red = entrenar(rasgos([t for d in referencia for t in d]))
    else:
        red = tj.crear_red()
        red.load_state_dict(torch.load(AQUI / "juez_cpu.pt", map_location=CPU, weights_only=True))
    h = tj.predecir(red, rasgos([t for d in control for t in d]), CPU, tam=256)
    acierto_h = float(np.mean(h > .5))
    informe = dict(personas_entrenamiento=cm.REFERENCIA, personas_prueba=cm.CONTROL,
                   etiquetas_humanas=sorted(cm.GRUPO_CONTORNO),
                   entrenamiento=json.loads((AQUI / "juez_entrenamiento.json").read_text(encoding="utf-8")),
                   naturalidad_control=cm.tn.calificar(control, ref, "OpenSketch control"), tomas={})
    for camara in ("fija", "orbita"):
        dibujos = cargar_dibujos(camara)
        m = tj.predecir(red, rasgos([t for d in dibujos for t in d]), CPU, tam=256)
        acierto_m = float(np.mean(m <= .5))
        nota = cm.tn.calificar(dibujos, ref, camara)
        geometria = json.loads((AQUI / f"mediciones_{camara}.json").read_text(encoding="utf-8"))["resumen"]
        informe["tomas"][camara] = dict(naturalidad=nota, geometria=geometria,
             juez=dict(humanos=len(h), mano=len(m), acierto_humanos=acierto_h, acierto_mano=acierto_m,
                       exactitud_equilibrada=(acierto_h + acierto_m) / 2))
        print(f"{camara}: juez {(acierto_h + acierto_m) / 2:.1%}; naturalidad {nota['total']}", flush=True)
        if camara == "fija":
            hoja_a_ciegas(dibujos)
    guardar("examen.json", informe)


if __name__ == "__main__":
    main()
