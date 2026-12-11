"""Construcciones 3D y detalles de materiales de los útiles de T80, en milímetros."""
import numpy as np
from scipy.interpolate import PchipInterpolator

from materiales import superficie, trazo
from muebles_recamara import bloque
from trazo_tinta_digital import Peso


def vuelta(lados):
    return np.arange(lados) * (2 * np.pi / lados)


def curva_cuadrada(angulo, exponente):
    c, s = np.cos(angulo), np.sin(angulo)
    return np.sign(c)*abs(c)**exponente, np.sign(s)*abs(s)**exponente


def cerrar(anillos, inicio, fin):
    return [np.tile(inicio, (len(anillos[0]), 1)), *anillos,
            np.tile(fin, (len(anillos[-1]), 1))]


def coser(guias, piel, posiciones, paso, escala, nombre):
    for i, punto in enumerate(posiciones):
        guias.append(trazo(piel(np.linspace(punto, punto+paso, 4)), f"puntada_{nombre}_{i}", escala))


def cierre(guias, piel, inicio, fin, escala, nombre, dientes):
    for lado in (-1, 1):
        guias.append(trazo(piel(np.linspace(inicio, fin, 44), lado), f"cierre_{nombre}_{lado}", escala))
    for i, t in enumerate(np.linspace(inicio, fin, dientes)[1:-1]):
        guias.append(trazo(piel(np.full(3, t), np.linspace(-.65, .65, 3)),
                           f"diente_{nombre}_{i}", escala))


def cinta(nombre, puntos, eje, semiancho, espesor, escala):
    t = np.linspace(0, 1, len(puntos))
    curva = PchipInterpolator(t, puntos, axis=0)
    centro = curva(np.linspace(0, 1, 22))
    tangente = np.gradient(centro, axis=0)
    normal = np.cross(tangente, eje)
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    c, s = curva_cuadrada(vuelta(12), .55)
    anillos = centro[:, None, :] + np.outer(c*semiancho, eje) + normal[:, None, :]*(s*espesor)[None, :, None]
    return superficie(nombre, cerrar(list(anillos), centro[0], centro[-1]), escala, [])


