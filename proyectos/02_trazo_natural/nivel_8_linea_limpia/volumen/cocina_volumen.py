"""Mobiliario, llave e interior del refrigerador con guías en el espacio."""
from types import SimpleNamespace

import numpy as np

from construir_cocina import Cocina, caja, desplazar, limites
from ensambles import Superficie, anillo, curva, giro_y
from ensambles_cocina import refrigerador as refrigerador_original
from geometria import cerrar_anillos
from geometria_volumen import caja_redonda, malla_con_guia, taza_redonda
from profundidad import Guia
from taza.generar import director, v


RADIOS_MUEBLES = {"mesa_tablero": 7., "mueble_frente_": 4., "mueble_tirador_": 4.,
                 "frigo_lado_": 4., "puerta_": 9., "enfriador_asa": 5., "congelador_asa": 5.,
                 "entrepaño_vidrio_": 2., "cajon_": 6., "anaquel_": 4.}


def cambiar_piezas(escena, grupo, nuevas):
    viejas, apoyo = escena.grupos[grupo]
    identidades = {id(p) for p in viejas}
    tabla = dict((p.pieza.nombre, tono) for p, tono in zip(escena.piezas, escena.paleta, strict=True)
                 if id(p) in identidades)
    pares = [(p, tono) for p, tono in zip(escena.piezas, escena.paleta, strict=True) if id(p) not in identidades]
    pares += [(p, tabla.get(p.pieza.nombre, tabla[viejas[0].pieza.nombre])) for p in nuevas]
    escena.piezas, escena.paleta = map(list, zip(*pares, strict=True))
    escena.grupos[grupo] = list(nuevas), apoyo


def cuello_delta(altura, alcance, z, base, escala):
    """Cuello de tubo variable, con un cabezal diferenciado y la boca a 184 mm."""
    radio_cima = 14.
    y_arco = altura - radio_cima - 105.
    t = np.linspace(0., np.pi, 31)
    curva_eje = np.column_stack([y_arco + 105*np.sin(t), z - alcance/2 + alcance/2*np.cos(t)])
    centros = np.vstack(([93, z], [202, z], curva_eje,
                        [[235, z-alcance], [230, z-alcance], [224, z-alcance], [219, z-alcance],
                         [193, z-alcance], [187, z-alcance], [184, z-alcance]]))
    radios = np.r_[14., 14., 14. + 3.*np.clip((t/np.pi-.52)/.48, 0, 1)**2,
                  17., 17., 20., 23., 23., 19., 15.]
    derivadas = np.gradient(centros, axis=0)
    derivadas /= np.linalg.norm(derivadas, axis=1, keepdims=True)
    xyz = np.column_stack([np.zeros(len(centros)), base+centros[:, 0], centros[:, 1]])
    base_aros = np.array([anillo(r, 0., 24) for r in radios])
    arcos = xyz[:, None] + base_aros[:, :, :1]*[1, 0, 0]
    arcos += base_aros[:, :, 2:] * np.column_stack((np.zeros(len(xyz)), -derivadas[:, 1], derivadas[:, 0]))[:, None]
    rasgos = [curva(arcos[i]/escala, k) for i, k in ((-6, "unión_cabezal"), (-1, "aro_salida"))]
    tapas = np.vstack((np.broadcast_to(xyz[0], (1, 24, 3)), arcos,
                       np.broadcast_to(xyz[-1], (1, 24, 3))))
    return Superficie("llave_cuello", tapas/escala, rasgos)


def instalar_llave(escena):
    p = escena.cargar("fregadero")["parametros"]
    escala = escena.escala
    piezas, _ = escena.grupos["fregadero"]
    delta = np.array([escena.plano["mueble_xz"][0], escena.plano["cubierta_y"],
                      escena.plano["mueble_xz"][1]])
    z, base = p["fondo"]/2-38, 5.
    formas = [(0., 0.), (29., 0.), (30., 3.), (29., 11.), (25., 17.),
              (22., 23.), (22., 96.), (21., 102.), (17., 105.), (0., 105.)]
    aros = [(anillo(r, y, 32) + [0, base, z])/escala for r, y in formas]
    pedestal = Superficie("llave_base", aros, [curva(aros[i], f"unión_pedestal_{i}") for i in (3, 7)])
    cuello = cuello_delta(p["altura_llave"], p["alcance_llave"], z, base, escala)
    brazo = caja_redonda(caja("llave_mando", [32, base+60, z], [34, 25, 24], escala), 5, escala)
    palanca = caja_redonda(caja("llave_palanca", [47, base+87, z-2], [17, 67, 19], escala, -11), 5, escala)

    llave = [trasladar(p, delta/escala, "fregadero_") for p in (pedestal, cuello, brazo, palanca)]
    cambiar_piezas(escena, "fregadero", [piezas[0], *llave])
    return llave


