"""Dibuja materiales comparables en línea v2 con la mano del estudio."""
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from cama import ESCALA, Entintador, bloque, cocina, guardar, plano_fijo, rectangulo_redondo
from ensambles import Superficie, curva, v
from tela import Obstaculo, Tela, dobladillo, malla_de_tela
from trazo_tinta_digital import Peso

import numpy as np
from PIL import Image, ImageDraw


def trazo(nombre, puntos, cerrado=False):
    return curva(np.asarray(puntos)/ESCALA, nombre, cerrado, "arista")


def caja_madera():
    guias = []
    for i, (z, x0, x1, ondulacion) in enumerate([
            (-92, -144, 137, 7), (-67, -147, 126, 8), (-32, -125, 139, 14),
            (2, -149, 143, 8), (35, -140, 103, 5), (68, -144, 149, 10),
            (94, -116, 122, 7)]):
        u = np.linspace(0, 1, 31)
        x = x0+(x1-x0)*u
        zz = z+ondulacion*np.sin(5*u+i*.9)+(18-i*2)*np.exp(-((x+36)/49)**2)
        guias.append(trazo(f"veta_{i}", np.column_stack((x, np.full(len(u), 200.1), zz))))
    t = np.linspace(-.45, 5.52, 36)
    guias.append(trazo("veta_nudo", np.column_stack((-26+23*np.cos(t), np.full(len(t), 200.1),
                                                    -12+6.4*np.sin(t)+2*np.cos(t)))))
    for i, y in enumerate((28, 62, 103, 146, 171)):
        u = np.linspace(0, 1, 24)
        x = -138+(262-(i%3)*34)*u
        yy = y+5*np.sin(u*6+i)+3*np.sin(u*16-.73*i)
        guias.append(trazo(f"veta_frente_{i}", np.column_stack((x, yy, np.full(len(u), -130.12)))))
    for i, y in enumerate((40, 78, 129, 160)):
        u = np.linspace(0, 1, 28)
        zz = -111 + (206-(i%2)*40)*u
        yy = y+5*np.sin(u*5+i)+2*np.sin(u*13)
        guias.append(trazo(f"veta_canto_{i}", np.column_stack((np.full(len(u), 160.12), yy, zz))))
    return [bloque("madera", [0, 100, 0], [320, 200, 260], 5, ESCALA, guias)]


def caja_metal():
    guias = [
        trazo("junta_doblada", [(-152, 174, -130.1), (152, 174, -130.1)]),
        trazo("junta_doblada_canto", [(160.1, 174, -124), (160.1, 174, 123)]),
        trazo("brillo_frente_a", [(-140, 70, -130.12), (-18, 165, -130.12)]),
        trazo("brillo_frente_b", [(-134, 56, -130.12), (7, 165, -130.12)]),
        trazo("brillo_frente_c", [(-30, 38, -130.12), (82, 125, -130.12)]),
        trazo("brillo_frente_d", [(93, 135, -130.12), (128, 162, -130.12)]),
        trazo("brillo_canto_a", [(160.1, 67, -90), (160.1, 142, 8)]),
        trazo("brillo_canto_b", [(160.1, 54, -78), (160.1, 140, 34)]),
        trazo("brillo_tapa_a", [(-134, 200.1, -73), (122, 200.1, 45)]),
        trazo("brillo_tapa_b", [(-137, 200.1, -58), (83, 200.1, 42)]),
    ]
    t = np.arange(20)*2*np.pi/20
    for x in (-133, 133):
        for y in (19, 157):
            guias.append(trazo("junta_remache", np.column_stack((x+4*np.cos(t), y+4*np.sin(t),
                                                                np.full(len(t), -130.15))), True))
    return [bloque("metal", [0, 100, 0], [320, 200, 260], 4, ESCALA, guias)]


class Vidrio:
    """Sólo guías: se ven los bordes traseros a través de las caras."""
    def __init__(self):
        self.pieza = v.td.Pieza("vidrio", "caja", 1, 1, 1)
        self.detalles = []
        for e in (0, 7):
            vertices = np.array([(x, y, z) for x in (-160+e, 160-e) for y in (e, 200-e)
                                 for z in (-130+e, 130-e)])
            if not e:
                self.vertices = vertices/ESCALA
            for i in range(len(vertices)):
                for salto in (1, 2, 4):
                    j = i ^ salto
                    if j <= i:
                        continue
                    atras = (vertices[[i, j], 0].max() < 0 and vertices[[i, j], 2].min() > 0) or (
                        vertices[[i, j], 1].max() < 10 and vertices[[i, j], 2].min() > 0)
                    tono = "trasera_vidrio" if atras else "canto_vidrio" if e else "contorno_vidrio"
                    self.detalles.append(trazo(f"{tono}_{e}_{i}_{j}", vertices[[i, j]]))
        self.detalles += [
            trazo("brillo_vidrio", [(-138, 68, -130), (-66, 164, -130)]),
            trazo("brillo_vidrio", [(-117, 69, -130), (-72, 129, -130)]),
        ]

    def guias(self, vista):
        return self.detalles


