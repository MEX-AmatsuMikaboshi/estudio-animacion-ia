"""Cama de T45 y hoja comparativa con la misma cámara e instrumento de tinta."""
import argparse
import os
from pathlib import Path
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "2"

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
sys.path[:0] = [str(AQUI), str(PROYECTO / "nivel_9_fondos")]

from linea_v2 import Entintador, cocina, guardar, leer, plano_fijo
from ensambles import Superficie, curva
from muebles_recamara import bloque, cama
from trazo_tinta_digital import Peso

from tela import Obstaculo, Tela, dobladillo, malla_de_tela

ESCALA = 350


def rectangulo_redondo(semiancho, semilargo, radio, zc):
    cuadrantes = np.arange(4)[:, None]
    theta = cuadrantes*np.pi/2 + np.linspace(0, np.pi/2, 7)
    x = np.where(np.isin(cuadrantes, [0, 3]), 1, -1)*(semiancho-radio)
    z = np.where(cuadrantes < 2, 1, -1)*(semilargo-radio)
    return np.column_stack(((x+radio*np.cos(theta)).ravel(), (zc+z+radio*np.sin(theta)).ravel()))


def colchon(p, zc):
    w = p["ancho_colchon"]/2
    d = p["largo_colchon"]/2
    piso, alto = p["apoyo_colchon"], p["grosor_colchon"]
    perfiles = [(0., 36), (.04, 17), (.15, 6), (.45, 0), (.67, 2), (.86, 10), (.96, 22), (1., 40)]
    aros = []
    for frac, dentro in perfiles:
        xz = rectangulo_redondo(w-dentro, d-dentro, 72-dentro*.65, zc)
        aros.append(np.column_stack((xz[:, 0], np.full(len(xz), piso+alto*frac), xz[:, 1])))
    inferior, superior = [np.tile([0, y, zc], (len(aros[0]), 1)) for y in (piso, piso+alto)]
    pespuntes = [curva(aros[i]/ESCALA, f"junta_colchon_{i}", sub="arista") for i in (1, 5)]
    return Superficie("cama_colchon_blando", [a/ESCALA for a in [inferior, *aros, superior]], pespuntes)


def almohada(xc, z_tope, piso, w, d, alto_original, indice):
    # Costado hundido por su propio peso, bulto hacia delante y borde posterior plano.
    alto = alto_original*(.73 if indice == 1 else .80)
    w *= 1.035
    d *= 1.025
    theta = np.arange(40)*2*np.pi/40
    cos, sin = np.cos(theta), np.sin(theta)
    x = np.sign(cos)*abs(cos)**.58
    z = np.sign(sin)*abs(sin)**.70
    aros = []
    niveles = [(0, .44), (.10, .79), (.30, 1.), (.53, .96), (.74, .84), (.91, .62), (.98, .32)]
    zc = z_tope-d*.47
    for fraccion, radio in niveles:
        xx = xc+w/2*radio*x*(1+.025*sin) + (indice*2-3)*13*fraccion
        zz = np.minimum(zc+d/2*radio*z-40*fraccion+9*x, z_tope)
        yy = piso+alto*fraccion + 11*np.sin(2*theta+.5*indice)*radio*np.sin(np.pi*fraccion)
        aros.append(np.column_stack((xx, yy, zz)))
    base = np.tile([xc, piso, zc], (len(theta), 1))
    cima = np.tile([xc+(indice*2-3)*13, piso+alto, zc-40], (len(theta), 1))
    costura = curva(aros[2]/ESCALA, f"junta_funda_{indice}", sub="arista")
    detalles = [costura]
    for extremo in ((20, 21) if indice == 1 else (0, 39)):
        puntos = np.vstack((aros[2][extremo], aros[3][extremo], aros[4][(extremo-1) % len(theta)],
                            aros[5][(extremo-2) % len(theta)]))
        detalles.append(curva(puntos/ESCALA, f"pliegue_funda_{extremo}", False, "arista"))
    return Superficie(f"cama_almohada_blanda_{indice}", [a/ESCALA for a in [base, *aros, cima]], detalles)


