"""Dibuja y comprueba las vistas de T18 en CPU. Los guiones usan el director existente."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageSequence
import torch

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(PROYECTO / "director"), str(AQUI.parents[3] / "herramientas")]
from preparar import SEMILLA, guardar, leer
import revisar_tapado as rt
import trazo_director as td

e3 = td.e3
COLORES = {"contorno": (25, 27, 32), "construccion": (159, 167, 182), "oculta": (189, 195, 206)}
PASOS = (np.arange(rt.N_PASOS) + 0.5) / rt.N_PASOS
GROSOR_OCULTO = .65
CELDA, CUADRO, FPS = 235, 440, 12


def lineas_para_boceto(piezas, vista):
    """Conserva el contorno del director e incorpora las aristas de atrás como boceto."""
    escena = td.lineas_escena(piezas, vista)
    # La vuelta completa de una elipse o un andamio oscuro duplicaría el borde oculto.
    presente = [(p, [L for L in Ls if L.tipo == "contorno" or
                    (L.tipo == "construccion" and L.sub not in {"elipse", "andamio"})]) for p, Ls in escena]
    bordes = [L for _, Ls in presente for L in Ls if L.tipo == "contorno"]
    ocultas = []
    for i, (pieza, _) in enumerate(escena):
        otras = [f for j, f in enumerate(vista.figs) if i != j]
        suaves = []
        for L in e3.lineas_de(vista.figs[i], vista.cam):
            if L.tipo == "construccion":
                continue
            P3 = td._denso3(L)
            atras = (np.ones(len(P3), dtype=bool) if L.tipo == "oculta" else td.tapados(P3, vista.cam, otras))
            if not atras.any():
                continue
            A, B = td._segmentos(bordes)
            repetido = td._dist_a_segmentos(P3, A, B) < .001 * vista.radio
            for tramo in td._quitar(L, ~atras | repetido, vista.cam, cerrada=L.cerrada):
                P = vista.cam.proyectar(td._denso3(tramo, 12)) * vista.esc + vista.desp
                if e3._largo(P) < 1:
                    continue
                # Los grupos de construcción del director ya saben ordenar rectas y curvas abiertas.
                sub = "andamio" if pieza.figura in {"caja", "piramide"} else "eje"
                suaves.append(replace(tramo, P=P, tipo="construccion", sub=sub, cerrada=False))
                bordes.append(tramo)
        ocultas.append((pieza, suaves))
    return presente, ocultas


def segmentos(polilineas):
    return (np.concatenate([P[:-1] for P in polilineas]), np.concatenate([P[1:] for P in polilineas]))


def muestras_uniformes(A, B):
    largos = np.linalg.norm(B - A, axis=1)
    suma = np.cumsum(largos)
    objetivo = (np.arange(512) + .5) / 512 * suma[-1]
    i = np.searchsorted(suma, objetivo)
    u = 1 - (suma[i] - objetivo) / largos[i]
    return A[i] + u[:, None] * (B[i] - A[i])


def medir_forma(dibujo, escena, lado):
    piezas = {}
    for p, Ls in escena:
        guias = [L.P for L in Ls if L.tipo == "contorno"]
        mano = [d["xy_t"][:, :2] for d in dibujo if d["pieza"] == p.nombre and d["tipo"] == "contorno"]
        if bool(guias) != bool(mano):
            raise ValueError(f"Contorno ausente o añadido: {p.nombre}")
        if not guias:
            piezas[p.nombre] = dict(visible=False)
            continue
        A, B = segmentos(guias)
        C, D = segmentos(mano)
        ida = td._dist2d(muestras_uniformes(C, D), A, B)
        vuelta = td._dist2d(muestras_uniformes(A, B), C, D)
        piezas[p.nombre] = dict(visible=True, forma_media_pct=float(100 * ida.mean() / lado),
                                cobertura_p95_pct=float(100 * np.percentile(vuelta, 95) / lado))
    valores = [f for f in piezas.values() if f["visible"]]
    return dict(piezas=piezas, forma_media_pct=max(f["forma_media_pct"] for f in valores),
                cobertura_p95_pct=max(f["cobertura_p95_pct"] for f in valores))


def verificar_tapado(vista, escena):
    """Usa adentro() y los 4000 pasos del revisor existente sobre las cámaras nuevas."""
    cam, O = vista.cam, vista.cam.posicion
    res = Counter(puntos=0, tapados=0, desacuerdos=0, roces_si_no=0, puntos_contorno=0, firmes_tapados=0)
    por_pieza = {}

    def contar(P, otras):
        X = O + PASOS[None, :, None] * (P[:, None, :] - O)
        return np.maximum.reduce([rt.adentro(f, X.reshape(-1, 3)).reshape(len(P), -1).mean(1) for f in otras])

    for i, (p, finales) in enumerate(escena):
        otras = [f for j, f in enumerate(vista.figs) if j != i]
        crudas = [L for L in e3.lineas_de(vista.figs[i], cam) if L.tipo == "contorno"]
        totales = Counter(puntos=0, tapados=0, desacuerdos=0, roces_si_no=0, puntos_contorno=0, firmes_tapados=0)
        for L in crudas:
            P = td._denso3(L, 40)
            a, b = td.cuanto_adentro(P, cam, otras), contar(P, otras)
            totales.update(puntos=len(P), tapados=int((b > td.ROCE).sum()),
                           desacuerdos=int((np.abs(a - b) > 2 / rt.N_PASOS + 1e-12).sum()),
                           roces_si_no=int(((a > td.ROCE) != (b > 0)).sum()))
        for L in finales:
            if L.tipo == "contorno":
                P = td._denso3(L, 40)
                totales.update(puntos_contorno=len(P), firmes_tapados=int((contar(P, otras) > .005).sum()))
        res.update(totales)
        por_pieza[p.nombre] = dict(totales)
    return dict(res, piezas=por_pieza)


def dibujar(piezas, cam, taller, lado_px, semilla, revisar):
    vista = td.mirar(piezas, cam, lado_px)
    escena, ocultas = lineas_para_boceto(piezas, vista)
    plan, _ = td.planear_escena(escena, semilla)
    aun_visible = [L.P for _, Ls in escena for L in Ls if L.tipo == "contorno"]
    lado = float(np.ptp(np.concatenate(aun_visible), axis=0).max())
    plan_oculto, _ = td.planear_escena(
        [(p, Ls + [L for L in firmes if L.tipo == "contorno"])
         for (p, Ls), (_, firmes) in zip(ocultas, escena)], semilla + 1)
    plan_oculto = [t for t in plan_oculto if t.tipo == "construccion"]
    for t in plan_oculto:
        t.tipo = "oculta"
        t.presion *= GROSOR_OCULTO
    plan = [t for t in plan if t.tipo == "construccion"] + plan_oculto + [t for t in plan if t.tipo == "contorno"]
    if not plan:
        raise ValueError("Escena sin trazos")
    plan[0].pausa_ms = 0
    dibujo, info = taller.dibujar(plan, lado, semilla + 5000)
    if not all(np.isfinite(d["xy_t"]).all() and np.all(np.diff(d["xy_t"][:, 2]) >= 0) for d in dibujo):
        raise ValueError("Coordenadas o tiempo inválidos")
    sombra = [d["presion"] for d in dibujo if d["tipo"] == "oculta"]
    tinta = [d["presion"] for d in dibujo if d["tipo"] == "contorno"]
    if not tinta or (sombra and max(sombra) >= min(tinta)):
        raise ValueError("Presión de los trazos ocultos fuera de orden")
    medida = dict(camara=cam, lado_proyectado_px=lado, **medir_forma(dibujo, escena, lado), **info,
                  trazos_ocultos=len(sombra), max_presion_oculta_relativa=max(sombra, default=0) / min(tinta))
    if revisar:
        medida["tapado"] = verificar_tapado(vista, escena)
    im = Image.new("RGB", (3 * lado_px, 3 * lado_px), "white")
    e3.pintar(ImageDraw.Draw(im), dibujo, zoom=3, grosor=2.5 if revisar else 2.6, colores=COLORES)
    return im.resize((lado_px, lado_px), Image.Resampling.LANCZOS), medida


def vistas_examen(escenas, sorteo, taller):
    margen, banda, cabecera = 18, 26, 53
    ancho = 2 * margen + 8 * CELDA
    fila_px = CELDA + banda
    alto = 2 * (cabecera + 3 * fila_px) + 18
    hoja = Image.new("RGB", (ancho, alto), (249, 248, 246))
    dr = ImageDraw.Draw(hoja)
    resultados = {}
    for i, (nombre, (piezas, cam)) in enumerate(escenas.items()):
        resultados[nombre] = []
        y_bloque = i * (cabecera + 3 * fila_px)
        dr.text((margen, y_bloque + 14), nombre.capitalize(), font=td._fuente(26), fill=COLORES["contorno"])
        for j, c in enumerate(sorteo[nombre]):
            x = margen + j % 8 * CELDA
            y = y_bloque + cabecera + j // 8 * fila_px
            im, med = dibujar(piezas, dict(cam, vuelta=c["vuelta"], altura=c["altura"]), taller,
                              CELDA, SEMILLA + i * 100, revisar=True)
            hoja.paste(im, (x, y))
            dr.text((x + 9, y + CELDA + 4), f"{c['fila'].capitalize()} · {c['vuelta']:.2f}° / {c['altura']:+.2f}°",
                    font=td._fuente(15), fill=(73, 76, 83))
            resultados[nombre].append(dict(sector=c["sector"], fila=c["fila"], **med))
            print(f"{nombre} vista {j + 1}/24 | forma {med['forma_media_pct']:.2f}%", flush=True)
    hoja.save(AQUI / "hoja_vistas.png")
    return resultados


def camino(cam, altura_alta):
    alta, baja = altura_alta, cam["altura"]
    alturas = [("ojos", baja)] * 30
    alturas += [("subida", baja + (alta - baja) * td._suave((i + 1) / 15)) for i in range(15)]
    alturas += [("arriba", alta)] * 30
    alturas += [("bajada", alta + (baja - alta) * td._suave((i + 1) / 15)) for i in range(15)]
    return [(fase, dict(cam, vuelta=(cam["vuelta"] + 12 * i) % 360, altura=float(altura)))
            for i, (fase, altura) in enumerate(alturas)]


def animar(nombre, piezas, cam, taller, semilla, alta):
    vistas, imagenes = [], []
    for i, (fase, c) in enumerate(camino(cam, alta), 1):
        im, med = dibujar(piezas, c, taller, CUADRO, semilla, revisar=False)
        vistas.append(dict(cuadro=i, fase=fase, **med))
        imagenes.append(im)
        if i % 10 == 0:
            print(f"{nombre} giro {i}/90", flush=True)
    gif = AQUI / f"{nombre}_girando.gif"
    mp4 = AQUI / f"{nombre}_girando.mp4"
    ms = [round(i * 100 / FPS) * 10 - round((i - 1) * 100 / FPS) * 10 for i in range(1, len(imagenes) + 1)]
    paleta = [0, 0, 0, 255, 255, 255] + [v for c in COLORES.values() for v in c]
    p = imagenes[0].quantize(colors=64)
    p.putpalette(paleta + p.getpalette()[:3 * 64])
    indexadas = [im.quantize(palette=p, dither=Image.Dither.NONE) for im in imagenes]
    indexadas[0].save(gif, append_images=indexadas[1:], save_all=True, duration=ms, loop=0, optimize=False)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                    "-s", f"{CUADRO}x{CUADRO}", "-framerate", str(FPS), "-i", "pipe:0", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   input=b"".join(im.tobytes() for im in imagenes), check=True)
    tira = Image.new("RGB", (5 * 220, 2 * 240), "white")
    dr = ImageDraw.Draw(tira)
    for i, j in enumerate((0, 8, 16, 24, 37, 45, 53, 61, 69, 82)):
        x, y = i % 5 * 220, i // 5 * 240
        tira.paste(imagenes[j].resize((220, 220), Image.Resampling.LANCZOS), (x, y))
        dr.text((x + 8, y + 220), f"{vistas[j]['fase'].capitalize()} · {vistas[j]['camara']['vuelta']:.1f}°",
                font=td._fuente(14), fill=(73, 76, 83))
    tira.save(AQUI / f"tira_{nombre}.png")
    with Image.open(gif) as im:
        distintos, duracion = set(), 0
        for f in ImageSequence.Iterator(im):
            distintos.add(sha256(f.convert("RGB").tobytes()).hexdigest())
            duracion += f.info["duration"]
        if im.n_frames != len(imagenes) or duracion != sum(ms) or any(not v["por_la_mano"] for v in vistas):
            raise ValueError(f"Cuadros, duración o uso de la mano inválidos: {nombre}")
    salida = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                      "-show_entries", "stream=nb_read_frames,width,height", "-of", "json", str(mp4)])
    stream = json.loads(salida)["streams"][0]
    if (int(stream["nb_read_frames"]), stream["width"], stream["height"]) != (len(vistas), CUADRO, CUADRO):
        raise ValueError(f"Video inválido: {nombre}")
    return dict(fps=FPS, cuadros_gif=len(vistas), cuadros_mp4=int(stream["nb_read_frames"]),
                cuadros_gif_distintos=len(distintos), duracion_ms=duracion, cuadros=vistas)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parte", choices=("examen", "giros", "todo"))
    args = p.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    taller = td.Taller("3d")
    escenas = {}
    sorteo = leer("vistas_sorteadas.json")
    for nombre in sorteo["vistas"]:
        g, piezas, avisos = td.leer_guion(leer(f"{nombre}.json"))
        if avisos or len(piezas) != 2:
            raise ValueError(f"Guion inválido: {nombre}: {avisos}")
        escenas[nombre] = (piezas, g["camara"])
    if args.parte in {"examen", "todo"}:
        resultados = vistas_examen(escenas, sorteo["vistas"], taller)
        guardar("examen.json", dict(semilla=SEMILLA, mano=taller.mano, vistas=resultados))
    if args.parte in {"giros", "todo"}:
        for i, (nombre, (piezas, cam)) in enumerate(escenas.items()):
            giros = animar(nombre, piezas, cam, taller, SEMILLA + 100 * i, 62 + 2 * i)
            guardar(f"giro_{nombre}.json", dict(semilla=SEMILLA + 100 * i, mano=taller.mano, **giros))


if __name__ == "__main__":
    main()
