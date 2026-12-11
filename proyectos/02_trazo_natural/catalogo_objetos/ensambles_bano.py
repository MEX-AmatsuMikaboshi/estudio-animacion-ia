"""Construye el tubo de pasta y el lavabo en milímetros."""
import numpy as np

from ensambles import Superficie, anillo, curva, medidas_mm


def pasta_dientes(p, escala):
    largo, diametro, ancho_sello, grosor, sello, transicion, cuello, tapa, alto_tapa = medidas_mm(
        p, "largo diametro_cuerpo ancho_sello grosor_sello alto_sello largo_transicion "
           "diametro_cuello diametro_tapa alto_tapa", escala)
    hombro = .43 * diametro
    if (not diametro < ancho_sello <= np.pi * diametro / 2
            or not grosor < sello < transicion / 2 or grosor >= .3 * diametro
            or not cuello < tapa <= diametro or sello + transicion + hombro + alto_tapa >= largo):
        raise ValueError("Revisa la anchura del sello, la transición del cuerpo y el espacio para cuello y tapa.")

    radio = diametro / 2
    angulos = np.arange(32) * (2 * np.pi / 32)

    def seccion(ancho, fondo, alto, exponente=1.):
        x, z = np.cos(angulos), np.sin(angulos)
        return np.column_stack((ancho * np.sign(x) * np.abs(x)**exponente,
                                np.full(len(x), alto), fondo * np.sign(z) * np.abs(z)**exponente))

    transiciones = [
        seccion(.485 * ancho_sello, .30 * grosor, largo, .56),
        seccion(ancho_sello/2, grosor/2, largo - .20*sello, .55),
        seccion(ancho_sello/2, grosor/2, largo - sello, .55),
        seccion(.475 * ancho_sello, .12 * radio, largo - sello - .18 * transicion, .65),
        seccion(.427 * ancho_sello, .49 * radio, largo - sello - .48 * transicion, .80),
        seccion(radio * 1.025, .91 * radio, largo - sello - .82 * transicion),
        seccion(radio, radio, largo - sello - transicion),
        seccion(radio, radio, alto_tapa + hombro),
        seccion(.94 * radio, .94 * radio, alto_tapa + .72 * hombro),
        seccion(.68 * radio, .68 * radio, alto_tapa + .31 * hombro),
        seccion(cuello/2, cuello/2, alto_tapa + .17 * hombro),
        seccion(cuello/2, cuello/2, alto_tapa - min(.08 * alto_tapa, .10 * hombro)),
    ]
    cuerpo = Superficie("tubo", [seccion(0, 0, largo), *transiciones, seccion(0, 0, transiciones[-1][0, 1])],
                        [curva(transiciones[2], "sello", sub="silueta")])
    base_tapa = [anillo(r * tapa/2, h * alto_tapa, 8) for r, h in
                 ((0, 0), (.82, 0), (1, .12), (.95, .88), (.83, 1), (0, 1))]
    cubierta = Superficie("tapa", base_tapa, [curva(base_tapa[3], "bisel_tapa", sub="silueta")])
    return [cuerpo, cubierta], dict(largo_mm=largo * escala, diametro_cuerpo_mm=diametro * escala,
                                    ancho_sello_mm=ancho_sello * escala, grosor_sello_mm=grosor * escala)