def cuadrilla_cobija(zc, w, d, y, almohadas):
    u, v = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(0, 1, 34))
    pie = zc-d/2
    esquina = (np.maximum(abs(u)-.80, 0)/.20)**2 * (np.maximum(.16-v, 0)/.16)**2
    x_reposo = 1.37*w/2*u-29*np.sign(u)*esquina
    z_reposo = pie-231 + (d*.749+231)*v + (135*np.sin(1.9*u+.51)-25*u)*v**3 + 29*esquina
    reposo = np.stack((x_reposo, z_reposo), axis=-1)

    # Dejar arrugas de tendido asimétricas y orientar la caída antes de soltarla.
    sobra_x = np.maximum(abs(x_reposo)-(w/2-30), 0)
    sobra_z = np.maximum(pie+25-z_reposo, 0)
    borde_x = np.minimum(sobra_x/240, 1)
    borde_z = np.minimum(sobra_z/270, 1)
    onda_x = 16*np.sin(21*v+.5) + 9*np.sin(38*v+.4*u)
    onda_z = 17*np.sin(14*u) + 6*np.sin(27*u+1)
    x = x_reposo-np.sign(u)*sobra_x*.64 + np.sign(u)*borde_x*onda_x
    z = z_reposo+sobra_z*.65 + borde_z*onda_z
    caida = np.hypot(sobra_x*.63, sobra_z*.68)
    alturas = [a.vertices[:, 1].max()*ESCALA for a in almohadas]
    sobre_almohada = np.maximum(v-.90, 0)/.10
    y0 = y+38-caida+8*np.sin(4*u+5*v)*np.sin(np.pi*v) + (max(alturas)-y)*sobre_almohada
    fijados = (abs(u) < .46) & ((v > .37) & (v < .77))
    y0[fijados] = y+5+4*np.sin(u[fijados]*8+v[fijados]*6)**2
    return np.stack((x, y0, z), axis=-1), reposo, fijados


def cobija(zc, p, superficies):
    w, d = p["ancho_colchon"], p["largo_colchon"]
    y = p["apoyo_colchon"] + p["grosor_colchon"]
    malla, reposo, fijados = cuadrilla_cobija(zc, w, d, y, superficies[-2:])
    obstaculos = {pieza.pieza.nombre: Obstaculo(pieza.vertices*ESCALA) for pieza in superficies}
    malla, datos = malla_de_tela(malla, reposo, fijados, obstaculos, flexion=.12, margen=4.8)

    detalles = [dobladillo(malla, ESCALA)]
    for i, (f, comienzo) in enumerate([(5, 5), (14, 4), (21, 6)]):
        puntos = malla[f, -comienzo:-1].copy()
        puntos[:2] = .65*puntos[:2] + .35*malla[f+1, -comienzo:2-comienzo]
        detalles.append(curva(puntos/ESCALA, f"pliegue_cobija_costado_{i}", False, "arista"))
    for i, (c, largo) in enumerate([(5, 4), (13, 5), (23, 4)]):
        detalles.append(curva(malla[1:largo, c]/ESCALA, f"pliegue_cobija_pie_{i}", False, "arista"))
    tela_curva = .68*malla[-4, 7:20] + .32*malla[-3, 7:20]
    detalles.append(curva(tela_curva/ESCALA, "pliegue_cobija_superior", False, "arista"))
    tela = Tela("cama_cobija", malla, detalles, ESCALA)
    contactos = {nombre: o.auditar(tela.triangulos*ESCALA) for nombre, o in obstaculos.items()}
    datos.update(triangulos=len(tela.triangulos), contactos=contactos,
                 caida_bajo_superficie_mm=float(y-malla[:, :, 1].min()),
                 caida_pie_mm=float(y-malla[0, :, 1].min()),
                 caida_laterales_mm=[float(y-malla[:, c, 1].min()) for c in (0, -1)])
    return tela, datos


def carcasa(p):
    w, d, h = (p[k] for k in ("ancho", "largo", "alto_cabecera"))
    nivel = p["apoyo_colchon"]
    medio = p["ancho_colchon"]/2
    e = 31
    interior = medio+7
    fondo, frente = d/2-54, -d/2
    y_alto = nivel+28
    refuerzo = bloque("cama_travesaño", [0, nivel-29, -27], [interior*2, 58, d-66], 8, ESCALA)
    respaldo = bloque("cama_cabecera", [0, (h+100)/2, d/2-27], [w, h-100, 54], 18, ESCALA)
    costados = [bloque(f"cama_costado_{s}", [s*(interior+e/2), y_alto-56, (frente+fondo)/2],
                       [e, 112, fondo-frente], 8, ESCALA) for s in (-1, 1)]
    espesor_pie = 14
    pie = bloque("cama_frente", [0, y_alto-56, frente+espesor_pie/2],
                 [2*interior, 112, espesor_pie], 5, ESCALA)
    patas = [bloque(f"cama_pata_{i}", [x, (y_alto-112)/2, z], [64, y_alto-112, 66], 9, ESCALA)
             for i, (x, z) in enumerate((s*(interior-e/2), zz)
                                        for s in (-1, 1) for zz in (frente+65, fondo-58))]
    return [refuerzo, respaldo, *costados, pie, *patas]


