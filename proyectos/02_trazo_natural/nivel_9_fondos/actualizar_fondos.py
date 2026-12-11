"""Regenera los planos de cocina y baño en línea digital v2, en CPU."""
import argparse
import importlib.util
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from linea_v2 import AQUI, Entintador, cocina, guardar, leer, plano_en, rodar
from demostracion import peso
from cocina_volumen import (GuíasDeCuarto, cambiar_piezas, cocina_nueva, cuarto,
                            colocar_refrigerador, puntos_llave, refrigerador)
from construir_cocina import limites
from ensambles import Caja, Superficie, curva
from geometria_volumen import caja_redonda
from trazo_tinta_digital import Peso


def peso_fondo(nombre, linea, tamaño):
    if nombre.startswith("cuarto_"):
        return Peso(.58, True, .1)
    if linea.extra["nombre"].startswith(("curva_taza", "canto_ceramica")):
        return Peso(.94, True, .22)
    return peso(nombre, linea, tamaño)


def proyectar_llave(escena, plano):
    vista = cocina.Vista(plano, 0, escena.escala)
    x, y = (vista.proyectar(puntos_llave(escena)/escena.escala)*plano["cuadro"][0]/cocina.v.LADO).T
    alto, alcance = float(abs(y[1]-y[0])), float(abs(x[2]-x[0]))
    return dict(alto_px=alto, alcance_horizontal_px=alcance,
                alto_sobre_alcance=alto/alcance if alcance > 1e-8 else None,
                base_x_px=float(x[0]), base_y_px=float(y[0]-(plano["cuadro"][0]-plano["cuadro"][1])/2))


def cocina_v2(artista):
    lugar = AQUI / "cocina"
    anterior = leer(lugar / "plano.json")
    plano = dict(anterior, ojo_inicio=[3480, 2030, -3810], ojo_fin=[3030, 1970, -3990],
                 mira=[-120, 780, 125], campo_horizontal_grados=55, ficus_xz=[-2360, 780])
    escena = cocina_nueva(plano, cocina.CATALOGO)
    parametros = escena.cargar("refrigerador")["parametros"]
    fijas, puerta, _ = refrigerador(parametros, escena.escala)
    cambiar_piezas(escena, "refrigerador", colocar_refrigerador(fijas+puerta, plano["refrigerador_xz"], escena.escala))
    fondo = cuarto(plano, escena.escala)
    contactos = escena.contactos
    mesa = limites([escena.grupos["mesa"][0][0]], escena.escala)[1, 1]
    contactos["apoyos_geometria_v2_mm"] = {
        nombre: float(limites(piezas, escena.escala)[0, 1] - (0 if apoyo == "piso" else mesa))
        for nombre, (piezas, apoyo) in escena.grupos.items() if apoyo in ("piso", "mesa")
    }
    contactos["holgura_refrigerador_pared_v2_mm"] = float(
        plano["pared_z"] - limites(escena.grupos["refrigerador"][0], escena.escala)[1, 2])
    cuello = next(p for p in escena.piezas if p.pieza.nombre == "fregadero_llave_cuello")
    xyz = cuello.vertices * escena.escala
    base, _, _, salida = puntos_llave(escena)
    boca = xyz[np.isclose(xyz[:, 1], salida[1]) & (abs(xyz[:, 2]-salida[2]) < 26)]
    contactos["llave_mm"] = dict(alto=float(xyz[:, 1].max()-base[1]),
                                  alcance=float(base[2]-(boca[:, 2].min()+boca[:, 2].max())/2),
                                  despeje=float(boca[:, 1].mean()-base[1]))

    def dibujar(vista, i):
        imagen, datos = artista.dibujar(escena.piezas, vista, True, [fondo], pesos=peso_fondo)
        previo = plano_en(anterior, i/(plano["dibujos"]-1))
        datos.update(llave_antes=proyectar_llave(escena, previo), llave_despues=proyectar_llave(escena, vista))
        datos["guias_llave_cuello"] = datos["guias"].get("fregadero_llave_cuello", 0)
        return imagen, datos

    def resumir(cuadros):
        resumen = {}
        for etapa in ("llave_antes", "llave_despues"):
            valores = [c[etapa]["alto_sobre_alcance"] for c in cuadros]
            resumen[etapa] = [min(valores), max(valores)]
        return resumen

    return plano, dibujar, contactos, lugar / "cocina.mp4", resumir