def mochila(p, escala):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    hundimiento = p["hundimiento"]
    if not 0 < hundimiento < .24*d:
        raise ValueError("El hundimiento de la mochila debe ser menor que el 24 % del fondo.")
    niveles = np.array([0, .025, .07, .14, .23, .34, .45, .53, .61, .69, .76, .83, .89, .94, .98, 1.])
    ancho = PchipInterpolator(niveles, [.83, .94, .99, 1, 1, .99, .97, .96, .94, .926, .91, .885, .84, .75, .59, .40])
    fondo = PchipInterpolator(niveles, [.77, .89, .97, .996, 1, 1, .98, .94, .91, .89, .86, .84, .78, .66, .52, .35])

    def piel(t, y, relieve=0., vacia=True):
        t, y = np.broadcast_arrays(t, y)
        c, s = curva_cuadrada(t, .63)
        x = (w/2*ancho(y)+relieve)*c + .022*w*y*y
        z = (d/2*fondo(y)+relieve)*s
        if vacia:
            z -= hundimiento*np.exp(-((t-1.35)/.49)**2-((y-.66)/.16)**2)
        altura = h*y + s*c*8*y*y
        return np.stack([x, altura, z], axis=-1)

    angulos = vuelta(56)
    aros = [piel(angulos, y) for y in np.unique(np.r_[niveles, np.linspace(0, 1, 28)])]
    guias = [trazo(piel(angulos, .095, 2.2), "costura_base", escala, True)]
    def zipper(t, lado):
        arco = np.maximum(0, np.sin(np.pi*(t-.42)/2.30))
        return piel(t, .32 + .565*arco**.65 + .010*lado, 2.35)

    cierre(guias, zipper, .42, 2.72, escala, "mochila", 36)
    tirador = np.array([[.64, .68], [.61, .625], [.64, .603], [.68, .626], [.645, .674]])
    guias.append(trazo(piel(tirador[:, 0], tirador[:, 1], 3.), "tirador_mochila", escala, True))
    coser(guias, lambda t: piel(t, .112, 2.4), np.arange(.45, 2.73, .14), .075, escala, "base")
    coser(guias, lambda t: zipper(t, 2.3), np.arange(.81, 2.42, .115), .067, escala, "superior")
    for i, (a, b, ya, yb, curvatura) in enumerate(((.67, 1.37, .59, .57, .046),
                                                      (2.48, 1.71, .57, .60, .047),
                                                      (1.65, 1.28, .54, .48, .018),
                                                      (2.64, 2.80, .38, .19, -.024),
                                                      (.30, .43, .46, .37, .017))):
        u = np.linspace(0, 1, 20)
        t = a+(b-a)*u
        y = ya+(yb-ya)*u-curvatura*np.sin(np.pi*u)
        guias.append(trazo(piel(t, y, 2.1), f"pliegue_{i}", escala))
        if i < 2:
            guias.append(trazo(piel(t[4:-4], y[4:-4]-.018, 2.1), f"pliegue_fino_{i}", escala))
    cuerpo = superficie("mochila_lona", cerrar(aros, (0, 0, 0), (.022*w, h, 0)), escala, guias)

    centro = np.array([-.023*w, .264*h, .68*d])

    def cara(x, y, extra=0.):
        x, y = np.broadcast_arrays(x, y)
        return centro + np.stack([w*x, h*y, d*(-.26*x*x-.64*y*y)+extra], axis=-1)

    c, s = curva_cuadrada(vuelta(48), .43)
    aros = [centro + np.column_stack([w*c*ax, h*s*ay, np.full(48, z*d)])
            for ax, ay, z in ((.35, .154, -.34), (.405, .185, -.19), (.402, .179, -.11),
                              (.376, .158, -.041), (.338, .131, -.010), (.252, .091, 0))]
    costura = aros[2].copy()
    costura[:, 2] += 2
    guias = [trazo(costura, "costura_bolsillo", escala, True)]
    zip_bolsillo = lambda x, lado: cara(x, .086+.013*(1-(x/.31)**2)+.007*lado, 2.)
    cierre(guias, zip_bolsillo, -.31, .31, escala, "bolsillo", 24)
    coser(guias, lambda x: cara(x, -.082+.018*(x/.30)**2, 1.9),
          np.linspace(-.27, .235, 13), .023, escala, "bolsillo")
    guias.append(trazo(cara([-.31, -.34, -.318, -.285], [.093, .034, .016, .086], 2.5),
                       "tirador_bolsillo", escala, True))
    bolsillo = superficie("mochila_bolsillo", cerrar(aros, centro+[0, 0, -.35*d], centro), escala, guias)

    tirantes = [cinta(f"tirante_{lado}", [(lado*w*x, h*y, -d*z) for x, y, z in
                 ((.14, .876, .35), (.17, .81, .66), (.235, .70, .78), (.275, .54, .81),
                  (.297, .35, .74), (.30, .19, .61), (.33, .103, .38))],
                 np.array([1, 0, 0]), .054*w, 3.1, escala) for lado in (-1, 1)]
    asa = cinta("mochila_asa", [(x*w, y*h, -.29*d) for x, y in
                ((-.118, .957), (-.102, 1.055), (-.047, 1.09), (.044, 1.085), (.097, 1.044), (.108, .96))],
                np.array([0, 0, 1]), 7.2, 3.1, escala)
    theta, y = np.meshgrid(vuelta(720), np.linspace(.4, .86, 93))
    diferencia = piel(theta, y, vacia=False)[..., 2]-piel(theta, y)[..., 2]
    return [cuerpo, bolsillo, *tirantes, asa], {"hundimiento_maximo_mm": float(diferencia.max()), "tirantes": 2}