def construir_lavabo(p, escala):
    (ancho, fondo, profundidad, desague, cubierta_ancho, cubierta_fondo, cubierta_grosor,
     grifo_alto, alcance, salida_alto, pie_grifo, ancho_grifo, margen_grifo) = medidas_mm(
         p, "ancho_taza fondo_taza profundidad_taza diametro_desague ancho_cubierta fondo_cubierta "
            "grosor_cubierta alto_grifo alcance_grifo alto_salida_grifo diametro_base_grifo ancho_grifo "
            "distancia_grifo_borde", escala)
    centro_grifo = fondo/2 + margen_grifo
    diametro_caño = .34 * ancho_grifo
    radio_caño = diametro_caño / 2
    radio_vertical = .82 * (grifo_alto - radio_caño - salida_alto)
    radio_horizontal = alcance / 2
    pared = .06 * profundidad
    if (desague/2 + pared >= min(.115*ancho, .114*fondo)
            or ancho*1.10 >= cubierta_ancho or fondo*1.10 >= cubierta_fondo
            or profundidad <= cubierta_grosor or ancho_grifo < pie_grifo
            or not ancho_grifo/2 < margen_grifo or centro_grifo + ancho_grifo/2 >= cubierta_fondo/2
            or not -fondo/2 + radio_caño < centro_grifo - alcance < fondo/2 - radio_caño
            or not 2*ancho_grifo < salida_alto < grifo_alto - diametro_caño or alcance <= 2*diametro_caño):
        raise ValueError("Revisa el espacio de la cubierta, la abertura de la taza y el alcance del grifo.")
    if min(radio_vertical, radio_horizontal)**2 <= radio_caño * max(radio_vertical, radio_horizontal):
        raise ValueError("La curva del caño necesita un radio mayor para que su pared no se cruce.")

    # Los cuatro ángulos extra colocan vértices exactamente en las esquinas de la cubierta.
    esquina = np.arctan2(cubierta_fondo, cubierta_ancho)
    theta = np.sort(np.r_[np.arange(32) * (2 * np.pi / 32),
                          esquina, np.pi-esquina, np.pi+esquina, 2*np.pi-esquina])
    theta = theta[np.r_[True, np.diff(theta) > 1e-10]]
    x, z = np.cos(theta), np.sin(theta)

    def aro(rx, rz, y):
        return np.column_stack((rx*x, np.full(len(x), y), rz*z))

    perimetro = 1 / np.maximum(np.abs(x)/(cubierta_ancho/2), np.abs(z)/(cubierta_fondo/2))
    exterior = np.column_stack((x*perimetro, np.zeros(len(x)), z*perimetro))
    boca = aro(ancho/2, fondo/2, 0)
    bajo = [0, -cubierta_grosor, 0]
    cubierta = Superficie("cubierta", [boca, exterior, exterior+bajo, boca+bajo],
                          [curva(boca, "boca_taza")], ciclo=True)
    h = -cubierta_grosor - profundidad
    r = desague / 2
    borde_desague = aro(r, r, h)
    aros = [boca+bajo, aro(.477*ancho, .474*fondo, -.18*profundidad-cubierta_grosor),
            aro(.403*ancho, .399*fondo, -.55*profundidad-cubierta_grosor),
            aro(.273*ancho, .268*fondo, -.86*profundidad-cubierta_grosor),
            aro(.115*ancho, .114*fondo, h), borde_desague,
            aro(r, r, h-3.0*pared), aro(r+pared, r+pared, h-3.0*pared),
            aro(r+pared, r+pared, h-pared), aro(.115*ancho, .114*fondo, h-pared),
            aro(.273*ancho+pared, .268*fondo+pared, -.86*profundidad-cubierta_grosor-pared),
            aro(.403*ancho+pared, .399*fondo+pared, -.55*profundidad-cubierta_grosor-pared),
            aro(.477*ancho+pared, .474*fondo+pared, -.18*profundidad-cubierta_grosor-pared),
            aro(.55*ancho, .55*fondo, -cubierta_grosor-pared),
            aro(.55*ancho, .55*fondo, -cubierta_grosor)]
    taza = Superficie("taza", aros, [curva(borde_desague, "desague")], ciclo=True)

    centro_bajo_arco = grifo_alto - radio_caño - radio_vertical
    cuerpo_perfil = [(0, 0), (pie_grifo/2, 0), (pie_grifo/2, .05*salida_alto),
                     (ancho_grifo/2, .12*salida_alto), (.42*ancho_grifo, .59*salida_alto),
                     (.31*ancho_grifo, .65*salida_alto), (0, .65*salida_alto)]
    cuerpo_aros = [anillo(rr, y, 24) + [0, 0, centro_grifo] for rr, y in cuerpo_perfil]
    base = Superficie("base_grifo", cuerpo_aros, [curva(cuerpo_aros[2], "borde_grifo")])

    # La boca del caño vertical apunta al interior de la taza.
    t = np.arange(20) * (2*np.pi / 20)
    ux, uz = radio_caño*np.cos(t), radio_caño*np.sin(t)
    aros_caño = [np.tile([0., .50*salida_alto, centro_grifo], (len(t), 1)),
                 np.column_stack((ux, np.full(len(t), .50*salida_alto), centro_grifo+uz))]
    for a in np.linspace(0, np.pi, 15):
        seno, coseno = np.sin(a), np.cos(a)
        ny, nz = np.array([radio_horizontal*seno, radio_vertical*coseno]) / np.hypot(
            radio_horizontal*seno, radio_vertical*coseno)
        aros_caño.append(np.column_stack((ux, centro_bajo_arco + radio_vertical*seno + uz*ny,
                                         centro_grifo - radio_horizontal + radio_horizontal*coseno + uz*nz)))
    aros_caño.extend([np.column_stack((ux, np.full(len(t), salida_alto), centro_grifo-alcance-uz)),
                      np.tile([0., salida_alto, centro_grifo-alcance], (len(t), 1))])
    caño = Superficie("cano", aros_caño, [curva(aros_caño[-2], "boca_grifo")])

    return [cubierta, taza, base, caño], dict(
        boca_mm=[ancho*escala, fondo*escala], profundidad_mm=profundidad*escala,
        diametro_desague_mm=desague*escala, alto_grifo_mm=grifo_alto*escala,
        alcance_grifo_mm=alcance*escala, alto_salida_grifo_mm=salida_alto*escala,
        centro_salida_grifo_mm=[0., salida_alto*escala, (centro_grifo-alcance)*escala])


