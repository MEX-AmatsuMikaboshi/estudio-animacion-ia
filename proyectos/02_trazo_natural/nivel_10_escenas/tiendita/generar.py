"""Dibuja la tiendita y anima la lata sobre el anaquel, el piso y el mostrador."""

import argparse
from itertools import product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
for carpeta in (PROYECTO / "nivel_13_interacciones", PROYECTO / "nivel_9_fondos", CATALOGO):
    sys.path.insert(0, str(carpeta))

import generar as catalogo
from linea_v2 import Entintador, cocina, codificar, extraer, guardar, leer, plano_fijo, ver_video
from cocina_volumen import GuíasDeCuarto, trasladar
from apoyos_t52 import tira_guion
from ensambles import v
from muebles_recamara import bloque
from muebles_salon import marca, tubo
from muebles_tiendita import construir, lata, niveles_anaquel, niveles_refrigerador, peso as peso_mueble
from trazo_tinta_digital import Peso

ESCALA = 350
CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 45
SELLADO = .72
GRAVEDAD = 9810.
ANAQUEL = np.array([-1185., 0., 1300.])
FRIGO = np.array([1550., 0., 1230.])
Z_LATA = 1180.
PLANO_GENERAL = plano_fijo([380, 1530, -3860], [5, 1000, 1250], 52, CUADRO)
PLANO_ACCION = plano_fijo([35, 640, -1110], [-182, 370, 1260], 42, CUADRO)


class Rodadura:
    """Centro y giro analíticos. El eje de la lata queda paralelo a Z."""

    def __init__(self, radio, canto, nivel):
        self.r = radio
        self.canto = canto
        self.nivel = nivel
        self.x0 = canto-1-185
        self.v0 = 650.
        self.t_borde = SELLADO+(canto-1-self.x0)/self.v0
        self.phi = .51
        self.t_salida = self.t_borde+(radio+1)*self.phi/self.v0
        self.x_salida = canto-1+(radio+1)*np.sin(self.phi)
        self.y_salida = nivel-1+(radio+1)*np.cos(self.phi)
        self.vx_salida = self.v0*np.cos(self.phi)
        self.vy_salida = -self.v0*np.sin(self.phi)
        self.t_contacto = self.t_salida+(self.vy_salida+np.sqrt(
            self.vy_salida**2+2*GRAVEDAD*(self.y_salida-radio)))/GRAVEDAD
        self.x_contacto = self.x_salida+self.vx_salida*(self.t_contacto-self.t_salida)
        self.giro_salida = (self.v0*(self.t_salida-SELLADO))/radio
        self.giro_contacto = self.giro_salida+self.v0*(self.t_contacto-self.t_salida)/radio
        self.rebotes = []
        t, x, giro = self.t_contacto, self.x_contacto, self.giro_contacto
        for alto, vx in ((76., 510.), (16., 452.)):
            vy = np.sqrt(2*GRAVEDAD*alto)
            duracion = 2*vy/GRAVEDAD
            self.rebotes.append(dict(t=t, x=x, giro=giro, vx=vx, vy=vy, duracion=duracion, alto=alto))
            t += duracion
            x += vx*duracion
            giro += vx*duracion/radio
        self.t_piso, self.x_piso, self.giro_piso = t, x, giro
        self.v_piso, self.t_freno = 420., 1.04
        self.t_final = t+self.t_freno
        self.x_final = x+.5*self.v_piso*self.t_freno

    def pose(self, t):
        r = self.r
        if t < self.t_borde:
            s = self.v0*max(0., t-SELLADO)
            return self.x0+s, self.nivel+r, s/r, "anaquel"
        if t < self.t_salida:
            s = self.v0*(t-self.t_borde)
            phi = s/(r+1)
            return (self.canto-1+(r+1)*np.sin(phi), self.nivel-1+(r+1)*np.cos(phi),
                    (s+self.canto-1-self.x0)/r, "canto")
        if t < self.t_contacto:
            dt = t-self.t_salida
            return (self.x_salida+self.vx_salida*dt, self.y_salida+self.vy_salida*dt-.5*GRAVEDAD*dt*dt,
                    self.giro_salida+self.v0*dt/r, "caida")
        for i, rebote in enumerate(self.rebotes, 1):
            dt = t-rebote["t"]
            if dt < rebote["duracion"]:
                s = rebote["vx"]*dt
                y = r+rebote["vy"]*dt-.5*GRAVEDAD*dt*dt
                return rebote["x"]+s, y, rebote["giro"]+s/r, f"rebote_{i}"
        dt = min(t-self.t_piso, self.t_freno)
        s = self.v_piso*dt*(1-dt/(2*self.t_freno))
        estado = "piso" if t < self.t_final else "mostrador"
        return self.x_piso+s, r, self.giro_piso+s/r, estado


