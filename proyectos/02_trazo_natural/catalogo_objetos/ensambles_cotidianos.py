"""Construcciones en milímetros de la rueda, la alcantarilla y el celular."""
import numpy as np

from ensambles import Caja, Superficie, anillo, curva, medidas_mm


def rueda(p, escala):
    ancho, diametro_rin = medidas_mm(p, "ancho_neumatico diametro_rin", escala)
    proporcion = float(p["perfil_pct"]) / 100
    huellas = p["pares_huellas"]
    if (not .2 <= proporcion <= .9 or not .12 <= ancho/diametro_rin <= .85
            or type(huellas) is not int or not 4 <= huellas <= 16):
        raise ValueError("Revisa el perfil, el ancho y la cantidad de pares de huellas del neumático.")
    asiento = diametro_rin / 2
    radio = asiento + ancho*proporcion
    flanco = radio - asiento
    s = ancho/2

    def aro(r, x):
        return anillo(r, x)[:, [1, 0, 2]]

    perfil = [(asiento, -.86*s), (asiento+.22*flanco, -s),
              (asiento+.72*flanco, -.96*s), (asiento+.94*flanco, -.80*s),
              (radio, -.57*s), (radio, -.18*s), (radio, .18*s), (radio, .57*s),
              (asiento+.94*flanco, .80*s), (asiento+.72*flanco, .96*s),
              (asiento+.22*flanco, s), (asiento, .86*s)]
    anillos = [aro(r, x) for r, x in perfil]
    marcas = [curva(anillos[i], n) for i, n in
              ((2, "costado_izq"), (9, "costado_der"), (5, "surco_izq"), (6, "surco_der"))]
    # Cada huella usa generatrices de la malla y un lado de uno de sus polígonos.
    for k in range(huellas):
        j = 48*k//huellas
        for lado, estaciones in (("izq", (3, 4, 5)), ("der", (8, 7, 6))):
            a, b, c = estaciones
            u = (j + (1 if lado == "der" else 0)) % 48
            w = (u + 1) % 48
            puntos = [anillos[a][u], anillos[b][u], anillos[b][w], anillos[c][w]]
            marcas.append(curva(puntos, f"huella_{lado}_{k}", cerrada=False, sub="silueta"))
    llanta = Superficie("neumatico", anillos, marcas, ciclo=True)

    cara = .86*s
    aros_rin = [aro(asiento*r, z*s) for r, z in
                ((0, -.86), (.93, -.86), (1., -.86), (1., .86), (.93, .86), (0, .86))]
    detalles = []
    for signo, lado in ((-1, "izq"), (1, "der")):
        x = signo*cara
        detalles.extend(curva(aro(asiento*r, x), f"rin_{lado}_{n}") for r, n in ((.92, "borde"), (.24, "cubo")))
        angulo = np.arange(24) * np.pi/12
        for k in range(5):
            theta = k * 2*np.pi/5
            r = asiento*(.59 + .23*np.cos(angulo))
            t = theta + .15*np.sin(angulo)
            puntos = np.column_stack((np.full(len(t), x), r*np.cos(t), r*np.sin(t)))
            detalles.append(curva(puntos, f"ranura_{lado}_{k}"))
    rin = Superficie("rin", aros_rin, detalles)
    return [llanta, rin], dict(ancho_mm=ancho*escala, diametro_rin_mm=diametro_rin*escala,
                               diametro_nominal_mm=2*radio*escala, pares_huellas=huellas)


