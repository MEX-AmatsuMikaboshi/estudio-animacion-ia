"""Prueba tres hipótesis sobre la naturalidad de T27 sin modificar sus entregables."""
import json
import sys
from dataclasses import replace
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from diagnostico_rueda import cm, contornos
from rodar import AQUI, guardar

import animar as rebote
import numpy as np
import torch
from scipy.ndimage import gaussian_filter1d
from trazo_director_contorno import _arco, _vecino_en_trazo


def atenuar_arriba(trazos, guia):
    """Suaviza solo el residual normal de la tinta en el cuarto superior de la silueta."""
    y0, y1 = guia[:, 1].min(), guia[:, 1].max()
    out, antes, despues = [], [], []
    for original in trazos:
        trazo = original.copy()
        xy = trazo[:, :2]
        vecino, tangente = _vecino_en_trazo(xy, guia)
        normal = tangente[:, [1, 0]] * [-1, 1]
        residuo = np.sum((xy - vecino) * normal, axis=1)
        suavizado = gaussian_filter1d(residuo, sigma=2., mode="nearest")
        u = (vecino[:, 1] - y0) / (y1 - y0)
        peso = np.clip((.25 - u) / .15, 0., 1.)
        peso[[0, -1]] = 0.
        cambio = peso * (suavizado - residuo)
        xy += cambio[:, None] * normal
        antes.extend(residuo[peso > 0])
        despues.extend((residuo + cambio)[peso > 0])
        out.append(trazo)
    return out, antes, despues


def dos_arcos(linea):
    mitad = len(linea.P) // 2
    return [replace(linea, P=linea.P[s].copy(), P3=linea.P3[s].copy(), cerrada=False)
            for s in (slice(None, mitad + 1), slice(mitad, None))]


def dibujar(taller, pincel, pieza, lineas):
    plan, ancho = pincel.planear_escena(taller, [(pieza, lineas)], rebote.SEMILLA)
    dibujo, _ = taller.dibujar(plan, ancho, rebote.SEMILLA + 5000)
    pincel.ajustar_dibujo(dibujo, plan, ancho)
    return cm.a_tiempo(dibujo)


def main():
    torch.set_num_threads(3)
    ref = cm.RefOS(contornos(cm.REFERENCIA))
    registro = json.loads((AQUI.parent / "pelota_rebota" / "examen.json").read_text(encoding="utf-8"))
    anterior = registro["prueba"]["fija"]["variantes"]["A"]["naturalidad"]
    taller, pincel = rebote.director.Taller(), rebote.director.Pincel()
    cambios = {"base": [], "arriba_atenuada": [], "dos_arcos": [], "escala_0_75": [], "escala_1_25": []}
    desviaciones = [[], []]
    cuentas, cerrados, tamanos = [], 0, []
    for n in rebote.FUENTE:
        pieza, radios, _ = rebote.pose(n, "A")
        linea = rebote.silueta(pieza.centro, radios, rebote.Vista(0.))
        base = dibujar(taller, pincel, pieza, [linea])
        cambios["base"].append(cm.normalizar(base))
        cuentas.append(len(base))
        cerrados += sum(int(np.linalg.norm(t[-1, :2] - t[0, :2]) <= .05 * _arco(t[:, :2])[-1]) for t in base)
        tamanos.append(float(np.ptp(linea.P, axis=0).max()))
        suave, antes, despues = atenuar_arriba(base, linea.P)
        cambios["arriba_atenuada"].append(cm.normalizar(suave))
        desviaciones[0].extend(antes)
        desviaciones[1].extend(despues)
        cambios["dos_arcos"].append(cm.normalizar(dibujar(taller, pincel, pieza, dos_arcos(linea))))
        for clave, escala in (("escala_0_75", .75), ("escala_1_25", 1.25)):
            c = (linea.P.min(0) + linea.P.max(0)) / 2
            escalada = replace(linea, P=c + escala * (linea.P - c))
            cambios[clave].append(cm.normalizar(dibujar(taller, pincel, pieza, [escalada])))
    resultados = {k: cm.tn.calificar(v, ref, k) for k, v in cambios.items()}
    assert resultados["base"]["por_rasgo"] == anterior["por_rasgo"], "No se reprodujo la base de T27."
    salida = dict(toma="T27 fija A", dibujos=len(cuentas), trazos=sum(cuentas),
                  trazos_por_dibujo=[min(cuentas), max(cuentas)], trazos_casi_cerrados=cerrados,
                  criterio_casi_cerrado="cuerda de los extremos <= 5 % del largo del trazo",
                  diametro_mayor_px=[min(tamanos), max(tamanos)], puntos_ondulacion=len(desviaciones[0]),
                  rms_desvio_normal_arriba_px=[float(np.sqrt(np.mean(np.square(r)))) for r in desviaciones],
                  control_humano=registro["naturalidad_control"], variantes=resultados)
    guardar("diagnostico_T27.json", salida)
    print({k: v["total"] for k, v in resultados.items()}, flush=True)
    print({k: salida[k] for k in ("trazos", "trazos_casi_cerrados", "trazos_por_dibujo", "diametro_mayor_px",
                                  "rms_desvio_normal_arriba_px")}, flush=True)


if __name__ == "__main__":
    main()
