"""Regenera las vistas, la vuelta y el examen de un guion de taza, en CPU."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
OBJETOS = PROYECTO / "nivel_4_3d" / "objetos_reales"
MOVIMIENTO = PROYECTO / "nivel_5_movimiento"
sys.path[:0] = [str(p) for p in (AQUI, PROYECTO.parents[1] / "herramientas", OBJETOS, OBJETOS / "taza",
                                 OBJETOS.parent / "elipse_caja")]
import comun as cm
from dibujar import densificar
from examen import regreso
from mallas import CarasProyectadas, Rayos
from modelo import Taza
import trazo_director_v6 as director
import trazo_juez as tj
from trazo_uniones import pintar as pintar_trazos
import vuelta as v

JUEZ = MOVIMIENTO / "cubo_rueda" / "juez_cpu.pt"
td = director.td


def preparar(taza, vertices, triangulos, giro, altura):
    vista = v.Vista(vertices, giro, altura)
    rayos = Rayos(triangulos, vista.ojo)
    profundidad = CarasProyectadas(triangulos, vista)
    grupos, guias = [], {}
    centro = np.array([[0, taza.fondo, 0]])
    visible = bool(rayos.libres(centro)[0])
    muestras, desacuerdos = 1, int(visible != profundidad.libres(centro)[0])
    for nombre, curvas in zip(("cuerpo", "asa"), taza.guias(vista.ojo), strict=True):
        lineas = []
        for etiqueta, puntos, sub, cerrada in curvas:
            puntos = densificar(puntos, vista.proyectar)
            libres = rayos.libres(puntos)
            muestras += len(puntos)
            desacuerdos += int(np.count_nonzero(libres != profundidad.libres(puntos)))
            fragmentos = v.fragmentos(puntos, libres, vista, sub, cerrada, nombre=etiqueta)
            guias[etiqueta] = dict(muestras=len(puntos), visibles=int(libres.sum()),
                                  fragmentos=len(fragmentos))
            lineas.extend(fragmentos)
        grupos.append((td.Pieza(nombre, "cilindro", 1, 1, 1), lineas))
    return grupos, dict(muestras=muestras, desacuerdos=desacuerdos, fondo_centro_visible=visible,
                         asa_visible=any(d["fragmentos"] for k, d in guias.items() if k.startswith("asa_")),
                         guias=guias)


def dibujar(taller, pincel, grupos, semilla):
    plan, lado = pincel.planear_escena(taller, grupos, semilla)
    trazos, cuenta = taller.dibujar(plan, lado, semilla + 5000)
    pincel.ajustar_dibujo(trazos, plan, lado)
    origen = [t.linea for t in plan]
    imagen, cortados = v.pintar(trazos, origen)
    forma = td.medir_forma(trazos, [l for _, lineas in grupos for l in lineas], lado)
    return imagen, dict(cuenta, **forma, pixeles_recortados_3x=cortados), trazos, origen


def camino(inicio, arriba):
    ruta = td.camino_vuelta(v0=inicio, alto_bajo=0, alto_alto=arriba)
    inicio_subida = next(i for i, (fase, _, _) in enumerate(ruta) if fase == "subiendo")
    giro_alto = next(giro for fase, giro, _ in ruta if fase == "vuelta desde arriba")
    cenital = next(i for i, (fase, _, _) in enumerate(ruta) if fase == "hasta arriba")
    ruta.insert(cenital, ("regreso desde arriba", giro_alto + 360, arriba))
    ruta.insert(inicio_subida, ("regreso a la altura", inicio + 360, 0))
    return ruta


def exportar(salida, imagenes, fps):
    ruta = salida / "vuelta.mp4"
    comandos = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{v.LADO}x{v.LADO}", "-framerate", str(fps), "-i", "pipe:0", "-an", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(ruta)]
    with subprocess.Popen(comandos, stdin=subprocess.PIPE) as video:
        for imagen in imagenes:
            video.stdin.write(imagen.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg no pudo codificar la vuelta.")
    datos = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                      "-count_frames", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate",
                      "-of", "json", str(ruta)]))["streams"][0]
    valida = (int(datos["nb_read_frames"]) == len(imagenes)
              and datos["width"] == datos["height"] == v.LADO and datos["r_frame_rate"] == f"{fps}/1")
    return dict(cuadros=int(datos["nb_read_frames"]), fps=fps, lado_px=v.LADO, valido=valida)


def diagnostico(dibujos, nombre="Taza del catálogo", clase_dibujos="taza"):
    conjuntos = []
    for personas in (cm.REFERENCIA, cm.CONTROL):
        bocetos = cm.cargar_opensketch(personas, con_etiquetas=True)
        conjuntos.append([[t for t, e in zip(b["trazos"], b["etiquetas"], strict=True)
                           if e in cm.GRUPO_CONTORNO] for b in bocetos])
    referencia, control = conjuntos
    ref = cm.RefOS(referencia)
    cpu = torch.device("cpu")
    red = tj.crear_red()
    red.load_state_dict(torch.load(JUEZ, map_location=cpu, weights_only=True))
    aciertos = {}
    for clase, conjunto in (("humanos", control), (clase_dibujos, dibujos)):
        rasgos = [tj.rasgos_entrada(cm.normalizar([t])[0]) for dibujo in conjunto for t in dibujo if len(t) >= 3]
        p = tj.predecir(red, rasgos, cpu, tam=256)
        aciertos[clase] = dict(trazos=len(p), tasa=float(np.mean((p > .5) == (clase == "humanos"))))
    return dict(naturalidad=cm.tn.calificar(dibujos, ref, nombre),
                control_humano=cm.tn.calificar(control, ref, "OpenSketch control"),
                personas_referencia=cm.REFERENCIA, personas_control=cm.CONTROL,
                juez=dict(modelo=JUEZ.relative_to(PROYECTO).as_posix(), clases=aciertos,
                          exactitud_equilibrada=float(np.mean([a["tasa"] for a in aciertos.values()]))))


def generar(ruta, salida, solo_hoja):
    guion = json.loads(ruta.read_text(encoding="utf-8"))
    taza = Taza.desde_guion(guion)
    giro = guion["camara"]["giro_inicial"]
    alturas = guion["camara"]["alturas_hoja"]
    fps = guion["camara"]["dibujos_por_segundo"]
    if (not np.isfinite(giro) or len(alturas) != 3 or not -80 <= alturas[0] < alturas[1] == 0 < alturas[2] <= 80
            or type(fps) is not int or not 1 <= fps <= 24 or type(guion["semilla"]) is not int
            or not 0 <= guion["semilla"] < 2**32):
        raise ValueError("Revisa la cámara, la exposición de los dibujos y la semilla.")
    mallas = taza.mallas()
    vertices = np.vstack([m.vertices for m in mallas])
    triangulos = np.concatenate([m.triangulos for m in mallas])
    geometria = taza.examinar_malla(mallas)
    taller, pincel = director.Taller(), director.Pincel()

    def vista(g, h):
        grupos, med = preparar(taza, vertices, triangulos, g, h)
        im, mano, trazos, origen = dibujar(taller, pincel, grupos, guion["semilla"])
        return im, dict(giro=g, altura=h, **med, **mano), grupos, trazos, origen

    imagenes, filas, titulos = [], [], []
    for h in alturas:
        for g in (giro + 45 * i for i in range(8)):
            im, datos, _, _, _ = vista(g, h)
            imagenes.append(im)
            filas.append(datos)
            titulos.append(f"Giro {g % 360:g}°  ·  Altura {h:g}°")
    v.hoja(salida / "hoja_vistas.png", imagenes, titulos, 8, 236)
    print("Hoja lista con 24 vistas.", flush=True)
    if solo_hoja:
        v.guardar(salida / "prueba_hoja.json", dict(guion=guion, geometria=geometria, hoja=filas))
        return

    inicio, retornos, dibujos, cuadros, video = {}, {}, {}, [], []
    for i, (fase, g, h) in enumerate(camino(giro, alturas[-1])):
        im, datos, grupos, trazos, origen = vista(g, h)
        if i == 0:
            total = td._tiempo_total(trazos)
            video.extend(v.pintar(trazos, origen, total * j / (2 * fps))[0] for j in range(1, 2 * fps + 1))
        if fase.startswith("vuelta"):
            inicio.setdefault(h, (grupos, im))
        if fase.startswith("regreso"):
            guias_inicio, imagen_inicio = inicio[h]
            retornos[fase] = dict(error_pct=regreso(guias_inicio, grupos),
                                   imagen_identica=imagen_inicio.tobytes() == im.tobytes())
        video.append(im)
        cuadros.append(dict(cuadro=i, fase=fase, **datos))
        clave = (round(g % 360, 8), round(h, 8))
        if clave not in dibujos:
            dibujos[clave] = cm.normalizar(cm.a_tiempo([d for d in trazos if d["tipo"] == "contorno"]))
        if i % 48 == 0:
            print(f"Vuelta, dibujo {i}.", flush=True)
    seleccion = np.linspace(0, len(cuadros) - 1, 12, dtype=int)
    v.hoja(salida / "tira.png", [video[2 * fps + i] for i in seleccion],
           [f"Giro {cuadros[i]['giro'] % 360:.0f}°  ·  Altura {cuadros[i]['altura']:.0f}°" for i in seleccion],
           4, 245)
    formato = exportar(salida, video + [video[-1]] * fps, fps)
    diagnosticos = diagnostico(list(dibujos.values()), guion["nombre"])
    todas = filas + cuadros
    nivel = [f for f in cuadros if f["fase"] == "vuelta a la altura"]
    alta = [f for f in cuadros if f["fase"] == "vuelta desde arriba"]
    peor = max(f["forma_media_pct"] for f in todas)
    desacuerdos = sum(f["desacuerdos"] for f in todas)
    pruebas = {
        "mallas": geometria["mallas_cerradas_y_orientadas"] and geometria["error_volumen_cuerpo_pct"] <= .2,
        "forma": peor <= 2,
        "visibilidad_de_guias": desacuerdos == 0,
        "fondo_oculto_a_la_altura_y_visible_desde_arriba": (
            not any(f["fondo_centro_visible"] for f in nivel) and all(f["fondo_centro_visible"] for f in alta)),
        "asa_se_esconde_y_vuelve": 0 < sum(f["asa_visible"] for f in nivel) < len(nivel),
        "cierre_de_las_dos_vueltas": all(r["error_pct"] <= 1 for r in retornos.values()),
        "video": formato["valido"],
        "naturalidad_medida": diagnosticos["naturalidad"]["total"] is not None,
    }
    resumen = dict(vistas_hoja=len(filas), vistas_vuelta=len(cuadros), muestras=sum(f["muestras"] for f in todas),
                   desacuerdos=desacuerdos, peor_forma_media_pct=peor, retorno=retornos,
                   trazos=sum(f["trazos"] for f in todas), de_la_mano=sum(f["por_la_mano"] for f in todas),
                   asa_visible_a_la_altura=sum(f["asa_visible"] for f in nivel), vistas_a_la_altura=len(nivel),
                   fondo_visible_desde_arriba=sum(f["fondo_centro_visible"] for f in alta),
                   vistas_desde_arriba=len(alta), video=formato)
    estados = {p: "APROBADA" if pasa else "FALLIDA" for p, pasa in pruebas.items()}
    estados["revision_externa"] = "NO EJECUTADA"
    v.guardar(salida / "examen.json", dict(guion=guion, mano=taller.mano, director="v6", geometria=geometria,
              criterios=dict(error_forma_pct=2, error_cierre_pct=1, error_volumen_cuerpo_pct=.2,
                             desacuerdos_permitidos=0), pruebas=estados, resumen=resumen,
              diagnosticos=diagnosticos, hoja=filas, vuelta=cuadros))
    print(json.dumps(dict(pruebas=estados, resumen=resumen, naturalidad=diagnosticos["naturalidad"]["total"],
                          juez=diagnosticos["juez"]), ensure_ascii=False), flush=True)
    if not all(pruebas.values()):
        raise SystemExit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("guion", type=Path)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--solo-hoja", action="store_true", help="Dibuja y mide únicamente las 24 vistas.")
    args = ap.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    # El recorte de T22 usa el mismo pintor que el director v6 durante esta ejecución.
    with patch.object(td.e3, "pintar", pintar_trazos):
        generar(args.guion, args.salida, args.solo_hoja)


if __name__ == "__main__":
    main()