def caja(nombre, centro, tamaño, radio=4, guias=()):
    return bloque(nombre, centro, tamaño, radio, ESCALA, guias)


def limites(pieza):
    p = pieza.vertices*ESCALA
    return np.array([p.min(0), p.max(0)])


def colocar(piezas, centro, prefijo=""):
    delta = np.array(centro)/ESCALA
    return [trasladar(p, delta, prefijo) for p in piezas]


def arquitectura():
    lineas = []
    z_fondo = 1630.
    suelo = [([x, .1, -2600], [x, .1, z_fondo]) for x in np.arange(-2800, 2801, 550)]
    suelo += [([-2800, .1, z], [2800, .1, z]) for z in np.arange(-2200, 1650, 550)]
    lineas.append(GuíasDeCuarto("suelo_tienda", suelo, ESCALA))
    pared = [([-2800, y, z_fondo], [2800, y, z_fondo]) for y in (4., 113., 2310., 2690.)]
    pared += [([x, 4, z_fondo], [x, 2690, z_fondo]) for x in (-2510, 2530)]
    lineas.append(GuíasDeCuarto("pared_tienda", pared, ESCALA))
    piezas = [
        caja("local_ribete", (0, 2270, 1618), (4860, 29, 26), 3),
        caja("local_dintel", (0, 2680, 1593), (5100, 85, 74), 5),
        caja("local_zoclo", (0, 56, 1619), (4880, 104, 28), 3),
        caja("local_marco_izquierdo", (-2260, 1240, 1565), (102, 2480, 110), 4),
        caja("local_marco_derecho", (2250, 1210, 1570), (118, 2420, 120), 5),
    ]
    ranuras = [marca(ESCALA, f"rejilla_lucerna_{i}", [(x, 2160, 1571), (x, 2208, 1571)])
               for i, x in enumerate(np.linspace(-840, 792, 19))]
    piezas.append(caja("local_lucerna", (-25, 2185, 1588), (1820, 95, 32), 8, ranuras))
    x, y, z = 295., 1770., 1579.
    reloj = tubo("local_reloj", (x, y, z+1), (x, y, z+32), 259, ESCALA, True)
    for i, theta in enumerate(np.arange(12)*np.pi/6):
        u, w = np.cos(theta), np.sin(theta)
        radio = 85 if i % 3 == 0 else 96
        reloj.detalles.append(marca(ESCALA, f"marca_reloj_{i}",
                                    [(x+radio*u, y+radio*w, z), (x+110*u, y+110*w, z)]))
    reloj.detalles.append(marca(ESCALA, "manecillas_reloj", [(x-48, y+32, z), (x, y, z),
                                                            (x+44, y+66, z)]))
    piezas.append(reloj)
    return piezas, lineas


def peso(nombre, linea, tamaño):
    if nombre.startswith("cuarto_"):
        return Peso(.76 if nombre.endswith(("suelo_tienda", "apoyo_lata")) else .97, True, .25)
    if nombre.startswith("lata_accion_") and linea.extra["nombre"].startswith("silueta"):
        return Peso(2.24, False, .35)
    return peso_mueble(nombre, linea, tamaño)