def alcantarilla(p, escala):
    luz, exterior, diametro_tapa, alto, relieve = medidas_mm(
        p, "abertura diametro_marco diametro_tapa altura_marco alto_relieve", escala)
    if not luz < diametro_tapa < exterior or not .025 <= alto/exterior <= .25 or relieve > alto/4:
        raise ValueError("Deja un asiento interior para la tapa y un relieve bajo sobre el disco.")
    interior, borde, disco = luz/2, exterior/2, diametro_tapa/2
    holgura = min((borde-disco)/3, (disco-interior)/3)
    base_asiento = .52*alto
    superior = alto - min(relieve/3, holgura/2)
    aros_marco = [anillo(r, y) for r, y in (
        (interior, 0), (borde, 0), (borde, alto), (disco+holgura, alto),
        (disco+holgura, base_asiento), (interior, base_asiento))]
    marco = Superficie("marco", aros_marco, ciclo=True)
    aros_tapa = [anillo(r, y) for r, y in ((0, base_asiento), (disco, base_asiento), (disco, superior), (0, superior))]
    tapa = Superficie("tapa", aros_tapa, [curva(anillo(.24*disco, superior), "centro_tapa")])
    piezas = [marco, tapa]
    for i in range(8):
        theta = i*2*np.pi/8
        centro = [.61*disco*np.cos(theta), superior+relieve/2, .61*disco*np.sin(theta)]
        piezas.append(Caja(f"relieve_{i}", centro, [.37*disco, relieve, .105*disco], -np.degrees(theta)))
    return piezas, dict(abertura_mm=luz*escala, diametro_marco_mm=exterior*escala,
                        diametro_tapa_mm=diametro_tapa*escala, alto_relieve_mm=relieve*escala,
                        altura_marco_mm=alto*escala, barras_relieve=8)


def rectangulo_redondo(ancho, alto, radio, z):
    a = np.linspace(0, np.pi/2, 7)
    esquinas = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        theta = i*np.pi/2 + a
        esquinas.append(np.column_stack((sx*(ancho/2-radio) + radio*np.cos(theta),
                                         sy*(alto/2-radio) + radio*np.sin(theta), np.full(len(a), z))))
    return np.concatenate(esquinas)


def celular(p, escala):
    ancho, alto, grosor, esquina, margen, ancho_modulo, alto_modulo, resalte, radio_lente = medidas_mm(
        p, "ancho alto grosor radio_esquina margen_pantalla ancho_modulo alto_modulo "
           "resalte_camara radio_lente", escala)
    if (not margen < esquina < min(ancho, alto)/2 or grosor >= ancho/3
            or not 2.6*radio_lente < ancho_modulo < ancho*.7
            or not 4.6*radio_lente < alto_modulo < alto/2 or resalte >= grosor):
        raise ValueError("Revisa el espacio ocupado por el borde de la pantalla y por las dos lentes.")
    z = grosor/2
    chaflan = grosor*.20
    aros = [rectangulo_redondo(ancho-2*k, alto-2*k, esquina-k, f) for k, f in
            ((chaflan, -z), (0, -z+chaflan), (0, z-chaflan), (chaflan, z))]
    aros = [np.tile([0., 0., -z], (len(aros[0]), 1)), *aros, np.tile([0., 0., z], (len(aros[0]), 1))]
    if margen <= chaflan:
        raise ValueError("El margen de pantalla debe ser mayor que el bisel.")
    pantalla = rectangulo_redondo(ancho-2*margen, alto-2*margen, esquina-margen, -z)
    sensor = anillo(radio_lente*.36, -z, 28)[:, [0, 2, 1]] + [0, alto/2-2.6*margen, 0]
    cuerpo = Superficie("cuerpo", aros, [curva(pantalla, "pantalla"), curva(sensor, "camara_frontal")])

    radio_modulo = ancho_modulo*.22
    zx = z + resalte
    cx = -ancho/2 + ancho_modulo/2 + .10*ancho
    cy = alto/2 - alto_modulo/2 - .052*alto
    aros_modulo = [rectangulo_redondo(ancho_modulo, alto_modulo, radio_modulo, f) + [cx, cy, 0] for f in (z, zx)]
    aros_modulo = [np.tile([cx, cy, z], (28, 1)), *aros_modulo, np.tile([cx, cy, zx], (28, 1))]
    lentes = [curva(anillo(radio_lente*r, zx, 28)[:, [0, 2, 1]] + [cx, cy+signo*1.20*radio_lente, 0],
                    f"lente_{i}_{n}") for i, signo in enumerate((-1, 1)) for r, n in ((1, "borde"), (.69, "vidrio"))]
    modulo = Superficie("modulo", aros_modulo, lentes)
    return [cuerpo, modulo], dict(ancho_mm=ancho*escala, alto_mm=alto*escala, grosor_mm=grosor*escala,
                                  resalte_camara_mm=resalte*escala, lentes_traseras=2)


def construir(nombre, parametros, escala):
    return {"rueda": rueda, "alcantarilla": alcantarilla, "celular": celular}[nombre](parametros, escala)
