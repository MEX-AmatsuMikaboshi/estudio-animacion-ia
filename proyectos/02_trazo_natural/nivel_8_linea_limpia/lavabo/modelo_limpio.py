"""Extiende el lavabo del catálogo con piezas pequeñas de la misma construcción."""
import numpy as np

from ensambles import Caja, Superficie, anillo, curva
from ensambles_bano import construir_lavabo


def canto(pieza, ancho, fondo, grosor):
    esquina = np.array([[-ancho, 0, -fondo], [ancho, 0, -fondo],
                        [ancho, 0, fondo], [-ancho, 0, fondo]]) / 2
    bajo = esquina - [0, grosor, 0]
    boca, = pieza.detalles
    detalles = [boca]
    for prefijo, nivel in (("canto_alto", esquina), ("canto_bajo", bajo)):
        detalles.extend(curva([nivel[i], nivel[(i + 1) % 4]], f"{prefijo}_{i}", False)
                        for i in range(4))
    detalles.extend(curva([a, b], f"canto_union_{i}", False)
                    for i, (a, b) in enumerate(zip(esquina, bajo, strict=True)))
    # Las doce aristas exactas ya incluyen las que forman la silueta rectangular.
    pieza.guias = lambda vista: iter(detalles)
    pieza.detalles = detalles
    return np.stack((esquina, bajo))


def caño_detallado(p, escala):
    centro = (p["fondo_taza"] / 2 + p["distancia_grifo_borde"]) / escala
    alcance = p["alcance_grifo"] / escala
    bajo = p["alto_salida_grifo"] / escala
    alto = p["alto_grifo"] / escala
    radio = .17 * p["ancho_grifo"] / escala
    vertical = .82 * (alto - radio - bajo)
    horizontal = alcance / 2
    cuello = alto - radio - vertical
    z = centro - alcance
    angulos = np.arange(32) * (2 * np.pi / 32)
    cos, sen = np.cos(angulos), np.sin(angulos)

    def banda(r, y, centro_z):
        return np.column_stack((r * cos, np.full(len(cos), y), centro_z - r * sen))

    base = np.array([0., .50 * bajo, centro])
    aros = [np.tile(base, (len(cos), 1)),
            np.column_stack((radio * cos, np.full(len(cos), base[1]), centro + radio * sen))]
    # Conserva el perfil del catálogo y refina las muestras longitudinales de la curva.
    for a in np.linspace(0, np.pi, 39):
        ny, nz = np.array([horizontal * np.sin(a), vertical * np.cos(a)]) / np.hypot(
            horizontal * np.sin(a), vertical * np.cos(a))
        aros.append(np.column_stack((radio * cos, cuello + vertical * np.sin(a) + radio * sen * ny,
                                    centro - horizontal + horizontal * np.cos(a) + radio * sen * nz)))
    # [DECISIÓN DE DISEÑO] Anillo del aireador y un hueco de 4 mm de profundidad.
    alto_collar = min(7 / escala, .60 * (cuello - bajo))
    media = alto_collar * .53
    reborde = .65 / escala
    radio_interno = radio - 2.2 / escala
    collar = banda(radio, bajo + alto_collar, z)
    aro_medio = banda(radio + reborde, bajo + media, z)
    labio = banda(radio + reborde, bajo, z)
    abierto = banda(radio_interno, bajo, z)
    fondo = banda(radio_interno, bajo + 4 / escala, z)
    aros.extend([collar, aro_medio, labio, abierto, fondo,
                 np.tile([0., bajo + 4 / escala, z], (len(cos), 1))])
    detalle = [curva(collar, "boquilla_junta"), curva(aro_medio, "boquilla_bisel"),
               curva(abierto, "boquilla_orificio")]
    pieza = Superficie("cano", aros, detalle)
    pares = [(f"boquilla {i}", "cano", np.stack((collar[k], aro_medio[k])),
              (alto_collar - media) * escala) for i, k in enumerate(range(0, len(cos), 4))]
    return pieza, pares


def coladera(p, escala):
    y = -(p["grosor_cubierta"] + p["profundidad_taza"]) / escala
    radio = p["diametro_desague"] / (2 * escala)
    exterior, interior = radio - .7 / escala, radio - 4.0 / escala
    labio, base = y + .45 / escala, y - 1.20 / escala
    borde, hueco = anillo(exterior, labio, 36), anillo(interior, labio, 36)
    aro = Superficie("rejilla", [borde, hueco, anillo(interior, base, 36), anillo(exterior, base, 36)],
                     [curva(borde, "rejilla_borde"), curva(hueco, "rejilla_interior")], ciclo=True)
    piezas, pares = [aro], []
    for i, fraccion in enumerate((-.50, 0., .50)):
        z = interior * fraccion
        ancho_barra = 2.4 / escala
        semilargo = np.sqrt(interior**2 - (abs(z) + ancho_barra/2)**2) + .38 / escala
        altura = .95 / escala
        nombre = f"barra_{i}"
        piezas.append(Caja(nombre, [0., y + .16 / escala - altura/2, z], [2*semilargo, altura, ancho_barra]))
        par = np.array([[0, y + .16 / escala, z - ancho_barra/2],
                        [0, y + .16 / escala, z + ancho_barra/2]])
        pares.append((f"barra {i}", nombre, par, 2.4))
    for i in range(2):
        pares.append((f"hueco {i}", ("barra_" + str(i), "barra_" + str(i + 1)),
                      np.stack((pares[i][2][1], pares[i + 1][2][0])), interior * escala / 2 - 2.4))
    return piezas, pares


def construir(guion):
    p, escala = guion["parametros"], guion["mm_por_unidad"]
    cubierta, taza, base, _ = construir_lavabo(p, escala)[0]
    bordes = canto(cubierta, p["ancho_cubierta"] / escala, p["fondo_cubierta"] / escala,
                   p["grosor_cubierta"] / escala)
    caño, medidas_caño = caño_detallado(p, escala)
    drenaje, medidas_drenaje = coladera(p, escala)
    medidas_canto = [(f"canto {i}", "cubierta", (bordes[:, i] + bordes[:, (i + 1) % 4]) / 2,
                      p["grosor_cubierta"]) for i in range(4)]
    # Junta de la base. La tira entre los dos perfiles tiene bordes reales.
    bajo, alto = base.vertices.reshape(-1, 24, 3)[1:3]
    base.detalles = [curva(bajo, "base_union"), *base.detalles]
    medidas_base = [(f"junta base {i}", "base_grifo", np.stack((bajo[k], alto[k])),
                     float((alto[k, 1] - bajo[k, 1]) * escala)) for i, k in enumerate(range(0, 24, 3))]
    piezas = [cubierta, taza, base, caño, *drenaje]
    return piezas, medidas_canto + medidas_caño + medidas_base + medidas_drenaje
