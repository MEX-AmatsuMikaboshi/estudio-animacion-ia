"""Separa el efecto de las posiciones y los tiempos sobre el juez fijo."""

import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("medir_muestreo_temporal", Path(__file__).with_name("medir.py"))
medir = importlib.util.module_from_spec(spec)
spec.loader.exec_module(medir)

import numpy as np
from scipy.stats import rankdata

BASE, PAREJO = medir.VERSIONES
POSICIONES, TIEMPOS = "solo_posiciones_parejas", "solo_tiempos_parejos"
VERSIONES = (BASE, POSICIONES, TIEMPOS, PAREJO)


def intercambiar(meta, datos):
    datos[POSICIONES] = {}
    datos[TIEMPOS] = {}
    for fila in meta["dibujos"]:
        clave = fila["clave"]
        para_posiciones, para_tiempos = [], []
        for base, parejo in zip(datos[BASE][clave], datos[PAREJO][clave], strict=True):
            if fila["origen"] == "persona":
                para_posiciones.append(base)
                para_tiempos.append(base)
                continue
            posiciones = np.column_stack((parejo[:, :2], base[:, 2]))
            tiempos = np.column_stack((base[:, :2], parejo[:, 2]))
            corte = medir.fin_del_movimiento(base)
            for trazo in (posiciones, tiempos):
                assert np.array_equal(trazo[[0, -1]], base[[0, -1]])
                assert np.array_equal(trazo[corte:], base[corte:]) and np.all(np.diff(trazo[:, 2]) > 0)
            para_posiciones.append(posiciones)
            para_tiempos.append(tiempos)
        datos[POSICIONES][clave], datos[TIEMPOS][clave] = para_posiciones, para_tiempos


def comparar(probabilidades, y, ids):
    personas, mano = y == 1, y == 0
    n_h, n_m = int(personas.sum()), int(mano.sum())
    _, local = np.unique(ids[mano], return_inverse=True)
    conteos = np.bincount(local)
    replicas = np.random.default_rng(7211).integers(0, len(conteos), size=(5000, len(conteos)))
    base = (probabilidades[BASE][mano] <= .5).astype(int)
    resultados = {}
    for nombre in VERSIONES:
        p = probabilidades[nombre]
        aciertos_mano = p[mano] <= .5
        acierto_personas = float(np.mean(p[personas] > .5))
        cambios = aciertos_mano.astype(int) - base
        diferencia = np.bincount(local, weights=cambios)
        remuestreos = 50 * diferencia[replicas].sum(axis=1) / conteos[replicas].sum(axis=1)
        # Positivo = persona. Un AUC menor a .5 indica orden invertido en promedio.
        rangos = rankdata(p)
        auc = (rangos[personas].sum() - n_h * (n_h + 1) / 2) / (n_h * n_m)
        resultados[nombre] = {
            "exactitud_balanceada_pct": 50 * (acierto_personas + float(aciertos_mano.mean())),
            "mano_identificada_pct": 100 * float(aciertos_mano.mean()),
            "auc_persona_vs_mano": float(auc),
            "cambio_en_puntos_vs_piso_con_pausa": 50 * float(cambios.mean()),
            "intervalo_del_95_pct_por_dibujos_de_mano": np.quantile(remuestreos, [.025, .975]).tolist(),
        }
    return resultados


def hoja_a_ciegas(meta, datos):
    receta = medir.anterior.cargar(medir.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py", "receta_t11")
    rng = np.random.default_rng(6137)
    elegidos = []
    for origen in ("persona", "mano"):
        for i, categoria in enumerate(medir.CATEGORIAS):
            candidatos = [f for f in meta["dibujos"] if f["origen"] == origen and f["categoria"] == categoria]
            elegidos.extend(candidatos[j] for j in rng.choice(len(candidatos), 3 if i < 2 else 2, replace=False))
    elegidos = [elegidos[i] for i in rng.permutation(len(elegidos))]
    celdas = [(None, datos[PAREJO][f["clave"]]) for f in elegidos]
    receta.hoja_gris(celdas, medir.CARPETA / "hoja_a_ciegas.png", tam=172,
                    rotulos=[str(i) for i in range(1, len(celdas) + 1)])
    receta.hoja_gris(celdas, medir.CARPETA / "hoja_rotulada.png", tam=172,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in enumerate(elegidos, 1)])
    clave = {i: {k: f[k] for k in ("origen", "categoria", "clave")} for i, f in enumerate(elegidos, 1)}
    (medir.CARPETA / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def main():
    medir.torch.set_num_threads(4)
    examen = medir.anterior.cargar(medir.NIVEL_2 / "examen.py", "examen_t07")
    meta, datos = medir.leer_validacion()
    intercambiar(meta, datos)
    probabilidades, y, ids, epoca = medir.pasar_juez(examen, meta, datos)
    comparacion = comparar(probabilidades, y, ids)
    registro = json.loads((medir.CARPETA / "medicion.json").read_text(encoding="utf8"))
    for nombre in medir.VERSIONES:
        previo = registro["juez"]["todas"][nombre]["exactitud_balanceada_pct"]
        assert np.isclose(comparacion[nombre]["exactitud_balanceada_pct"], previo, atol=1e-9, rtol=0)
    humanos = [(a, f["escala"]) for f in meta["dibujos"] if f["origen"] == "persona" for a in datos[BASE][f["clave"]]]
    resultado = {
        "particion": medir.GRUPO, "epoca_juez_fijo": epoca, "juez": comparacion,
        "medidas_independientes": medir.medidas_independientes(examen, meta, datos),
        "medidas_persona": medir.anterior.resumir(humanos),
    }
    hoja_a_ciegas(meta, datos)
    (medir.CARPETA / "diagnostico.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps({"juez": comparacion, "medidas_persona": resultado["medidas_persona"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