def botella(p, escala):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    abolladura = p["abolladura"]
    if not 0 < abolladura < .15*min(w, d):
        raise ValueError("La abolladura debe ser menor que el 15 % del diámetro nominal.")
    perfil = np.array([(0, .73), (.012, .88), (.026, .975), (.052, 1), (.13, 1), (.17, .98),
                       (.213, .963), (.266, .986), (.34, .996), (.42, .995), (.50, .989),
                       (.57, .98), (.64, .976), (.701, .961), (.75, .926), (.795, .828),
                       (.827, .70), (.860, .52), (.891, .435), (.912, .403), (.94, .398)])
    def piel(t, y, relieve=0., abollada=True):
        t, y = np.broadcast_arrays(t, y)
        radio = np.interp(y, *perfil.T)
        diferencia = np.arctan2(np.sin(t-1.13), np.cos(t-1.13))
        golpe = abolladura*np.exp(-(diferencia/.63)**2-((y-.51)/.12)**2) if abollada else 0
        nervios = sum(.75*np.exp(-((y-centro)/.009)**2) for centro in (.143, .194, .39, .612, .671))
        return np.stack([np.cos(t)*(w/2*radio-golpe-nervios+relieve), y*h,
                         np.sin(t)*(d/2*radio-golpe-nervios+relieve)], axis=-1)

    a = vuelta(56)
    niveles = np.unique(np.r_[perfil[:, 0], np.arange(.18, .74, .022),
                              [c+delta for c in (.143, .194, .39, .612, .671) for delta in (-.008, 0, .008)]])
    aros = [piel(a, y) for y in niveles]
    guias = [trazo(piel(a, y, .72), f"canto_botella_{i}", escala, True)
             for i, y in enumerate((.036, .057, .143, .194, .392, .612, .671, .905, .925))]
    for i, (t, ini, fin, giro) in enumerate(((2.36, .68, .777, -.31), (2.48, .62, .67, -.10),
                                             (.55, .719, .809, .17), (1.28, .432, .546, -.34),
                                             (1.40, .456, .534, -.17), (4.19, .695, .783, .18))):
        u = np.linspace(0, 1, 17)
        guias.append(trazo(piel(t+giro*u+.038*np.sin(np.pi*u), ini+(fin-ini)*u, .72),
                           f"brillo_botella_{i}", escala))
    t = np.linspace(.60, 1.43, 25)
    y = .582-.042*np.exp(-((t-1.13)/.23)**2)
    guias.append(trazo(piel(t, y, .85), "pliegue_plastico", escala))
    cuerpo = superficie("botella_pet", cerrar(aros, (0, 0, 0), (0, .94*h, 0)), escala, guias)

    def tapa(t, y, r):
        t, y = np.broadcast_arrays(t, y)
        return np.stack([r*w/2*np.cos(t), y*h, r*d/2*np.sin(t)], axis=-1)

    aros = [tapa(a, y, r) for y, r in ((.917, .42), (.923, .48), (.943, .49), (.986, .49), (1, .446))]
    guias = [trazo(tapa(a, y, r), f"canto_tapa_{i}", escala, True)
             for i, (y, r) in enumerate(((.929, .49), (.946, .507), (.987, .485)))]
    for i, t in enumerate(vuelta(34)):
        guias.append(trazo(tapa(t, np.linspace(.951, .982, 5), .512), f"estria_tapon_{i}", escala))
    tapon = superficie("botella_tapon", cerrar(aros, (0, .917*h, 0), (0, h, 0)), escala, guias)
    radio = np.linalg.norm(piel(1.13, .51) - piel(1.13, .51, abollada=False))
    return [cuerpo, tapon], {"abolladura_radial_maxima_mm": float(radio)}


def lonchera(p, escala):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    a = vuelta(72)

    def aro(t, y, x, z):
        c, s = curva_cuadrada(t, .34)
        return np.stack([x*w/2*c, np.full_like(c, y*h), z*d/2*s], axis=-1)

    base = [aro(a, y, x, z) for y, x, z in ((0, .79, .75), (.032, .85, .81), (.117, .88, .87),
                                            (.72, .96, .94), (.816, .98, .97))]
    guias = [trazo(aro(a, .107, .889, .878), "canto_base", escala, True)]
    for lado in (-1, 1):
        centro = lado*np.pi/2
        for i, (ini, fin, nivel) in enumerate(((-.52, -.31, .66), (-.48, -.38, .60), (.33, .51, .69))):
            guias.append(trazo(aro(np.linspace(centro+ini, centro+fin, 20), nivel, .97, .958),
                               f"brillo_lunch_{lado}_{i}", escala))
    cubeta = superficie("lonchera_cuerpo", cerrar(base, (0, 0, 0), (0, .816*h, 0)), escala, guias)
    anillos = [aro(a, y, x, z) for y, x, z in ((.783, .969, .962), (.812, 1, 1), (.935, 1, 1),
                                              (.981, .971, .97), (1, .90, .87), (1, .834, .795),
                                              (.964, .79, .746))]
    guias = [trazo(aro(a, y, x, z), f"canto_tapa_{i}", escala, True)
             for i, (y, x, z) in enumerate(((.846, 1.012, 1.012), (1.005, .837, .799)))]
    guias.extend(trazo(aro(np.linspace(a0, a1, 20), 1.014, .884, .843), f"brillo_tapa_{i}", escala)
                 for i, (a0, a1) in enumerate(((.59, 1.21), (2.10, 2.49), (3.53, 4.30))))
    tapa = superficie("lonchera_tapa", cerrar(anillos, (0, .783*h, 0), (0, .964*h, 0)), escala, guias)

    broches = []
    for lado in (-1, 1):
        z = lado*.503*d
        borde = [(w*x, y*h, z+lado*.048*d) for x, y in
                 ((-.135, .77), (-.117, .69), (-.078, .668), (.079, .668), (.118, .69), (.136, .77))]
        detalle = trazo(borde, f"encastre_broche_{lado}", escala)
        broches.append(bloque(f"broche_{lado}", (0, .73*h, z), (.34*w, .315*h, .098*d),
                              min(.028*w, .05*h, .04*d), escala, [detalle]))
    return [cubeta, tapa, *broches], {"broches": len(broches), "canto_vertical_tapa_mm": .123*h}


