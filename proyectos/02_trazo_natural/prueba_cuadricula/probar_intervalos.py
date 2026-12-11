"""Prueba tiempos parcialmente uniformes sobre el recorrido original de validación."""

import importlib.util
import json
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("medir_cuadricula", CARPETA / "medir.py")
cuadricula = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cuadricula)

import numpy as np

temporal = cuadricula.temporal
BASE, PAREJO = temporal.VERSIONES
MEZCLAS = {"mezcla_25_pct": .25, "mezcla_50_pct": .50, "mezcla_75_pct": .75}
FRENADO = "ley_potencia_pendiente"


def interpolar(original, base, parejo, proporcion):
    corte = temporal.fin_del_movimiento(base)
    tiempos = base[1:corte, 2] + proporcion * (parejo[1:corte, 2] - base[1:corte, 2])
    nuevo = base.copy()
    nuevo[1:corte, 2] = tiempos
    for eje in range(2):
        nuevo[1:corte, eje] = np.interp(tiempos, original[:, 2], original[:, eje])
    assert len(nuevo) == len(base) and np.all(np.diff(nuevo[:, 2]) > 0)
    assert np.array_equal(nuevo[0], base[0]) and np.array_equal(nuevo[corte:], base[corte:])
    assert temporal.fin_del_movimiento(nuevo) == corte
    return nuevo


def preparar(meta, datos):
    mezclas = {nombre: {} for nombre in MEZCLAS}
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for fila in meta["dibujos"]:
            clave = fila["clave"]
            bases = datos[BASE][clave]
            if fila["origen"] == "persona":
                for dibujos in mezclas.values():
                    dibujos[clave] = bases
                continue
            crudos = temporal.anterior.dividir_dibujo(archivo[clave])
            parejas = list(zip(crudos, bases, datos[PAREJO][clave], strict=True))
            for nombre, proporcion in MEZCLAS.items():
                mezclas[nombre][clave] = [interpolar(crudo, base, parejo, proporcion)
                                          for crudo, base, parejo in parejas]
    return {BASE: datos[BASE], **mezclas, PAREJO: datos[PAREJO]}


def elegir(medidas, juez):
    # Prioriza el frenado si mejora frente al tiempo parejo y el AUC fijo queda más cerca de .5.
    frenado = {n: medidas[n]["distancia_ks_a_personas_de_validacion"][FRENADO] for n in medidas}
    separacion = {n: abs(juez[n]["auc_persona_vs_mano"] - .5) for n in juez}
    candidatos = [n for n in MEZCLAS if frenado[n] < frenado[PAREJO] and separacion[n] < separacion[PAREJO]
                  and medidas[n]["forma_error_medio_pct"] <= 1]
    return min(candidatos, key=lambda n: (frenado[n], separacion[n]), default=None)


def hojas(meta, dibujos):
    receta = temporal.anterior.cargar(temporal.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py",
                                     "hoja_nivel_2")
    rng = np.random.default_rng(13871)
    elegidos = []
    for origen in ("persona", "mano"):
        for i, categoria in enumerate(temporal.CATEGORIAS):
            candidatos = [f for f in meta["dibujos"] if f["origen"] == origen and f["categoria"] == categoria]
            elegidos.extend(candidatos[j] for j in rng.choice(len(candidatos), 3 if i < 2 else 2, replace=False))
    elegidos = [elegidos[i] for i in rng.permutation(len(elegidos))]
    celdas = [(None, dibujos[f["clave"]]) for f in elegidos]
    receta.hoja_gris(celdas, CARPETA / "intervalos_a_ciegas.png", tam=172,
                    rotulos=[str(i) for i in range(1, len(celdas) + 1)])
    receta.hoja_gris(celdas, CARPETA / "intervalos_rotulada.png", tam=172,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in enumerate(elegidos, 1)])
    clave = {i: {k: f[k] for k in ("origen", "categoria", "clave")} for i, f in enumerate(elegidos, 1)}
    (CARPETA / "clave_intervalos.json").write_text(json.dumps(clave, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def main():
    temporal.torch.set_num_threads(4)
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07")
    meta, datos = temporal.leer_validacion()
    datos = preparar(meta, datos)
    probabilidades, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    juez = cuadricula.comparar(probabilidades, y, ids, PAREJO)
    anterior = json.loads((CARPETA / "medicion.json").read_text(encoding="utf8"))
    for nombre in temporal.VERSIONES:
        assert juez[nombre] == anterior["juez"][nombre]
    medidas = temporal.medidas_independientes(examen, meta, datos)
    elegido = elegir(medidas, juez)
    version_hoja = elegido or "mezcla_50_pct"
    resultado = {"particion": temporal.GRUPO, "epoca_juez_fijo": epoca, "juez": juez,
                 "medidas_independientes": medidas, "pasos": cuadricula.pasos_adicionales(meta, datos),
                 "candidata_exploratoria": elegido, "version_hoja": version_hoja}
    hojas(meta, datos[version_hoja])
    cuadricula.guardar_probabilidades(meta, probabilidades, y, ids, CARPETA / "intervalos_por_trazo.csv")
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + "\n"
    (CARPETA / "intervalos.json").write_text(texto, encoding="utf8")
    for nombre, medicion in medidas.items():
        print(f"{nombre}: juez {juez[nombre]['exactitud_balanceada_pct']:.2f} %, "
              f"AUC {juez[nombre]['auc_persona_vs_mano']:.3f}, "
              f"frenado {medicion['distancia_ks_a_personas_de_validacion'][FRENADO]:.3f}, "
              f"forma {medicion['forma_error_medio_pct']:.3f} %, "
              f"pasos de 1 a <5 px {medicion['pasos_de_1_a_menos_de_5_pct']:.2f} %")
    print(f"Candidata exploratoria: {elegido}. Lámina: {version_hoja}.")


if __name__ == "__main__":
    main()
