"""Prueba el juez de sólidos con el boceto y la tinta en seis vistas del lavabo."""
import argparse
from collections import defaultdict
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t36", AQUI / "generar.py")
t36 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t36)
import trazo_juez as juez

PT = AQUI.parents[1] / "nivel_4_3d/solidos/juez_cpu.pt"


def al_contorno(xy, camino, arbol):
    d, i = arbol.query(xy)
    tramos = np.column_stack((np.maximum(i - 1, 0), np.minimum(i, len(camino) - 2)))
    a, b = camino[tramos], camino[tramos + 1]
    vector = b - a
    u = (np.sum((xy[:, None] - a) * vector, axis=2) / np.maximum(np.sum(vector**2, axis=2), 1e-12)).clip(0, 1)
    vecinos = a + u[..., None] * vector
    distancias = np.linalg.norm(vecinos - xy[:, None], axis=2)
    salidas = vecinos[np.arange(len(xy)), np.argmin(distancias, axis=1)]
    return salidas, float(np.median(d))


def normalizar(xyt):
    xy = xyt[:, :2] - xyt[:, :2].min(0)
    return np.column_stack((xy / max(xy.max(), 1e-9), xyt[:, 2] - xyt[0, 2]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pulir-cano", action="store_true")
    args = ap.parse_args()
    entintar = t36.pintar_tinta
    carpeta = AQUI
    if args.pulir_cano:
        from trazo_linea_limpia_v2 import pintar_tinta as entintar
        carpeta /= "pulido"
    carpeta.mkdir(parents=True, exist_ok=True)
    t36.torch.set_num_threads(3)
    guion = json.loads((t36.CATALOGO / "lavabo/guion.json").read_text(encoding="utf-8"))
    lavabo = t36.Lavabo(guion, entintar)
    filas, descartes = [], []
    for giro, altura in t36.VISTAS_HOJA:
        def capturar(trazos, plan, boceto):
            lineas = defaultdict(list)
            for pieza, guia, xy, *_ in trazos:
                lineas[pieza, guia.extra["nombre"]].append((xy, cKDTree(xy)))
            for t, dibujo in zip(plan, boceto, strict=True):
                bruto = dibujo["xy_t"]
                if dibujo.get("repaso") or len(bruto) < 3 or not dibujo["por_la_mano"]:
                    continue
                pieza, nombre = t.pieza, t.linea.extra["nombre"]
                candidatos = [al_contorno(bruto[:, :2], xy, arbol) for xy, arbol in lineas[pieza, nombre] if len(xy) >= 2]
                limpia, distancia = min(candidatos, key=lambda r: r[1], default=(None, np.inf))
                if distancia > 4:
                    descartes.append(dict(pieza=pieza, linea=nombre, giro=giro, altura=altura))
                    continue
                limpio = np.column_stack((limpia, bruto[:, 2]))
                filas.append((dict(pieza=pieza, linea=nombre, giro=giro, altura=altura,
                                   ajuste_mediano_px=round(distancia * t36.ESCALA, 3)),
                              [juez.rasgos_entrada(normalizar(x)) for x in (bruto, limpio)]))
        lavabo.dibujar(giro, altura, observar=capturar)

    red = juez.crear_red()
    red.load_state_dict(t36.torch.load(PT, map_location="cpu", weights_only=True))
    puntos = juez.predecir(red, [x for _, par in filas for x in par], t36.torch.device("cpu")).reshape(-1, 2)
    for (fila, _), par in zip(filas, puntos, strict=True):
        fila.update(p_humana_boceto=float(par[0]), p_humana_limpia=float(par[1]))
    resumen = dict(pares=len(filas), sin_par_cercano=len(descartes),
                   llamados_humanos_boceto=int((puntos[:, 0] > .5).sum()),
                   llamados_humanos_limpia=int((puntos[:, 1] > .5).sum()),
                   probabilidad_mediana_boceto=float(np.median(puntos[:, 0])),
                   probabilidad_mediana_limpia=float(np.median(puntos[:, 1])))
    t36.v.guardar(carpeta / "juez_diagnostico.json", dict(resumen=resumen, descartes=descartes,
                                                        pares=[fila for fila, _ in filas],
                                                        modelo=str(PT.relative_to(AQUI.parents[3])),
                                                        tiempo="mismos instantes del boceto y de su proyección en la tinta"))
    print(json.dumps(resumen, ensure_ascii=False))


if __name__ == "__main__":
    main()
