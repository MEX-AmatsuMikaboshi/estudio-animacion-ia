"""Regenera los videos de T27 o T28 con la v6 y repite sus comprobaciones."""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from comparar import (AQUI, CAMARAS, CUBO, PELOTA, abrir, calificar, cuadro_cubo,
                      cuadro_pelota, cubo, diagnostico, examen, guardar, medir_rueda,
                      pelota, preparar_pelota, resumen_cubo, resumen_pelota)

import numpy as np
import torch
from PIL import Image, ImageDraw

import trazo_director_v6 as director
import trazo_juez as tj


def juez_de_referencia(origen):
    cpu = torch.device("cpu")
    red = tj.crear_red()
    red.load_state_dict(torch.load(origen / "juez_cpu.pt", weights_only=True, map_location=cpu))
    control = diagnostico.contornos(diagnostico.cm.CONTROL)
    pred = tj.predecir(red, diagnostico.rasgos([t for d in control for t in d]), cpu, tam=256)
    return red, pred


def medir_juez(juez, dibujos):
    red, h = juez
    trazos = [d["xy_t"] for dibujo in dibujos for d in dibujo if d["por_la_mano"]]
    m = tj.predecir(red, diagnostico.rasgos(trazos), torch.device("cpu"), tam=256)
    humano, mano = float(np.mean(h > .5)), float(np.mean(m <= .5))
    return dict(humanos=len(h), mano=len(m), acierto_humanos=humano, acierto_mano=mano,
                exactitud_equilibrada=(humano + mano) / 2)


def validar_visibilidad(filas, originales, claves, campo):
    for f, a in zip(filas, originales, strict=True):
        assert all(f[k] == a[k] for k in (*claves, "cuadro")), f["cuadro"]
        assert f["desacuerdos"] == 0 and bool(f[campo]) == bool(a[campo]), f["cuadro"]


def hoja(ruta, titulo, bloques):
    """Compara el mismo recorte de cada cuadro en v5 y v6."""
    w, h = 184, 205
    im = Image.new("RGB", (w * len(bloques), 2 * h + 45), (247, 245, 240))
    text = ImageDraw.Draw(im)
    fuente = pelota.td._fuente
    text.text((12, 10), titulo, font=fuente(22), fill=(41, 41, 40))
    for j, (rotulo, centro, versiones) in enumerate(bloques):
        x = j * w
        cx, cy = np.rint(centro).astype(int)
        for k, (version, foto) in enumerate(zip(("v5", "v6"), versiones, strict=True)):
            y = 45 + k * h
            text.text((x + 9, y), f"{rotulo} · {version}", font=fuente(16), fill=(65, 62, 56))
            recorte = foto.crop((cx - 83, cy - 83, cx + 83, cy + 83))
            im.paste(recorte, (x + 9, y + 26))
    im.save(ruta)


