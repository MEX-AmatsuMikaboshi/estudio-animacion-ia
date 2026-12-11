"""Compara tres reflejos de escenas del estudio, en tinta digital y CPU."""

import argparse
from copy import copy
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
sys.path.insert(0, str(BASE / "nivel_9_fondos"))

from actualizar_fondos import bano_v2, peso_fondo
from linea_v2 import Entintador, codificar, cocina, guardar, leer, plano_fijo, ver_video
from profundidad import MallaVisible
from trazo_tinta_digital import Peso

CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 48


def cargar(nombre, ruta):
    spec = spec_from_file_location(nombre, BASE / ruta)
    modulo = module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def pixeles(vista, puntos):
    return vista.proyectar(puntos)*CUADRO[0]/cocina.v.LADO - [0, (CUADRO[0]-CUADRO[1])/2]


def mascara(contornos, factor=2):
    hoja = Image.new("L", tuple(n*factor for n in CUADRO))
    pincel = ImageDraw.Draw(hoja)
    for contorno in contornos:
        pincel.polygon([tuple(p) for p in contorno*factor], fill=255)
    return np.asarray(hoja.resize(CUADRO, Image.Resampling.BOX))


def rectangulo(bajo, alto, eje, valor):
    a, b = [i for i in range(3) if i != eje]
    puntos = np.tile(bajo, (4, 1))
    puntos[[1, 2], a], puntos[[2, 3], b] = alto[a], alto[b]
    puntos[:, eje] = valor
    return puntos


def cortar_tramos(puntos, distancia, cerrado):
    """Conserva los tramos del lado de la cámara y cruza el plano por interpolación."""
    if (distancia >= 0).all():
        return [puntos]
    if (distancia < 0).all():
        return []
    if cerrado and not np.array_equal(puntos[0], puntos[-1]):
        puntos = np.vstack((puntos, puntos[0]))
        distancia = np.r_[distancia, distancia[0]]
    respuesta, tramo = [], []
    for i, (a, b) in enumerate(zip(distancia[:-1], distancia[1:], strict=True)):
        p, q = puntos[i:i+2]
        if a >= 0 and not tramo:
            tramo.append(p)
        if (a < 0) != (b < 0):
            interseccion = p+(q-p)*a/(a-b)
            tramo.append(interseccion)
        if b >= 0:
            tramo.append(q)
        elif tramo:
            if len(tramo) >= 2:
                respuesta.append(np.asarray(tramo))
            tramo = []
    if len(tramo) >= 2:
        respuesta.append(np.asarray(tramo))
    return respuesta


class PlanoReflectante:
    def __init__(self, eje, valor):
        self.eje, self.valor = eje, valor
        self.signo = np.ones(3)
        self.signo[eje] = -1.
        self.delta = np.zeros(3)
        self.delta[eje] = 2.*valor

    def reflejar(self, p):
        return p*self.signo + self.delta

    def vista_especular(self, vista):
        opuesta = copy(vista)
        opuesta.ojo = self.reflejar(vista.ojo)
        opuesta.pivote = self.reflejar(vista.pivote)
        opuesta.giro = vista.giro*self.signo
        return opuesta

    def medir(self, vista, p, escala):
        q = self.reflejar(p)
        distancia = p[:, self.eje]-self.valor
        ojo = vista.ojo
        u = (self.valor-ojo[self.eje])/(q[:, self.eje]-ojo[self.eje])
        if np.any((u < -1e-10) | (u > 1.+1e-10)):
            raise ValueError("La cámara y los objetos de un reflejo deben estar del mismo lado.")
        hit = ojo + u[:, None]*(q-ojo)
        # En los vértices del corte, el rayo incidente tiene longitud cero.
        definidos = abs(distancia) > 1e-10
        llega = hit[definidos]-p[definidos]
        sale = ojo-hit[definidos]
        llega /= np.linalg.norm(llega, axis=1, keepdims=True)
        sale /= np.linalg.norm(sale, axis=1, keepdims=True)
        a = np.degrees(np.arccos(np.clip(abs(llega[:, self.eje]), 0., 1.)))
        b = np.degrees(np.arccos(np.clip(abs(sale[:, self.eje]), 0., 1.)))
        datos = dict(vertices=len(p), angulos=int(definidos.sum()), error_angulo_grados=float(abs(a-b).max()),
                     error_simetria_mm=float(abs(distancia + q[:, self.eje]-self.valor).max()*escala),
                     error_proyeccion_px=float(abs(pixeles(vista, q)-pixeles(vista, hit)).max()))
        errores = [v for k, v in datos.items() if k.startswith("error")]
        if not np.isfinite(errores).all() or max(errores) > 1e-7:
            raise ValueError(datos)
        return datos