def tapizado():
    aros = []
    n = 28
    for y, inset, radio in [(0, 18, 24), (12, 7, 29), (62, 2, 31), (137, 0, 33), (155, 6, 32),
                             (169, 2, 31), (184, 9, 30), (194, 24, 25), (200, 61, 19)]:
        xz = rectangulo_redondo(160-inset, 130-inset, radio, 0)
        yy = y + (3*np.sin(xz[:, 0]/34+xz[:, 1]/47) if 10 < y < 160 else 0)
        aros.append(np.column_stack((xz[:, 0], np.broadcast_to(yy, (n,)), xz[:, 1])))
    tapas = [np.tile([0, y, 0], (n, 1)) for y in (0, 200)]
    costuras = [trazo("junta_tapizado", aros[i], True) for i in (3, 4)]
    guias = [trazo("pliegue_tapizado", np.array([aros[3][i], aros[2][(i+1)%n],
                                               .68*aros[2][(i+1)%n]+.32*aros[1][(i+1)%n]]))
             for i in (4, 8, 15, 18, 24)]
    return [Superficie("tapizado", [a/ESCALA for a in [tapas[0], *aros, tapas[1]]], [*costuras, *guias])]


def mesa_y_tela(gruesa):
    tablero = bloque("mesa_cubierta", [0, 435, 0], [590, 30, 440], 9, ESCALA)
    patas = [bloque(f"mesa_pata_{i}", [x, 210, z], [34, 420, 34], 5, ESCALA)
             for i, (x, z) in enumerate((x, z) for x in (-256, 256) for z in (-181, 181))]
    u, t = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(0, 1, 23))
    x0 = 405*u+12*np.sin(t*4)
    z0 = -369+552*t+24*u*t
    exceso_x = np.maximum(abs(x0)-282, 0)
    exceso_z = np.maximum(-207-z0, 0)
    n = 10 if gruesa else 19
    onda_x = (18 if gruesa else 11)*np.sin(n*t+.5)*np.minimum(1, exceso_x/110)
    onda_z = (14 if gruesa else 11)*np.sin(n*u+1)*np.minimum(1, exceso_z/140)
    x = x0 - np.sign(u)*exceso_x*.56 + onda_x
    z = z0 + exceso_z*.62 + onda_z
    y = 472 - np.hypot(exceso_x*.51, exceso_z*.55)
    fijados = (abs(u) < .36) & ((t > .56) & (t < .85))
    y[fijados] = 457
    solidos = {p.pieza.nombre: Obstaculo(p.vertices*ESCALA) for p in [tablero, *patas]}
    malla, datos = malla_de_tela(np.stack((x, y, z), axis=-1), np.stack((x0, z0), axis=-1),
                                fijados, solidos, flexion=.79 if gruesa else .085, margen=3.8)
    indices = (6, 15) if gruesa else (3, 7, 12, 18)
    guias = [dobladillo(malla, ESCALA, .62 if gruesa else .15)]
    for i, c in enumerate(indices):
        guias.append(trazo(f"pliegue_tela_{i}", malla[1:(6 if i%2 else 5), c]))
    tela = Tela("tela_gruesa" if gruesa else "tela_fina", malla, guias, ESCALA)
    contactos = {n: o.auditar(tela.triangulos*ESCALA) for n, o in solidos.items()}
    datos.update(caida_mm=float(450-malla[:, :, 1].min()), contactos=contactos,
                 amplitud_del_borde_frontal_mm=float(np.ptp(malla[0, 2:-2, 2])))
    if (any(c["triangulos_interiores"] for c in contactos.values())
            or datos["cruces_propios"]["pares_con_cruce"]):
        raise ValueError(f"La tela de la mesa atraviesa una pieza: {contactos}")
    return [tablero, *patas, tela], datos


