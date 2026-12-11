"""Diagnóstico con los jueces ya guardados y las medidas independientes del examen.

Desde la raíz: python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py
  proyectos/02_trazo_natural/prueba_grabacion_5px/evaluar.py
"""
import hashlib
import json

import numpy as np
import torch

import medir


def calificar(examen, grupos, guia, categorias, semilla=None):
    opciones = {} if semilla is None else {"semilla": semilla}
    ref = examen.naturalidad.Referencia(por_categoria=300, categorias=categorias, **opciones)
    salida = {}
    for nombre, dibujos in grupos.items():
        notas = examen.naturalidad.calificar(dibujos, ref, nombre)
        resultado = {"naturalidad": notas["total"], "dibujos": len(dibujos)}
        if nombre != "persona":
            errores = [examen.error_forma(a, g) for dibujo, guias in zip(dibujos, guia, strict=True)
                       for a, g in zip(dibujo, guias, strict=True)]
            resultado.update(forma_media_pct=100 * float(np.mean(errores)),
                             forma_maxima_pct=100 * float(np.max(errores)),
                             forma_trazos_sobre_5_pct=int(np.sum(np.asarray(errores) > .05)))
        salida[nombre] = resultado
    return salida


def juez_fijo(examen, modelo, datos, clave_hash, grupos, minimo):
    ck = torch.load(modelo, map_location="cpu", weights_only=True)
    assert hashlib.sha256(datos.read_bytes()).hexdigest() == ck[clave_hash]
    red = examen.juez.crear_red()
    red.load_state_dict(ck["red"])
    humano = [a for dibujo in grupos["persona"] for a in dibujo if len(a) >= minimo]
    notas = {}
    for nombre in ("persona", "mano_original", "mano_5px"):
        trazos = humano if nombre == "persona" else [
            dibujo[fila] for anterior, posterior, dibujo in zip(grupos["mano_original"], grupos["mano_5px"],
                                                                 grupos[nombre], strict=True)
            for fila, (a, b) in enumerate(zip(anterior, posterior, strict=True))
            if len(a) >= minimo and len(b) >= minimo
        ]
        rasgos = [examen.juez.rasgos_entrada(a) for a in trazos]
        probabilidades = examen.juez.predecir(red, rasgos, torch.device("cpu"), tam=64)
        notas[nombre] = {"trazos": len(trazos), "fraccion_acertada": float(np.mean((probabilidades > 0.5) == (nombre == "persona")))}
    for nombre in ("mano_original", "mano_5px"):
        notas[nombre]["exactitud_balanceada_pct"] = 50 * (notas["persona"]["fraccion_acertada"]
                                                          + notas[nombre]["fraccion_acertada"])
    return notas


def nivel_1(piso):
    origen = medir.NIVEL_1
    datos = origen / "pares.npz"
    examen = medir.cargar(origen / "examen.py", "examen_t06")
    grupos = {"persona": [], "mano_original": [], "mano_5px": []}
    guias = []
    with np.load(datos) as z:
        todas = medir.trazos_cortados(z["guia"], z["inicio_guia"])
        guias = [[todas[i]] for i in np.flatnonzero(z["grupo"] == "examen")]
    for _, particion, _, humano, anterior, posterior, _ in medir.nivel_1(piso, examen.mano.a_pixeles):
        if particion == "examen":
            for nombre, dibujo in zip(grupos, (humano, anterior, posterior), strict=True):
                grupos[nombre].append(dibujo)
    control = calificar(examen, grupos, guias, examen.mano.CATS)
    juez = juez_fijo(examen, origen / "juez_t06.pt", datos, "pares_sha256", grupos, 2)
    return {"control": control, "juez_fijo": juez}


def nivel_2(piso):
    origen = medir.NIVEL_2
    datos = origen / "dibujos.npz"
    examen = medir.cargar(origen / "examen.py", "examen_t07")
    meta, dib = examen.leer()
    grupos = {"persona": [], "mano_original": [], "mano_5px": []}
    guias = []
    for elemento in meta["dibujos"]:
        if elemento["grupo"] != "examen":
            continue
        trazos = dib[elemento["clave"]]
        if elemento["origen"] == "persona":
            grupos["persona"].append(trazos)
        else:
            grupos["mano_original"].append(trazos)
            grupos["mano_5px"].append([piso(a, elemento["escala"]) for a in trazos])
            guias.append(dib[elemento["guia"]])
    control = calificar(examen, grupos, guias, examen.CATS, semilla=11)
    juez = juez_fijo(examen, origen / "juez_t07.pt", datos, "dibujos_sha256", grupos, 3)
    return {"control": control, "juez_fijo": juez,
            "dibujos_completos": {nombre: examen.comparar_dibujos(meta, {
                m["clave"]: ([piso(a, m["escala"]) for a in dib[m["clave"]]]
                             if nombre == "mano_5px" and m["origen"] == "mano" else dib[m["clave"]])
                for m in meta["dibujos"] if m["grupo"] == "examen"
            }) for nombre in ("mano_original", "mano_5px")}}


def main():
    piso = medir.cargar(medir.PROYECTO / "nivel_3_rasgos" / "examen_intento4" / "preparar.py", "grabacion_t08").grabar
    salida = {"nivel_1": nivel_1(piso), "nivel_2": nivel_2(piso)}
    (medir.CARPETA / "diagnostico.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf8")
    for nombre, resultado in salida.items():
        print(nombre, json.dumps({k: resultado[k] for k in ("control", "juez_fijo")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