class ImagenVirtual:
    def __init__(self, pieza, reflejo, triangulos, ojo):
        self.original, self.reflejo = pieza, reflejo
        self.lado = np.sign(ojo[reflejo.eje]-reflejo.valor)
        self.pieza = copy(pieza.pieza)
        self.pieza.nombre = "reflejo_" + pieza.pieza.nombre
        d = self.distancia(triangulos)
        incluidas = (d >= 0.).all(axis=1)
        cortadas = []
        for tr, ds in zip(triangulos[~incluidas & (d >= 0.).any(axis=1)],
                          d[~incluidas & (d >= 0.).any(axis=1)], strict=True):
            # Reordenar desde un vértice excluido evita partir un único polígono en dos.
            inicio = int(np.argmax(ds < 0))
            poligonos = cortar_tramos(np.roll(tr, -inicio, axis=0), np.roll(ds, -inicio), True)
            for pol in poligonos:
                cortadas.extend(pol[[0, i, i+1]] for i in range(1, len(pol)-1))
        real = np.concatenate([triangulos[incluidas], np.asarray(cortadas).reshape(-1, 3, 3)])
        self.vertices_reales = np.unique(real.reshape(-1, 3), axis=0)
        self.vertices = reflejo.reflejar(self.vertices_reales)
        self.triangulos = reflejo.reflejar(real[:, ::-1, :])

    def distancia(self, p):
        return self.lado*(p[..., self.reflejo.eje]-self.reflejo.valor)

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)

    def guias(self, vista):
        opuesta = self.reflejo.vista_especular(vista)
        for g in self.original.guias(opuesta):
            if not g.nombre.startswith(("cerda_", "veta_", "tornillo", "hilo_", "rejilla")):
                distancia = self.distancia(g.puntos)
                for i, tramo in enumerate(cortar_tramos(g.puntos, distancia, g.cerrada)):
                    yield replace(g, puntos=self.reflejo.reflejar(tramo), nombre=f"{g.nombre}_{i}",
                                  cerrada=g.cerrada and (distancia >= 0.).all())


def virtual(mano, plano, vista, escala, reflejo, originales, grosor):
    def triangulos(p):
        return p.triangulos if hasattr(p, "triangulos") else p.solido(vista).triangulos

    piezas = [ImagenVirtual(p, reflejo, triangulos(p), vista.ojo) for p in originales]
    piezas = [p for p in piezas if len(p.vertices)]
    capa, datos = mano.dibujar(piezas, plano, True, escala=escala,
                              pesos=lambda n, l, tam: Peso(grosor, True, .18))
    medidas = reflejo.medir(vista, np.vstack([p.vertices_reales for p in piezas]), escala)
    medidas.update(comparaciones=datos["comparaciones"], desacuerdos=datos["desacuerdos"])
    return 255-np.asarray(capa.convert("L")), medidas


