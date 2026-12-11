"""Dibuja el cubo de T28 en dos, con el director v5 y la mano en CPU."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.dont_write_bytecode = True

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
NIVEL4 = AQUI.parents[1] / "nivel_4_3d"
T21 = NIVEL4 / "lo_que_no_se_ve"
sys.path[:0] = [str(AQUI), str(AQUI.parents[3] / "herramientas")]
import trazo_director_v5 as director
from trazo_uniones import pintar as pintar_mano

td, e3 = director.td, director.td.e3
LADO, SS, FOCAL = 640, 3, 1120.
FPS, DURACION = 24, 18
FUENTE = tuple(range(0, 4 * DURACION + 1, 2))
PIVOTE_PLANO = np.array([0., .63, 0.])
SEMILLA = 28121
PAPEL, TINTA, SELLO = (252, 251, 248), (38, 36, 36), (146, 65, 44)


def guardar(archivo, datos):
    (AQUI / archivo).write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                                encoding="utf-8")


def pose(n):
    vuelco, resto = divmod(n, DURACION)
    u = resto / DURACION
    angulo = 90. * (vuelco + u * u * (3. - 2. * u))
    R = e3._rot(0., 0., -angulo)
    if vuelco == 4:
        # La pose final asienta con la misma orientación exacta del comienzo.
        R = np.eye(3)
        centro = np.array([2., .5, 0.])
    else:
        apoyo = np.array([vuelco - 1.5, 0., 0.])
        propio = e3._rot(0., 0., 90. * vuelco) @ [.5, -.5, 0.]
        centro = apoyo - R @ propio
    figura = e3.Figura("caja", centro=centro)
    figura.R = R
    return figura, angulo


def vista_de(figura, azimut):
    giro = e3._rot(0., -21., 0.) @ e3._rot(azimut % 360, 0., 0.)
    f = e3.Figura("caja", centro=giro @ (figura.c - PIVOTE_PLANO))
    f.R = giro @ figura.R
    cam = e3.Camara(distancia=10.)
    vista = td.Vista([f], cam, FOCAL, np.array([LADO / 2, LADO / 2]), LADO, 1.)
    return vista, giro


def escena(taller):
    guion = json.loads((T21 / "cubo.json").read_text(encoding="utf-8"))
    guion["calcomanias"][0]["cara"] = "derecha"
    limpio, piezas, _, _ = director.leer_guion(guion)
    marcas = td.preparar_calcomanias(limpio["calcomanias"], taller, limpio["semilla"])
    return piezas, marcas


def contorno(taller, pincel, piezas, vista, semilla):
    grupos = td.lineas_escena(piezas, vista)
    plan, ancho = pincel.planear_escena(taller, grupos, semilla)
    dibujo, info = taller.dibujar(plan, ancho, semilla + 5000)
    pincel.ajustar_dibujo(dibujo, plan, ancho)
    return grupos, [d for d in dibujo if d["tipo"] == "contorno"], info


def preparar_piso(taller):
    marcas = [(-2.68, -.64, .42, .045), (-1.67, -.63, .37, -.016), (-.68, -.63, .27, .009),
              (.24, -.66, .34, .024), (1.22, -.65, .44, .004), (2.25, -.64, .35, -.016),
              (-2.43, .71, .51, .036), (-1.09, .73, .35, -.014), (.29, .73, .41, -.03),
              (1.63, .71, .53, .022)]
    sombra = [(-.41, -.10, .78, .009), (-.46, .015, .91, -.014), (-.36, .125, .69, -.02)]
    guias = [e3.Trazo(100 * np.array([[x, z], [x + .58 * largo, z + dz * .4], [x + largo, z + dz]]),
                      "contorno", "arista", .48, 160.) for x, z, largo, dz in marcas + sombra]
    dibujo, _ = taller.dibujar(guias, 100., SEMILLA + 71)
    return dibujo[:len(marcas)], dibujo[len(marcas):]


def proyectar_piso(trazos, vista, giro, x=0.):
    planos = []
    for d in trazos:
        p = d["xy_t"]
        mundo = np.column_stack((x + p[:, 0] / 100, np.zeros(len(p)), p[:, 1] / 100))
        xy = vista.cam.proyectar((mundo - PIVOTE_PLANO) @ giro.T) * vista.esc + vista.desp
        planos.append(dict(d, xy_t=np.column_stack((xy, p[:, 2]))))
    return planos


def pintar(vista, giro, contornos, marcas, piso, sombra, centro, esquinas):
    im = Image.new("RGB", (LADO * SS, LADO * SS), PAPEL)
    dr = ImageDraw.Draw(im)
    pintar_mano(dr, proyectar_piso(piso, vista, giro), zoom=SS, grosor=1.8, colores={"contorno": (177, 170, 155)})
    oscuro = int(135 + 140 * (centro[1] - .5))
    pintar_mano(dr, proyectar_piso(sombra, vista, giro, centro[0]), zoom=SS, grosor=2.4,
                colores={"contorno": (oscuro + 8, oscuro + 4, oscuro)})
    silueta = vista.cam.proyectar(esquinas) * vista.esc + vista.desp
    hull = silueta[ConvexHull(silueta).vertices]
    dr.polygon([tuple(p) for p in hull * SS], fill=PAPEL)
    pintar_mano(dr, contornos, zoom=SS, grosor=2.9, colores={"contorno": TINTA})
    im = im.resize((LADO, LADO), Image.Resampling.LANCZOS)
    mascara, _ = td.pintar_calcomanias(marcas, LADO, SS, 3.6)
    im.paste(SELLO, mask=mascara)
    return im, mascara, silueta


def exportar(nombre, imagenes):
    temporal = AQUI / f"{nombre}.tmp.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LADO}x{LADO}",
           "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "3", "-qp", "16",
           "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporal)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for im in imagenes:
            crudo = im.tobytes()
            video.stdin.write(crudo)
            video.stdin.write(crudo)
        video.stdin.close()
        if video.wait():
            raise RuntimeError(f"FFmpeg no pudo codificar {nombre}")
    temporal.replace(AQUI / f"{nombre}.mp4")
    return [hashlib.sha256(im.tobytes()).hexdigest() for im in imagenes]


def guardar_trazos(nombre, dibujos):
    largos = [[len(t) for t in d] for d in dibujos]
    np.savez_compressed(AQUI / f"trazos_{nombre}.npz", puntos=np.concatenate([t for d in dibujos for t in d]),
                        trazos=np.cumsum([0] + [n for d in largos for n in d]),
                        dibujos=np.cumsum([0] + [len(d) for d in largos]))


def tira(nombre, imagenes, centros, filas):
    ancho, alto = 284, 251
    papel, tinta, gris = (247, 245, 240), (42, 42, 41), (102, 99, 91)
    im = Image.new("RGB", (5 * ancho + 48, 2 * alto + 116), papel)
    dr = ImageDraw.Draw(im)
    estados = np.array([bool(f["muestras_visibles"]) for f in filas])
    cruces = np.flatnonzero(estados[1:] != estados[:-1]) + 1
    ids = {0, 9, 18, 27, 36}
    for j in cruces:
        if len(ids) + len({j - 1, j} - ids) <= 10:
            ids.update((j - 1, j))
    for j in (4, 14, 23, 32, 5, 19, 15, 7):
        if len(ids) >= 10:
            break
        ids.add(j)
    fuente = td._fuente
    etiqueta = "Cámara fija" if nombre == "fija" else "Cámara en órbita"
    dr.text((29, 19), "El cubo con la carita", fill=tinta, font=fuente(37))
    dr.text((31, 68), f"{etiqueta}  ·  La carita se esconde y vuelve al mismo lado  ·  Dibujado en dos", fill=gris, font=fuente(21))
    for i, j in enumerate(sorted(ids)):
        x, y = 24 + i % 5 * ancho, 106 + i // 5 * alto
        cx, cy = centros[j]
        recorte = imagenes[j].crop((round(cx - 136), round(cy - 96), round(cx + 136), round(cy + 105)))
        im.paste(recorte, (x, y))
        f = filas[j]
        dr.text((x + 11, y + 206), f"Cuadro {f['cuadro']:02}   ·   {f['giro_deg']:.0f}°", fill=tinta, font=fuente(18))
        estado = "Visible" if estados[j] else "Oculta"
        asiento = "  ·  Apoyo plano" if f["cuadro"] % DURACION == 0 else ""
        dr.text((x + 11, y + 227), estado + asiento, fill=SELLO if estados[j] else gris, font=fuente(16))
    im.save(AQUI / f"tira_{nombre}.png")


def main():
    from medir_rueda import ESQUINAS, examinar_cuadro, regreso, resumir, verificar_video
    import torch

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("camara", choices=["fija", "orbita"])
    args = ap.parse_args()
    torch.set_num_threads(4)
    taller, pincel = director.Taller(), director.Pincel()
    piezas, preparadas = escena(taller)
    piso, sombra = preparar_piso(taller)
    imagenes, centros, filas, poses, trazos = [], [], [], [], []
    for n in FUENTE:
        fig, angulo = pose(n)
        azimut = 38. + (360. * n / FUENTE[-1] if args.camara == "orbita" else 0.)
        vista, giro = vista_de(fig, azimut)
        marcas = td.situar_calcomanias(preparadas, piezas, vista)
        grupos, dibujo, _ = contorno(taller, pincel, piezas, vista, SEMILLA)
        esquinas = vista.figs[0].mundo(ESQUINAS)
        im, mascara, silueta = pintar(vista, giro, dibujo, marcas, piso, sombra, fig.c, esquinas)
        filas.append(examinar_cuadro(n, angulo, azimut, fig, vista, giro, marcas[0], mascara, silueta, grupos, dibujo))
        fotos_centro = silueta.mean(0)
        # Un recorte cerca del margen conserva encuadre y papel en la tira.
        centros.append((np.clip(fotos_centro[0], 136, LADO - 136), fotos_centro[1]))
        imagenes.append(im)
        poses.append(fig)
        trazos.append(taller.cm.normalizar(taller.cm.a_tiempo(dibujo)))
        if n % DURACION == 0:
            print(f"{args.camara}: cuadro {n}, giro {angulo:.0f}°", flush=True)
    hashes = exportar(args.camara, imagenes)
    tira(args.camara, imagenes, centros, filas)
    video = verificar_video(AQUI / f"{args.camara}.mp4", hashes)
    retorno = regreso(poses[0], poses[-1], preparadas, vista_de)
    resumen = resumir(filas, video, retorno)
    guardar(f"mediciones_{args.camara}.json", dict(mano=taller.mano, director="v5", semilla=SEMILLA,
            video=video, regreso=retorno, dibujos=filas, resumen=resumen))
    guardar_trazos(args.camara, trazos)
    print(json.dumps(resumen, ensure_ascii=False), flush=True)
    if not resumen["pasa"]:
        raise SystemExit("Falló una prueba automática. Ver el JSON de mediciones.")


if __name__ == "__main__":
    main()