class Tiendita:
    def __init__(self):
        ids = ("anaquel_metal", "refrigerador_bebidas", "mostrador_tienda",
               "lata_bebida", "botella_vidrio", "caja_producto")
        self.guiones = {nombre: leer(CATALOGO / nombre / "guion.json") for nombre in ids}
        anaquel = self.guiones["anaquel_metal"]["parametros"]
        frigo = self.guiones["refrigerador_bebidas"]["parametros"]
        barra = self.guiones["mostrador_tienda"]["parametros"]
        self.parametros_lata = self.guiones["lata_bebida"]["parametros"]
        niveles = niveles_anaquel(anaquel["alto"])
        self.mov = Rodadura(self.parametros_lata["ancho"]/2, ANAQUEL[0]+anaquel["ancho"]/2, niveles[1])
        self.barra = np.array([self.mov.x_final+self.mov.r+barra["ancho"]/2, 0., 918.])
        self.fijas, self.guias = arquitectura()
        for id_, posicion in (("anaquel_metal", ANAQUEL), ("refrigerador_bebidas", FRIGO),
                              ("mostrador_tienda", self.barra)):
            self.fijas.extend(self.objeto(id_, posicion))
        self.productos(niveles, niveles_refrigerador(frigo["alto"]))
        self.registro()
        vidrio = [p for p in self.fijas if getattr(p, "transparente", False)]
        self.fijas = [p for p in self.fijas if not getattr(p, "transparente", False)]
        self.guias.extend(vidrio)

    def objeto(self, id_, pos, prefijo=""):
        piezas, _ = construir(self.guiones[id_], ESCALA)
        return colocar(piezas, pos, prefijo)

    def productos(self, niveles, frigo_niveles):
        grupos = [
            (0, "caja_producto", (-486, -377, -250, -132, 95, 210, 346, 487), -120),
            (1, "lata_bebida", (-492, -407, -318, -226, -133, -44), -109),
            (1, "caja_producto", (-447, -270, -125, 32), 58),
            (2, "caja_producto", (-469, -375, -251, -134, 30, 137, 258, 431), -135),
            (3, "lata_bebida", (-460, -372, -271, -177, 165, 255, 349, 451), -127),
        ]
        for i, (fila, id_, posiciones, z) in enumerate(grupos):
            for j, x in enumerate(posiciones):
                pos = ANAQUEL+[x, niveles[fila], z]
                self.fijas.extend(self.objeto(id_, pos, f"gondola_{i}_{j}_"))
        for fila, y in enumerate(frigo_niveles):
            id_ = "lata_bebida" if fila % 2 == 0 else "botella_vidrio"
            for i, x in enumerate((-211, -117, -16, 96, 207)):
                pos = FRIGO+[x, y, -178+(i%2)*21]
                self.fijas.extend(self.objeto(id_, pos, f"en_frigo_{fila}_{i}_"))

    def registro(self):
        x, _, z = self.barra
        y = self.guiones["mostrador_tienda"]["parametros"]["alto"]
        self.fijas.append(caja("caja_registradora_base", (x+171, y+37, z-98), (318, 74, 267), 13))
        cara = z-105
        guias = [marca(ESCALA, "pantalla", [(x+95, y+155, cara-67.2), (x+245, y+155, cara-67.2),
                                           (x+245, y+111, cara-67.2), (x+95, y+111, cara-67.2)], True)]
        self.fijas.append(caja("caja_registradora_display", (x+170, y+124, cara), (210, 104, 134), 8, guias))
        self.fijas.extend(self.objeto("caja_producto", (x-261, y, z+85), "en_mostrador_"))
        self.fijas.extend(self.objeto("botella_vidrio", (x-165, y, z+137), "en_mostrador_"))

    def lata(self, t):
        x, y, giro, _ = self.mov.pose(t)
        pieza = lata(self.parametros_lata, ESCALA)[0]
        pieza.pieza.nombre = "lata_accion_lata_cuerpo"
        al_eje = Rotation.from_rotvec([-np.pi/2, 0, 0])
        rodar = Rotation.from_rotvec([0, 0, -giro])
        rotacion = rodar*al_eje
        medio = np.array([0, self.parametros_lata["alto"]/2, 0])/ESCALA
        centro = np.array([x, y, Z_LATA])/ESCALA

        def transformar(p):
            return (p-medio)@rotacion.as_matrix().T+centro

        pieza.vertices = transformar(pieza.vertices)
        pieza.triangulos = transformar(pieza.triangulos)
        pieza.normales = rotacion.apply(pieza.normales)
        pieza.detalles = [type(g)(transformar(g.puntos), g.sub, g.nombre, g.cerrada) for g in pieza.detalles]
        return pieza

    def medir(self):
        mov = self.mov
        eventos = [SELLADO, mov.t_borde, mov.t_salida, mov.t_contacto, mov.t_piso, mov.t_final]
        eventos += [p["t"]+p["duracion"]/2 for p in mov.rebotes]
        tiempos = np.unique(np.r_[np.linspace(0, (DIBUJOS-1)/FPS, (DIBUJOS-1)*32+1), eventos])
        obstáculos = [p for p in self.fijas if limites(p)[0, 2] <= Z_LATA+self.parametros_lata["alto"]/2
                      and limites(p)[1, 2] >= Z_LATA-self.parametros_lata["alto"]/2]
        cotas = np.asarray([limites(p) for p in obstáculos])
        anaquel = [p.pieza.nombre for p in obstáculos].index("anaquel_canto_1")
        mostrador = [p.pieza.nombre for p in obstáculos].index("mostrador_frente")
        ox, oy = cotas[:, :, :2].mean(1).T
        sx, sy = (np.diff(cotas[:, :, :2], axis=1)[:, 0, :]/2).T
        borde = np.zeros(len(obstáculos))
        borde[anaquel] = 1.
        otro = np.arange(len(obstáculos)) != anaquel
        otro[mostrador] = False
        muestras = []
        for t in tiempos:
            x, y, giro, estado = mov.pose(t)
            d = np.column_stack((abs(x-ox)-sx+borde, abs(y-oy)-sy+borde))
            distancias = np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0)-borde-mov.r
            muestras.append([float(t), x, y, giro, estado, y-mov.r, float(distancias[anaquel]),
                             float(distancias[mostrador]), float(distancias[otro].min())])
        valores = np.asarray([m[5:] for m in muestras])
        if valores.min() < -1e-6:
            i, j = np.unravel_index(valores.argmin(), valores.shape)
            raise ValueError(f"La lata atraviesa un obstáculo ({j}) en {muestras[i]}.")
        apoyos = dict(anaquel=max(abs(m[6]) for m in muestras if m[4] in ("anaquel", "canto")),
                       piso=max(abs(m[5]) for m in muestras if m[4] in ("piso", "mostrador")),
                       mostrador=abs(muestras[-1][7]))
        apoyo_malla = max(abs(limites(self.lata(i/FPS))[0, 1]-(mov.pose(i/FPS)[1]-mov.r))
                          for i in range(DIBUJOS))
        rodadas = {}
        for estado in ("anaquel", "piso"):
            tramos = np.array([[m[1], m[3]] for m in muestras if m[4] == estado])
            origen = tramos[0]
            rodadas[estado] = float(np.max(abs((tramos[:, 0]-origen[0])-mov.r*(tramos[:, 1]-origen[1]))))
        u = np.linspace(0, 1, 41)
        comprobacion_canto = mov.pose(mov.t_borde)
        angulos = mov.phi*u
        avance_arco = (mov.r+1)*angulos
        giros = np.array([mov.pose(mov.t_borde+(mov.t_salida-mov.t_borde)*p)[2] for p in u])
        rodadas["canto"] = float(max(abs(avance_arco-mov.r*(giros-comprobacion_canto[2]))))
        if max(*apoyos.values(), *rodadas.values()) > 1e-6 or apoyo_malla > .15:
            raise ValueError(f"El contacto pierde apoyo o patina: {apoyos}, {rodadas}, {apoyo_malla}.")
        return dict(instantes=len(muestras), radio_mm=mov.r, caida_mm=mov.y_salida-mov.r,
                    alturas_rebotes_mm=[r["alto"] for r in mov.rebotes],
                    instantes_rebotes_s=[r["t"] for r in mov.rebotes], salida_anaquel_s=mov.t_salida,
                    rodadura_piso_mm=mov.x_final-mov.x_piso, primer_apoyo_piso_s=mov.t_piso,
                    stop_s=mov.t_final, apoyos_error_mm=apoyos, desfase_rodadura_mm=rodadas,
                    diferencia_malla_cilindro_mm=float(apoyo_malla),
                    holgura_otros_minima_mm=float(valores[:, 3].min()),
                    columnas=["s", "centro_x_mm", "centro_y_mm", "giro_rad", "fase", "distancia_piso_mm",
                              "distancia_anaquel_mm", "distancia_mostrador_mm", "distancia_otros_mm"],
                    muestras=muestras)

    def dibujar(self, mano, i=None):
        t = 0. if i is None else i/FPS
        plano = PLANO_GENERAL if i is None or i < 11 else PLANO_ACCION
        x, y, _, _ = self.mov.pose(t)
        guias = list(self.guias)
        if plano is PLANO_ACCION and y-self.mov.r < 18:
            contacto = [([x-17, .55, Z_LATA-71], [x+16, .55, Z_LATA-71]),
                        ([x-8, .55, Z_LATA-79], [x+10, .55, Z_LATA-79])]
            guias.append(GuíasDeCuarto("apoyo_lata", contacto, ESCALA))
        foto, datos = mano.dibujar([*self.fijas, self.lata(t)], plano, True, guias,
                                   escala=ESCALA, pesos=peso)
        if not datos["guias"].get("lata_accion_lata_cuerpo") or datos["desacuerdos"]:
            raise ValueError(f"Falló la lectura de la lata en el dibujo {i}.")
        if plano is PLANO_GENERAL:
            trazos = datos["trazos"]
            vidrio = [tr["guia"] for tr in trazos if tr["pieza"] == "exhibidor_vidrio"]
            lineas_detras = sum(datos["guias"].get(p.pieza.nombre, 0)
                                for p in self.fijas if p.pieza.nombre.startswith(("en_frigo_", "exhibidor_repisa_")))
            if not any(g.startswith("reflejo_vidrio_") for g in vidrio) or not lineas_detras:
                raise ValueError("La puerta necesita reflejo y líneas visibles al fondo.")
            datos.update(vidrio=vidrio, lineas_detras_del_vidrio=lineas_detras)
        datos.pop("trazos")
        return foto, datos


