"""Genera las comparaciones de línea de T41 en CPU."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
FONDO = PROYECTO / "nivel_9_fondos/cocina"
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(FONDO), str(AQUI)]
spec_cocina = importlib.util.spec_from_file_location("generar_cocina_t37", FONDO / "generar.py")
cocina = importlib.util.module_from_spec(spec_cocina)
spec_cocina.loader.exec_module(cocina)
from construir_cocina import Cocina, limites
from ensambles import Caja
from geometria_volumen import taza_redonda
from profundidad import Auditoria, profundidad_de_guia
from trazo_linea_limpia import Estilo, pintar_tinta
from trazo_tinta_digital import Peso, pintar


ESCALA = 350
SOL = np.array([-.57, .68, -.46])
SOL /= np.linalg.norm(SOL)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def estilo_anterior(nombre, linea):
    estilo = cocina.estilo(nombre, linea)
    return Estilo(estilo.grosor_px, (0, 0, 0), estilo.curva, estilo.afinar)


def peso(nombre, linea, tamaño_px):
    etiqueta = linea.extra["nombre"]
    detalle = etiqueta.startswith(("labio", "aro_", "canto_vidrio", "marca_", "unión", "boca_desague",
                                   "fondo", "borde_interior", "junta", "brillo", "ranura"))
    if nombre.startswith("taza_"):
        tamaño = np.interp(tamaño_px, [35, 130, 310], [.42, .84, 1.])
        return Peso(tamaño*(1.60 if detalle else 3.10), detalle, .42)
    if nombre.startswith("cuarto_"):
        return Peso(.95, True, .12)
    if nombre.startswith(("refrigerador_", "fregadero_")):
        return Peso(1.12 if detalle else 2.25, detalle, .32)
    return Peso(1.04 if detalle else 1.77, detalle, .30)


class Entintador:
    def __init__(self, taller=None, pincel=None):
        self.taller = taller if taller is not None else cocina.director.Taller()
        self.pincel = pincel if pincel is not None else cocina.director.Pincel()

    def dibujar(self, piezas, plano, nueva, extras=(), *, escala=ESCALA, pesos=peso, capturar=None, pintor=pintar):
        lado = cocina.v.LADO
        ancho, alto = plano["cuadro"]
        banda = (ancho-alto)//2
        recorte = (0, banda, ancho, banda+alto)
        vista = cocina.Vista(plano, 0, escala)
        activos = []
        # Descartar las piezas que no alcanzan la ventana de cámara.
        for p in piezas:
            x, y, z = vista.a_camara(p.vertices).T
            borde_x = (lado/2+5)/vista.escala
            borde_y = (lado*alto/(2*ancho)+5)/vista.escala
            if (z <= 0).all() or any((d > 0).all() for d in (x-z*borde_x, -x-z*borde_x,
                                                              y-z*borde_y, -y-z*borde_y)):
                continue
            if (z <= 0).any():
                raise ValueError(f"{p.pieza.nombre} cruza la cámara.")
            activos.append(p)
        solidos = {p.pieza.nombre: p.solido(vista) for p in activos}
        auditoria = Auditoria(vista, solidos)
        grupos, omisiones, volumenes, guias_visibles, tamaños = [], {}, {}, {}, {}
        for p in [*activos, *extras]:
            nombre = p.pieza.nombre
            propias = (nombre,) if isinstance(p, Caja) else ()
            if nombre.startswith("encimera_"):
                propias = tuple(k for k in solidos if k.startswith("encimera_"))
            guias = [g for g in p.guias(vista) if len(g.puntos) >= 2]
            if nombre.startswith("encimera_"):
                x, z = plano["mueble_xz"]
                # Los cuatro bloques forman una sola cubierta. Conservamos su perímetro y la tarja.
                guias = [g for g in guias if np.isclose(abs(g.puntos[:, 0]*escala-x), 700).all()
                         or np.isclose(abs(g.puntos[:, 2]*escala-z), 325).all()]
            bajo, alto_p = p.vertices.min(0), p.vertices.max(0)
            volumenes[nombre] = ((bajo+alto_p)/2, np.maximum((alto_p-bajo)/2, .001))
            lineas, _ = auditoria.recortar(p.pieza, guias, propias)
            y0, y1 = banda*lado/ancho, (banda+alto)*lado/ancho
            lineas = [l for l in lineas if l.P[:, 0].max() >= -5 and l.P[:, 0].min() <= lado+5
                      and l.P[:, 1].max() >= y0-5 and l.P[:, 1].min() <= y1+5]
            if lineas:
                grupos.append((p.pieza, lineas))
                guias_visibles[nombre] = len(lineas)
                tamaños[nombre] = float(np.ptp(vista.proyectar(p.vertices), axis=0).max()*ancho/lado)
            omisiones[nombre] = propias or (nombre,)

        semilla = plano["semilla"]
        plan, lado_mano = self.pincel.planear_escena(self.taller, grupos, semilla)
        boceto, _ = self.taller.dibujar(plan, lado_mano, semilla+5000)
        self.pincel.ajustar_dibujo(boceto, plan, lado_mano)
        if nueva:
            tinta, registro = pintor(grupos, plan, boceto, auditoria, omisiones,
                                     lambda n, l: pesos(n, l, tamaños[n]),
                                     volumenes, SOL, lado, ancho, profundidad_de_guia, (banda, banda+alto))
        else:
            tinta, trazos = pintar_tinta(grupos, plan, boceto, auditoria, omisiones, estilo_anterior,
                                        lado, ancho, profundidad_de_guia)
            registro = [dict(pieza=n, guia=l.extra["nombre"], grosor_min_px=float(g.min()*ancho/lado),
                             grosor_max_px=float(g.max()*ancho/lado)) for n, l, _, g, _ in trazos]
        imagen = tinta.crop(recorte)
        rgb = np.asarray(imagen)
        if np.any(rgb[:, :, 0] != rgb[:, :, 1]) or np.any(rgb[:, :, 1] != rgb[:, :, 2]):
            raise ValueError("La imagen debe contener solamente gris neutro.")
        datos = dict(comparaciones=sum(auditoria.muestras.values()),
                     desacuerdos=sum(auditoria.desacuerdos.values()), guias=guias_visibles, trazos=registro)
        if capturar is not None:
            capturar(datos, grupos, plan, boceto, lado_mano)
        return imagen, datos


def plano_fijo(ojo, mira, campo, cuadro=(1440, 1080)):
    return dict(ojo_inicio=ojo, ojo_fin=ojo, mira=mira, campo_horizontal_grados=campo,
                cuadro=cuadro, semilla=3750)


def comparar(entintador, filas, ruta):
    fondo = Image.new("RGB", (1600, 74+len(filas)*466), "white")
    texto = ImageDraw.Draw(fondo)
    grande, chica = cocina.v.td._fuente(29), cocina.v.td._fuente(22)
    texto.text((42, 24), "Antes", fill="black", font=grande)
    texto.text((842, 24), "T41 · Volumen en línea", fill="black", font=grande)
    resultados = {}
    for i, (titulo, antes, despues, plano_antes, plano_despues) in enumerate(filas):
        y = 74 + i*466
        resultados[titulo] = {}
        texto.line((38, y, 1562, y), fill="#bbb", width=1)
        for nueva, piezas, plano in ((False, antes, plano_antes), (True, despues, plano_despues)):
            imagen, medidas = entintador.dibujar(piezas, plano, nueva)
            imagen.thumbnail((755, 415), Image.Resampling.LANCZOS)
            x = 400 + 800*int(nueva) - imagen.width//2
            fondo.paste(imagen, (x, y+10))
            resultados[titulo]["después" if nueva else "antes"] = medidas
        texto.text((42, y+432), titulo, fill="black", font=chica)
    fondo.save(ruta)
    return resultados


def comparar_taza(entintador):
    contexto = SimpleNamespace(cargar=lambda nombre: leer(CATALOGO/nombre/"guion.json"), escala=ESCALA)
    antes = Cocina.taza(contexto, "taza_te", "taza_te", (0, 0), 0, 22)
    despues, malla = taza_redonda(contexto.cargar("taza_te"), "taza_te", (0, 0), 0, 22, ESCALA)
    exclusivas = (limites(antes, ESCALA), limites(despues, ESCALA))
    if abs(exclusivas[1][0, 1]) > 1e-8 or abs(exclusivas[1][1, 1]-exclusivas[0][1, 1]) > 1e-8:
        raise ValueError("La taza debe conservar altura y apoyo al redondear los cantos.")
    filas = []
    for nombre, ojo, campo in (("Taza de té · vista a la altura de la boca", [153, 114, -247], 37),
                               ("Taza de té · vista desde arriba", [153, 199, -216], 37)):
        plano = plano_fijo(ojo, [13, 32, -2], campo)
        filas.append((nombre, antes, despues, plano, plano))
    return filas, malla


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--solo-taza", action="store_true")
    modo.add_argument("--solo-hoja", action="store_true")
    modo.add_argument("--previa", type=int, nargs="+", metavar="CUADRO")
    args = parser.parse_args()
    cocina.torch.set_num_threads(2)
    entintador = Entintador()
    filas, radios = comparar_taza(entintador)
    if args.previa is None:
        resultados = comparar(entintador, filas, AQUI / "taza_antes_y_despues.png")
        guardar(AQUI / "medidas_taza.json", dict(geometria=radios, vistas=resultados))
        print(json.dumps(radios, ensure_ascii=True), flush=True)
    if args.solo_taza:
        return

    from cocina_volumen import cocina_nueva
    from escena import CAMARA_GENERAL, CAMARA_INTERIOR, Interior, medir_llave, planos_de_rodaje, rodar

    base = leer(FONDO / "plano.json")
    antes = Cocina(base, CATALOGO)
    despues = cocina_nueva(base, CATALOGO)
    anterior = Interior(antes, nuevo=False)
    nuevo = Interior(despues, nuevo=True)
    guion = planos_de_rodaje()
    originales = leer(PROYECTO / "nivel_10_escenas/cocina_refri/planos.json")
    general = originales["planos"][0]
    camara_general = plano_fijo(general["ojo"], general["mira"], general["campo"], (1920, 1080))
    ajustado = plano_fijo(*CAMARA_GENERAL, (1920, 1080))
    medidas_llave = medir_llave(antes, despues, camara_general, ajustado)
    guardar(AQUI / "medidas_grifo.json", medidas_llave)
    print(json.dumps(medidas_llave, ensure_ascii=True), flush=True)
    if args.previa is None:
        vista_llave = plano_fijo([-43, 1530, 680], [-840, 1100, 1190], 35)
        vista_interior = plano_fijo(*CAMARA_INTERIOR)
        grados = guion["apertura_grados"]
        comparacion = [filas[1], ("Grifo · mismo encuadre para ver la diferencia de forma",
                                 antes.grupos["fregadero"][0], despues.grupos["fregadero"][0], vista_llave, vista_llave),
                       ("Refrigerador abierto · misma pose de la puerta", anterior.cuadro(grados, False),
                        nuevo.cuadro(grados, False), vista_interior, vista_interior)]
        pruebas = comparar(entintador, comparacion, AQUI / "antes_y_despues.png")
        guardar(AQUI / "medidas_hoja.json", pruebas)
    if not args.solo_hoja:
        rodar(entintador, nuevo, guion, args.previa)


if __name__ == "__main__":
    main()