def estuche(p, escala):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    niveles = np.array([-1, -.982, -.945, -.878, -.73, -.53, -.25, 0, .25, .53, .73, .878, .945, .982, 1])
    seccion = np.array([.73, .827, .952, .992, 1, .99, .977, .953, .967, .992, 1, .991, .925, .81, .71])
    forma = PchipInterpolator(niveles, seccion)

    def piel(x, t, relieve=0):
        x, t = np.broadcast_arrays(x, t)
        c, s = curva_cuadrada(t, .74)
        ancho = forma(x)
        y = h/2+(h/2*ancho+relieve)*c-.069*h*(1-x*x)*np.maximum(0, c)**2
        z = (d/2*ancho+relieve)*s + .018*d*x*(1-x*x)
        return np.stack([x*w/2, y, z], axis=-1)

    a = vuelta(48)
    aros = [piel(x, a) for x in niveles]
    guias = [trazo(piel(pos, a, 1.1), f"costura_extremo_{i}", escala, True)
             for i, pos in enumerate((-.907, .907))]
    closure = lambda x, lado: piel(x, .09+.095*np.sin(np.pi*x)+.066*lado, 1.1)
    cierre(guias, closure, -.967, .965, escala, "estuche", 46)
    coser(guias, lambda x: piel(x, .48+.095*np.sin(np.pi*x), 1.2),
          np.arange(-.88, .86, .085), .047, escala, "estuche")
    guias.append(trazo(piel([-.765, -.83, -.903, -.901, -.831, -.764],
                            [.058, .13, .122, -.025, -.03, .021], 2.35), "tirador_estuche", escala, True))
    for i, (x0, x1, t0, t1) in enumerate(((-.80, -.49, 1.19, 1.39), (-.72, -.54, 1.34, 1.54),
                                            (.83, .56, 1.03, 1.45), (.84, .64, -1.17, -1.40))):
        u = np.linspace(0, 1, 16)
        guias.append(trazo(piel(x0+(x1-x0)*u, t0+(t1-t0)*u+.085*np.sin(np.pi*u), 1.25),
                           f"pliegue_{i}", escala))
    cuerpo = superficie("estuche_tela", cerrar(aros, (-w/2, h/2, 0), (w/2, h/2, 0)), escala, guias)
    return [cuerpo], {"depresion_central_por_forma_mm": float(piel(.73, 0)[1]-piel(0., 0)[1])}


CONSTRUCTORES = {"mochila_lona": mochila, "botella_agua_pet": botella, "lonchera": lonchera,
                 "estuche_lapices": estuche}


def construir(guion, escala):
    p = guion["parametros"]
    if not all(np.isfinite(valor) and 0 < valor <= 5000 for valor in p.values()):
        raise ValueError("Las medidas deben ser positivas y expresarse en milímetros.")
    piezas, medidas = CONSTRUCTORES[guion["id"]](p, escala)
    vertices = np.vstack([parte.vertices for parte in piezas])*escala
    return piezas, dict(parametros_mm=p, limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()], **medidas)


def peso(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith("silueta"):
        return Peso(2.24 if nombre in ("mochila_lona", "estuche_tela") else 1.88, False, .31)
    if guia.startswith(("brillo", "puntada", "diente", "estria")):
        return Peso(.72 if guia.startswith("brillo") else .91, True, .37)
    if guia.startswith(("cierre", "tirador", "costura")):
        return Peso(1.18, True, .25)
    if guia.startswith("pliegue"):
        return Peso(.83 if guia.startswith("pliegue_fino") else 1.25, True, .42)
    return Peso(1.03, True, .28)
