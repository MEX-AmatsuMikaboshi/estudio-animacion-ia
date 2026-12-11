"""Regenera el examen T21, los tres giros y los datos de cada cuadro con la mano en CPU."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageSequence
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parents[3] / "herramientas"), str(AQUI.parents[1] / "director")]
import trazo_director_v2 as td
from revisar_tapado import adentro

LADO = 480
FPS = 12
SS = 3
GROSOR = 3.0
TINTA_MARCA = (129, 55, 35)
CORNERS = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
                    [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
CARAS = {"frente": [0, 3, 2, 1], "detras": [4, 5, 6, 7], "derecha": [1, 2, 6, 5],
         "izquierda": [0, 4, 7, 3], "arriba": [3, 7, 6, 2], "abajo": [0, 1, 5, 4]}


def guardar(nombre, datos):
    (AQUI / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def leer(nombre):
    return json.loads((AQUI / nombre).read_text(encoding="utf-8"))


def cruz2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def bordes(puntos):
    return puntos, np.roll(puntos, -1, axis=0)


def distancia_al_borde(puntos, a, b):
    ab = b - a
    ap = puntos[:, None, :] - a
    propor = np.sum(ap * ab, axis=2) / np.maximum(np.sum(ab * ab, axis=1), 1e-18)
    return np.linalg.norm(ap - np.clip(propor, 0, 1)[..., None] * ab, axis=2).min(axis=1)


def depth_triangulo(xy, t, z):
    """Profundidad del triángulo en el papel, interpolando 1/z en coordenadas baricéntricas."""
    ab, ac = t[1:] - t[0]
    den = cruz2(ab, ac)
    if abs(den) <= 1e-10:
        return np.full(len(xy), np.inf)
    x = xy - t[0]
    s, r = cruz2(x, ac) / den, cruz2(ab, x) / den
    o = 1 - s - r
    dentro = (s >= -1e-10) & (r >= -1e-10) & (o >= -1e-10)
    profundidad = np.full(len(xy), np.inf)
    profundidad[dentro] = 1 / (o[dentro] / z[0] + s[dentro] / z[1] + r[dentro] / z[2])
    return profundidad


def depth_cara(xy, t, z):
    diag = [0, 2, 3]
    return np.minimum(depth_triangulo(xy, t[:3], z[:3]), depth_triangulo(xy, t[diag], z[diag]))


class Referencia:
    """Proyecta las caras completas y compara sus profundidades en el papel."""

    def __init__(self, vista, indice, cara):
        self.vista = vista
        poligonos, profundidad = [], []
        self.aristas = []
        for i, fig in enumerate(vista.figs):
            esquinas = (CORNERS * np.asarray(fig.tam) / 2) @ fig.R.T + fig.c
            q = vista.cam.a_camara(esquinas)
            px = vista.desp + vista.esc * vista.cam.focal * q[:, :2] * [1, -1] / q[:, 2:3]
            if i == indice:
                kc = CARAS[cara]
                self.cara, self.depth_cara = px[kc], q[kc, 2]
                v0, v1, v2 = esquinas[kc[:3]]
                n = np.cross(v1 - v0, v2 - v0)
                n /= np.linalg.norm(n)
                if n @ (fig.c - v0) > 0:
                    n = -n
                self.distancia = float(n @ (vista.cam.posicion - v0))
                self.aristas.append(bordes(px[kc]))
            else:
                self.aristas.append(bordes(px[ConvexHull(px).vertices]))
                for ids in CARAS.values():
                    poligonos.append(px[ids])
                    profundidad.append(q[ids, 2])
        self.oclusores = list(zip(poligonos, profundidad))
        self.a, self.b = (np.concatenate(x) for x in zip(*self.aristas))

    @property
    def orientacion(self):
        if abs(self.distancia) <= 1e-9:
            return "canto"
        return "frente" if self.distancia > 0 else "espaldas"

    def predecir(self, xy):
        libre = np.zeros(len(xy), bool)
        if self.orientacion == "frente":
            z = depth_cara(xy, self.cara, self.depth_cara)
            libre = np.isfinite(z)
            for q, profundidad in self.oclusores:
                libre &= depth_cara(xy, q, profundidad) >= z - 1e-8
        return libre, distancia_al_borde(xy, self.a, self.b)


def varios_pasos(marca, p3, libres, cerca):
    """Recorre rayos seleccionados en 4 000 pasos y usa la prueba de interior de T18."""
    if not marca.otras or marca.orientacion != "frente":
        return 0, 0
    o = marca.vista.cam.posicion
    s = (np.arange(4000) + .5)[:, None] / 4000
    cuenta = desacuerdos = 0
    for i in np.linspace(0, len(p3) - 1, 5).round().astype(int):
        if cerca[i]:
            continue
        camino = o + s * (p3[i] - o)
        tapado = any(adentro(f, camino).any() for f in marca.otras)
        desacuerdos += int(bool(libres[i]) == tapado)
        cuenta += 1
    return cuenta, desacuerdos


def examinar(marca, ref):
    franjas = []
    proyecciones = []
    for t in marca.trazos:
        xy = marca.proyectar(t["curva"])
        p = td.muestras_calcomania(xy, LADO)
        _, vista = marca.clasificar(p)
        libre, borde = ref.predecir(p)
        cerca = borde <= 1
        pasos_px = np.linalg.norm(np.diff(p, axis=0), axis=1)
        dist = float(pasos_px.sum())
        area = float(np.sum(pasos_px * (vista[:-1] * .5 + vista[1:] * .5)))
        # Los puntos homólogos conservan su identidad antes de cualquier corte.
        proyecciones.append(marca.proyectar(t["uv"]))
        originales_3d = marca.cara.puntos(t["uv"])
        proy_original = marca.proyectar(t["uv"])
        ref_orig, borde_orig = ref.predecir(proy_original)
        n, fallos = varios_pasos(marca, originales_3d, ref_orig, borde_orig <= 1)
        hueco = vista[0] and vista[-1] and (~vista).any()
        hueco_confirmado = libre[0] and libre[-1] and ((~libre) & (~cerca)).any()
        franjas.append(dict(puntos=len(p), visibles=int(vista.sum()), visibles_ref=int(libre.sum()),
                            en_franja=int(cerca.sum()), desacuerdos=int(np.sum(vista != libre)),
                            desacuerdos_fuera_franja=int(np.sum((vista != libre) & ~cerca)),
                            longitud_px=dist, visible_px=area, paso_max_px=float(pasos_px.max(initial=0)),
                            corte_interior=bool(hueco and hueco_confirmado),
                            rayos_por_pasos=n, desacuerdos_por_pasos=fallos))
    total = sum(f["puntos"] for f in franjas)
    visibles = sum(f["visibles"] for f in franjas)
    estado = ("libre" if visibles == total else "parcial" if visibles else
              "tapada" if marca.orientacion == "frente" else marca.orientacion)
    return dict(orientacion=marca.orientacion, orientacion_ref=ref.orientacion, estado=estado, trazos=franjas), proyecciones


def comprobar_tinta(marcas, ref):
    firme, normal = td.pintar_calcomanias(marcas, LADO, SS, GROSOR)
    firme_construccion, tenue = td.pintar_calcomanias(marcas, LADO, SS, GROSOR, construccion=True)
    alfa = np.asarray(firme)
    y, x = np.nonzero(alfa)
    libres, borde = ref.predecir(np.column_stack((x + .5, y + .5)))
    return dict(pixeles_firmes=len(x), firmes_fuera_franja=int(np.sum(~libres & (borde > 1))),
                firmes_en_franja=int(np.sum(~libres & (borde <= 1))), tinta_normal_tenue=int(np.asarray(normal).max()),
                tinta_construccion_tenue=int(np.asarray(tenue).max()),
                misma_tinta_firme=np.array_equal(alfa, np.asarray(firme_construccion)))


def caminos():
    for nombre in ("vuelta_360", "camara_subiendo", "dos_cubos"):
        guion = leer("dos_cubos.json" if nombre == "dos_cubos" else "cubo.json")
        cam = guion["camara"]
        if nombre == "dos_cubos":
            tramos = ([cam["vuelta"], 0, 0, 62, cam["vuelta"]], [0, 0, 60, 34, 0])
            x = (0, 18, 42, 54, 76)
            v, h = (np.interp(np.arange(x[-1] + 1), x, q) for q in tramos)
        else:
            v = np.linspace(cam["vuelta"], cam["vuelta"] + 360, 61)
            u = np.linspace(0, 1, len(v))
            h = np.full(len(v), cam["altura"], dtype=float)
            if nombre == "camara_subiendo":
                h += (65 - cam["altura"]) * np.minimum(td._suave(u / .24), td._suave((1 - u) / .30))
        yield nombre, guion, [dict(cam, vuelta=float(a), altura=float(b)) for a, b in zip(v, h)]


def referencia(vista):
    return Referencia(vista, 0, "frente")


def control_derecha_y_canto(piezas, preparadas, cam):
    plano = dict(cam, vuelta=0, altura=0)
    vista = td.mirar(piezas, plano, LADO)
    marca, = td.situar_calcomanias(preparadas, piezas, vista)
    # La marca auxiliar tiene un punto arriba a la izquierda y dos abajo a la derecha.
    puntos = marca.proyectar(np.array([[-.27, .31], [.18, -.14], [.33, -.21]]))
    ref = referencia(vista)
    esperado = np.array([ref.cara[0] + (u + .5) * (ref.cara[3] - ref.cara[0])
                         + (v + .5) * (ref.cara[1] - ref.cara[0])
                         for u, v in [(-.27, .31), (.18, -.14), (.33, -.21)]])
    espejo = float(np.linalg.norm(puntos - esperado, axis=1).max())
    vuelta_canto = np.degrees(np.arccos(piezas[0].fondo / (2 * vista.cam.distancia)))
    de_canto = td.mirar(piezas, dict(plano, vuelta=vuelta_canto), LADO)
    marcas_canto = td.situar_calcomanias(preparadas, piezas, de_canto)
    tinta = comprobar_tinta(marcas_canto, referencia(de_canto))
    return dict(error_asimetria_px=espejo, canto=marcas_canto[0].orientacion,
                canto_ref=referencia(de_canto).orientacion, **tinta)


def exportar(nombre, imagenes):
    gif = AQUI / f"{nombre}.gif"
    mp4 = AQUI / f"{nombre}.mp4"
    ms = [10 * (round((i + 1) * 100 / FPS) - round(i * 100 / FPS)) for i in range(len(imagenes))]
    muestrario = Image.new("RGB", (LADO * 3, LADO))
    for j, i in enumerate((0, len(imagenes) // 3, 2 * len(imagenes) // 3)):
        muestrario.paste(imagenes[i], (j * LADO, 0))
    p = muestrario.quantize(colors=128)
    indexadas = [im.quantize(palette=p, dither=Image.Dither.NONE) for im in imagenes]
    indexadas[0].save(gif, save_all=True, append_images=indexadas[1:], duration=ms, loop=0, optimize=False)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                    "-s", f"{LADO}x{LADO}", "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   input=b"".join(im.tobytes() for im in imagenes), check=True)
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                   "-show_entries", "stream=nb_read_frames,width,height", "-of", "json", str(mp4)])
    video = json.loads(out)["streams"][0]
    with Image.open(gif) as im:
        duracion = sum(f.info["duration"] for f in ImageSequence.Iterator(im))
        info = dict(cuadros_gif=im.n_frames, cuadros_mp4=int(video["nb_read_frames"]), ancho=video["width"],
                    alto=video["height"], duracion_gif_ms=duracion, fps=FPS)
    assert info["cuadros_gif"] == info["cuadros_mp4"] == len(imagenes), info
    assert info["ancho"] == info["alto"] == LADO and duracion == sum(ms), info
    return info


def tira(nombre, imagenes, medidas, ids):
    ancho, alto, cols = 260, 221, 5
    hoja = Image.new("RGB", (ancho * cols, alto * ((len(ids) + cols - 1) // cols)), "white")
    dr = ImageDraw.Draw(hoja)
    for i, (j, estado) in enumerate(ids):
        x, y = i % cols * ancho, i // cols * alto
        hoja.paste(imagenes[j].resize((188, 188), Image.Resampling.LANCZOS), (x + 36, y))
        v = medidas[j]["camara"]["vuelta"]
        h = medidas[j]["camara"]["altura"]
        dr.text((x + 18, y + 179), estado, font=td._fuente(17), fill=(25, 27, 30))
        dr.text((x + 18, y + 199), f"Cuadro {medidas[j]['cuadro']}  ·  Giro {v:.0f}°  ·  Altura {h:.0f}°",
                font=td._fuente(14), fill=(74, 80, 90))
    hoja.save(AQUI / nombre)


def marcar_eventos(nombre, filas):
    estados = [f["estado"] for f in filas]
    if nombre == "dos_cubos":
        pleno = estados.index("tapada")
        candidatos = [(t["longitud_px"] - t["visible_px"], i) for i, f in enumerate(filas)
                      for t in f["trazos"] if t["corte_interior"]]
        _, corte = max(candidatos)
        vuelve = next(i for i in range(corte + 1, len(filas)) if estados[i] == "libre")
        parciales = [i for i in range(pleno) if estados[i] == "parcial"]
        parcial = parciales[len(parciales) // 2]
        return [(0, "Marca libre"), (parcial, "Empieza a taparse"), (pleno, "Tapada por el cubo"),
                (corte, "Boca cortada por dentro"), (vuelve, "Los tres trazos vuelven")]
    ida = estados.index("espaldas")
    regreso = next(i for i in range(ida + 1, len(filas)) if estados[i] == "libre")
    return [(0, "Marca de frente"), (ida - 3, "Se estrecha al girar"), (ida, "Se esconde"),
            (regreso + 3, "Vuelve a verse"), (len(filas) - 1, "Regresa a su sitio")]


def resumir(filas):
    trazos = [t for f in filas for t in f["trazos"]]
    return dict(cuadros=len(filas), estados={e: sum(f["estado"] == e for f in filas)
                                           for e in ("libre", "parcial", "tapada", "espaldas", "canto")},
                diferencias_orientacion=sum(f["orientacion"] != f["orientacion_ref"] for f in filas),
                cortes_interiores=sum(any(t["corte_interior"] for t in f["trazos"]) for f in filas),
                diferencia_presencia=sum((f["tinta"]["pixeles_firmes"] > 0) !=
                                         any(t["visibles_ref"] > 0 for t in f["trazos"]) for f in filas),
                paso_max_px=max(t["paso_max_px"] for t in trazos),
                max_tenue=max(f["tinta"]["tinta_construccion_tenue"] for f in filas),
                firme_igual=all(f["tinta"]["misma_tinta_firme"] for f in filas),
                **{k: sum(t[k] for t in trazos) for k in ("puntos", "en_franja", "desacuerdos",
                                                        "desacuerdos_fuera_franja", "rayos_por_pasos",
                                                        "desacuerdos_por_pasos")},
                **{k: sum(f["tinta"][k] for f in filas) for k in ("firmes_fuera_franja", "firmes_en_franja",
                                                                "tinta_normal_tenue")})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-geometria", action="store_true", help="comprueba las tres cámaras sin dibujar ni exportar")
    args = ap.parse_args()
    import torch
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    resumen, tiras = {}, {}
    for nombre, g, cams in caminos():
        limpio, piezas, _ = td.leer_guion(g)
        preparadas = td.preparar_calcomanias(limpio["calcomanias"], taller, limpio["semilla"])
        filas, imagenes, posiciones = [], [], []
        for j, cam in enumerate(cams):
            vista = td.mirar(piezas, cam, LADO)
            marcas = td.situar_calcomanias(preparadas, piezas, vista)
            ref = referencia(vista)
            fila, puntos = examinar(marcas[0], ref)
            tinta = comprobar_tinta(marcas, ref)
            filas.append(dict(cuadro=j + 1, camara=cam, tinta=tinta, **fila))
            posiciones.append(np.concatenate(puntos))
            if not args.solo_geometria:
                r = td.dibujar_guion(g, LADO, camara=cam, taller=taller)
                imagenes.append(td.pintar_cuadro(r, LADO, ss=SS, grosor=GROSOR, color_calcomania=TINTA_MARCA))
                filas[-1]["mano_cubos"] = r["medidas"]
                if j % 15 == 0:
                    print(f"{nombre} · cuadro {j + 1}/{len(cams)}", flush=True)
        lado_cara = np.linalg.norm(np.diff(np.vstack([ref.cara, ref.cara[0]]), axis=0), axis=1).max()
        max_px = float(np.linalg.norm(posiciones[-1] - posiciones[0], axis=1).max())
        retorno = dict(puntos=len(posiciones[0]), error_px=max_px, error_pct=100 * max_px / float(lado_cara),
                       lado_proyectado_px=float(lado_cara), libre_antes_y_despues=filas[0]["estado"] == filas[-1]["estado"] == "libre")
        resumen[nombre] = dict(**resumir(filas), retorno=retorno)
        print(nombre, json.dumps(resumen[nombre], ensure_ascii=False), flush=True)
        eventos = marcar_eventos(nombre, filas)
        if nombre == "vuelta_360":
            control = control_derecha_y_canto(piezas, preparadas, cams[0])
        if args.solo_geometria:
            continue
        resumen[nombre]["video"] = exportar(nombre, imagenes)
        resumen[nombre]["eventos"] = [{"cuadro": i + 1, "evento": e} for i, e in eventos]
        guardar(f"{nombre}_cuadros.json", filas)
        tiras[nombre] = imagenes, filas, eventos
        if nombre == "vuelta_360":
            guardar("trazos_en_la_cara.json", [
                dict(pieza=m["pieza"], cara=m["cara"], trazos=[
                    dict(uv=t["uv"].tolist(), tiempo_ms=t["xy_t"][:, 2].tolist(), presion=t["presion"],
                         pausa_ms=t["pausa_ms"], por_la_mano=t["por_la_mano"]) for t in m["trazos"]])
                for m in preparadas
            ])
        if nombre == "dos_cubos":
            i = eventos[3][0]
            r = td.dibujar_guion(g, LADO, camara=cams[i], taller=taller)
            td.pintar_cuadro(r, LADO, ss=SS, grosor=GROSOR, construccion=True,
                            color_calcomania=TINTA_MARCA).save(AQUI / "tapado_construccion.png")
            imagenes[i].save(AQUI / "tapado_parcial.png")
    print("Asimetría y canto", control, flush=True)
    if not args.solo_geometria:
        giros = ("vuelta_360", "camara_subiendo", "dos_cubos")
        fotos, datos, indices = [], [], []
        for nombre in giros:
            fotos_giro, datos_giro, eventos = tiras[nombre]
            for i, e in eventos:
                indices.append((len(fotos), e))
                fotos.append(fotos_giro[i])
                datos.append(datos_giro[i])
        tira("tira.png", fotos, datos, indices)
        guardar("examen.json", dict(mano=taller.mano, resolucion=LADO, fps=FPS, giros=resumen, control=control))
    for m in resumen.values():
        assert m["paso_max_px"] <= 1 + 1e-9 and m["max_tenue"] <= 85 and m["firme_igual"], m
        assert not any(m[k] for k in ("diferencias_orientacion", "diferencia_presencia", "desacuerdos_fuera_franja",
                                     "desacuerdos_por_pasos", "firmes_fuera_franja", "tinta_normal_tenue")), m
        assert m["retorno"]["error_pct"] <= 1 and m["retorno"]["libre_antes_y_despues"], m
    assert control["error_asimetria_px"] < 1e-8 and control["canto"] == control["canto_ref"] == "canto"
    assert control["pixeles_firmes"] == control["tinta_construccion_tenue"] == 0


if __name__ == "__main__":
    main()