def cojin(cargado):
    aros = []
    for y, dentro, radio in [(0, 33, 37), (13, 11, 45), (33, 0, 45), (61, 8, 47),
                             (83, 21, 43), (91, 47, 37)]:
        xz = rectangulo_redondo(190-dentro, 150-dentro, radio, 0)
        aros.append(np.column_stack((xz[:, 0], np.full(len(xz), y), xz[:, 1])))
    base = np.tile([0., 0., 0.], (28, 1))
    xz = rectangulo_redondo(81, 64, 20, 0)
    meseta = np.column_stack((xz[:, 0], np.full(28, 95.), xz[:, 1]))
    centro = np.tile([0., 95., 0.], (28, 1))
    descenso = 0
    if cargado:
        descenso = 32
        for a in [*aros, meseta, centro]:
            dist = np.hypot(a[:, 0]/190, a[:, 2]/150)
            y = a[:, 1].copy()
            aumento = .066*(1-np.clip(y/120, 0, 1))
            a[:, [0, 2]] *= (1+aumento[:, None])
            a[:, 1] -= descenso*np.maximum(0, 1-(np.maximum(dist-.45, 0)/.5)**2)*np.clip(y/95, 0, 1)
        meseta[:, 1] = 95-descenso
    detalles = [trazo("junta_cojin", aros[2], True)]
    if cargado:
        for i in (4, 8, 16, 21, 26):
            detalles.append(trazo("pliegue_cojin", [aros[3][i], aros[4][(i+1)%28], aros[5][i]]))
    pieza = Superficie("cojin", [a/ESCALA for a in [base, *aros, meseta, centro]], detalles)
    piezas = [pieza]
    medida = dict(altura_centro_mm=95-descenso, hundimiento_mm=descenso,
                  ancho_mm=float(np.ptp(pieza.vertices[:, 0])*ESCALA))
    if cargado:
        altura = 102
        guias = [trazo("junta_lastre", [(-57, 70, -47.11), (57, 70, -47.11)]),
                 trazo("junta_lastre", [(-56, 90, -47.11), (56, 90, -47.11)])]
        lastre = bloque("lastre", [0, 95-descenso+altura/2, 0], [142, altura, 94], 9, ESCALA, guias)
        medida["contacto"] = Obstaculo(lastre.vertices*ESCALA).auditar(pieza.triangulos*ESCALA)
        medida["error_apoyo_mm"] = float(abs(lastre.vertices[:, 1].min()*ESCALA-meseta[0, 1]))
        if medida["contacto"]["triangulos_interiores"] or medida["error_apoyo_mm"] > 1e-7:
            raise ValueError(f"El lastre no apoya en el cojín: {medida}")
        piezas.append(lastre)
    return piezas, medida


def peso_material(nombre, linea, tamaño):
    g = linea.extra["nombre"]
    if g.startswith("trasera"):
        return Peso(.64, True, .35)
    if g.startswith(("veta", "brillo", "pliegue", "quiebre")):
        return Peso(.93 if g.startswith("veta") else .84, True, .19)
    if g.startswith(("junta", "canto")):
        return Peso(1.05 if nombre != "tela_gruesa" else 1.55, True, .23)
    return Peso(2.20 if nombre != "tela_fina" else 1.76, False, .26)


def lamina(entintador, filas, nombre, tamaño):
    ancho, alto = tamaño
    hoja = Image.new("RGB", (ancho*len(filas), alto+52), "white")
    texto = ImageDraw.Draw(hoja)
    font = cocina.v.td._fuente(24)
    datos = {}
    for i, (titulo, piezas, extras, camara) in enumerate(filas):
        imagen, registro = entintador.dibujar(piezas, camara, True, extras, pesos=peso_material)
        imagen.thumbnail(tamaño, Image.Resampling.LANCZOS)
        hoja.paste(imagen, (i*ancho+(ancho-imagen.width)//2, 45+(alto-imagen.height)//2))
        texto.text((i*ancho+22, 15), titulo, font=font, fill="black")
        datos[titulo] = registro
    hoja.save(AQUI / nombre)
    return datos


def main():
    cocina.torch.set_num_threads(2)
    entintador = Entintador()
    caja = plano_fijo([481, 403, -619], [0, 95, 0], 38, (540, 458))
    mesa = plano_fijo([835, 830, -1070], [0, 230, -15], 42, (660, 538))
    peso = plano_fijo([450, 237, -540], [0, 81, 0], 43, (660, 538))
    fina, datos_fina = mesa_y_tela(False)
    gruesa, datos_gruesa = mesa_y_tela(True)
    libre, datos_libre = cojin(False)
    cargado, datos_cargado = cojin(True)
    registro = {"telas": {"fina": datos_fina, "gruesa": datos_gruesa},
                "cojin": {"libre": datos_libre, "cargado": datos_cargado}}
    registro["tinta_telas"] = lamina(entintador, [("Tela fina", fina, [], mesa),
                                                  ("Tela gruesa", gruesa, [], mesa)],
                                     "telas.png", (660, 538))
    registro["tinta_cajas"] = lamina(entintador, [("Madera", caja_madera(), [], caja),
                                                  ("Metal", caja_metal(), [], caja),
                                                  ("Vidrio", [], [Vidrio()], caja),
                                                  ("Tapizado", tapizado(), [], caja)],
                                     "materiales.png", (480, 407))
    registro["tinta_cojin"] = lamina(entintador, [("Sin carga", libre, [], peso),
                                                  ("Con carga", cargado, [], peso)],
                                     "cojin.png", (660, 538))
    guardar(AQUI / "medidas_muestrario.json", registro)
    print("Caída (fina, gruesa) en mm:", datos_fina["caida_mm"], datos_gruesa["caida_mm"], flush=True)


if __name__ == "__main__":
    main()