def puntos_llave(escena):
    p = escena.cargar("fregadero")["parametros"]
    x, z = escena.plano["mueble_xz"]
    z += p["fondo"]/2-38.
    y = escena.plano["cubierta_y"]+5.
    alto, alcance = p["altura_llave"], p["alcance_llave"]
    return np.array([[x, y, z], [x, y+alto, z-alcance/2], [x, y, z-alcance],
                     [x, y+184., z-alcance]])


def refrigerador(p, escala):
    piezas, datos = refrigerador_original(p, escala)
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo_caja"))
    fijas, puerta = [], []
    for pieza in piezas:
        nombre = pieza.pieza.nombre
        if nombre == "frigo_entrepaño_0":
            continue
        if nombre.startswith("frigo_entrepaño_"):
            i = int(nombre[-1])
            # La línea fina de arriba y el borde inferior permiten leer el espesor del vidrio.
            centro = pieza.pieza.centro * escala
            ancha = w - 58.
            fondo = d - 126.
            vidrio = caja(f"entrepaño_vidrio_{i}", centro, [ancha, 11., fondo], escala)
            x0, y0, z0 = centro + [-ancha/2+9, 2.4, -fondo/2]
            x1 = -x0
            orden = np.array([[x0, y0, z0+.12], [x1, y0, z0+.12]]) / escala
            fijas.append(caja_redonda(vidrio, 2., escala, [Guia(orden, "arista", "canto_vidrio")]))
            continue
        radio = next((r for k, r in RADIOS_MUEBLES.items() if nombre.startswith(k)), None)
        redonda = caja_redonda(pieza, radio, escala) if radio else pieza
        (puerta if nombre.startswith(("enfriador_", "puerta_enfriador")) else fijas).append(redonda)

    def bloque(nombre, centro, tamaño, radio):
        return caja_redonda(caja(nombre, centro, tamaño, escala), radio, escala)

    # Dos cajones frontales con asa rebajada bajo la primera repisa de vidrio.
    for i, x in enumerate((-w*.232, w*.232), 1):
        ancho = w*.438
        fijas.append(bloque(f"cajon_{i}", [x, 149., -140.], [ancho, 197., 314.], 6.))
        fijas.append(bloque(f"cajon_{i}_asa", [x, 202., -293.5], [ancho*.48, 19., 13.], 4.))
    fijas.append(bloque("luz_lente", [70., h*.698-102., d/2-46.], [126., 28., 23.], 6.))

    angulo = p["apertura_enfriador_grados"]
    eje = np.array(datos["enfriador"]["eje_mm"])
    rot = giro_y(angulo)

    def montado(local):
        return np.asarray(local) @ rot.T + eje

    # Las piezas caben en los 68 mm entre la puerta y el frente de los cajones cerrados.
    for i, (altura, largo, centro_x) in enumerate(((151., w-114., w*.50),
                                                 (602., w-114., w*.50),
                                                 (920., w*.63, w*.57)), 1):
        for sufijo, local, tam, r in (
            ("base", [centro_x, altura, 28.], [largo, 15., 56.], 3.5),
            ("labio", [centro_x, altura+28., 56.], [largo, 47., 15.], 4.),
            ("izquierda", [centro_x-largo/2+6, altura+23., 28.], [12., 40., 47.], 3.5),
            ("derecha", [centro_x+largo/2-6, altura+23., 28.], [12., 40., 47.], 3.5),
        ):
            pieza = caja(f"anaquel_{i}_{sufijo}", montado(local), tam, escala, angulo)
            puerta.append(caja_redonda(pieza, r, escala))
    for i, (x, y, r, alto) in enumerate(((w*.39, 158.5, 17., 165.), (w*.49, 158.5, 20., 140.)), 1):
        perfil = [(r*.90, 0), (r, 4.), (r, alto*.67), (r*.61, alto*.85),
                  (r*.48, alto*.89), (r*.53, alto*.90), (r*.53, alto*.98), (r*.47, alto)]
        arcos = np.array([montado(anillo(ra, h0, 32)+[x, y, 29.]) for ra, h0 in perfil]) / escala
        malla = cerrar_anillos(arcos, montado([[x, y, 29.], [x, y+alto, 29.]])/escala)
        botella = malla_con_guia(f"botella_{i}", malla.vertices, malla.caras)
        botella.ejes = rot[np.ix_([0, 2], [0, 2])].T
        silueta = botella.guias
        botella.guias = lambda vista, guia=silueta, aro=arcos[-3]: [*guia(vista), curva(aro, "aro_tapa")]
        puerta.append(botella)
    carton = caja("carton", montado([w*.60, 682., 29.]), [82., 145., 44.], escala, angulo)
    extra = Guia(montado([[w*.60-32., 737., 51.1], [w*.60+32., 737., 51.1]])/escala,
                 "arista", "marca_carton")
    puerta.append(caja_redonda(carton, 3., escala, [extra]))
    return fijas, puerta, datos["enfriador"]


