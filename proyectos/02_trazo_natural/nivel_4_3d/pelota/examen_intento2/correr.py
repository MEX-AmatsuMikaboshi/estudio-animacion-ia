"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py desarrollo|examen|gif|juez"""
import argparse
from functools import partial
import json
import sys

import numpy as np

from arcos import AQUI, ManoPorArcos, pc
sys.path.insert(0, str(pc.AQUI))  # pelota y elipse_caja tienen sendos módulos examen.py


def guardar(nombre, datos):
    (AQUI / nombre).write_text(json.dumps(datos, indent=1, ensure_ascii=False), encoding="utf-8")


def desarrollo():
    datos = pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True)
    _, _, md = pc.preparar(datos)
    escenas = pc.escenas_examen(np.random.default_rng(4141), por_direccion=1)
    mano = ManoPorArcos(41000)
    hechos, _ = pc.dibujar_lista(escenas, 41000, md, mano)
    filas = []
    for r, cuenta in zip(hechos, mano.conteos):
        for d in r["dibujo"]:
            assert np.isfinite(d["xy_t"]).all() and np.all(np.diff(d["xy_t"][:, 2]) >= 0)
        filas.append(dict(**cuenta, cruz=pc.medir_cruz(r), forma=pc.cm.medir_forma(r)))
    guardar("desarrollo.json", filas)
    print("Arcos red/total:", [(d["arcos_red"], d["arcos"]) for d in filas], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fase", choices=("desarrollo", "examen", "juez", "gif"))
    fase = ap.parse_args().fase
    comando = "python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py " + fase
    if fase == "desarrollo":
        desarrollo()
    elif fase == "examen":
        import examen
        from hoja import crear
        mano = ManoPorArcos(examen.SEMILLA_MANO)
        examen.main(AQUI, crear, mano, "v2 y mano v15 c3 por arcos en la cruz", comando,
                    juez="examen_intento2/correr.py juez")
        guardar("uso_de_la_red.json", mano.conteos)
    elif fase == "gif":
        import gif
        gif.main(AQUI, ManoPorArcos(7000), comando)
    else:
        import juez_pelota as jp
        jc = jp.jc
        jc.CACHE = AQUI / "trazos_mano_juez.npz"
        jc._ARGS.cache = str(jc.CACHE)
        jc.SUF = jc._ARGS.sufijo = "_arcos"
        jc.cm.CARPETA = AQUI
        jc.generar = partial(jp.generar, fabrica=ManoPorArcos)
        jc.main()
        ruta = AQUI / "juez_cpu_arcos.json"
        salida = json.loads(ruta.read_text(encoding="utf-8"))
        guardar(ruta.name, dict(salida, _como=comando, variante="cruz por arcos, mano v15 c3"))


if __name__ == "__main__":
    main()
