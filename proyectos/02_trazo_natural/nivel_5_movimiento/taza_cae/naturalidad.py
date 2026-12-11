"""Diagnóstico de los trazos de la taza con OpenSketch y una hoja con Quick, Draw!."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animar import (AQUI, CUP, MALLAS, NIVEL_4, VERTICES, ExamenVisibilidad, Toma, Triangulos,
                    dibujar, director, guardar, np, pose, leer, torch)

sys.path.insert(0, str(NIVEL_4 / "elipse_caja"))
import comun as cm
import trazo_datos
import trazo_hoja


def contornos(personas):
    bocetos = cm.cargar_opensketch(personas, con_etiquetas=True)
    return [[t for t, e in zip(b["trazos"], b["etiquetas"], strict=True) if e in cm.GRUPO_CONTORNO]
            for b in bocetos]


def comparar_curva(trazo):
    xy = trazo[:, :2] - trazo[0, :2]
    largo = np.linalg.norm(xy[-1])
    if len(xy) < 6 or largo < .15:
        return None
    eje = xy[-1] / largo
    xy = xy @ np.column_stack((eje, [-eje[1], eje[0]])) / largo
    recorrido = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    if recorrido[-1] > 1.65:
        return None
    perfil = np.interp(np.linspace(0., recorrido[-1], 24), recorrido, xy[:, 1])
    if perfil[np.argmax(np.abs(perfil))] < 0:
        perfil = -perfil
        xy[:, 1] *= -1
    return np.column_stack((xy, trazo[:, 2])), perfil


def hoja(dibujos):
    rng = np.random.default_rng(30223)
    datos = trazo_datos.Conjunto("cup")
    humanos = []
    for i in rng.choice(datos.n_trazos, min(5000, datos.n_trazos), replace=False):
        candidatura = comparar_curva(datos.trazo(int(i)))
        if candidatura:
            humanos.append((int(i), int(datos.trazo_dibujo[i]), *candidatura))
    perfiles = np.array([h[-1] for h in humanos])
    dibujos = {n: d for n, d in dibujos.items() if 8 <= n <= 62}
    tomados, lista = set(), []
    for n in rng.permutation(list(dibujos)):
        curvas = [(j, candidato) for j, trazo in enumerate(dibujos[n])
                  if (candidato := comparar_curva(trazo)) is not None]
        if not curvas:
            continue
        j, (trazo, perfil) = curvas[int(rng.integers(len(curvas)))]
        distancia = np.mean((perfil - perfiles) ** 2, axis=1)
        i, boceto, humano, _ = next(humanos[k] for k in np.argsort(distancia) if humanos[k][1] not in tomados)
        tomados.add(boceto)
        angulo = rng.uniform(-.7, .7)
        c, s = np.cos(angulo), np.sin(angulo)
        for linea, metadatos in ((trazo, dict(origen="Mano", cuadro=int(n), trazo=j)),
                                 (humano, dict(origen="Quick, Draw!", categoria="cup", dibujo=boceto, trazo=i))):
            rotada = np.column_stack((linea[:, :2] @ [[c, s], [-s, c]], linea[:, 2]))
            lista.append((rotada, metadatos))
        if len(lista) == 24:
            break
    assert len(lista) == 24, "No hubo suficientes curvas comparables para la hoja."
    lista = [lista[k] for k in rng.permutation(len(lista))]
    clave = [dict(celda=k, **fila) for k, (_, fila) in enumerate(lista, 1)]
    trazos = [[t] for t, _ in lista]
    trazo_hoja.hoja(trazos, AQUI / "hoja_a_ciegas.png", columnas=6, tam=144, punto_inicio=False)
    guardar(AQUI / "clave.json", clave)


def muestras(camara, datos, taller, pincel):
    toma = Toma(camara, datos)
    resultado = {}
    vistas = set()
    for f in datos:
        postura = pose(f)
        vista = toma.vista(f["tiempo_video_s"])
        clave = tuple(np.round(np.r_[postura.centro, postura.giro.ravel(), vista.ojo], 12))
        if clave in vistas:
            continue
        vistas.add(clave)
        mallas = {k: Triangulos(m, vista) for k, m in toma.mesa.items()}
        mallas.update((k, Triangulos(postura.transformar(p)[m.caras], vista))
                      for k, p, m in zip(CUP, VERTICES, MALLAS, strict=True))
        frente, _ = toma.frente(vista, ExamenVisibilidad(vista, mallas), postura)
        if not any(grupo for _, grupo in frente):
            continue
        lista, _ = dibujar(taller, pincel, frente, toma.semilla + 1)
        trazo = cm.a_tiempo([d for _, d in lista])
        if trazo:
            resultado[f["cuadro"]] = cm.normalizar(trazo)
    return resultado


def main():
    torch.set_num_threads(4)
    ref = cm.RefOS(contornos(cm.REFERENCIA))
    control = cm.tn.calificar(contornos(cm.CONTROL), ref, "OpenSketch control")
    resultados = dict(control=control, personas_referencia=cm.REFERENCIA, personas_control=cm.CONTROL, tomas={})
    taller, pincel = director.Taller(), director.Pincel()
    datos = leer(AQUI / "poses.json")["poses"]
    for nombre in ("fija", "orbita"):
        dibujos = muestras(nombre, datos, taller, pincel)
        resultados["tomas"][nombre] = cm.tn.calificar(list(dibujos.values()), ref, nombre)
        if nombre == "fija":
            hoja(dibujos)
        print(nombre, f"{resultados['tomas'][nombre]['total']}/100", flush=True)
    guardar(AQUI / "naturalidad.json", resultados)


if __name__ == "__main__":
    main()
