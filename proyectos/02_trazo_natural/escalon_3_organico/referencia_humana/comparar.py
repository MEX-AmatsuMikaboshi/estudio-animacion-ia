"""Diagnóstico espacial del borde del ficus contra hojas humanas de Quick, Draw!."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d
from scipy.stats import ks_2samp

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path.insert(0, str(AQUI.parent / "planta_linea_limpia"))
from dibujo import Dibujante, Estilo, Vista, arco, pintar_superficies, pasar_en_limpio, visible
from trazo_datos import Conjunto


def normalizar(xy):
    lado = np.ptp(xy, axis=0).max()
    return (xy - (xy.max(0) + xy.min(0)) / 2) / lado


def hojas_humanas():
    fuente = Conjunto("leaf")
    filas = []
    for i in np.random.default_rng(3805).permutation(fuente.n_dibujos)[:5000]:
        contorno = max(fuente.dibujo(i), key=lambda t: arco(t[:, :2])[-1])
        xy = contorno[:, :2]
        if len(xy) < 12 or np.ptp(xy, axis=0).min() < .20:
            continue
        xy = normalizar(xy)
        if np.linalg.norm(xy[0] - xy[-1]) <= .12:
            filas.append((int(i), xy))
        if len(filas) == 240:
            return filas
    raise ValueError("No se consiguieron 240 contornos humanos candidatos.")


def hojas_ficus():
    artista = Dibujante()
    filas = []
    for hoja in artista.hojas:
        trazo = next(t for t in hoja.trazos() if t.tipo == "borde")
        vista = Vista.acercamiento(hoja)
        malla = artista.dos_caras([(hoja.pieza, hoja.malla())])
        _, _, inv, regiones = pintar_superficies(vista, malla, True)
        lineas, gestos, _ = artista.pinceladas([trazo], vista, inv, regiones)
        linea = lineas[trazo.nombre]
        xy, _ = pasar_en_limpio(linea, gestos[str(hoja.pieza), trazo.nombre],
                                Estilo(trazo.ancho, trazo.color), 1.)
        total = arco(linea.P)
        z = np.interp(np.linspace(0, total[-1], len(xy)), total, vista.a_camara(trazo.puntos)[:, 2])
        libres = visible(xy, z, inv, regiones, trazo)
        if libres.mean() < .98:
            raise ValueError(f"El borde aislado {trazo.nombre} no se ve casi completo.")
        filas.append((trazo.nombre, normalizar(xy)))
    return filas


def rasgos(xy):
    s = arco(xy)
    muestra = np.column_stack([np.interp(np.linspace(0, s[-1], 128), s, eje) for eje in xy.T])
    suave = gaussian_filter1d(muestra, 2., axis=0, mode="nearest")
    rms = np.sqrt(np.mean(np.sum((muestra[6:-6] - suave[6:-6])**2, axis=1)))
    return np.r_[np.linalg.norm(xy[0] - xy[-1]), s[-1], rms]


def comparar(candidatos, referencia):
    a = np.array([rasgos(xy) for _, xy in candidatos])
    b = np.array([rasgos(xy) for _, xy in referencia])
    return {nombre: dict(mediana=float(np.median(a[:, i])), mediana_humana=float(np.median(b[:, i])),
                         ks=float(ks_2samp(a[:, i], b[:, i]).statistic))
            for i, nombre in enumerate(("cierre", "longitud", "desvio_local"))}


def hoja_ciega(humanos, ficus):
    filas = [("humano", *f) for f in humanos[:len(ficus)]] + [("ficus", *f) for f in ficus]
    rng = np.random.default_rng(3806)
    imagen = Image.new("RGB", (1000, 800), (249, 247, 241))
    lapiz = ImageDraw.Draw(imagen)
    clave = []
    for celda, i in enumerate(rng.permutation(len(filas))):
        fuente, id_, xy = filas[i]
        centro = [(celda % 5) * 200 + 100, (celda // 5) * 200 + 100]
        lapiz.line([tuple(p) for p in xy * 152 + centro], fill=(34, 42, 35), width=3, joint="curve")
        clave.append(dict(fila=1 + celda // 5, columna=1 + celda % 5, fuente=fuente, id=id_))
    imagen.save(AQUI / "hoja_a_ciegas.png")
    (AQUI / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    humanos, ficus = hojas_humanas(), hojas_ficus()
    referencia, control = humanos[:120], humanos[120:]
    datos = dict(referencia="Quick, Draw! leaf", semilla=3805, n_ficus=len(ficus),
                 n_referencia=len(referencia), n_control_humano=len(control),
                 ids_referencia=[i for i, _ in referencia], ids_control=[i for i, _ in control],
                 ficus=comparar(ficus, referencia), control=comparar(control, referencia))
    salida = json.dumps(datos, ensure_ascii=False, indent=2)
    (AQUI / "medidas.json").write_text(salida, encoding="utf-8")
    print(json.dumps({k: datos[k] for k in ("n_ficus", "n_referencia", "n_control_humano", "ficus", "control")}))
    hoja_ciega(control, ficus)


if __name__ == "__main__":
    main()