def aplicar(base, imagen, limite, fuerza, medidas):
    aporte = np.rint(imagen.astype(np.float32)*(limite/255.)*fuerza).astype(np.uint8)
    antes = np.asarray(base.convert("L"))
    despues = np.minimum(antes, 255-aporte)
    cambio = antes != despues
    fuera = int(np.count_nonzero(cambio & (limite == 0)))
    cuantos = int(np.count_nonzero(cambio))
    medidas.update(pixeles_modificados=cuantos, pixeles_fuera=fuera)
    if fuera or cuantos < 150:
        raise ValueError(f"El reflejo no se lee o sale de su superficie: {medidas}")
    return Image.fromarray(despues).convert("RGB")


class CapturarBano:
    def dibujar(self, piezas, plano, nueva, extras, *, escala, pesos):
        return piezas, extras, escala


def espejo(mano):
    _, fondo, _, _, _ = bano_v2(CapturarBano())
    piezas, extras, escala = fondo(None, None)
    plano = plano_fijo([205, 1620, -720], [0, 415, 150], 55, CUADRO)
    vista = cocina.Vista(plano, 0, escala)
    antes, _ = mano.dibujar(piezas, plano, True, extras, escala=escala, pesos=peso_fondo)
    vidrio = next(p for p in piezas if p.pieza.nombre == "espejo")
    bajo, alto = vidrio.vertices.min(0), vidrio.vertices.max(0)
    cristal = rectangulo(bajo+[1.5/escala, 1.5/escala, 0], alto-[1.5/escala, 1.5/escala, 0], 2, bajo[2])
    limite = mascara([pixeles(vista, cristal)])
    lavabo = [p for p in piezas if p.pieza.nombre in ("cubierta", "taza", "cano", "base_grifo", "rejilla")]
    capa, datos = virtual(mano, plano, vista, escala, PlanoReflectante(2, bajo[2]), lavabo, 1.60)
    return antes, aplicar(antes, capa, limite, .58, datos), datos


def ventana(mano):
    cuarto = cargar("recamara_t65", "nivel_9_fondos/recamara/generar.py")
    original = leer(cuarto.AQUI / "plano.json")
    grupos, alturas, _ = cuarto.ensamble(original)
    cuarto.marcar_apoyos(grupos, alturas)
    extras = cuarto.lineas_del_cuarto(original)
    # Las últimas cuatro guías eran brillos dibujados sobre el vidrio de T43.
    extras.lineas = extras.lineas[:-4]
    escala = cuarto.ESCALA
    plano = plano_fijo([-980, 2510, -710], [-708, 1380, 1680], 56, CUADRO)
    vista = cocina.Vista(plano, 0, escala)
    antes, _ = mano.dibujar([p for grupo in grupos.values() for p in grupo], plano, True, [extras],
                           escala=escala, pesos=cuarto.peso_recamara)
    z = original["pared_z"]/escala
    vidrios = [rectangulo(np.array([x0, 1252, 0])/escala, np.array([x1, 2013, 0])/escala, 2, z)
               for x0, x1 in ((-1413., -724.), (-696., -7.))]
    pantallas = [pixeles(vista, v) for v in vidrios]
    limite = mascara(pantallas)
    centro = np.vstack(pantallas).mean(0)
    y, x = np.ogrid[:CUADRO[1], :CUADRO[0]]
    diagonal = (x-centro[0])+.86*(y-centro[1])-58.
    fuerza = (1.-.92*np.clip((diagonal+3.)/7., 0., 1.))*.46
    capa, datos = virtual(mano, plano, vista, escala, PlanoReflectante(2, z), grupos["cama"], 1.36)
    return antes, aplicar(antes, capa, limite, fuerza, datos), datos