def construir(nombre, parametros, escala):
    return {"pasta_dientes": pasta_dientes, "lavabo": construir_lavabo}[nombre](parametros, escala)


def comprobar(nombre, p, escala, examen):
    if nombre == "pasta_dientes":
        piezas, _ = pasta_dientes(p, escala)
        forma = piezas[0].vertices * escala
        faja = forma[np.isclose(forma[:, 1], p["largo"] - p["alto_sello"])]
        cilindro = forma[np.isclose(forma[:, 1], p["largo"] - p["alto_sello"] - p["largo_transicion"])]
        ancho, grosor = np.ptp(faja, axis=0)[[0, 2]]
        diametro = np.ptp(cilindro[:, 2])
        alto_tapa = np.ptp(piezas[1].vertices[:, 1]) * escala
        vistas_sello = sum(f["visibles"]["tubo"]["sello"] > 0 for f in examen["vuelta"])
        vistas_tapa = sum(f["tinta"].get("tapa", 0) > 0 for f in examen["vuelta"])
        datos = dict(ancho_sello_mm=ancho, grosor_sello_mm=grosor, diametro_cuerpo_mm=diametro,
                     alto_tapa_mm=alto_tapa, vistas_con_sello=vistas_sello, vistas_con_tapa=vistas_tapa)
        pasa = (np.allclose([ancho, grosor, diametro, alto_tapa],
                            [p["ancho_sello"], p["grosor_sello"], p["diametro_cuerpo"], p["alto_tapa"]])
                and ancho > diametro > grosor and vistas_sello > 0 and vistas_tapa > 0)
    else:
        from profundidad import mallas

        piezas, _ = construir_lavabo(p, escala)
        boca = piezas[0].detalles[0].puntos * escala
        desague = piezas[1].detalles[0].puntos * escala
        ancho, fondo = np.ptp(boca, axis=0)[[0, 2]]
        diametro = np.ptp(desague[:, 0])
        profundidad = -desague[0, 1] - p["grosor_cubierta"]
        boca_grifo = piezas[3].detalles[0].puntos[:-1] * escala
        boca_grifo_centro = boca_grifo.mean(axis=0)
        alcance = np.mean(piezas[2].detalles[0].puntos[:-1, 2]) * escala - boca_grifo_centro[2]
        alto_grifo = piezas[3].vertices[:, 1].max() * escala
        salida_sobre_taza = np.all((boca_grifo[:, 0]/(ancho/2))**2 + (boca_grifo[:, 2]/(fondo/2))**2 < 1)
        medidas_grifo = np.allclose([alcance, boca_grifo_centro[1], alto_grifo],
                                    [p["alcance_grifo"], p["alto_salida_grifo"], p["alto_grifo"]])
        rayos = mallas.Rayos(piezas[1].triangulos, np.array([0., p["profundidad_taza"], 0.]) / escala)
        bajo = desague[0, 1] - p["profundidad_taza"]
        puntos_bajo_taza = np.array([[0., bajo, 0.], [p["diametro_desague"], bajo, 0.]]) / escala
        pasa_centro, pasa_costado = rayos.libres(puntos_bajo_taza)
        vistas_bajas = sum(f["visibles"]["taza"]["desague"] > 0 for f in examen["hoja"][:8])
        vistas_altas = sum(f["visibles"]["taza"]["desague"] > 0 for f in examen["hoja"][-8:])
        datos = dict(boca_mm=[ancho, fondo], profundidad_mm=profundidad, diametro_desague_mm=diametro,
                     alcance_grifo_mm=alcance, alto_grifo_mm=alto_grifo, alto_salida_grifo_mm=boca_grifo_centro[1],
                     salida_sobre_taza=bool(salida_sobre_taza), rayo_por_orificio=bool(pasa_centro),
                     rayo_al_costado_bloqueado=bool(not pasa_costado),
                     vistas_bajas_con_desague=vistas_bajas, vistas_altas_con_desague=vistas_altas)
        pasa = (np.allclose([ancho, fondo, profundidad, diametro],
                            [p["ancho_taza"], p["fondo_taza"], p["profundidad_taza"], p["diametro_desague"]])
                and medidas_grifo and salida_sobre_taza and pasa_centro and not pasa_costado
                and vistas_bajas == 0 and vistas_altas == 8)
    return dict(estado="APROBADA" if pasa else "FALLIDA", **datos)
