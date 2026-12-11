"""Anima lluvia en gris sobre la calle de T44 y comprueba sus apoyos."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import ImageChops


AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CALLE = PROYECTO / "nivel_10_escenas/calle_balon"
spec = spec_from_file_location("calle_t44", CALLE / "generar.py")
calle = module_from_spec(spec)
spec.loader.exec_module(calle)
sys.path[:0] = [str(CALLE), str(AQUI.parent)]

from escenas import Lineas
from linea_v2 import codificar, plano_fijo, ver_video
from movimiento import Movimiento
from renderizar import tira


ESCALA = calle.ESCALA
CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 49
INICIO = .50
CHARCO = np.array([-70., 1115.])
RADIOS = np.array([316., 229.])
CAPAS = ((1810., 2400., 24, 120.), (720., 3280., 23, 172.), (-1150., 4000., 18, 240.))


def guia(puntos, nombre, cerrada=False):
    return calle.curva(np.asarray(puntos)/ESCALA, nombre, cerrada, "arista")


def arco(xz, y, radio, a, b, nombre, aspecto=1.):
    t = np.linspace(a, b, 25)
    return guia(np.column_stack([xz[0]+radio*np.cos(t), np.full_like(t, y), xz[1]+aspecto*radio*np.sin(t)]), nombre)


def altura_malla(pieza, xz):
    tr = pieza.triangulos * ESCALA
    a, b, c = tr.transpose(1, 0, 2)
    u, v, d = (b-a)[:, [0, 2]], (c-a)[:, [0, 2]], np.asarray(xz)-a[:, [0, 2]]
    determinante = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]
    util = np.abs(determinante) > 1e-8
    p = (d[util, 0]*v[util, 1] - d[util, 1]*v[util, 0])/determinante[util]
    q = (u[util, 0]*d[util, 1] - u[util, 1]*d[util, 0])/determinante[util]
    dentro = (p >= -1e-8) & (q >= -1e-8) & (p+q <= 1+1e-8)
    if not dentro.any():
        raise ValueError(f"Punto fuera de {pieza.pieza.nombre}: {xz}.")
    alturas = a[util, 1] + p*(b-a)[util, 1] + q*(c-a)[util, 1]
    return float(alturas[dentro].max())


class SoloOclusion:
    def __init__(self, original):
        self.pieza, self.vertices, self.solido = original.pieza, original.vertices, original.solido

    def guias(self, vista):
        return ()


def peso(nombre, linea, tamanio):
    P = calle.Peso
    if nombre.startswith("lluvia_capa_"):
        capa = int(nombre[-1])
        return P((.77, 1.00, 1.39)[capa], True, 0.)
    if nombre.startswith("lluvia_"):
        tipo = nombre[7:]
        grosor = dict(charco=1.58, anillos=1.37, concreto=1.04, tapa=1.70, alero=1.70, balon=1.35)[tipo]
        if linea.extra["nombre"].startswith("mate_"):
            grosor = .80
        return P(grosor, tipo != "charco", .12)
    return calle.peso(nombre, linea, tamanio)


class Escena:
    def __init__(self):
        plano = calle.leer(CALLE / "plano.json")
        piezas, extras, _, _, _ = calle.armar(plano)
        self.suelo = plano["calle"]["peralte"]
        self.bote = np.array(plano["calle"]["bote_xz"])
        self.tapa = next(p for p in piezas if p.pieza.nombre == "bote_tapa")
        self.alero = next(p for p in piezas if p.pieza.nombre == "alero")
        radio = calle.leer(calle.cocina.CATALOGO / "balon/guion.json")["parametros"]["radio"]
        self.centro_balon = np.array([-725., self.suelo+radio, 1270.])
        self.radio_balon = radio
        estado = dict(centro_mm=self.centro_balon, giro_rad=0.)
        balon = calle.Balon(radio)
        balon.posar(estado)
        extras.extend(calle.apoyo_balon(estado, Movimiento(plano, radio)))
        self.piezas = [*piezas, balon]
        self.ocultantes = [SoloOclusion(p) for p in self.piezas]
        self.plano = plano_fijo([4580, 2520, -5060], [520, 1420, 1380], 47, CUADRO)
        self.extras = extras
        self.mano = calle.Entintador()
        self.en_seco = None
        self.registros = []
        self.z_alero = float(self.alero.vertices[:, 2].min()*ESCALA)
        self.puntos_alero = [(x, self.z_alero - 3) for x in (230., 1250.)]
        self.puntos_tapa = [self.bote + p for p in ((-80., -112.), (44., -84.), (130., -33.), (-110., -25.))]
        self.alturas_tapa = [altura_malla(self.tapa, punto) for punto in self.puntos_tapa]
        rng = np.random.default_rng(5514)
        self.gotas = []
        for z, velocidad, n, largo in CAPAS:
            self.gotas.append(np.column_stack([rng.uniform(-4800., 5100., n), z+rng.uniform(-190., 190., n),
                                               rng.uniform(0., 4750., n), velocidad*rng.uniform(.84, 1.18, n),
                                               largo*rng.uniform(.72, 1.24, n), rng.uniform(.105, .23, n),
                                               rng.uniform(0., 1.14, n)]))

    def lluvia(self, t):
        salidas = []
        for i, gotas in enumerate(self.gotas):
            trazos = []
            for j, (x, z, fase, v, largo, deriva, demora) in enumerate(gotas):
                if t < INICIO + demora:
                    continue
                piso = self.suelo if z > 150 else 0.
                y = piso + (fase-v*(t-INICIO-demora)) % 4750 - 490
                alto = y + largo
                if alto <= piso or y > 3600:
                    continue
                bajo = max(y, piso + .04)
                x += deriva * (y-1700.)
                trazos.append(guia([[x+deriva*(bajo-y), bajo, z], [x+deriva*(alto-y), alto, z]], f"gota_{j}"))
            salidas.append(trazos)
        return salidas

    def charco(self, t):
        contorno, anillos = [], []
        u = np.clip((t-.72)/1.95, 0., 1.)
        if u > 0:
            factor = .67 + .33*u
            for j, (a, b) in enumerate(((-.26, 2.36), (2.48, 3.76), (3.91, 5.82))):
                s = np.linspace(a, b, 43)
                r = factor*(1+.07*np.sin(3*s+.3)+.035*np.cos(5*s-1.))
                x, z = CHARCO[:, None] + (RADIOS[:, None]*r)*[np.cos(s), np.sin(s)]
                contorno.append(guia(np.column_stack((x, np.full_like(x, self.suelo+.8), z)), f"orilla_{j}"))
            for j, (offset, retraso, lapso) in enumerate((((-76., 5.), .83, .79), ((70., -46.), 1.12, .91),
                                                           ((15., 65.), 1.42, 1.07), ((-12., -74.), 1.75, 1.17))):
                if t < retraso:
                    continue
                edad = (t-retraso) % lapso
                alcance = min(108., (.895*factor-np.linalg.norm(offset/RADIOS))*RADIOS.min()-8.)
                if edad < .67:
                    r = 7 + (alcance-7)*edad/.67
                    giro = j*.58 + .27*np.floor((t-retraso)/lapso)
                    anillos.extend([arco(CHARCO+offset, self.suelo+1.8, r, giro, giro+2.23, f"onda_{j}_a"),
                                    arco(CHARCO+offset, self.suelo+1.8, r, giro+2.52, giro+5.69, f"onda_{j}_b")])
                if .16 < edad < .49:
                    anillos.append(arco(CHARCO+offset, self.suelo+1.8, 5 + 100*(edad-.16),
                                        j+.40, j+3.93, f"onda_{j}_eco"))
        return contorno, anillos

    def concreto(self, t):
        trazos = []
        for i, (x, z) in enumerate(((386., 927.), (-512., 985.), (1280., 1495.), (1000., 1460.),
                                     (1195., 850.), (235., 1420.), (-680., 1615.), (2070., 1060.))):
            if t < .61 + .12*i:
                continue
            u = ((t-.61-.12*i)/(.59+.043*i)) % 1
            y = self.suelo+.22
            if u < .38:
                largo = 19 + 23*u
                trazos.append(guia([[x-largo/2, y, z+5], [x-4, y, z], [x+largo/2, y, z-3]], f"mota_{i}"))
                if u < .20:
                    trazos.append(guia([[x-8, y+18*(1-u/.2), z-4], [x, y, z]], f"rebote_{i}"))
            if t > 1.34 + .19*i:
                trazos.append(guia([[x-31, y, z+18], [x-15, y, z+15], [x+4, y, z+16]], f"mate_{i}_a"))
                trazos.append(guia([[x+13, y, z+12], [x+32, y, z+10]], f"mate_{i}_b"))
        return trazos

    def salpicaduras(self, t):
        trazos = []
        for i, (p, y) in enumerate(zip(self.puntos_tapa, self.alturas_tapa, strict=True)):
            x, z = p
            entrada = .72 + .22*i
            if t < entrada:
                continue
            edad = (t-entrada) % (.76+.11*i)
            if edad <= .24:
                u = edad/.24
                for j, lado in enumerate((-1., 1.)):
                    s = np.linspace(0., 1., 9)
                    alcance = 27+42*u
                    altura = (37+13*j)*(1-.66*u)
                    dx = x + lado*s*alcance
                    dz = z - (21+8*j)*s
                    base = np.array([altura_malla(self.tapa, [a, b]) for a, b in zip(dx, dz, strict=True)])
                    dy = base+.35+s*(1.23-.70*s)*altura
                    trazos.append(guia(np.column_stack((dx, dy, dz)), f"salto_{i}_{j}"))
                trazos.append(guia([[x+16*u, y+43-21*u, z-18], [x+22*u+3, y+61-30*u, z-19]], f"gota_tapa_{i}"))
        if t > 1.31:
            for j, (a, b) in enumerate(((-1.20, -.86), (-.79, -.68))):
                s = np.linspace(a, b, 13)
                xz = self.bote + 188*np.column_stack((np.cos(s), np.sin(s)))
                y = [altura_malla(self.tapa, p)+.65 for p in xz]
                trazos.append(guia(np.column_stack((xz[:, 0], y, xz[:, 1])), f"reflejo_humedo_{j}"))
        return trazos

    def escurrir(self, t):
        trazos = []
        for i, (x, z) in enumerate(self.puntos_alero):
            inicio = 1.16 + .31*i
            if t < inicio:
                continue
            altura = altura_malla(self.alero, [x, self.z_alero+.8])
            u = (t-inicio) % (.88+.17*i)
            s = np.linspace(0, 1, 16)
            pasada = [[x-5, altura_malla(self.alero, [x-5, self.z_alero+24])+.8, self.z_alero+24],
                       [x, altura+.8, self.z_alero+.8], [x+2, altura-2., z-6]]
            trazos.append(guia(pasada, f"borde_alero_{i}"))
            for j, longitud in enumerate((114.+95*np.sin(np.pi*u)**2, 50.)):
                demora = j*.135
                caida = max(0., u-demora)
                y = altura - (0. if j == 0 else 98+1480*caida**1.6)
                largo = min(longitud, max(0., y-self.suelo-2), 15+caida*510)
                if u < demora or largo < 9:
                    continue
                trazos.append(guia(np.column_stack((x+(8+10*j)*(1+s)*s, y-largo*s,
                                                    z-6-14*s)), f"escurrido_{i}_{j}"))
        return trazos

    def brillo_balon(self, t):
        if t < 1.34:
            return []
        trazos = []
        for j, (a, b) in enumerate(((.38, .58), (.62, .73))):
            s = np.linspace(a, b, 20)
            direcciones = np.column_stack((np.sin(s), .56+.11*np.sin(1.8*s), -np.cos(s)))
            direcciones /= np.linalg.norm(direcciones, axis=1)[:, None]
            trazos.append(guia(self.centro_balon + direcciones*(self.radio_balon+.32), f"brillo_{j}"))
        return trazos

    def efectos(self, t):
        lejos, medio, cerca = self.lluvia(t)
        orilla, anillos = self.charco(t)
        return dict(capa_0=lejos, capa_1=medio, capa_2=cerca, charco=orilla, anillos=anillos,
                    concreto=self.concreto(t), tapa=self.salpicaduras(t), alero=self.escurrir(t), balon=self.brillo_balon(t))

    def medir(self):
        alturas_impacto = []
        cantidad = dict.fromkeys(self.efectos(0.), 0)
        margen_charco = np.inf
        error_contacto_tapa = 0.
        y_banqueta = np.inf
        margen_alero = np.inf
        for i in range(DIBUJOS*4-3):
            t = i/(FPS*4)
            efectos = self.efectos(t)
            for nombre, guias in efectos.items():
                cantidad[nombre] += len(guias)
            for g in efectos["tapa"]:
                if g.nombre.startswith("salto_"):
                    x, y, z = g.puntos[0]*ESCALA
                    altura = altura_malla(self.tapa, [x, z])
                    error_contacto_tapa = max(error_contacto_tapa, abs(y-altura-.35))
                    alturas_impacto.append(altura)
            for g in efectos["anillos"]:
                puntos = g.puntos*ESCALA
                factor = .67 + .33*np.clip((t-.72)/1.95, 0., 1.)
                # La orilla más estrecha conserva al menos el 89,5 % del radio de diseño.
                radio_relativo = np.linalg.norm((puntos[:, [0, 2]]-CHARCO)/RADIOS, axis=1).max()
                margen_charco = min(margen_charco, (.895*factor-radio_relativo)*RADIOS.min())
                y_banqueta = min(y_banqueta, float(puntos[:, 1].min()-self.suelo))
            for g in efectos["alero"]:
                if g.nombre.startswith("escurrido_"):
                    margen_alero = min(margen_alero, float(self.z_alero-(g.puntos[:, 2]*ESCALA).max()))
        if (any(n == 0 for n in cantidad.values()) or min(margen_charco, y_banqueta, margen_alero) <= 0
                or error_contacto_tapa > 1e-8):
            raise ValueError(f"Falla en alcance o contactos: {cantidad}, {margen_charco=}, {error_contacto_tapa=}.")
        regreso_balon = float(self.centro_balon[1]-self.radio_balon-self.suelo)
        if abs(regreso_balon) > 1e-8:
            raise ValueError("El balón debe apoyar sobre la banqueta.")
        return dict(instantes=DIBUJOS*4-3, frecuencia_hz=FPS*4, muestras_de_guias=cantidad,
                    charco_radios_mm=RADIOS.tolist(), margen_anillos_mm=float(margen_charco),
                    altura_anillos_sobre_banqueta_mm=float(y_banqueta),
                    alturas_tapa_mm=[min(alturas_impacto), max(alturas_impacto)],
                    error_contacto_tapa_mm=float(error_contacto_tapa), altura_visual_inicio_tapa_mm=.35,
                    distancia_min_escurrido_al_canto_mm=float(margen_alero),
                    movimiento_balon_mm=0., error_apoyo_balon_mm=regreso_balon,
                    inicio_lluvia_s=INICIO, capas=[dict(distancia_z_mm=z, velocidad_guia_mm_s=v, gotas=n)
                                                  for z, v, n, _ in CAPAS])

    def dibujar(self, i):
        if self.en_seco is None:
            self.en_seco, self.datos_seco = self.mano.dibujar(self.piezas, self.plano, True, self.extras,
                                                             escala=ESCALA, pesos=peso)
        grupos = self.efectos(i/FPS)
        lineas = [Lineas(f"lluvia_{n}", guias) for n, guias in grupos.items() if guias]
        if lineas:
            capa, datos = self.mano.dibujar(self.ocultantes, self.plano, True, lineas, escala=ESCALA, pesos=peso)
            imagen = ImageChops.multiply(self.en_seco, capa)
        else:
            imagen = self.en_seco
            datos = dict(guias={}, comparaciones=0, desacuerdos=0)
        datos.pop("trazos", None)
        self.registros.append(datos)
        return imagen


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--medir", action="store_true")
    modo.add_argument("--previa", nargs="+", type=int)
    args = cli.parse_args()
    calle.cocina.torch.set_num_threads(2)
    escena = Escena()
    if args.previa:
        for i in args.previa:
            if not 0 <= i < DIBUJOS:
                cli.error(f"Dibujo fuera de rango: {i}.")
            escena.dibujar(i).save(AQUI / f".previa_{i:02}.png")
        return
    datos = escena.medir()
    if args.medir:
        print(datos, flush=True)
        return
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as temporal:
        salida = Path(temporal)
        ruta = salida / "lluvia_calle.mp4"

        def cuadro(i):
            imagen = escena.dibujar(i)
            if i == 32:
                imagen.save(salida / "lluvia.png")
            return imagen

        codificar(ruta, CUADRO, DIBUJOS, FPS, cuadro)
        vistos = {n: sum(d["guias"].get(f"lluvia_{n}", 0) > 0 for d in escena.registros) for n in datos["muestras_de_guias"]}
        desacuerdos = escena.datos_seco["desacuerdos"] + sum(d["desacuerdos"] for d in escena.registros)
        if escena.registros[0]["guias"] or desacuerdos or any(n == 0 for n in vistos.values()):
            raise ValueError(f"Hay un efecto fuera de cuadro o una diferencia de visibilidad: {vistos}, {desacuerdos}.")
        datos.update(video=ver_video(ruta, *CUADRO, FPS*2, DIBUJOS), dibujos_con_efecto_visible=vistos,
                     cuadros=escena.registros, desacuerdos=desacuerdos, comparaciones=escena.datos_seco["comparaciones"] +
                     sum(d["comparaciones"] for d in escena.registros))
        tira(salida / "tira.png", ruta, [0, 7, 12, 17, 24, 31, 39, 48], FPS)
        calle.guardar(salida / "medidas.json", datos)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(vistos, datos["comparaciones"], desacuerdos, flush=True)


if __name__ == "__main__":
    main()