class Charco:
    def __init__(self, mano):
        ll = cargar("lluvia_t65", "nivel_14_efectos/lluvia_calle/generar.py")
        escena = ll.Escena()
        self.ll, self.mano, self.escena = ll, mano, escena
        self.escala = ll.ESCALA
        agua = escena.suelo + .8
        self.plano = plano_fijo([-1380, 660, 1685], [435, 365, 880], 60, CUADRO)
        self.vista = cocina.Vista(self.plano, 0, self.escala)
        self.bote = [p for p in escena.piezas if p.pieza.nombre.startswith("bote_")]
        orillas, _ = escena.charco(3.)

        def peso_escena(nombre, linea, tam):
            return Peso(1.38, True, .14) if nombre.startswith("cuarto_") else ll.calle.peso(nombre, linea, tam)

        fondo = [p for p in escena.extras if p.pieza.nombre in
                 ("cuarto_contacto", "cuarto_canto", "cuarto_juntas_canto", "cuarto_losas", "cuarto_arroyo")]
        borde = ll.Lineas("borde_charco", orillas)
        self.base, _ = mano.dibujar(self.bote, self.plano, True, [*fondo, borde], escala=self.escala, pesos=peso_escena)
        reflector = PlanoReflectante(1, agua/self.escala)
        imagen, self.datos = virtual(mano, self.plano, self.vista, self.escala, reflector, self.bote, 1.54)
        a = np.linspace(0., 2.*np.pi, 181)
        radio = 1. + .07*np.sin(3*a+.3) + .035*np.cos(5*a-1.)
        x, z = ll.CHARCO[:, None] + ll.RADIOS[:, None]*radio*[np.cos(a), np.sin(a)]
        contorno = np.column_stack([x, np.full_like(x, agua), z])/self.escala
        self.limite = mascara([pixeles(self.vista, contorno)])
        ys, xs = np.nonzero(self.limite)
        self.ventana = np.s_[max(0, ys.min()-2):ys.max()+3, max(0, xs.min()-2):xs.max()+3]
        self.imagen = imagen[self.ventana].astype(np.float32)
        self.y, self.x = np.indices(self.imagen.shape, dtype=np.float32)
        xy = np.column_stack((xs + .5, ys + .5))
        xy -= [CUADRO[0]/2, CUADRO[1]/2]
        focal = self.vista.escala*CUADRO[0]/cocina.v.LADO
        rayos = np.column_stack((xy[:, 0]/focal, -xy[:, 1]/focal, np.ones(len(xy)))) @ self.vista.giro
        ojo = self.vista.ojo
        t = (agua/self.escala-ojo[1])/rayos[:, 1]
        puntos = (ojo+t[:, None]*rayos)*self.escala
        plano_xz = np.zeros((*self.limite.shape, 2), dtype=np.float32)
        plano_xz[ys, xs] = puntos[:, [0, 2]]
        self.xz = plano_xz[self.ventana]
        self.registros = []

    def cuadro(self, t, registrar=True):
        # La anchura de la banda y el desplazamiento del reflejo se ajustan a mano.
        impactos = (([-64., 19.], .26, .93), ([84., -36.], .62, 1.19),
                    ([18., 72.], 1.05, 1.34), ([-104., -48.], 1.49, 1.45))
        desplazamiento = np.zeros_like(self.x)
        huecos = np.ones_like(self.x)
        aros = []
        ondas = 0
        fuerzas = {}
        for i, (offset, inicio, periodo) in enumerate(impactos):
            if t < inicio:
                continue
            edad = (t-inicio) % periodo
            if edad >= .76:
                continue
            ondas += 1
            centro = self.ll.CHARCO+offset
            radio = 7.+126.*edad
            distancia = np.linalg.norm(self.xz-centro, axis=2)-radio
            fade = np.clip((.76-edad)/.20, .0, 1.)
            desplazamiento += fade*6.5*np.sin(distancia*.16)*np.exp(-.5*(distancia/10.)**2)
            huecos *= 1.-fade*.90*np.exp(-.5*(distancia/3.4)**2)
            giro = i*.72 + .24*np.floor((t-inicio)/periodo)
            for j, (a, b) in enumerate(((giro, giro+2.27), (giro+2.57, giro+5.91))):
                g = self.ll.arco(centro, self.escena.suelo+.8, radio, a, b, f"onda_{i}_{j}")
                aros.append(g)
                fuerzas[g.nombre] = fade
            if edad < .11:
                x0, z0 = centro
                y0 = self.escena.suelo+.8
                g = self.ll.guia([[x0-8., y0+22., z0], [x0, y0, z0]], f"salpicadura_{i}")
                aros.append(g)
                fuerzas[g.nombre] = .6

        capa = np.zeros_like(self.limite)
        capa[self.ventana] = np.clip(map_coordinates(self.imagen, (self.y, self.x+desplazamiento), order=1,
                                                    mode="constant", cval=0.)*huecos, 0, 255).astype(np.uint8)
        # Las ondas usan líneas abiertas y se mantienen dentro del agua.
        antes = self.base
        if aros:
            def peso_onda(nombre, linea, tam):
                fade = fuerzas[linea.extra["nombre"]]
                return Peso(.35+1.16*fade, True, .10)

            tinta, _ = self.mano.dibujar([], self.plano, True, [self.ll.Lineas("ondas", aros)],
                                         escala=self.escala, pesos=peso_onda)
            agua = np.where(self.limite > 0, np.asarray(tinta.convert("L")), 255)
            antes = Image.fromarray(np.minimum(agua, np.asarray(self.base.convert("L")))).convert("RGB")
        resumen = dict(ondas=ondas, desvio_maximo_px=float(abs(desplazamiento).max()))
        despues = aplicar(antes, capa, self.limite, .62, resumen)
        if registrar:
            self.registros.append(resumen)
        return antes, despues