def cama_blanda(p, *, base_nueva=False):
    anterior = cama(p, ESCALA)[0]
    fijas = carcasa(p) if base_nueva else anterior[:6]
    zc = -27.
    y = p["apoyo_colchon"] + p["grosor_colchon"]
    colch = colchon(p, zc)
    cara_cabecera = p["largo"]/2-54
    w, d, alto = p["almohada"]
    almohadas = [almohada(s*(w/2+27), cara_cabecera, y, w, d, alto, i)
                 for i, s in enumerate((-1, 1), 1)]
    ropa, medidas = cobija(zc, p, [colch, *fijas, *almohadas])
    datos = dict(
        tela=medidas,
        almohadas=[dict(alto_mm=float(np.ptp(a.vertices[:, 1])*ESCALA),
                        holgura_cabecera_mm=float(cara_cabecera-a.vertices[:, 2].max()*ESCALA),
                        holgura_colchon_mm=float(a.vertices[:, 1].min()*ESCALA-y),
                        volumen_envolvente_l=float(ConvexHull(a.vertices*ESCALA).volume/1e6))
                   for a in almohadas],
        colchon=dict(abombamiento_lateral_mm=float(np.ptp(colch.vertices[:, 0])*ESCALA/2 -
                                                   colch.detalles[1].puntos[:, 0].max()*ESCALA),
                     apoyo_mm=float(colch.vertices[:, 1].min()*ESCALA-p["apoyo_colchon"])))
    return [*fijas, colch, ropa, *almohadas], datos


def peso_cama(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith(("junta", "pliegue")):
        return Peso(1.12 if guia.startswith("junta") else .87, True, .21)
    if guia.startswith("quiebre"):
        return Peso(.72, True, .28)
    return Peso(2.55 if nombre.startswith(("cama_cobija", "cama_almohada")) else 2.08, False, .30)


def comparar(antes, despues, entintador):
    vistas = [
        ("Desde el pie y el costado", plano_fijo([2040, 1810, -2900], [0, 465, -125], 53, (1280, 830))),
        ("Desde arriba", plano_fijo([1660, 3010, -2220], [0, 480, -155], 61, (1280, 830))),
    ]
    hoja = Image.new("RGB", (1856, 1300), "white")
    texto = ImageDraw.Draw(hoja)
    titulo, vista = cocina.v.td._fuente(34), cocina.v.td._fuente(21)
    texto.text((46, 22), "Antes", fill="black", font=titulo)
    texto.text((974, 22), "Después", fill="black", font=titulo)
    datos = {}
    for i, (nombre, plano) in enumerate(vistas):
        fila = 64+i*615
        texto.text((46, fila), nombre, fill="black", font=vista)
        estados = {}
        for j, piezas in enumerate([antes, despues]):
            imagen, registro = entintador.dibujar(piezas, plano, True, pesos=peso_cama)
            imagen.thumbnail((920, 575), Image.Resampling.LANCZOS)
            hoja.paste(imagen, (j*928+(928-imagen.width)//2, fila+24))
            estados["despues" if j else "antes"] = registro
        datos[nombre] = estados
    hoja.save(AQUI / "cama_antes_y_despues.png")
    guardar(AQUI / "tinta_cama.json", datos)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--solo-geometria", action="store_true")
    args = cli.parse_args()
    p = leer(PROYECTO / "catalogo_objetos/cama/guion.json")["parametros"]
    nueva, medidas = cama_blanda(p)
    guardar(AQUI / "medidas_cama.json", medidas)
    resumen = {k: v for k, v in medidas["tela"]["contactos"].items()}
    print(medidas["tela"]["caida_bajo_superficie_mm"], resumen,
          medidas["tela"]["cruces_propios"]["pares_con_cruce"], flush=True)
    if (any(contacto["triangulos_interiores"] for contacto in resumen.values())
            or medidas["tela"]["cruces_propios"]["pares_con_cruce"]):
        raise ValueError("La cobija tiene una intersección en la pose final.")
    if not args.solo_geometria:
        cocina.torch.set_num_threads(2)
        comparar(cama(p, ESCALA)[0], nueva, Entintador())


if __name__ == "__main__":
    main()
