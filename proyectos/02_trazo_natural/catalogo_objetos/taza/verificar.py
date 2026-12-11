"""Comprueba que el guion cambia el dibujo y crea una comparación visual a ciegas."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar import AQUI, Taza, dibujar, director, pintar_trazos, preparar, td, v
from comun import normalizar
import numpy as np
import torch
import trazo_datos
import trazo_hoja


def perfil(trazo):
    if len(trazo) < 6:
        return None
    xy = trazo[:, :2] - trazo[0, :2]
    cuerda = np.linalg.norm(xy[-1])
    if cuerda < .15:
        return None
    x = xy[-1] / cuerda
    xy = xy @ np.column_stack((x, [-x[1], x[0]])) / cuerda
    recorrido = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    if recorrido[-1] > 1.65:
        return None
    muestra = np.interp(np.linspace(0., recorrido[-1], 24), recorrido, xy[:, 1])
    if muestra[np.argmax(np.abs(muestra))] < 0:
        muestra = -muestra
        xy[:, 1] *= -1
    return np.column_stack((xy, trazo[:, 2])), muestra


def hoja_ciega(dibujos):
    rng = np.random.default_rng(31024)
    datos = trazo_datos.Conjunto("cup")
    humanos = []
    for i in rng.choice(datos.n_trazos, min(5000, datos.n_trazos), replace=False):
        if (candidato := perfil(datos.trazo(int(i)))) is not None:
            humanos.append((int(i), int(datos.trazo_dibujo[i]), *candidato))
    perfiles = np.array([t[-1] for t in humanos])
    usados, lista = set(), []
    for i in rng.permutation(len(dibujos)):
        opciones = [(j, p) for j, t in enumerate(dibujos[i]) if (p := perfil(t)) is not None]
        if not opciones:
            continue
        j, (trazo, muestra) = opciones[int(rng.integers(len(opciones)))]
        cerca = np.mean((perfiles - muestra) ** 2, axis=1)
        k, d, humano, _ = next(humanos[k] for k in np.argsort(cerca) if humanos[k][1] not in usados)
        usados.add(d)
        angulo = rng.uniform(-.7, .7)
        c, s = np.cos(angulo), np.sin(angulo)
        for t, origen in ((trazo, dict(origen="mano", vista=int(i), trazo=j)),
                          (humano, dict(origen="Quick, Draw!", dibujo=d, trazo=k))):
            linea = np.column_stack((t[:, :2] @ [[c, s], [-s, c]], t[:, 2]))
            lista.append((linea, origen))
        if len(lista) == 24:
            break
    if len(lista) != 24:
        raise RuntimeError("Faltan pares de curvas para la comparación.")
    mezcla = [lista[k] for k in rng.permutation(len(lista))]
    trazo_hoja.hoja([[t] for t, _ in mezcla], AQUI / "hoja_a_ciegas.png", columnas=6, tam=144, punto_inicio=False)
    v.guardar(AQUI / "clave.json", [dict(celda=i, **o) for i, (_, o) in enumerate(mezcla, 1)])


def main():
    torch.set_num_threads(4)
    guion = json.loads((AQUI / "guion.json").read_text(encoding="utf-8"))
    variante = deepcopy(guion)
    variante["parametros"]["alto"] += 6
    variante["parametros"]["asa"]["radio_horizontal"] += 4
    taller, pincel = director.Taller(), director.Pincel()

    def contexto(g):
        taza = Taza.desde_guion(g)
        mallas = taza.mallas()
        return taza, np.vstack([m.vertices for m in mallas]), np.concatenate([m.triangulos for m in mallas])

    def muestra(forma, giro, altura):
        grupos, tapado = preparar(*forma, giro, altura)
        imagen, medida, trazos, _ = dibujar(taller, pincel, grupos, guion["semilla"])
        elegidos = [d["xy_t"] for d in trazos if d["tipo"] == "contorno" and d["por_la_mano"]]
        return imagen, dict(tapado, **medida), elegidos

    base, otra = contexto(guion), contexto(variante)
    giro, arriba = guion["camara"]["giro_inicial"], guion["camara"]["alturas_hoja"][-1]
    with patch.object(td.e3, "pintar", pintar_trazos):
        a, orig, _ = muestra(base, giro, arriba)
        b, nueva, _ = muestra(otra, giro, arriba)
        distintos = int(np.count_nonzero(np.any(np.asarray(a) != np.asarray(b), axis=2)))
        alto_base = float(np.ptp(base[1][:, 1]))
        alto_nuevo = float(np.ptp(otra[1][:, 1]))
        ancho_base = float(np.ptp(base[1][:, 0]))
        ancho_nuevo = float(np.ptp(otra[1][:, 0]))
        pasa = (distintos > 0 and np.isclose(alto_nuevo - alto_base, 6)
                and np.isclose(ancho_nuevo - ancho_base, 4) and orig["desacuerdos"] == nueva["desacuerdos"] == 0
                and max(orig["forma_media_pct"], nueva["forma_media_pct"]) <= 2)
        resultado = dict(estado="APROBADA" if pasa else "FALLIDA", alto_mm=[alto_base, alto_nuevo],
                         ancho_incluido_asa_mm=[ancho_base, ancho_nuevo], pixeles_distintos=distintos,
                         original=orig, variante=nueva)
        v.guardar(AQUI / "verificacion_variante.json", resultado)
        if not pasa:
            raise RuntimeError("La variante no reprodujo el cambio esperado.")
        dibujos = []
        for altura in (0, arriba):
            for offset in range(0, 360, 45):
                _, _, trazos = muestra(base, giro + offset, altura)
                dibujos.append(normalizar(trazos))
    hoja_ciega(dibujos)
    print(f"La variante cambia {distintos} píxeles. Hoja a ciegas lista.")

if __name__ == "__main__":
    main()