def cubierta_redondeada(pieza, medidas, escala):
    boca, exterior, _, inferior = pieza.vertices.reshape(4, -1, 3)
    w, d, h = (medidas[k] for k in ("ancho_cubierta", "fondo_cubierta", "grosor_cubierta"))
    mitad = np.array([w, d])/2
    aros = []
    for y, rebaje in ((0, 5), (-1, 2), (-4, 0), (-h+4, 0), (-h+1, 2), (-h, 5)):
        limite = mitad-rebaje
        xy = exterior[:, [0, 2]]*escala*limite/mitad
        nucleo = limite-6
        centro = np.clip(xy, -nucleo, nucleo)
        vector = xy-centro
        xz = centro + 6*vector/np.linalg.norm(vector, axis=1, keepdims=True)
        aros.append(np.column_stack((xz[:, 0], np.full(len(xz), y), xz[:, 1]))/escala)
    frente = aros[1][aros[1][:, 2] < -.45*d/escala]
    detalle = curva(frente[np.argsort(frente[:, 0])], "canto_ceramica", False)
    return Superficie("cubierta", [boca, *aros, inferior], [curva(boca, "boca_taza"), detalle], ciclo=True)


def bano_v2(artista):
    lugar = AQUI / "bano"
    plano = leer(lugar / "plano.json")
    # La toma panorámica anterior mantenía los 51° de la ventana cuadrada central.
    campo = np.degrees(2*np.arctan(1920/1080*np.tan(np.radians(plano["campo_horizontal_grados"]/2))))
    plano = dict(plano, cuadro=[1920, 1080], campo_horizontal_grados=float(campo + 4),
                 ojo_inicio=[500, 865, -1940], ojo_fin=[260, 920, -1900])
    t36 = AQUI.parent / "nivel_8_linea_limpia/lavabo"
    sys.path[:0] = [str(lugar), str(t36)]
    spec = importlib.util.spec_from_file_location("escena_bano", lugar / "escena.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    escena = modulo.Bano(plano, cocina.CATALOGO)
    plano["semilla"] = escena.semilla
    escala = escena.escala
    piezas = []
    for p in escena.piezas:
        nombre = p.pieza.nombre
        radio = 5 if nombre == "pie_mueble" else 3
        if nombre == "cubierta":
            p = cubierta_redondeada(p, escena.medidas_lavabo, escala)
        elif nombre == "taza":
            # La curva está sobre la pared trasera del cuenco, en su primer aro interior.
            n_aro = len(escena.lavabo[0].vertices)//4
            aro = p.vertices[n_aro:2*n_aro]
            marca = aro[(aro[:, 2] > 0) & (abs(aro[:, 0]) < .79*abs(aro[:, 0]).max())]
            p.detalles.append(curva(marca + [0, .30/escala, 0], "curva_taza", False))
        elif nombre.startswith(("puerta_", "costado_", "tirador_", "pie_mueble", "marco_espejo")) and isinstance(p, Caja):
            p = caja_redonda(p, radio, escala)
        piezas.append(p)
    contactos = escena.contactos
    pie = next(p for p in piezas if p.pieza.nombre == "pie_mueble")
    contactos["pie_v2_error_apoyo_mm"] = float(abs(pie.vertices[:, 1].min()*escala-plano["piso_y"]))
    z, y = plano["pared_z"], plano["piso_y"]
    uniones = [[[-5300, h, z], [5300, h, z]] for h in (*range(-850, 2201, 275), y+58)]
    uniones += [[[x, y+58, z], [x, 2650, z]] for x in range(-5040, 5041, 360)]
    uniones += [[[x, y, -3300], [x, y, z]] for x in range(-5200, 5201, 400)]
    uniones += [[[-5300, y, q], [5300, y, q]] for q in range(-2930, 100, 400)]
    fondo = GuíasDeCuarto("azulejos", uniones, escala)

    def dibujar(vista, i):
        return artista.dibujar(piezas, vista, True, [fondo], escala=escala, pesos=peso_fondo)

    return plano, dibujar, contactos, lugar / "panoramico/bano.mp4", None


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("lugar", choices=("cocina", "bano"))
    cli.add_argument("--previa", action="store_true")
    args = cli.parse_args()
    cocina.torch.set_num_threads(3)
    salida = AQUI / args.lugar / "linea_v2"
    artista = Entintador()
    construir = {"cocina": cocina_v2, "bano": bano_v2}[args.lugar]
    plano, dibujar, contactos, antes, resumir = construir(artista)
    if args.previa:
        salida = salida / "previa"
        salida.mkdir(parents=True, exist_ok=True)
        i = plano["dibujos"]//2
        imagen, datos = dibujar(plano_en(plano, i/(plano["dibujos"]-1)), i)
        imagen.save(salida / f"{args.lugar}.png")
        guardar(salida / "medidas.json", dict(contactos=contactos, vista=datos))
        print({k: v for k, v in datos.items() if k not in ("trazos", "guias")})
        return
    rodar(args.lugar, salida, plano, dibujar, contactos, antes, resumir)


if __name__ == "__main__":
    main()
