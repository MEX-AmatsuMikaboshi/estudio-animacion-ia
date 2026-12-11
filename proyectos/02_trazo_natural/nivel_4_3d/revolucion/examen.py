"""Regenera y comprueba las hojas, las tiras y las vueltas del examen T26."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy.ndimage import binary_erosion, distance_transform_edt
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parents[3] / "herramientas"))
sys.path.insert(0, str(AQUI.parent / "objetos_reales"))
from guiones import OBJETOS, guion
import trazo_director_v3 as director
import vuelta as v
from trazo_director_contorno import _vecino_en_trazo
from trazo_revolucion import EPS, MARGEN, TOL_ALTURA, Solido, validar_perfil
from trazo_uniones import ContornoConUniones

CELDA_HOJA = 215


def oclusion_independiente(solido, puntos, ojo):
    """Busca material en el tramo del rayo que queda antes del objetivo.

    En cada banda usa el mínimo de la distancia radial cuadrada a la pared exterior.
    Acota por bisección dónde entra y dónde sale. Dentro de ese tramo busca el máximo
    respecto de la pared interior. No usa los eventos ni la fórmula de raíces del director.
    """
    ojo = solido.local(ojo)
    delta = solido.local(puntos) - ojo
    oculto = np.zeros(len(puntos), bool)
    for inferior, superior, hueco, pared in solido.bandas:
        candidatos = np.flatnonzero(~oculto)
        d = delta[candidatos]
        dy = d[:, 1]
        hacia = abs(dy) >= 1e-13
        inicio = np.divide(inferior - ojo[1], dy, where=hacia, out=np.zeros(len(d)))
        fin = np.divide(superior - ojo[1], dy, where=hacia, out=np.zeros(len(d)))
        a = np.maximum(0., np.minimum(inicio, fin))
        b = np.minimum(1 - MARGEN, np.maximum(inicio, fin))
        if inferior + TOL_ALTURA < ojo[1] < superior - TOL_ALTURA:
            b[~hacia] = 1 - MARGEN
        validos = b - a > 1e-12
        if not validos.any():
            continue
        dd, a, b = d[validos], a[validos], b[validos]
        indices = candidatos[validos]
        radial = np.sum(dd[:, [0, 2]] ** 2, axis=1)
        d_radial = dd[:, [0, 2]] @ ojo[[0, 2]]
        radio0_2 = ojo[0] ** 2 + ojo[2] ** 2

        def extremos(pareja, lo, hi, maximo, margen):
            pendiente = (pareja[1] - pareja[0]) / (superior - inferior)
            r0 = pareja[0] + pendiente * (ojo[1] - inferior)
            dr = pendiente * dd[:, 1]
            q = radial - dr ** 2
            l = 2 * (d_radial - r0 * dr)
            constante = radio0_2 - r0 ** 2 + margen

            def f(t):
                return (q * t + l) * t + constante

            usa_vertice = q < -1e-13 if maximo else q > 1e-13
            t = np.divide(-l, 2 * q, where=usa_vertice, out=lo.copy())
            t = np.clip(t, lo, hi)
            fa, fb = f(lo), f(hi)
            elige = (fa > fb) if maximo else (fa < fb)
            mejor = np.where(elige, lo, hi)
            return np.where(usa_vertice, t, mejor), f

        t, f = extremos(pared, a, b, False, EPS)
        entra = f(t) < 0
        if not entra.any():
            continue
        if (hueco == 0).all():
            oculto[indices[entra]] = True
            continue

        def frontera(fuera, dentro):
            for _ in range(28):
                medio = (fuera + dentro) / 2
                adentro = f(medio) < 0
                fuera, dentro = np.where(adentro, fuera, medio), np.where(adentro, medio, dentro)
            return np.where(f(fuera) <= 0, fuera, dentro)

        inicio, fin = frontera(a, t), frontera(b, t)
        u, dentro_del_material = extremos(hueco, inicio, fin, True, -EPS)
        oculto[indices[entra & (dentro_del_material(u) > 0)]] = True
    i = np.flatnonzero(~oculto & (abs(delta[:, 1]) < 1e-13))
    if len(i):
        o = ojo[[0, 2]]
        d = delta[i][:, [0, 2]] * (1 - MARGEN)
        d2 = np.sum(d * d, axis=1)
        u = np.clip(np.divide(-(d @ o), d2, where=d2 > 0, out=np.zeros(len(i))), 0, 1)
        minima = np.sum((o + u[:, None] * d) ** 2, axis=1)
        maxima = np.maximum(o @ o, np.sum((o + d) ** 2, axis=1))
        for r0, r1 in solido.cortes_en_altura(ojo[1]):
            oculto[i] |= (minima < r1 ** 2 - EPS) & ((maxima > r0 ** 2 + EPS) | (r0 == 0))
    return oculto


def comprobar_casos_limite():
    fig = director.td.e3.Figura("cilindro", centro=(0, .5, 0), tam=(1.2, 1., 1.2))
    perfil = validar_perfil([[0, 0], [.6, 0], [.6, .5], [.6, 1], [0, 1]])
    solido = Solido(perfil, {}, fig)
    frente_y_detras = np.array([[0, .5, -.6], [0, .5, .6]])
    ojo = np.array([0, .5, -3])
    assert solido.libres(frente_y_detras, ojo).tolist() == [True, False]
    assert oclusion_independiente(solido, frente_y_detras, ojo).tolist() == [False, True]
    for ojo in (np.array([0, 3, 0]), np.array([0, -3, 0])):
        curvas = solido.curvas(ojo)
        assert len(curvas) == 1 and np.allclose(curvas[0].puntos[0], curvas[0].puntos[-1])
    perfil = validar_perfil([[0, 0], [.6, 0], [.6, 1], [.5, 1], [.5, .2], [0, .2]])
    solido = Solido(perfil, {}, fig)
    fondo = np.array([[0, .2, 0]])
    for ojo, visible in ((np.array([0, .5, -3]), False), (np.array([0, 3, 0]), True)):
        assert bool(solido.libres(fondo, ojo)[0]) == visible
        assert bool(~oclusion_independiente(solido, fondo, ojo)[0]) == visible
    assert director.anillos_del_perfil(perfil) == dict(base=1, boca_exterior=2, boca_interior=3, fondo_interior=4)
    print("Controles: rayo horizontal, vista axial, fondo del vaso y anillos del perfil", flush=True)


def perimetro(solido, vista):
    """Referencia por proyección de discos sucesivos del exterior, sin usar sus tangencias."""
    escala = 4
    tam = vista.lado_px
    im = Image.new("1", (escala * tam, escala * tam))
    dr = ImageDraw.Draw(im)
    tramo = solido.perfil[:int(np.argmax(solido.perfil[:, 1])) + 1]
    t = np.arange(256) * (2 * np.pi / 256)
    r, h = tramo.T
    puntos = np.stack((r[:, None] * np.cos(t), np.broadcast_to(h[:, None], (len(r), len(t))),
                       r[:, None] * np.sin(t)), axis=-1)
    xy = director.proyectar(solido.mundo(puntos.reshape(-1, 3)), vista).reshape(len(r), len(t), 2)
    for i in range(len(xy) - 1):
        vertices = np.vstack((xy[i], xy[i + 1]))
        hull = vertices[ConvexHull(vertices).vertices] * escala
        dr.polygon([tuple(p) for p in hull], fill=1)
    mascara = np.asarray(im.convert("L").resize((tam, tam), Image.Resampling.BOX)) > 127
    return mascara & ~binary_erosion(mascara)


def medir(r):
    vista = r["vista"]
    solido = r["solidos"][0]
    comparaciones, diferencias, ciclos = 0, 0, 0
    por_anillo = {}
    tramos = [p for _, _, p, _ in r["muestras"]]
    indices = np.cumsum([len(t) for t in tramos[:-1]])
    ocultos = oclusion_independiente(solido, np.concatenate(tramos), vista.cam.posicion)
    for (_, curva, puntos, libres), oculto in zip(r["muestras"], np.split(ocultos, indices), strict=True):
        control = ~oculto
        diferencia = int(np.count_nonzero(control != libres))
        comparaciones += len(libres)
        diferencias += diferencia
        if diferencia:
            print("DESACUERDO", curva.nombre, puntos[control != libres][:4].tolist(), flush=True)
        if curva.silueta:
            assert np.linalg.norm(puntos[0] - puntos[-1]) < 1e-8, curva.nombre
            ciclos += 1
        else:
            por_anillo[curva.nombre] = por_anillo.get(curva.nombre, 0) + int(libres.sum())
    assert ciclos > 0
    assert diferencias == 0, diferencias
    fondo = None
    if "fondo_interior" in solido.anillos.values():
        punto = solido.mundo(np.array([[0., solido.perfil[-1, 1], 0.]]))
        fondo = bool(solido.libres(punto, vista.cam.posicion)[0])
        assert fondo == bool(~oclusion_independiente(solido, punto, vista.cam.posicion)[0])
        comparaciones += 1

    distancias, bases = [], []
    for t, d in zip(r["plan"], r["dibujo"], strict=True):
        if t.tipo == "contorno":
            xy = d["xy_t"][:, :2]
            vecinos, _ = _vecino_en_trazo(xy, t.linea.P)
            dist = np.linalg.norm(xy - vecinos, axis=1) * 100 / r["ancho"]
            distancias.append(dist)
            if not d["repaso"]:
                bases.append(dist)
    dist = np.concatenate(distancias)
    media, mayor_base = float(dist.mean()), float(np.max(np.concatenate(bases)))
    repasos = sum(d["repaso"] for d in r["dibujo"])
    assert repasos <= int(.08 * (len(distancias) - repasos))
    mascara_firme = np.asarray(director.pintar(r, solo_firme=True))[:, :, 0] < 140
    p = perimetro(solido, vista)
    mayor_hueco = float(distance_transform_edt(~mascara_firme)[p].max())
    return dict(comparaciones=comparaciones, desacuerdos=diferencias, ciclos=ciclos,
                muestras_visibles_por_anillo=por_anillo, centro_fondo_visible=fondo,
                forma_media_pct=media, forma_p95_pct=float(np.percentile(dist, 95)),
                forma_max_pct=float(dist.max()), pico_trazo_base_pct=mayor_base,
                distancia_max_perimetro_a_tinta_px=mayor_hueco, repasos=repasos, **r["info"])


def tomar(piezas, perfiles, cam, taller, pincel, semilla):
    r = director.dibujar_vista(piezas, perfiles, cam, v.LADO, taller, pincel, semilla)
    datos = medir(r)
    datos.update(giro=float(cam["vuelta"] % 360), altura=float(cam["altura"]))
    if (datos["forma_media_pct"] > 2 or datos["pico_trazo_base_pct"] > 2 or
            datos["distancia_max_perimetro_a_tinta_px"] > 5):
        raise AssertionError(datos)
    return director.pintar(r), datos, r


def resumen(filas):
    maximos = ["forma_media_pct", "forma_p95_pct", "forma_max_pct", "pico_trazo_base_pct",
               "distancia_max_perimetro_a_tinta_px"]
    sumas = ["comparaciones", "desacuerdos", "ciclos", "repasos", "trazos", "por_la_mano"]
    return dict(dibujos=len(filas), **{k: max(f[k] for f in filas) for k in maximos},
                **{k: sum(f[k] for f in filas) for k in sumas})


def anotar(imagen, giro, altura):
    im = imagen.copy()
    texto = f"Giro {giro % 360:.0f}°  ·  Altura {altura:.0f}°"
    ImageDraw.Draw(im).text((15, v.LADO - 27), texto, fill=(92, 97, 107), font=director.td._fuente(15))
    return im


def exportar(nombre, taller, pincel, modo):
    carpeta = AQUI / nombre
    carpeta.mkdir(exist_ok=True)
    g = guion(nombre)
    v.guardar(carpeta / "guion.json", g)
    limpio, piezas, _, perfiles = director.leer_guion(g)
    semilla, camara = limpio["semilla"], limpio["camara"]
    if modo == "prueba":
        alturas = [-20, -10, 0, 12, 25, 40, 55, 68, 80, 89]
        pruebas = [tomar(piezas, perfiles, dict(camara, altura=h), taller, pincel, semilla)[:2] for h in alturas]
        v.hoja(carpeta / "prueba.png", [im for im, _ in pruebas], [f"{h}°" for h in alturas], 5, 250)
        print(nombre, resumen([f for _, f in pruebas]), flush=True)
        return

    imagenes, vistas = [], []
    for altura in v.ALTURAS:
        for giro in range(0, 360, 45):
            im, datos, _ = tomar(piezas, perfiles, dict(camara, vuelta=giro, altura=altura), taller, pincel, semilla)
            imagenes.append(im)
            vistas.append(datos)
    titulos = [f"Giro {f['giro']:.0f}° · Altura {f['altura']:.0f}°" for f in vistas]
    v.hoja(carpeta / "hoja_vistas.png", imagenes, titulos, 8, CELDA_HOJA)
    v.guardar(carpeta / "vistas.json", dict(resumen=resumen(vistas), vistas=vistas))
    if modo == "hoja":
        return

    cuadros, filas, retornos, inicios = [], [], {}, {}
    fases = ("vuelta a la altura", "vuelta desde arriba")
    for i, (fase, giro, altura) in enumerate(v.camino()):
        im, datos, r = tomar(piezas, perfiles, dict(camara, vuelta=giro, altura=altura), taller, pincel, semilla)
        if i == 0:
            duracion = director.td._tiempo_total(r["dibujo"])
            tiempos = [duracion * j / 30 for j in range(30)] + [duracion + 1e-6]
            entrada = [director.pintar(r, hasta_ms=t) for t in tiempos]
            assert ImageChops.difference(entrada[-1], im).getbbox() is None
        if fase in fases and fase not in inicios:
            inicios[fase] = (im, [l.P for _, ls in r["grupos"] for l in ls])
        if fase.startswith("regreso"):
            inicio = "vuelta desde arriba" if fase == "regreso desde arriba" else "vuelta a la altura"
            original, xy = inicios[inicio]
            actual = [l.P for _, ls in r["grupos"] for l in ls]
            distancia = max(float(np.linalg.norm(p - q, axis=1).max()) for p, q in zip(actual, xy, strict=True))
            assert distancia == 0 and ImageChops.difference(original, im).getbbox() is None
            retornos[fase] = distancia
        cuadros.append(anotar(im, giro, altura))
        filas.append(dict(cuadro=i, fase=fase, **datos))
        if i % 30 == 0:
            print(nombre, "cuadro", i, f"altura {altura:.2f}", flush=True)
    fondo = [f["centro_fondo_visible"] for f in filas]
    if nombre in ("florero", "vaso"):
        assert fondo[0] is False and fondo[-1] is True
    elegir = [0, 18, 36, 54, 72, 79, 88, 96, 115, 150, 175, 189]
    v.hoja(carpeta / "tira.png", [cuadros[i] for i in elegir], [f"Cuadro {i}" for i in elegir], 4, 240)
    formatos = v.exportar(carpeta, entrada + cuadros + [cuadros[-1]] * 12)
    datos = dict(hoja=resumen(vistas), vuelta=resumen(filas), formatos=formatos, retornos_px=retornos,
                 mano=taller.mano, entrada_cuadros=len(entrada), entrada_coincide=True)
    if nombre in ("florero", "vaso"):
        datos.update(fondo_visible_cuadros=sum(fondo), fondo_primer_cuadro_visible=fondo.index(True),
                     fondo_primera_altura_visible=filas[fondo.index(True)]["altura"])
    v.guardar(carpeta / "vuelta.json", dict(resumen=datos, cuadros=filas))
    print(nombre, json.dumps(datos, ensure_ascii=True), flush=True)


def hoja_conjunta():
    """Una vista de cada altura por objeto para comparar las tres formas de un vistazo."""
    hojas = []
    for nombre in OBJETOS:
        with Image.open(AQUI / nombre / "hoja_vistas.png") as im:
            hojas.append(im.copy())
    imagenes, titulos = [], []
    for i, altura in enumerate(v.ALTURAS):
        y = i * (CELDA_HOJA + 24)
        for nombre, hoja in zip(OBJETOS, hojas, strict=True):
            imagenes.append(hoja.crop((0, y, CELDA_HOJA, y + CELDA_HOJA)))
            titulos.append(f"{nombre.capitalize()} · Altura {altura}°")
    v.hoja(AQUI / "hoja_vistas.png", imagenes, titulos, len(OBJETOS), CELDA_HOJA)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objeto", nargs="?", choices=OBJETOS)
    accion = parser.add_mutually_exclusive_group()
    accion.add_argument("--prueba", action="store_const", const="prueba", dest="modo")
    accion.add_argument("--solo-hoja", action="store_const", const="hoja", dest="modo")
    args = parser.parse_args()
    import torch
    torch.set_num_threads(4)
    comprobar_casos_limite()
    taller, pincel = director.td.Taller("3d"), ContornoConUniones(.52)
    for nombre in ((args.objeto,) if args.objeto else OBJETOS):
        exportar(nombre, taller, pincel, args.modo)
    if not args.objeto and args.modo != "prueba":
        hoja_conjunta()


if __name__ == "__main__":
    main()