def lamina_vidrio(fondo, tienda, ruta):
    proy = cocina.Vista(PLANO_GENERAL, 0, ESCALA)
    esquinas = np.array(list(product((-410, 421), (0, 2060), (-450, 370))))
    pixeles = proy.proyectar((FRIGO+esquinas)/ESCALA)
    pixeles = pixeles*CUADRO[0]/cocina.v.LADO-[0, (CUADRO[0]-CUADRO[1])/2]
    x0, y0 = np.floor(pixeles.min(0)-30).astype(int)
    x1, y1 = np.ceil(pixeles.max(0)+30).astype(int)
    puerta = fondo.crop((max(0, x0), max(0, y0), min(CUADRO[0], x1), min(CUADRO[1], y1)))
    botella = catalogo.Vistas(tienda.guiones["botella_vidrio"]).tomar(31, 18)[0]
    hoja = Image.new("L", (880, 590), 255)
    texto = ImageDraw.Draw(hoja)
    for x, titulo, arte in ((20, "Puerta · repisas y envases a través del vidrio", puerta),
                            (456, "Botella · base gruesa y brillo", botella)):
        arte = arte.convert("L")
        arte.thumbnail((405, 512), Image.Resampling.LANCZOS)
        hoja.paste(arte, (x+(405-arte.width)//2, 43+(512-arte.height)//2))
        texto.text((x, 12), titulo, fill=27, font=cocina.v.td._fuente(20))
    hoja.save(ruta)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--medir", action="store_true")
    modo.add_argument("--previa", nargs="+", type=int)
    args = parser.parse_args()
    cocina.torch.set_num_threads(3)
    tienda = Tiendita()
    contacto = tienda.medir()
    print({k: v for k, v in contacto.items() if k not in ("columnas", "muestras")}, flush=True)
    if args.medir:
        return
    mano = Entintador()
    fondo, datos_fondo = tienda.dibujar(mano)
    if args.previa:
        fondo.convert("L").save(AQUI / "previa_general.png")
        for i in args.previa:
            tienda.dibujar(mano, i)[0].convert("L").save(AQUI / f"previa_{i:02d}.png")
        return

    registros, cache = [], {}
    indices = [0, 11, 13, 15, 18, 22, 28, 42]
    with TemporaryDirectory(dir=AQUI, prefix=".tiendita_") as tmp:
        salida = Path(tmp)
        fondo.convert("L").save(salida / "tiendita.png")
        lamina_vidrio(fondo, tienda, salida / "vidrio.png")

        def dibujar(i):
            t = i/FPS
            clave = 0 if t <= SELLADO else DIBUJOS-1 if t >= tienda.mov.t_final else i
            nuevo = clave not in cache
            if nuevo:
                cache.clear()
                cache[clave] = tienda.dibujar(mano, i) if clave else (fondo, datos_fondo)
            foto, datos = cache[clave]
            registros.append(dict(dibujo=i, t=t, fase=tienda.mov.pose(t)[3],
                                   comparaciones=datos["comparaciones"] if nuevo else 0,
                                   desacuerdos=datos["desacuerdos"]))
            return foto

        video = salida / "lata.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, dibujar)
        prueba = ver_video(video, *CUADRO, 2*FPS, DIBUJOS)
        tira_guion(salida / "tira.png", extraer(video, indices, 480, 270), indices, FPS)
        guardar(salida / "medidas.json", dict(contacto=contacto, fondo=datos_fondo, video=prueba,
                planos=[PLANO_GENERAL, PLANO_ACCION], tira_indices=indices, por_dibujo=registros,
                comparaciones=sum(r["comparaciones"] for r in registros),
                desacuerdos=sum(r["desacuerdos"] for r in registros)))
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)


if __name__ == "__main__":
    main()
