"""Dibuja la calle en CPU y comprueba el recorrido del balón."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(PROYECTO / "nivel_9_fondos")]

from linea_v2 import Entintador, cocina, guardar, leer
from cocina_volumen import GuíasDeCuarto, trasladar
from construir_cocina import Malla, limites
from ensambles import anillo, construir_puerta, curva
from ensambles_cotidianos import alcantarilla
from mobiliario_calle import construir as construir_bote
from movimiento import Movimiento, medir
from muebles_recamara import bloque
from profundidad import EsferaVisible, guias_solido
from trazo_tinta_digital import Peso

ESCALA = 350
spec = spec_from_file_location("examen_balon_t22", PROYECTO / "nivel_4_3d/objetos_reales/balon/examen.py")
balon_catalogo = module_from_spec(spec)
spec.loader.exec_module(balon_catalogo)


def malla(nombre, cuadrilateros):
    q = np.asarray(cuadrilateros, dtype=float)/ESCALA
    caras = q[:, [(0, 1, 2), (0, 2, 3)]].reshape(-1, 3, 3)
    return Malla(nombre, np.unique(q.reshape(-1, 3), axis=0), caras, lambda vista: [])


def tablero(x0, x1, y, z0, z1):
    return [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]]


def pavimento(calle, radio_tapa):
    x0, x1 = calle["extremos_x"]
    z0, h, r = (calle[k] for k in ("arroyo_desde_z", "peralte", "radio_canto"))
    ancho, _, _, _ = calle["franjas"]
    fachada_z = sum(calle["franjas"])
    xm, zm = calle["tapa_xz"]
    agujero = anillo(radio_tapa, 0)
    caja = agujero * (500/np.max(abs(agujero), axis=1))[:, None]
    agujero, caja = (a+[xm, 0, zm] for a in (agujero, caja))
    arroyo = [tablero(x0, xm-500, 0, z0, 0), tablero(xm+500, x1, 0, z0, 0),
              tablero(xm-500, xm+500, 0, z0, zm-500), tablero(xm-500, xm+500, 0, zm+500, 0)]
    arroyo += list(zip(agujero, np.roll(agujero, -1, axis=0), np.roll(caja, -1, axis=0), caja, strict=True))
    theta = np.linspace(np.pi/2, 0, 17)
    canto = np.vstack(([0, 0], np.column_stack((r-r*np.sin(theta), h-r+r*np.cos(theta))), [ancho, h]))
    guarnicion = [[[x0, a[1], a[0]], [x1, a[1], a[0]], [x1, b[1], b[0]], [x0, b[1], b[0]]]
                  for a, b in zip(canto[:-1], canto[1:], strict=True)]
    piezas = [malla("arroyo", arroyo), malla("guarnicion", guarnicion),
              malla("banqueta", [tablero(x0, x1, h, ancho, fachada_z)])]
    perfil = np.vstack(([z0, 0], canto, [fachada_z, h]))
    return piezas, perfil, canto


def fachada(calle, p):
    x0, x1 = -6200, 3700
    h, z = calle["peralte"], sum(calle["franjas"])
    px = calle["puerta_x"]
    ancho_marco = p["ancho_hoja"]/2+p["holgura"]+p["ancho_marco"]
    dintel = h+p["holgura_piso"]+p["alto_hoja"]+p["holgura"]+p["ancho_marco"]
    wx0, wx1, wy0, wy1 = 370, 1900, h+1110, h+2090
    sx0, sx1, sy0, sy1 = -4110, -2890, h+1310, h+2000
    cornisa = h+2800
    ventanas = [(wx0, wx1, wy0, wy1), (sx0, sx1, sy0, sy1)]
    huecos = [(px-ancho_marco, px+ancho_marco, h, dintel), *ventanas]
    cortes = sorted({x0, x1, *[x for a, b, _, _ in huecos for x in (a, b)]})
    q = []
    for a, b in zip(cortes[:-1], cortes[1:], strict=True):
        hueco = next(((c, d) for i, j, c, d in huecos if (i, j) == (a, b)), None)
        tramos = [(h, cornisa)] if hueco is None else [(h, hueco[0]), (hueco[1], cornisa)]
        q.extend([[a, c, z], [b, c, z], [b, d, z], [a, d, z]] for c, d in tramos if d > c)
    q.append([[x0, h, z], [x0, h, z+1100], [x0, cornisa, z+1100], [x0, cornisa, z]])
    muro = malla("fachada", q)
    poner = lambda n, c, t, r: bloque(n, c, t, r, ESCALA)
    marcos = []
    for j, (a, b, c, d) in enumerate(ventanas):
        marcos += [poner(f"ventana_{j}_jamba_{i}", [x, (c+d)/2, z-14], [47, d-c, 64], 7)
                   for i, x in enumerate((a+23.5, b-23.5, (a+b)/2))]
        niveles = (c+23, (c+d)/2, d-23) if j == 0 else (c+23, d-23)
        marcos += [poner(f"ventana_{j}_travesano_{i}", [(a+b)/2, y, z-14], [b-a-64, 46, 64], 7)
                   for i, y in enumerate(niveles)]
        marcos.append(poner(f"ventana_{j}_alfeizar", [(a+b)/2, c-29, z-48], [b-a+148, 58, 140], 9))
        marcos.append(malla(f"ventana_{j}_vidrio", [[[a, c, z+12], [b, c, z+12],
                                                    [b, d, z+12], [a, d, z+12]]]))
    alero = poner("alero", [(x0+x1)/2, cornisa+18, z+80], [x1-x0+180, 104, 590], 13)
    return [muro, *marcos, alero], (x0, x1, ventanas, z)


def trazo(calle, canto, casa, parametros):
    x0, x1, ventanas, zw = casa
    a, b = calle["extremos_x"]
    h = calle["peralte"]
    z_guarnicion = calle["franjas"][0]
    dz = calle["puerta_x"]
    mitad = parametros["ancho_hoja"]/2+parametros["holgura"]+parametros["ancho_marco"]
    contacto = [[[a, 0, 0], [b, 0, 0]],
                [[x0, h, zw], [dz-mitad, h, zw]], [[dz+mitad, h, zw], [x1, h, zw]]]
    borde = [[[a, h, z_guarnicion], [b, h, z_guarnicion]]]
    bordillo = []
    for x in range(-6840, 4000, 760):
        bordillo.extend([[x, y, z], [x, v, w]] for (z, y), (w, v) in zip(canto[:-1], canto[1:], strict=True))
    banqueta = [[[a, h, z], [b, h, z]] for z in (700, 1600)]
    for i, (z0, z1) in enumerate(((z_guarnicion, 700), (700, 1600), (1600, zw))):
        banqueta.extend([[x, h, z0], [x, h, z1]] for x in range(-7020 + 260*(i % 2), 4100, 880))
    pared = [[[x0, h, zw], [x0, h+2780, zw]]] + [
        [[i, h+alto, zw], [j, h+alto, zw]]
        for alto in (164, 219) for i, j in ((x0, dz-mitad), (dz+mitad, x1))]
    ladrillo = []
    for x, y in ((-2260, 400), (-2000, 552), (-2415, 645), (2470, 398), (2590, 539), (2210, 664)):
        ladrillo += [[[x, h+y, zw], [x+172, h+y, zw]],
                     [[x+172, h+y, zw], [x+172, h+y+51, zw]]]
    vidrio = []
    for a, b, c, _ in ventanas:
        for x in (a+125, (a+b)/2+140):
            for k in (0, 54):
                vidrio.append([[x+k, c+165, zw+12], [x+k+178, c+350, zw+12]])
    paneles = []
    z_hoja = zw+22-parametros["grosor_hoja"]/2
    for y0, y1 in ((h+250, h+850), (h+1110, h+1770)):
        corners = [[dz-248, y0, z_hoja], [dz+248, y0, z_hoja],
                   [dz+248, y1, z_hoja], [dz-248, y1, z_hoja]]
        paneles.extend(zip(corners, corners[1:]+corners[:1], strict=True))
    asfalto = []
    for x, z, largo in ((1310, -710, 94), (-2060, -2270, 112), (-2185, -2210, 81),
                        (950, -2160, 116), (2210, -2960, 93), (-1120, -2660, 64)):
        p = [[x, 0, z], [x+largo*.48, 0, z+16], [x+largo, 0, z+11]]
        asfalto.extend(zip(p[:-1], p[1:], strict=True))
    return [GuíasDeCuarto(n, g, ESCALA) for n, g in
            (("contacto", contacto), ("canto", borde), ("juntas_canto", bordillo),
             ("losas", banqueta), ("fachada", pared), ("ladrillo", ladrillo),
             ("vidrio", vidrio), ("paneles", paneles), ("arroyo", asfalto))]


def colocar(piezas, x, y, z, prefijo):
    return [trasladar(p, np.array([x, y, z])/ESCALA, prefijo) for p in piezas]


class Balon:
    def __init__(self, radio):
        self.radio = radio/ESCALA
        vertices, _, aristas = balon_catalogo.construir()
        inclinacion = Rotation.from_euler("yz", [19, -13], degrees=True)
        self.costuras = [inclinacion.apply(balon_catalogo.muestrear(vertices[[i, j]])*self.radio/balon_catalogo.RADIO)
                         for i, j in aristas]

    def posar(self, estado):
        centro = np.asarray(estado["centro_mm"])/ESCALA
        diametro = 2*self.radio
        self.pieza = cocina.v.td.Pieza("balon", "pelota", diametro, diametro, diametro,
                                     base=centro-[0, self.radio, 0])
        self.vertices = centro+np.vstack((np.eye(3), -np.eye(3)))*self.radio
        giro = Rotation.from_rotvec([-estado["giro_rad"], 0., 0.])
        self.aristas = giro.apply(np.asarray(self.costuras).reshape(-1, 3)).reshape(90, -1, 3)+centro

    def solido(self, vista):
        return EsferaVisible(self.pieza, vista)

    def guias(self, vista):
        yield from guias_solido(self.pieza, vista)
        for i, p in enumerate(self.aristas):
            yield curva(p, f"costura_{i}", cerrada=False, sub="arista")


def apoyo_balon(estado, movimiento):
    x, y, z = estado["centro_mm"]
    if z >= movimiento.r+14:
        suelo = movimiento.h
    elif z <= -movimiento.radio*.72:
        suelo = 0.
    else:
        return []
    aire = y-movimiento.radio-suelo
    if aire > 70:
        return []
    largo = np.interp(aire, [0, 70], [93, 56])
    z -= np.interp(aire, [0, 70], [39, 46])
    surcos = [[[x-.63*largo, suelo, z], [x+.37*largo, suelo, z-6]],
              [[x-.39*largo, suelo, z-12], [x+.21*largo, suelo, z-16]]]
    return [GuíasDeCuarto("pelota_apoyo", surcos, ESCALA)]


def peso(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if nombre == "balon":
        return Peso(1.30, True, .22) if guia.startswith("costura") else Peso(2.85, False, .42)
    if nombre == "cuarto_contacto" or guia == "junta_apoyo":
        return Peso(2.25, True, .18)
    if nombre.startswith("cuarto_"):
        grueso = {"canto": 1.10, "juntas_canto": .63, "losas": .83, "fachada": 1.28,
                  "ladrillo": .76, "vidrio": .62, "arroyo": .65, "paneles": .90, "pelota_apoyo": 1.20}
        return Peso(grueso[nombre[7:]], True, .10)
    interior = guia.startswith(("aro_", "centro_", "silueta_1"))
    contorno = 2.25 if nombre.startswith(("bote_", "tapa_", "puerta_")) else 1.62
    return Peso(1.02 if interior else contorno, interior, .30)


def armar(plano):
    calle = plano["calle"]
    alto = calle["peralte"]
    puerta = leer(cocina.CATALOGO / "puerta/guion.json")["parametros"]
    puerta["apertura_grados"] = 0
    tapa = leer(cocina.CATALOGO / "alcantarilla/guion.json")["parametros"]
    pisos, perfil, canto = pavimento(calle, tapa["diametro_marco"]/2)
    casa, cotas = fachada(calle, puerta)
    extras = trazo(calle, canto, cotas, puerta)
    xm, zm = calle["tapa_xz"]
    xb, zb = calle["bote_xz"]
    puerta_p, medida_puerta = construir_puerta(puerta, ESCALA)
    puerta_p = colocar(puerta_p, calle["puerta_x"], alto, cotas[-1]+22, "puerta_")
    tapa_p = colocar(alcantarilla(tapa, ESCALA)[0], xm, -tapa["altura_marco"], zm, "tapa_")
    bote = leer(cocina.CATALOGO / "bote_basura/guion.json")
    bote_p = colocar(construir_bote(bote, ESCALA)[0], xb, alto, zb, "")
    cajas = {n: limites(ps, ESCALA) for n, ps in
             (("fachada", casa), ("puerta", puerta_p), ("tapa", tapa_p), ("bote", bote_p))}
    marco = limites(tapa_p[:1], ESCALA)
    franja_bote = np.cumsum(calle["franjas"])[:2]
    apoyo = dict(banqueta_guarnicion_mm=float(limites(pisos[2:], ESCALA)[0, 1]-alto),
                 fachada_mm=float(limites(casa[:1], ESCALA)[0, 1]-alto),
                 puerta_marco_mm=float(cajas["puerta"][0, 1]-alto),
                 tapa_marco_al_ras_mm=float(marco[1, 1]),
                 bote_mm=float(cajas["bote"][0, 1]-alto))
    margen_bote = float(min(cajas["bote"][0, 2]-franja_bote[0], franja_bote[1]-cajas["bote"][1, 2]))
    if max(map(abs, apoyo.values())) > .01 or margen_bote <= 0:
        raise ValueError(dict(apoyos=apoyo, margen_bote_mm=margen_bote))
    ambiente = dict(apoyos_mm=apoyo, ancho_paso_libre_mm=calle["franjas"][2],
                    margen_bote_franja_mm=margen_bote, relieve_tapa_mm=float(cajas["tapa"][1, 1]),
                    puerta=medida_puerta)
    return [*pisos, *casa, *puerta_p, *tapa_p, *bote_p], extras, perfil, cajas, ambiente


def generar(plano, previa, solo_medidas, comparar, lote, salida_lote):
    cocina.torch.set_num_threads(2)
    piezas, extras, perfil, cajas, ambiente = armar(plano)
    radio = leer(cocina.CATALOGO / "balon/guion.json")["parametros"]["radio"]
    fs, n = plano["dibujos_por_segundo"], plano["dibujos"]
    movimiento = Movimiento(plano, radio)
    medidas = medir(movimiento, perfil, cajas, (n-1)/fs)
    if solo_medidas:
        print(medidas)
        return
    mano, balon = Entintador(), Balon(radio)
    estados = []

    def dibujar(i):
        toma = "general" if i < plano["corte"] else "detalle"
        base = plano[toma]
        cámara = dict(base, ojo_fin=base["ojo_inicio"], cuadro=plano["cuadro"], semilla=plano["semilla"])
        estado = movimiento.estado(i/fs)
        balon.posar(estado)
        guias_fondo = [*extras, *apoyo_balon(estado, movimiento)]
        imagen, datos = mano.dibujar([*piezas, balon], cámara, True, guias_fondo, escala=ESCALA, pesos=peso)
        vista = cocina.Vista(cámara, 0, ESCALA)
        banda = (plano["cuadro"][0]-plano["cuadro"][1])/2
        xy = vista.proyectar(balon.vertices)*plano["cuadro"][0]/cocina.v.LADO-[0, banda]
        estados.append(dict(estado, dibujo=i, toma=toma, centro_px=xy.mean(0).tolist(), **datos))
        if not datos["guias"].get("balon"):
            raise ValueError(f"El balón está completamente oculto en el dibujo {i}.")
        if (xy.min(0) < 0).any() or (xy.max(0) >= plano["cuadro"]).any():
            raise ValueError(f"Balón fuera de cuadro en el dibujo {i}: {xy.min(0)}, {xy.max(0)}.")
        return imagen

    if comparar:
        from diagnostico import medir_escena
        comparacion = medir_escena(dibujar, [5, plano["corte"]+5, n-7])
        guardar(AQUI / "comparacion.json", comparacion)
        print(comparacion, flush=True)
        return
    if previa:
        salida = AQUI / "previa"
        salida.mkdir(exist_ok=True)
        for i in previa:
            dibujar(i).save(salida / f"dibujo_{i:02}.png")
        guardar(salida / "medidas.json", dict(entorno=ambiente, movimiento=medidas, cuadros=estados))
        return
    salida_lote.mkdir(exist_ok=True)
    if not (0 <= lote[0] < lote[1] <= n):
        raise ValueError(f"Lote fuera de los {n} dibujos: {lote}.")
    guardar(salida_lote / "escena.json", dict(entorno=ambiente, movimiento=medidas))
    for i in range(*lote):
        foto, registro = (salida_lote / f"{i:03}.{ext}" for ext in ("png", "json"))
        if foto.exists() and registro.exists():
            continue
        imagen = dibujar(i)
        temporal = registro.with_suffix(".tmp")
        imagen.save(foto, compress_level=2)
        guardar(temporal, estados[-1])
        temporal.replace(registro)
        print(f"Calle: dibujo {i+1}/{n} guardado.", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--previa", nargs="+", type=int)
    modo.add_argument("--solo-medidas", action="store_true")
    modo.add_argument("--comparar", action="store_true")
    modo.add_argument("--lote", nargs=2, type=int, metavar=("INICIO", "FIN"))
    cli.add_argument("--salida-lote", type=Path)
    args = cli.parse_args()
    if args.lote and args.salida_lote is None:
        cli.error("--lote requiere --salida-lote; usa renderizar.py para generar la escena completa.")
    generar(leer(AQUI / "plano.json"), args.previa, args.solo_medidas, args.comparar, args.lote, args.salida_lote)