def rehacer_pelota(taller, pincel, ref, juez):
    destino = AQUI / "pelota"
    destino.mkdir(exist_ok=True)
    preparadas = preparar_pelota(taller)
    anterior = director.v5.Pincel()
    comparacion = abrir(AQUI / "comparacion_pelota.json")
    for nombre, toma in comparacion.items():
        a, b = toma["v5"], toma["candidato"]
        forma = ("forma_media_pct", "peor_forma_media_pct", "peor_forma_p95_pct")
        assert all(b["resumen"][k] <= a["resumen"][k] for k in forma), nombre
        assert b["resumen"]["hueco_max_px"] == 0 and b["naturalidad"]["total"] > a["naturalidad"]["total"], nombre
    informe, bloques = {}, []
    for camara in CAMARAS:
        original = abrir(PELOTA / f"mediciones_{camara}.json")["variantes"]
        datos = {}
        for v in "AB":
            nombre = f"{camara}_{v}"
            registros = [cuadro_pelota(int(n), v, camara, taller, pincel, preparadas) for n in pelota.FUENTE]
            filas, dibujos, imagenes = map(list, zip(*registros))
            validar_visibilidad(filas, original[v]["dibujos"], ("muestras", "visibles", "cruces"), "pixeles_marca")
            assert filas == comparacion[nombre]["candidato"]["filas"]
            archivo = destino / nombre
            hashes = pelota.exportar(archivo, imagenes)
            video = examen.verificar_video(archivo, hashes)
            datos[v] = dict(dibujos=filas, video=video)
            informe[nombre] = dict(video=video, resumen=resumen_pelota(filas),
                                   naturalidad=calificar(taller, dibujos, ref), juez=medir_juez(juez, dibujos))
            n = 14 if camara == "fija" else 48
            _, _, foto = cuadro_pelota(n, v, camara, taller, anterior, preparadas)
            bloques.append((f"{camara} {v} · {n}", filas[n // 2]["centro_px"], (foto, imagenes[n // 2])))
        geometria = diagnostico.geometria(datos)
        assert geometria["pruebas_automaticas_pasan"], camara
        informe[camara] = geometria
        guardar(destino / f"mediciones_{camara}.json", datos)
    hoja(destino / "comparacion.png", "Pelota · Contorno antes y después", bloques)
    return destino, informe


def rehacer_cubo(taller, pincel, ref, juez):
    destino = AQUI / "cubo"
    destino.mkdir(exist_ok=True)
    preparadas = (*cubo.escena(taller), *cubo.preparar_piso(taller))
    anterior = director.v5.Pincel()
    comparacion = abrir(AQUI / "comparacion_cubo.json")
    informe, bloques = {}, []
    for camara in CAMARAS:
        original = abrir(CUBO / f"mediciones_{camara}.json")
        registros = [cuadro_cubo(n, camara, taller, pincel, preparadas) for n in cubo.FUENTE]
        filas, dibujos, imagenes, poses, siluetas = map(list, zip(*registros))
        validar_visibilidad(filas, original["dibujos"], ("muestras", "muestras_visibles", "orientacion",
                                                       "pixeles_marca", "pixeles_marca_fuera"), "pixeles_marca")
        assert filas == comparacion[camara]["candidato"]["filas"]
        archivo = destino / camara
        hashes = cubo.exportar(archivo, imagenes)
        video = medir_rueda.verificar_video(archivo.with_suffix(".mp4"), hashes)
        regreso = medir_rueda.regreso(poses[0], poses[-1], preparadas[1], cubo.vista_de)
        geometria = medir_rueda.resumir(filas, video, regreso)
        assert geometria["pasa"] and regreso == original["regreso"], camara
        informe[camara] = dict(video=video, geometria=geometria, regreso=regreso,
                              resumen=resumen_cubo(filas), naturalidad=calificar(taller, dibujos, ref),
                              juez=medir_juez(juez, dibujos))
        por_exceso = []
        for a, b in zip(comparacion[camara]["v5"]["filas"], filas, strict=True):
            for p, q in zip(a["puntas"], b["puntas"], strict=True):
                assert p["vertices"] == q["vertices"]
                for punta, (antes, despues) in enumerate(zip(p["exceso_px"], q["exceso_px"], strict=True)):
                    por_exceso.append((antes - despues, a["cuadro"], p["extremos_px"][punta]))
        vistos = set()
        for _, n, xy in sorted(por_exceso, reverse=True):
            if n in vistos:
                continue
            _, _, foto, _, _ = cuadro_cubo(n, camara, taller, anterior, preparadas)
            centro = np.clip(xy, [83, 83], [cubo.LADO - 83, cubo.LADO - 83])
            bloques.append((f"{camara} · {n}", centro, (foto, imagenes[n // 2])))
            vistos.add(n)
            if len(vistos) == 2:
                break
        guardar(destino / f"mediciones_{camara}.json", dict(dibujos=filas, video=video, regreso=regreso,
                                                          resumen=geometria))
    hoja(destino / "comparacion.png", "Cubo · Puntas de las aristas antes y después", bloques)
    return destino, informe


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tipo", choices=["pelota", "cubo"])
    args = ap.parse_args()
    torch.set_num_threads(3)
    cm = diagnostico.cm
    ref = cm.RefOS(diagnostico.contornos(cm.REFERENCIA))
    taller, pincel = director.Taller(), director.Pincel()
    producir, origen = (rehacer_pelota, PELOTA) if args.tipo == "pelota" else (rehacer_cubo, CUBO)
    destino, informe = producir(taller, pincel, ref, juez_de_referencia(origen))
    guardar(destino / "examen.json", dict(director="v6", mano=taller.mano, tomas=informe))
    print(f"Videos verificados en {destino}", flush=True)


if __name__ == "__main__":
    main()