def lamina(filas):
    w, h, margen, salto = 768, 432, 22, 478
    papel = Image.new("RGB", (2*w+3*margen, 95+3*salto), "white")
    d = ImageDraw.Draw(papel)
    grande = ImageFont.truetype("arialbd.ttf", 30)
    normal = ImageFont.truetype("arialbd.ttf", 20)
    d.text((margen, 16), "Reflejos en línea", fill="#191919", font=grande)
    for i, titulo in enumerate(("Antes", "Con reflejo")):
        d.text((margen+i*(w+margen), 59), titulo, fill="#333", font=normal)
    for j, (titulo, antes, despues) in enumerate(filas):
        y = 95+j*salto
        for i, foto in enumerate((antes, despues)):
            x = margen+i*(w+margen)
            papel.paste(foto.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            d.rectangle((x, y, x+w-1, y+h-1), outline="#c5c5c5")
        d.text((margen, y+h+8), titulo, fill="#191919", font=normal)
    papel.save(AQUI / "antes_y_despues.png")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--previa", action="store_true", help="Guarda la comparación sin exportar el video.")
    args = cli.parse_args()
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    print("Espejo", flush=True)
    a, b, datos_espejo = espejo(mano)
    print("Charco", flush=True)
    charco = Charco(mano)
    c, d = charco.cuadro(1.17, registrar=False)
    print("Ventana", flush=True)
    e, f, datos_ventana = ventana(mano)
    lamina([("Espejo del baño", a, b), ("Charco de la banqueta", c, d), ("Ventana de la recámara", e, f)])
    datos = dict(espejo=datos_espejo, charco=charco.datos, ventana=datos_ventana)
    if not args.previa:
        ruta = AQUI / "charco.mp4"
        codificar(ruta, CUADRO, DIBUJOS, FPS, lambda i: charco.cuadro(i/FPS)[1])
        datos["video"] = ver_video(ruta, *CUADRO, 2*FPS, DIBUJOS)
        charco.ll.tira(AQUI / "charco_tira.png", ruta, [0, 6, 12, 18, 24, 30, 38, 46], FPS)
        datos["charco"]["cuadros"] = charco.registros
    guardar(AQUI / ("medidas_previa.json" if args.previa else "medidas.json"), datos)


if __name__ == "__main__":
    main()