def trasladar(pieza, delta, prefijo):
    if hasattr(pieza, "detalles") or not hasattr(pieza, "triangulos"):
        return desplazar(pieza, delta, prefijo)
    # Las guías de la malla se evalúan con el ojo en las coordenadas originales.
    anterior = pieza.guias
    def guias(vista):
        ojo = SimpleNamespace(ojo=vista.ojo-delta)
        return [Guia(g.puntos+delta, g.sub, g.nombre, g.cerrada) for g in anterior(ojo)]
    pieza.guias = guias
    pieza.pieza.nombre = prefijo + pieza.pieza.nombre
    pieza.vertices = pieza.vertices + delta
    pieza.triangulos = pieza.triangulos + delta
    return pieza


def colocar_refrigerador(piezas, xz, escala):
    delta = np.array([xz[0], 0., xz[1]])/escala
    return [trasladar(p, delta, "refrigerador_") for p in piezas]


def redondear_mobiliario(escena):
    for grupo in ("mesa", "mueble"):
        piezas, _ = escena.grupos[grupo]
        nuevas = []
        for pieza in piezas:
            nombre = pieza.pieza.nombre
            radio = next((r for k, r in RADIOS_MUEBLES.items() if nombre.startswith(k)), None)
            nuevas.append(caja_redonda(pieza, radio, escena.escala) if radio else pieza)
        cambiar_piezas(escena, grupo, nuevas)
    madera = limites([escena.grupos["mesa"][0][0]], escena.escala)[1, 1]
    for i, servicio in enumerate(escena.plano["servicios"], 1):
        modelo = "taza_te" if i == 1 else "taza_jarro"
        nombre = f"taza_{i}"
        piezas, _ = taza_redonda(escena.cargar(modelo), nombre, servicio["taza"], madera,
                                 servicio["giro_taza"], escena.escala)
        cambiar_piezas(escena, nombre, piezas)


class GuíasDeCuarto:
    def __init__(self, nombre, lineas, escala):
        self.pieza = director.td.Pieza(f"cuarto_{nombre}", "cilindro", 1, 1, 1)
        self.lineas = [Guia(np.asarray(p)/escala, "arista", f"junta_{i}") for i, p in enumerate(lineas)]
        self.vertices = np.vstack([g.puntos for g in self.lineas])

    def guias(self, vista):
        campo = (v.LADO/2 + 8) / vista.escala
        for g in self.lineas:
            x, y, z = vista.a_camara(g.puntos).T
            planos = np.array([z-.05, z*campo+x, z*campo-x, z*campo+y, z*campo-y])
            inicio, fin = 0., 1.
            for a, b in planos:
                if a < 0 and b < 0:
                    break
                if a < 0:
                    inicio = max(inicio, a/(a-b))
                elif b < 0:
                    fin = min(fin, a/(a-b))
            else:
                if inicio < fin:
                    p, q = g.puntos
                    yield Guia(p + np.array([[inicio], [fin]])*(q-p), g.sub, g.nombre)


def cuarto(plano, escala):
    z = plano["pared_z"]
    x0, x1 = -3200., 3200.
    uniones = [[[x0, y, z], [x1, y, z]] for y in (0., 96.)]
    for x in (-2400., -1560., -720., 120., 960., 1800., 2640.):
        uniones.append([[x, 0, -3500.], [x, 0., z]])
    for x in (-1482., -244.):
        uniones.append([[x, 1370., z], [x, 2210., z]])
    for y in (1370., 1736., 2210.):
        uniones.append([[-1482., y, z], [-244., y, z]])
    return GuíasDeCuarto("pared_y_piso", uniones, escala)


def cocina_nueva(plano, catalogo):
    escena = Cocina(plano, catalogo)
    redondear_mobiliario(escena)
    instalar_llave(escena)
    return escena
