"""Construye muebles de recámara en milímetros y mide sus ensambles."""
import numpy as np

from construir_cocina import caja, limites
from ensambles import Superficie, anillo, curva, giro_y
from geometria_volumen import caja_redonda


def bloque(nombre, centro, tamaño, radio, escala, guias=(), giro=0):
    return caja_redonda(caja(nombre, centro, tamaño, escala, giro), radio, escala, guias)


def perfil(nombre, puntos, escala, marcas=(), ciclo=False):
    aros = [anillo(r, h, 36)/escala for r, h in puntos]
    return Superficie(nombre, aros, [curva(aros[i], etiqueta) for i, etiqueta in marcas], ciclo=ciclo)


def cama(p, escala):
    w, d, h = (p[k] for k in ("ancho", "largo", "alto_cabecera"))
    wm, dm, tm = (p[k] for k in ("ancho_colchon", "largo_colchon", "grosor_colchon"))
    nivel, grosor, cabecera = p["apoyo_colchon"], 106., 54.
    pw, pd, ph = p["almohada"]
    if not (wm+34 < w and dm+cabecera < d and nivel > 156 and tm > 45 and h > nivel+tm+ph
            and 2*pw+40 < wm and 180 < pd < dm*.35 and 55 <= ph < 170):
        raise ValueError("Las partes de la cama deben caber en la base.")
    poner = lambda n, c, t, r, g=(): bloque(f"cama_{n}", c, t, r, escala, g)
    base = poner("base", [0, nivel-grosor/2, -cabecera/2], [w, grosor, d-cabecera], 13)
    respaldo = poner("cabecera", [0, (h-100)/2+100, d/2-cabecera/2], [w, h-100, cabecera], 18)
    alto_pata = nivel-grosor
    patas = [poner(f"pata_{i}", [x, alto_pata/2, z], [70, alto_pata, 70], 10)
             for i, (x, z) in enumerate(((-w/2+63, -d/2+90), (w/2-63, -d/2+90),
                                         (-w/2+63, d/2-99), (w/2-63, d/2-99)), 1)]
    z_colchon = -cabecera/2
    colchon = poner("colchon", [0, nivel+tm/2, z_colchon], [wm, tm, dm], 31)
    top = nivel+tm
    l_sabana, t_sabana = dm*.65, 47.
    z_sabana = z_colchon-(dm-l_sabana)/2+27
    borde = z_sabana+l_sabana/2-126
    sx = np.linspace(-wm*.42, wm*.42, 49)
    junta = curva(np.column_stack((sx, np.full_like(sx, top+t_sabana),
                                   borde+22*np.sin(2*np.pi*sx/wm)))/escala,
                  "junta_doblez_sabana", False)
    u = np.linspace(0, 1, 26)
    pliegues = [curva(np.column_stack((s*wm*(.41-.14*u), np.full_like(u, top+t_sabana),
                                      borde-115-168*u+34*u**2))/escala,
                     f"junta_pliegue_{s}", False) for s in (-1, 1)]
    sabana = poner("sabana", [0, top+t_sabana/2, z_sabana], [wm+25, t_sabana, l_sabana], 19, [junta, *pliegues])
    z_almohada = z_colchon+dm/2-pd/2-65
    almohadas = [poner(f"almohada_{i}", [x, top+ph/2, z_almohada], [pw, ph, pd], 48)
                 for i, x in enumerate((-pw/2-19, pw/2+19), 1)]
    hueco = z_almohada-pd/2 - (z_sabana+l_sabana/2)
    if hueco < 10:
        raise ValueError("La sábana debe dejar sitio para las almohadas.")
    apoyo = {n: float(abs(limites([pieza], escala)[0, 1] - receptor))
             for n, pieza, receptor in [("colchon/base", colchon, nivel), ("sabana/colchon", sabana, top),
                                        *[(f"almohada_{i}/colchon", a, top)
                                          for i, a in enumerate(almohadas, 1)],
                                        *[(f"pata_{i}/piso", a, 0) for i, a in enumerate(patas, 1)]]}
    return [base, respaldo, *patas, colchon, sabana, *almohadas], dict(
        apoyos_mm=apoyo, hueco_sabana_almohada_mm=hueco)


