"""Dibuja el plano de la recámara en línea v2 a 1080p."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from linea_v2 import Entintador, cocina, guardar, leer, plano_en, rodar
from cocina_volumen import GuíasDeCuarto, trasladar
from construir_cocina import distancia_cajas, limites
from ensambles import curva, giro_y
from ensambles_cotidianos import celular
from muebles_recamara import CONSTRUCTORES, bloque, construir
from trazo_tinta_digital import Peso

ESCALA = 350


def ensamble(plano):
    medidas, piezas = {}, {}
    lugares = plano["muebles"]
    alturas = dict.fromkeys(lugares, 0.)
    for nombre in CONSTRUCTORES:
        guion = leer(cocina.CATALOGO / nombre / "guion.json")
        if nombre == "buro":
            guion["parametros"]["apertura_cajon_mm"] = plano["buro_apertura_mm"]
            alturas["lampara_buro"] = alturas["celular"] = guion["parametros"]["alto"]
        if nombre == "ropero":
            guion["parametros"]["aperturas_grados"] = plano["ropero_aperturas_grados"]
        modelo, medidas[nombre] = construir(guion, ESCALA)
        x, z = lugares[nombre]
        piezas[nombre] = [trasladar(p, np.array([x, alturas[nombre], z])/ESCALA, "") for p in modelo]

    guion = leer(cocina.CATALOGO / "celular/guion.json")
    telefono, _ = celular(guion["parametros"], ESCALA)
    x, z = lugares["celular"]
    plano_celular = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
    rot = giro_y(-16) @ plano_celular
    y_min = min((p.vertices @ rot.T)[:, 1].min() for p in telefono)
    delta = np.array([x, alturas["celular"]-y_min*ESCALA, z])/ESCALA
    for p in telefono:
        p.pieza.nombre = "celular_"+p.pieza.nombre
        p.vertices = p.vertices @ rot.T + delta
        p.triangulos = p.triangulos @ rot.T + delta
        p.normales = p.normales @ rot.T
        p.detalles = [type(g)(g.puntos @ rot.T + delta, g.sub, g.nombre, g.cerrada) for g in p.detalles]
    piezas["celular"] = telefono

    guion = leer(cocina.CATALOGO / "silla_barrotes/guion.json")
    x, z = lugares["silla"]
    angulo = -36
    piezas["silla"] = [bloque("silla_"+p["nombre"],
                             (np.asarray(p["en"]) + [0, p["tam"][1]/2, 0]) @ giro_y(angulo).T + [x, 0, z],
                             p["tam"], min(4, min(p["tam"])*.18), ESCALA, giro=angulo)
                       for p in guion["parametros"]["piezas"]]

    cajas = {n: limites(ps, ESCALA) for n, ps in piezas.items()}
    apoyo = {n: float(cajas[n][0, 1]-alturas[n]) for n in piezas}
    espacios = {f"{a}/{b}": distancia_cajas(cajas[a], cajas[b])
                for i, a in enumerate(piezas) for b in list(piezas)[i+1:]
                if set((a, b)) not in ({"buro", "lampara_buro"}, {"buro", "celular"})}
    pared = {n: float(min(plano["pared_z"]-b[1, 2], b[0, 0]-plano["pared_x"])) for n, b in cajas.items()}
    cubierta = limites([next(p for p in piezas["buro"] if p.pieza.nombre == "buro_cubierta")], ESCALA)
    bordes = {n: float(np.minimum(cajas[n][0]-cubierta[0], cubierta[1]-cajas[n][1])[[0, 2]].min())
              for n in ("lampara_buro", "celular")}
    if max(map(abs, apoyo.values())) > 1e-7 or min(*espacios.values(), *pared.values(), *bordes.values()) <= 0:
        raise ValueError(dict(apoyo=apoyo, espacios=espacios, pared=pared, bordes=bordes))
    return piezas, alturas, dict(apoyos_mm=apoyo, distancias_entre_objetos_mm=espacios,
                                 holgura_paredes_mm=pared, borde_del_buro_mm=bordes, ensambles=medidas)


def lineas_del_cuarto(plano):
    x, z, h = (plano[k] for k in ("pared_x", "pared_z", "alto_cuarto"))
    juntas = [[[x, y, -4300], [x, y, z]] for y in (0, 92, h)]
    juntas += [[[x, y, z], [3800, y, z]] for y in (0, 92, h)]
    juntas.append([[x, 0, z], [x, h, z]])
    for i, p in enumerate(range(x+255, 3600, 280)):
        juntas.append([[p, 0, -4300], [p, 0, z]])
        for q in range(-3800+(i % 4)*270, z-100, 1170):
            juntas.append([[p-280 if i else x, 0, q], [p, 0, q]])
    y0, y1, x0, x1 = 1215, 2050, -1450, 30
    for d in (0, 34):
        esquinas = [[x0+d, y0+d, z], [x1-d, y0+d, z], [x1-d, y1-d, z], [x0+d, y1-d, z]]
        juntas += list(zip(esquinas, esquinas[1:]+esquinas[:1], strict=True))
    medio = (x0+x1)/2
    juntas += [[[medio+i, y0+34, z], [medio+i, y1-34, z]] for i in (-11, 11)]
    juntas += [[[p, 1520+i*46, z], [p+105-i*26, 1710+i*3, z]]
               for p in (-1230, -495) for i in (0, 1)]
    return GuíasDeCuarto("juntas_y_ventana", juntas, ESCALA)


def marcar_apoyos(grupos, alturas):
    for nombre, piezas in grupos.items():
        for p in piezas:
            puntos = p.vertices[np.isclose(p.vertices[:, 1]*ESCALA, alturas[nombre], atol=1e-7)]
            if not len(puntos):
                continue
            puntos = np.unique(puntos, axis=0)
            huella = puntos[:, [0, 2]]
            if len(puntos) < 3 or np.linalg.matrix_rank(huella-huella[0]) < 2:
                continue
            orden = ConvexHull(huella).vertices
            guia = curva(puntos[orden], "junta_apoyo", True, "arista")
            original = p.guias
            p.guias = lambda vista, anterior=original, g=guia: [*anterior(vista), g]


def peso_recamara(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if nombre.startswith("cuarto_"):
        return Peso(.60, True, .10)
    if guia.startswith("junta_apoyo"):
        return Peso(2.45, True, .15)
    if guia.startswith(("aro_", "junta_", "pantalla", "camara_", "lente")):
        return Peso(.87 if tamaño < 90 else 1.16, True, .21)
    es_textil = nombre.startswith(("cama_sabana", "cama_almohada", "cama_colchon"))
    return Peso(2.37 if es_textil else (1.55 if tamaño < 82 else 1.98), False, .34)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--previa", action="store_true")
    args = cli.parse_args()
    cocina.torch.set_num_threads(3)
    plano = leer(AQUI / "plano.json")
    grupos, alturas, contactos = ensamble(plano)
    marcar_apoyos(grupos, alturas)
    piezas = [p for ps in grupos.values() for p in ps]
    fondo, mano = lineas_del_cuarto(plano), Entintador()

    def dibujar(vista, i):
        imagen, datos = mano.dibujar(piezas, vista, True, [fondo], pesos=peso_recamara)
        entintadas = {t["pieza"] for t in datos["trazos"]}
        datos["grupos_entintados"] = {n: sum(p.pieza.nombre in entintadas for p in ps) for n, ps in grupos.items()}
        datos["trazos_de_contacto"] = [t for t in datos["trazos"] if t["guia"].startswith("junta_apoyo")]
        return imagen, datos

    def resumir(dibujos):
        return dict(todos_los_objetos_visibles=sum(all(c["grupos_entintados"].values()) for c in dibujos),
                    trazos_de_contacto=sum(len(c["trazos_de_contacto"]) for c in dibujos),
                    max_error_de_apoyo_mm=max(map(abs, contactos["apoyos_mm"].values())),
                    menor_distancia_entre_objetos_mm=min(contactos["distancias_entre_objetos_mm"].values()))

    if args.previa:
        salida = AQUI / "previa"
        salida.mkdir(exist_ok=True)
        vista = dict(plano_en(plano, .5), cuadro=[960, 540])
        imagen, datos = dibujar(vista, 0)
        imagen.save(salida / "recamara.png")
        guardar(salida / "medidas.json", dict(contactos=contactos, cuadro=datos))
        print(resumir([datos]))
    else:
        rodar("recamara", AQUI, plano, dibujar, contactos, extra=resumir)


if __name__ == "__main__":
    main()
