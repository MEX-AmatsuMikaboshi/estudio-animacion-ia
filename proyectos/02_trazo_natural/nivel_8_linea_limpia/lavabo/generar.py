"""Compara los dos modos del mismo lavabo y codifica su giro en CPU."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
CATALOGO = AQUI.parents[1] / "catalogo_objetos"
sys.path[:0] = [str(CATALOGO), str(AQUI)]
from generar import director, torch, v
from profundidad import Auditoria, profundidad_de_guia, pintar as pintar_boceto
from ensambles import Caja
from modelo_limpio import construir
from trazo_linea_limpia import Estilo, arco, pintar_tinta, remuestrear

LADO = 1080
ANCHO = 1920
FPS = 12
ESCALA = LADO / v.LADO
VISTAS_HOJA = [(25., 31.), (145., 12.), (265., 61.), (62., -26.), (324., 47.), (202., 61.)]


def estilo(pieza, linea):
    nombre = linea.extra["nombre"]
    if pieza.startswith("barra_"):
        return Estilo(1.30, (53, 55, 62), curva=False)
    if nombre.startswith("canto_"):
        return Estilo(3.15 if nombre.startswith("canto_alto") else 2.55, curva=False)
    if nombre == "boca_taza":
        return Estilo(2.95)
    if nombre.startswith(("boquilla_", "rejilla_", "base_union")):
        return Estilo(1.55, (52, 55, 62), afinar=not linea.extra["cortes"])
    if nombre.startswith("silueta_"):
        return Estilo(3.20 if pieza in ("cano", "taza") else 2.65)
    return Estilo(1.85, (42, 44, 52), afinar=not linea.extra["cortes"])


def intensidad(imagen, xy):
    return map_coordinates(imagen, (xy[:, 1] - .5, xy[:, 0] - .5), order=1,
                           mode="constant", cval=255, prefilter=False)


def huecos(grupos, imagen):
    gris = np.asarray(imagen.convert("L"))
    cantidad, total, mayor, guiadas = 0, 0., 0., 0.
    por_linea = {}
    for pieza, lineas in grupos:
        for linea in lineas:
            xy, s = remuestrear(linea.P * ESCALA, .50)
            if s[-1] < 8:
                continue
            dominio = (s >= 2) & (s <= s[-1] - 2) if not linea.cerrada else s < s[-1]
            falta = (intensidad(gris, xy) > 200)[dominio]
            paso = s[-1] / (len(s) - 1)
            guiadas += len(falta) * paso
            if linea.cerrada and falta.any() and not falta.all():
                falta = np.roll(falta, -np.flatnonzero(~falta)[0])
            saltos = np.flatnonzero(np.diff(np.r_[False, falta, False]))
            for largo in np.diff(saltos)[::2] * paso:
                if largo >= 2:
                    cantidad += 1
                    total += largo
                    mayor = max(mayor, largo)
                    nombre = f"{pieza.nombre}.{linea.extra['nombre']}"
                    por_linea[nombre] = round(por_linea.get(nombre, 0.) + largo, 3)
    return dict(cortes=cantidad, total_px=round(total, 3), mayor_px=round(mayor, 3),
                guia_medida_px=round(guiadas, 3), por_linea=por_linea)


def giro_entre_pasos(xy):
    puntos, distancia = remuestrear(xy * ESCALA, 4.)
    if distancia[-1] < 35:
        return np.empty(0)
    pasos = np.diff(puntos, axis=0)
    giros = np.diff(np.unwrap(np.arctan2(pasos[:, 1], pasos[:, 0])))
    return np.degrees(np.abs(giros))


def detalle(imagen, vista, auditoria, pares):
    gris = np.asarray(imagen.convert("L"))
    filas = []
    for nombre, piezas, par, mm in pares:
        a, b = par
        if isinstance(piezas, str):
            visibles = auditoria.libres(par, piezas, "guias")
        else:
            visibles = [auditoria.libres(p[None], pieza, "guias")[0]
                        for p, pieza in zip(par, piezas, strict=True)]
        xy = vista.proyectar(par) * ESCALA
        separacion = float(np.linalg.norm(xy[1] - xy[0]))
        contraste, pasa = leer_par(gris, xy, separacion)
        filas.append(dict(nombre=nombre, mm=round(mm, 3), px=round(separacion, 3),
                          visible=bool(all(visibles)), contraste=round(contraste, 1),
                          legible=bool(all(visibles) and pasa), xy=xy.tolist()))
    return filas


def leer_par(gris, xy, separacion):
    pixeles = intensidad(gris, np.vstack((xy, xy.mean(0)))).astype(float)
    tono_bordes = max(pixeles[:2])
    contraste = float(pixeles[2] - tono_bordes)
    return contraste, bool(separacion >= 2 and tono_bordes <= 175 and contraste >= 30)


def recortar_caño(pieza, vista, auditoria):
    """Refina la entrada y salida de oclusión en las curvas pequeñas del grifo."""
    lineas = []
    for guia in pieza.guias(vista):
        puntos = guia.puntos
        proyectados = vista.proyectar(puntos)
        n = np.maximum(1, np.ceil(np.linalg.norm(np.diff(proyectados, axis=0), axis=1) / .22)).astype(int)
        if n.sum() > 16 * v.LADO:
            raise ValueError("La guía fina del grifo supera el límite de muestras.")
        i = np.repeat(np.arange(len(n)), n)
        t = (np.arange(len(i)) - np.r_[0, np.cumsum(n[:-1])][i]) / n[i]
        xyz = np.vstack((puntos[i] + (puntos[i + 1] - puntos[i]) * t[:, None], puntos[-1]))
        libres = auditoria.libres(xyz, pieza.pieza.nombre, "guias")
        lineas.extend(v.fragmentos(xyz, libres, vista, guia.sub, guia.cerrada, guia.nombre))
    return lineas


class Lavabo:
    def __init__(self, guion, entintar=pintar_tinta):
        self.semilla = guion["semilla"]
        self.taller, self.pincel = director.Taller(), director.Pincel()
        self.entintar = entintar
        self.piezas, self.pares = construir(guion)
        self.vertices = np.vstack([p.vertices for p in self.piezas])

    def dibujar(self, giro, altura, ambos=False, observar=None):
        giro = round(giro % 360, 8)
        vista = v.Vista(self.vertices, giro, altura)
        solidos = {p.pieza.nombre: p.solido(vista) for p in self.piezas}
        guias_auditadas = Auditoria(vista, solidos)
        grupos, omisiones = [], {}
        for p in self.piezas:
            nombre = p.pieza.nombre
            if nombre == "cano":
                guias = recortar_caño(p, vista, guias_auditadas)
            else:
                guias, _ = guias_auditadas.recortar(p.pieza, p.guias(vista),
                                                    (nombre,) if isinstance(p, Caja) else ())
            grupos.append((p.pieza, guias))
            omisiones[nombre] = (nombre,)
        plan, lado = self.pincel.planear_escena(self.taller, grupos, self.semilla)
        dibujo, cuenta = self.taller.dibujar(plan, lado, self.semilla + 5000)
        self.pincel.ajustar_dibujo(dibujo, plan, lado)
        aud_limpia = Auditoria(vista, solidos)
        limpia, trazos = self.entintar(grupos, plan, dibujo, aud_limpia, omisiones, estilo,
                                      v.LADO, LADO, profundidad_de_guia)
        if observar is not None:
            observar(trazos, plan, dibujo)
        detalles = detalle(limpia, vista, guias_auditadas, self.pares)
        boceto, metricas_boceto, aud_boceto = None, {}, Auditoria(vista, solidos)
        if ambos:
            colores = {l.extra["nombre"]: (1.55, (59, 59, 62)) for p, ls in grupos for l in ls
                       if not l.extra["nombre"].startswith("silueta_") and not p.nombre.startswith("barra_")}
            boceto, _ = pintar_boceto(dibujo, plan, aud_boceto, omisiones, colores)
            boceto = boceto.resize(limpia.size, Image.Resampling.LANCZOS)
            metricas_boceto = huecos(grupos, boceto)
        curvaturas = {}
        for clave, caminos in (("boceto", [d["xy_t"][:, :2] for t, d in zip(plan, dibujo, strict=True)
                                            if t.linea.extra["nombre"] == "boca_taza" and not d["repaso"]]),
                                 ("limpia", [xy for _, l, xy, _, _ in trazos
                                             if l.extra["nombre"] == "boca_taza"])):
            valores = np.concatenate([np.empty(0), *(giro_entre_pasos(xy) for xy in caminos)])
            if len(valores):
                curvaturas[clave] = dict(p95_grados=round(float(np.percentile(valores, 95)), 3),
                                          cambios=len(valores))
        auditorias = (guias_auditadas, aud_limpia, aud_boceto)
        nombres = ("guias", "tinta_limpia", "tinta_boceto")
        conteos = {n: sum(a.muestras.values()) for n, a in zip(nombres, auditorias, strict=True)}
        cierres = [float(np.linalg.norm(xy[0] - xy[-1]) * ESCALA)
                   for _, l, xy, _, _ in trazos if l.cerrada]
        n_desague = sum(l.extra["nombre"] == "desague" for _, l, *_ in trazos)
        datos = dict(giro=giro, altura=altura, continuidad=dict(boceto=metricas_boceto, limpia=huecos(grupos, limpia)),
                     curvatura=curvaturas, detalles=detalles, cierres=len(cierres),
                     max_cierre_px=max(cierres, default=0.), desague_visible=n_desague > 0,
                     comparaciones=conteos, desacuerdos=sum(sum(a.desacuerdos.values()) for a in auditorias),
                     mano=dict(trazos=cuenta["trazos"], aprendidos=cuenta["por_la_mano"]))
        return boceto, limpia, datos


def fuente(tam, negrita=False):
    ruta = Path(os.environ["WINDIR"]) / "Fonts" / ("segoeuib.ttf" if negrita else "segoeui.ttf")
    return ImageFont.truetype(str(ruta), tam)


def hoja(salida, vistas):
    ancho, celda, alto_fila = 1160, 362, 350
    papel = Image.new("RGB", (ancho, 126 + alto_fila * ((len(vistas) + 1) // 2)), "#f3f1ec")
    pluma = ImageDraw.Draw(papel)
    pluma.text((34, 22), "Lavabo · boceto y línea limpia", fill="#1d222b", font=fuente(37, True))
    pluma.text((35, 72), "Mismo modelo, encuadre y mano 3D en cada pareja", fill="#535a61", font=fuente(20))
    # Una pareja por fila, a un tamaño que permite comparar el contorno de un vistazo.
    if len(vistas) > 1:
        alto_fila, celda = 285, 262
        papel = papel.crop((0, 0, ancho, 113 + alto_fila * ((len(vistas) + 1) // 2)))
        pluma = ImageDraw.Draw(papel)
    else:
        celda = 500
        papel = papel.crop((0, 0, ancho, 464))
        pluma = ImageDraw.Draw(papel)
    for i, (boceto, limpia, datos) in enumerate(vistas):
        x = 34 + (i % 2) * 559 if len(vistas) > 1 else 70
        y = 102 + (i // 2) * alto_fila
        pluma.text((x, y), f"Giro {datos['giro']:g}°   ·   Altura {datos['altura']:g}°",
                   fill="#454c57", font=fuente(17, True))
        for k, (imagen, modo) in enumerate(((boceto, "Boceto v6"), (limpia, "Línea limpia"))):
            izquierda = x + (celda + 8) * k
            recorte = imagen.crop((45, 70, 1035, 1010))
            alto = int(celda * .85) if len(vistas) > 1 else 305
            recorte.thumbnail((celda, alto), Image.Resampling.LANCZOS)
            pluma.rectangle((izquierda, y + 27, izquierda + celda, y + 29 + alto), fill="white")
            papel.paste(recorte, (izquierda + (celda - recorte.width) // 2, y + 28))
            pluma.text((izquierda + 9, y + 34), modo, fill="#454c57", font=fuente(14))
    papel.save(salida)


def detalle_hoja(salida, vistas):
    familias = (("canto", "Canto de la cubierta", 210),
                ("boquilla", "Boquilla del grifo", 105),
                ("junta base", "Junta del grifo", 110),
                ("barra", "Rejilla del desagüe", 88))
    papel = Image.new("RGB", (1160, 506), "#f3f1ec")
    pluma = ImageDraw.Draw(papel)
    pluma.text((33, 22), "Detalles del lavabo", fill="#1d222b", font=fuente(37, True))
    pluma.text((35, 72), "Recortes ampliados del dibujo a 1080p", fill="#535a61", font=fuente(20))
    for i, (familia, titulo, ventana) in enumerate(familias):
        opciones = [(d, imagen, datos) for _, imagen, datos in vistas for d in datos["detalles"]
                    if d["nombre"].startswith(familia) and d["visible"]]
        if not opciones:
            continue
        d, imagen, datos = max(opciones, key=lambda t: (t[0]["legible"], t[0]["contraste"]))
        x, y = np.mean(d["xy"], axis=0)
        celda = (int(x - ventana / 2), int(y - ventana / 2),
                 int(x + ventana / 2), int(y + ventana / 2))
        panel = imagen.crop(celda).resize((260, 260), Image.Resampling.LANCZOS)
        px = 35 + i * 276
        papel.paste(panel, (px, 111))
        pluma.text((px, 393), titulo, fill="#222935", font=fuente(19, True))
        pluma.text((px, 424), f"{d['mm']:g} mm · {d['px']:.1f} px de separación",
                   fill="#535a61", font=fuente(15))
        pluma.text((px, 450), f"Giro {datos['giro']:g}° · altura {datos['altura']:g}°",
                   fill="#535a61", font=fuente(15))
    papel.save(salida)


def camino():
    for altura in (12., 61.):
        for i in range(49):
            yield 25 + i * 7.5, altura
        if altura == 12:
            for i in range(1, 13):
                u = i / 13
                yield 25., 12 + (61 - 12) * u * u * (3 - 2 * u)


def comprobar_detalle_video(ruta, cuadros):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-threads", "2", "-i", str(ruta), "-an",
           "-f", "rawvideo", "-pix_fmt", "gray", "-threads", "2", "pipe:1"]
    tam = ANCHO * LADO
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as video:
        for cuadro in cuadros:
            datos = video.stdout.read(tam)
            if len(datos) != tam:
                raise RuntimeError("Falta un cuadro del giro al decodificar.")
            gris = np.frombuffer(datos, np.uint8).reshape(LADO, ANCHO)
            for d in cuadro["detalles"]:
                xy = np.asarray(d["xy"]) + [(ANCHO - LADO) / 2, 0]
                contraste, legible = leer_par(gris, xy, d["px"])
                d.update(contraste_mp4=round(contraste, 1), legible_mp4=bool(d["visible"] and legible))
        extra = video.stdout.read(1)
        if extra or video.wait():
            raise RuntimeError("La decodificación de control no terminó correctamente.")


def resumir(datos):
    hoja = datos["hoja"]
    giro = datos.get("giro", [])
    resumen = dict(vistas_hoja=len(hoja), dibujos_giro=len(giro))
    for modo in ("boceto", "limpia"):
        filas = [d["continuidad"][modo] for d in hoja]
        giros = [d["curvatura"][modo]["p95_grados"] for d in hoja if modo in d["curvatura"]]
        resumen[modo] = dict(cortes=sum(d["cortes"] for d in filas),
                             longitud_cortes_px=round(sum(d["total_px"] for d in filas), 3),
                             mayor_corte_px=max(d["mayor_px"] for d in filas),
                             mediana_de_p95_grados=round(float(np.median(giros)), 3))
    resumen["giro_limpia"] = dict(cortes=sum(d["continuidad"]["limpia"]["cortes"] for d in giro),
                                  mayor_corte_px=max((d["continuidad"]["limpia"]["mayor_px"] for d in giro),
                                                    default=0.))
    resumen["comparaciones"] = {k: sum(d["comparaciones"][k] for d in hoja + giro)
                               for k in hoja[0]["comparaciones"]}
    resumen["desacuerdos"] = sum(d["desacuerdos"] for d in hoja + giro)
    resumen["cierres"] = sum(d["cierres"] for d in hoja + giro)
    resumen["max_cierre_px"] = max(d["max_cierre_px"] for d in hoja + giro)
    resumen["trazos_aprendidos"] = sum(d["mano"]["aprendidos"] for d in hoja + giro)
    resumen["trazos_total"] = sum(d["mano"]["trazos"] for d in hoja + giro)
    detalle_hojas = [m for d in hoja for m in d["detalles"] if m["legible"]]
    if detalle_hojas:
        resumen["detalle_min_hoja"] = min(detalle_hojas, key=lambda d: (d["mm"], d["px"]))
    for familia in ("barra", "boquilla", "canto", "junta base"):
        disponibles = [(i + 1, d, m) for i, d in enumerate(giro) for m in d["detalles"]
                       if m["nombre"].startswith(familia) and m["legible_mp4"]]
        if disponibles:
            indice, fila, detalle = min(disponibles, key=lambda t: (t[2]["mm"], t[2]["px"]))
            resumen.setdefault("detalle_mp4", {})[familia] = dict(
                cuadros_legibles=len({i for i, _, _ in disponibles}), cuadro_min=indice,
                giro=fila["giro"], altura=fila["altura"], mm=detalle["mm"], px=detalle["px"],
                contraste=detalle["contraste_mp4"])
    return resumen


def generar(salida, previa, pulir_cano=False):
    guion = json.loads((CATALOGO / "lavabo" / "guion.json").read_text(encoding="utf-8"))
    if pulir_cano:
        from trazo_linea_limpia_v2 import pintar_tinta as pulir_tinta
        lavabo = Lavabo(guion, pulir_tinta)
    else:
        lavabo = Lavabo(guion)
    capturas = [lavabo.dibujar(*p, ambos=True) for p in VISTAS_HOJA]
    hoja(salida / "boceto_y_linea.png", capturas)
    detalle_hoja(salida / "detalle.png", capturas)
    resumen = dict(mode="vista previa" if previa else "giro completo", hoja=[d for _, _, d in capturas])
    if not previa:
        ruta = salida / "giro_limpio.mp4"
        comandos = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt",
                    "rgb24", "-s", f"{ANCHO}x{LADO}", "-framerate", str(FPS), "-i", "pipe:0",
                    "-an", "-c:v", "libx264", "-threads", "3", "-pix_fmt", "yuv420p", "-crf", "17",
                    "-movflags", "+faststart", str(ruta)]
        cuadros, inicio, regreso, tiras = [], {}, {}, []
        with subprocess.Popen(comandos, stdin=subprocess.PIPE) as video:
            lienzo = Image.new("RGB", (ANCHO, LADO), "white")
            for i, (giro, altura) in enumerate(camino()):
                _, imagen, d = lavabo.dibujar(giro, altura)
                cuadros.append(d)
                if i in (0, 12, 24, 36, 61, 73, 85, 97):
                    tiras.append((imagen, f"{d['giro']:g}° · {altura:g}°"))
                lienzo.paste(imagen, ((ANCHO - LADO) // 2, 0))
                video.stdin.write(lienzo.tobytes())
                if giro == 25 and altura in (12., 61.):
                    inicio[altura] = imagen.tobytes()
                if giro == 385:
                    regreso[altura] = imagen.tobytes() == inicio[altura]
                if i % 12 == 0:
                    print(f"Dibujo {i + 1}", flush=True)
            video.stdin.close()
            if video.wait():
                raise RuntimeError("FFmpeg no pudo codificar el giro.")
        formato = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", str(ruta)]))["streams"][0]
        if (int(formato["nb_read_frames"]), formato["width"], formato["height"], formato["r_frame_rate"]) != (
                len(cuadros), ANCHO, LADO, f"{FPS}/1"):
            raise RuntimeError(f"El video no coincide con las medidas previstas: {formato}")
        comprobar_detalle_video(ruta, cuadros)
        v.hoja(salida / "tira.png", [im for im, _ in tiras], [t for _, t in tiras], 4, 245)
        resumen.update(giro=cuadros, video=formato, regreso_identico=regreso)
    resumen["resumen"] = resumir(resumen)
    v.guardar(salida / "medidas.json", resumen)
    print("Medidas y dibujos guardados.", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--previa", action="store_true")
    modo.add_argument("--resumir", action="store_true")
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--pulir-cano", action="store_true")
    args = ap.parse_args()
    destino = AQUI / "pulido" if args.pulir_cano else AQUI
    args.salida = args.salida or (destino / "previa" if args.previa else destino)
    if args.resumir:
        ruta = args.salida / "medidas.json"
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        datos["resumen"] = resumir(datos)
        v.guardar(ruta, datos)
        print(json.dumps(datos["resumen"], indent=2, ensure_ascii=True))
        return
    torch.set_num_threads(3)
    args.salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.salida, prefix=".lavabo_") as carpeta:
        generar(Path(carpeta), args.previa, args.pulir_cano)
        for archivo in Path(carpeta).iterdir():
            shutil.move(archivo, args.salida / archivo.name)


if __name__ == "__main__":
    main()
