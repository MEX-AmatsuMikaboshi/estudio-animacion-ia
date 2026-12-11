"""Compara seis convenciones de línea sobre las construcciones del estudio."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path.insert(0, str(AQUI.parent))

from cama import ESCALA, Entintador, bloque, cocina, curva, guardar, leer, plano_fijo
from ensambles_cotidianos import rueda
from geometria_volumen import TazaRedonda, taza_redonda
from mobiliario_calle import construir as construir_bote
from trazo_tinta_digital import Peso
from PIL import Image, ImageDraw, ImageFont
import numpy as np

PANEL = (650, 408)


def guion(nombre):
    return leer(CATALOGO / nombre / "guion.json")


def tinta(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith("material_"):
        return Peso(1.08 if guia.endswith("fuerte") else .69, True, .20)
    if guia.startswith(("labio_", "aro_", "huella", "surco", "junta", "costado")):
        return Peso(.92, True, .18)
    return Peso(1.93, False, .27)


class Trazos:
    def __init__(self, nombre, caminos):
        self.pieza = cocina.v.td.Pieza(nombre, "cilindro", 1., 1., 1.)
        self.caminos = caminos
        self.vertices = np.vstack([g.puntos for g in caminos])

    def guias(self, vista):
        return self.caminos


def guia(nombre, puntos):
    return curva(np.asarray(puntos)/ESCALA, nombre, False, "arista")


def concreto():
    archivo = PROYECTO / "nivel_10_escenas/calle_balon/generar.py"
    spec = spec_from_file_location("calle_t44", archivo)
    calle = module_from_spec(spec)
    spec.loader.exec_module(calle)
    p = leer(archivo.with_name("plano.json"))["calle"]
    _, _, boca = calle.pavimento(p, 330.)
    h, z, radio = p["peralte"], 1050., p["radio_canto"]
    tramos = [(q[0], q[1]) for q in boca]
    tramos.append((z, h))
    caras = [[[-900, y0, z0], [900, y0, z0], [900, y1, z1], [-900, y1, z1]]
             for (z0, y0), (z1, y1) in zip(tramos[:-1], tramos[1:], strict=True)]
    piezas = [calle.malla("banqueta", caras)]
    formas = [guia("junta_canto", [[-900, h-radio, 0], [900, h-radio, 0]]),
              guia("junta_borde", [[-900, h, radio], [900, h, radio]]),
              guia("junta_losa", [[-205, h+.6, radio], [-205, h+.6, z]]),
              guia("junta_frente", [[-900, 1, 0], [900, 1, 0]])]
    for x in (-900, 900):
        formas.append(guia("junta_lateral", [[x, y, zz] for zz, y in tramos]))
    motas = []
    for i, (x, zz, d) in enumerate(((-552, 157, 15), (-533, 183, 9), (-490, 158, 19), (-438, 192, 12),
                                    (-372, 182, 8), (-563, 548, 11), (-614, 578, 22), (254, 518, 16),
                                    (290, 497, 12), (344, 530, 19), (492, 135, 15), (565, 175, 9),
                                    (604, 131, 20), (627, 156, 13))):
        signo = -1 if i % 3 == 0 else 1
        motas.append(guia(f"material_porito_{i}", [(x, h+.4, zz), (x+d*.62, h+.4, zz+signo*d*.32),
                                                   (x+d, h+.4, zz+signo*d*.13)]))
    for i, (x, y, d) in enumerate(((-630, 55, 23), (-540, 83, 13), (-195, 51, 12), (46, 83, 19),
                                   (76, 70, 12), (193, 94, 14), (624, 47, 24), (690, 61, 14))):
        motas.append(guia(f"material_poro_vertical_{i}", [(x, y, -.45), (x+d*.61, y+3, -.45),
                                                          (x+d, y-1, -.45)]))
    for i, (x, zz) in enumerate(((-780, 146), (-660, 162), (-580, 199), (-453, 166),
                                 (-333, 170), (450, 220), (592, 184), (724, 205))):
        motas.append(guia(f"material_porito_{i}_fuerte", [(x, h+.4, zz), (x+19, h+.4, zz+9+i%3),
                                                          (x+31-i%4, h+.4, zz+6)]))
    vista = plano_fijo([1480, 1120, -1950], [0, 104, 375], 53, PANEL)
    return piezas, vista, [Trazos("banqueta_base", formas)], [Trazos("concreto", motas)]


def plastico():
    piezas, _ = construir_bote(guion("bote_basura"), ESCALA)
    cuerpo = piezas[0]
    anillos = cuerpo.vertices.reshape(-1, 36, 3)
    a, b = anillos[5:7, 0]*ESCALA
    detalles = []
    for i, angulo in enumerate((-1.89, -1.58, -1.26, -.91, -.58)):
        s = np.linspace(.21+.035*i, .90-.045*(i % 2), 15)
        for j in (0, 1):
            r = a[0]+(b[0]-a[0])*s+1.15
            y = a[1]+(b[1]-a[1])*s
            t = angulo + .032*j + .04*(s-.5)**2
            detalles.append(guia(f"material_nervio_{i}_{j}", np.column_stack((r*np.cos(t), y, r*np.sin(t)))))
    vista = plano_fijo([710, 655, -1070], [0, 300, 0], 51, PANEL)
    return piezas, vista, [], [Trazos("plastico", detalles)]


def ceramica():
    g = guion("taza_te")
    piezas, _ = taza_redonda(g, "taza_te", (0, 0), 0, -2, ESCALA)
    modelo = TazaRedonda.desde_guion(g)
    curvas, _ = modelo.perfil_curvo()
    a, b = curvas[0][-1], curvas[1][0]
    detalles = []
    for i, (inicio, fin, t0, deriva) in enumerate(((.33, .78, -1.53, -.21), (.50, .76, -1.71, -.13))):
        u = np.linspace(inicio, fin, 28)
        r, y = (a[None, :]+u[:, None]*(b-a)).T
        theta = t0 + deriva*u + .028*np.sin(np.pi*u)
        detalles.append(guia(f"material_esmalte_{i}", np.column_stack(((r+.28)*np.cos(theta), y,
                                                                      (r+.28)*np.sin(theta)))))
    vista = plano_fijo([183, 133, -241], [9, 31, 0], 43, PANEL)
    return piezas, vista, [], [Trazos("ceramica", detalles)]


def papel():
    p = guion("libro")["parametros"]
    piezas = [bloque(a["nombre"], np.array(a["en"])+[0, a["tam"][1]/2, 0], a["tam"], 1.2, ESCALA)
              for a in p["piezas"]]
    tapa = [guia("junta_portada", [[-46, 40.2, z] for z in (-73, 72)] +
                 [[57, 40.2, 72], [57, 40.2, -73], [-46, 40.2, -73]])]
    dibujo = []
    for i, y in enumerate((10.2, 13.5, 16.1, 20, 22.1, 26, 30.8)):
        x = np.linspace(-59+3*(i % 3), 67, 12)
        z = np.linspace(-96, 85-6*(i % 2), 12)
        ondula = .32*np.sin(np.linspace(-.7, 1.9, 12)+i*.28)
        dibujo += [guia(f"material_canto_frente_{i}", np.column_stack((x, y+ondula, np.full(12, -97.02)))),
                   guia(f"material_canto_costado_{i}", np.column_stack((np.full(12, 72.66), y+ondula, z)))]
    vista = plano_fijo([301, 174, -360], [0, 20, 0], 44, PANEL)
    return piezas, vista, [Trazos("portada", tapa)], [Trazos("papel", dibujo)]


def hule():
    piezas, _ = rueda(guion("rueda")["parametros"], ESCALA)
    llanta = piezas[0]
    aros = llanta.vertices.reshape(-1, 48, 3)*ESCALA
    detalles = []
    for i, j in enumerate((21, 23, 26, 28, 31, 34, 37)):
        k = j+1
        u = .17 if i % 2 == 0 else .38
        a = (1-u)*aros[8, j]+u*aros[8, k]
        b = .64*aros[8, k]+.36*aros[9, k]
        c = .34*aros[8, k]+.66*aros[9, k]
        detalles.append(guia(f"material_laminilla_{i}", np.array([a, b, c])+[.36, 0, 0]))
    lado = .49*aros[9]+.51*aros[10]+[.68, 0, 0]
    for i, j in enumerate((25, 32, 36)):
        detalles.append(guia(f"material_franja_lateral_{i}", lado[j:j+4]))
    vista = plano_fijo([1100, 422, -1010], [0, 0, 0], 48, PANEL)
    return piezas, vista, [], [Trazos("hule", detalles)]


def corteza():
    # La planta y la taza tienen módulos distintos que se llaman modelo.py.
    with TemporaryDirectory(dir=AQUI, prefix=".arbol_") as temporal:
        carpeta = Path(temporal)
        subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(AQUI / "corteza.py"), str(carpeta)],
                       check=True)
        fotos = []
        for i in range(2):
            with Image.open(carpeta / f"{i}.png") as original:
                imagen = original.copy()
            imagen.thumbnail(PANEL, Image.Resampling.LANCZOS)
            panel = Image.new("RGB", PANEL, "white")
            panel.paste(imagen, ((PANEL[0]-imagen.width)//2, (PANEL[1]-imagen.height)//2))
            fotos.append(panel)
        return fotos, leer(carpeta / "tinta.json")


def main():
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    resultados = {}
    etiquetas = [("Concreto", "Banqueta y guarnición", concreto), ("Plástico", "Bote moldeado", plastico),
                 ("Cerámica", "Taza de té esmaltada", ceramica), ("Papel", "Canto de un libro", papel),
                 ("Hule", "Hombro del neumático", hule), ("Corteza", "Tronco y ramas del árbol", None)]
    alto = PANEL[1]+53
    hoja = Image.new("RGB", (2*PANEL[0]+52, 100+len(etiquetas)*alto), "white")
    texto = ImageDraw.Draw(hoja)
    titulo = ImageFont.truetype("arial.ttf", 30)
    fuente = ImageFont.truetype("arial.ttf", 21)
    texto.text((25, 19), "Muestrario de materiales en línea", font=titulo, fill="black")
    texto.text((26, 64), "Antes", font=fuente, fill="black")
    texto.text((PANEL[0]+32, 64), "Con el material", font=fuente, fill="black")
    for i, (nombre, objeto, armar) in enumerate(etiquetas):
        if armar is None:
            fotos, datos = corteza()
        else:
            piezas, plano, base, material = armar()
            imagenes = [mano.dibujar(piezas, plano, True, extras, pesos=tinta) for extras in (base, [*base, *material])]
            fotos, datos = zip(*imagenes, strict=True)
            datos = [{k: r[k] for k in ("comparaciones", "desacuerdos", "guias")} for r in datos]
        if any(d["desacuerdos"] or not d["comparaciones"] for d in datos):
            raise ValueError((nombre, datos))
        if any(imagen.convert("L").convert("RGB").tobytes() != imagen.tobytes() for imagen in fotos):
            raise ValueError(f"Se detectó color en {nombre}.")
        if fotos[0].tobytes() == fotos[1].tobytes():
            raise ValueError(f"No se ve ningún cambio en {nombre}.")
        franja = np.asarray(fotos[0]).astype(np.int16)-np.asarray(fotos[1]).astype(np.int16)
        resultados[nombre] = dict(antes=datos[0], despues=datos[1], pixeles_cambiados=int((abs(franja[:, :, 0]) > 7).sum()))
        y = 100+i*alto
        texto.line((25, y, hoja.width-25, y), fill="#bbb", width=1)
        texto.text((25, y+12), f"{nombre} · {objeto}", font=fuente, fill="black")
        for j, foto in enumerate(fotos):
            hoja.paste(foto, (25+j*(PANEL[0]+3), y+40))
        print(nombre, resultados[nombre]["pixeles_cambiados"], flush=True)
    hoja.save(AQUI / "muestrario_2.png")
    guardar(AQUI / "medidas.json", resultados)


if __name__ == "__main__":
    main()