def buro(p, escala):
    w, d, h, apertura = (p[k] for k in ("ancho", "fondo", "alto", "apertura_cajon_mm"))
    e, claro = 20., 6.
    frente, fondo = -d/2, d/2
    nivel = h*.63
    ancho_cajon, largo_cajon, altura_cajon = w-2*(e+claro), d-2*e-18, h-e-nivel-2*claro
    if min(w, d, h) < 280 or not 0 <= apertura <= min(240., largo_cajon*.65):
        raise ValueError("El recorrido del cajón debe conservar el solape con sus guías.")
    poner = lambda n, c, t, r: bloque(f"buro_{n}", c, t, r, escala)
    fijas = [poner(f"costado_{i}", [s*(w-e)/2, (h-e)/2, 0], [e, h-e, d], 4) for i, s in enumerate((-1, 1))]
    fijas += [poner("cubierta", [0, h-e/2, 0], [w, e, d], 6),
              poner("trasera", [0, (h-e)/2, fondo-e/2], [w-2*e, h-e, e], 3),
              poner("repisa", [0, 88, 0], [w-2*e, e, d-2*e], 4),
              poner("travesaño", [0, nivel-e/2, 0], [w-2*e, e, d-2*e], 4)]
    zf = frente+e-apertura
    y = nivel+claro+altura_cajon/2
    cajon = [poner("cajon_frente", [0, y, frente-e/2-apertura], [w-2*(e+3), altura_cajon+4, e], 5),
             poner("cajon_tirador", [0, y+13, frente-e-7-apertura], [122, 14, 14], 4),
             poner("cajon_fondo", [0, nivel+claro+5, zf+largo_cajon/2], [ancho_cajon, 10, largo_cajon], 3)]
    cajon += [poner(f"cajon_lado_{i}", [s*(ancho_cajon/2-5), y+5, zf+largo_cajon/2],
                    [10, altura_cajon-10, largo_cajon], 3) for i, s in enumerate((-1, 1))]
    cajon += [poner("cajon_trasera", [0, y+5, zf+largo_cajon-5],
                    [ancho_cajon-20, altura_cajon-10, 10], 3),
              poner("cajon_interior_frente", [0, y, zf/2+(frente-apertura)/2],
                    [ancho_cajon-20, altura_cajon-10, e], 3)]
    cotas = limites(cajon[2:], escala)
    holguras = dict(lateral=float(w/2-e-max(abs(cotas[:, 0]))),
                    arriba=float(h-e-cotas[1, 1]), abajo=float(cotas[0, 1]-nivel),
                    posterior=float(fondo-e-cotas[1, 2]-apertura),
                    solape_guia=float(min(d-e, zf+largo_cajon-frente)))
    if min(holguras.values()) <= 0:
        raise ValueError(f"Hay interferencia en el recorrido del cajón: {holguras}.")
    return fijas+cajon, dict(apertura_mm=apertura, holguras_recorrido_mm=holguras,
                            apoyo_mm=float(limites(fijas, escala)[0, 1]))


def lampara_buro(p, escala):
    h, ds, db = (p[k] for k in ("alto", "diametro_pantalla", "diametro_base"))
    R, r = ds/2, db/2
    y = h*.64
    if not (h >= 250 and 55 <= r <= R*.94 and R < h*.50):
        raise ValueError("Revisa el alto de la lámpara y sus diámetros.")
    base = perfil("lampara_base", [(0, 0), (r-6, 0), (r, 6), (r, 12), (r-8, 26), (0, 26)],
                  escala, [(2, "aro_base")])
    soporte = perfil("lampara_soporte", [(0, 26), (19, 26), (18, 52), (12, 86), (12, y+21),
                                         (22, y+29), (23, y+63), (0, y+63)], escala)
    pantalla = perfil("lampara_pantalla", [(R-2, y), (R, y+4), (R*.65, h-4), (R*.64, h),
                                           (R*.64-4, h), (R*.65-4, h-4), (R-4, y+4), (R-6, y)],
                       escala, [(0, "aro_inferior"), (4, "aro_superior")], ciclo=True)
    foco = perfil("lampara_foco", [(0, y+63), (20, y+63), (31, y+83), (35, y+103),
                                   (24, y+125), (0, y+137)], escala)
    # Tres radios sostienen la pantalla cerca del borde inferior.
    yc = y+48
    radio_interior = (R-4)+(R*.65-R)*(yc-y)/(h-y)
    radios = [bloque(f"lampara_varilla_{i}",
                     np.array([radio_interior*.51, yc, 0.]) @ giro_y(a).T,
                     [radio_interior*.98, 5, 5], 1.2, escala, giro=a) for i, a in enumerate((0, 120, 240))]
    if y+137 > h or radio_interior < 45:
        raise ValueError("El foco y sus soportes deben caber en la pantalla.")
    return [base, soporte, pantalla, foco, *radios], dict(altura_mm=h, base_mm=db, pantalla_mm=ds,
                                                        apoyo_mm=float(base.vertices[:, 1].min()*escala))


def ropero(p, escala):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    aperturas = p["aperturas_grados"]
    e, espesor = 20., 18.
    if len(aperturas) != 2 or min(w, d) < 360 or h < 950 or not all(0 <= a <= 86 for a in aperturas):
        raise ValueError("Revisa las medidas del ropero y sus dos ángulos de 0° a 86°.")
    f = -d/2
    poner = lambda n, c, t, r, giro=0: bloque(f"ropero_{n}", c, t, r, escala, giro=giro)
    fijas = [poner(f"costado_{i}", [s*(w-e)/2, h/2, 0], [e, h, d], 5) for i, s in enumerate((-1, 1))]
    fijas += [poner("dorso", [0, h/2, d/2-e/2], [w-2*e, h, e], 3),
              poner("tapa", [0, h-e/2, 0], [w-2*e, e, d], 4),
              poner("piso", [0, 83, 0], [w-2*e, e, d-2*e], 4),
              poner("entrepaño", [0, h*.72, 0], [w-2*e, e, d-2*e], 4),
              poner("barra", [0, h*.64, 20], [w-2*e, 24, 24], 9)]
    ancho_hoja = w/2-10
    hojas = []
    for i, (s, a) in enumerate(zip((-1, 1), aperturas, strict=True)):
        eje = np.array([s*(w/2-3), 0., f-2.])
        giro = -s*a
        rot = giro_y(giro)
        centro = np.array([-s*ancho_hoja/2, h/2, -espesor/2]) @ rot.T + eje
        asa = np.array([-s*(ancho_hoja-45), h*.54, -espesor-9]) @ rot.T + eje
        hojas += [poner(f"puerta_{i}", centro, [ancho_hoja, h-12, espesor], 6, giro),
                  poner(f"tirador_{i}", asa, [15, 118, 18], 5, giro)]
    # Toda la hoja queda delante del eje en el barrido. La diagonal acota el alcance hasta la otra hoja.
    holgura = 2*(w/2-3-np.hypot(ancho_hoja, espesor))
    if holgura <= 0:
        raise ValueError("Las dos puertas pueden chocar durante el giro.")
    return fijas+hojas, dict(aperturas_grados=aperturas, holgura_entre_hojas_mm=float(holgura),
                            holgura_carcasa_mm=2., apoyo_mm=float(limites(fijas, escala)[0, 1]))


CONSTRUCTORES = {"cama": cama, "buro": buro, "lampara_buro": lampara_buro, "ropero": ropero}


def construir(guion, escala):
    if guion["id"] == "vela":
        from vela.modelo import construir as construir_vela
        return construir_vela(guion["parametros"], escala)
    return CONSTRUCTORES[guion["id"]](guion["parametros"], escala)
