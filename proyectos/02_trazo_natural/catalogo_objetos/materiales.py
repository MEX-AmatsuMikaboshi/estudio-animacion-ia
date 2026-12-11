"""Construcciones 3D de cartón, mimbre y cuero para el catálogo."""
import numpy as np

from ensambles import Superficie, curva
from muebles_recamara import bloque
from trazo_tinta_digital import Peso


def trazo(puntos, nombre, escala, cerrado=False):
    return curva(np.asarray(puntos) / escala, nombre, cerrado, "curva")


def superficie(nombre, anillos, escala, detalles):
    return Superficie(nombre, [np.asarray(a) / escala for a in anillos], detalles)


def tapa(anillo, y):
    return np.tile([0., y, 0.], (len(anillo), 1))


def caja(p, escala, material=True, carga=False):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    descenso = p["descenso_bajo_carga"] if carga else 0.
    if not 0 <= descenso < .18 * h:
        raise ValueError("El descenso debe ser positivo y menor que el 18 % del alto.")
    niveles = np.array([0, .14, .38, .58, .77, .88, 1])
    alturas = niveles * (h - descenso)
    cede = descenso * np.array([0, 0, .13, -.19, .58, -.32, 0])
    anillos = [np.array([[-w/2, y, -d/2-inflexion], [w/2, y, -d/2-inflexion],
                         [w/2+inflexion*.55, y, d/2], [-w/2, y, d/2]])
               for y, inflexion in zip(alturas, cede, strict=True)]
    superior = h - descenso
    detalles = [trazo(anillos[i], f"junta_canto_{i}", escala, True) for i in (0, -1)]
    for i in range(4):
        detalles.append(trazo(np.stack(anillos)[:, i], f"junta_vertical_{i}", escala))
    if material:
        for x in (-18., 18.):
            guia_cinta = [[x, superior+.25, d/2], [x, superior+.25, -d/2-.25],
                          [x, superior-18, -d/2-.25-cede[-2]*18/(alturas[-1]-alturas[-2])]]
            detalles.append(trazo(guia_cinta, f"material_cinta_{x}", escala))
        detalles.append(trazo([[-w/2, superior+.2, 0], [-19., superior+.2, 0],
                               [19., superior+.2, 0], [w/2, superior+.2, 0]],
                              "junta_solapas", escala))
        for i, lado in enumerate((-1., 1.)):
            x = lado * np.arange(35, min(95, w*.35), 7)
            y = superior-4 + 1.9*np.sin(np.arange(len(x))*np.pi*.75)
            picos = np.column_stack((x, y, np.full_like(x, -d/2+cede[-2]*.19-.7)))
            detalles.append(trazo(picos, f"material_ondulado_{i}", escala))
        if carga:
            for i, (u0, u1, xmin, xmax) in enumerate(((.57, .77, -w*.46, w*.14),
                                                        (.83, .65, w*.18, w*.46),
                                                        (.43, .53, -w*.44, -w*.14))):
                u = np.linspace(0, 1, 17)
                f = u0+(u1-u0)*u+.038*np.sin(np.pi*u)
                detalles.append(trazo(np.column_stack((xmin+(xmax-xmin)*u, f*superior,
                                        -d/2-np.interp(f, niveles, cede)-.7)),
                                      f"material_pliegue_{i}", escala))
    piezas = [superficie("carton", [tapa(anillos[0], 0), *anillos, tapa(anillos[-1], superior)], escala, detalles)]
    if carga:
        ancho_libro, fondo_libro = .61*w, .68*d
        for nombre, disp, alto, retiro in (("tapa_inferior", 2, 4, 0), ("paginas", 15, 22, 3),
                                          ("tapa_superior", 28, 4, 0)):
            piezas.append(bloque(f"libro_{nombre}", [0, superior+disp, 6],
                                  [ancho_libro-retiro, alto, fondo_libro-retiro], 1, escala))
    return piezas, {"altura_mm": superior, "descenso_mm": descenso, "piso_mm": 0.}


def canasta(p, escala, material=True):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    niveles = np.array([0., .065, .17, .38, .67, .92, .97, 1.])
    perfil = np.array([.66, .71, .76, .84, .93, .989, 1.012, .997])

    def pared(t, u, retiro=0.):
        f = np.interp(u, niveles, perfil)
        onda = 1. + .014*np.sin(3*t+.8) + .008*np.cos(5*t-.7)
        x, z = f*onda * np.cos(t), f*onda * np.sin(t)
        return np.stack((x*(w/2-retiro), np.broadcast_to(u*h, np.shape(x)), z*(d/2-retiro)), axis=-1)

    t = np.arange(64)*2*np.pi/64
    exterior = [pared(t, u) for u in niveles]
    interior = [pared(t, u, 10.) for u in niveles[-1:1:-1]]
    detalles = [trazo(pared(t, u, r), f"junta_aro_{i}", escala, True)
                for i, (u, r) in enumerate(((.1, 0), (.947, -.3), (1., 3.), (.965, 11.)))]
    fondo = pared(t, niveles[2], 13.)+[0, .65, 0]
    detalles.append(trazo(fondo, "junta_fondo_interior", escala, True))
    if material:
        paso = 2*np.pi/18
        for fila, y in enumerate(np.linspace(.17, .89, 6)):
            for col in range(18):
                u = np.linspace(-.45, .44, 8)
                fase = (col+(fila % 2)*.5)*paso
                ang = fase+paso*u
                altura = y+.013*np.cos(np.pi*u)+.004*np.sin(ang*5+fila)
                detalles.append(trazo(pared(ang, altura, -1.5), f"material_mimbre_{fila}_{col}", escala))
                if col % 5 != 2:
                    detalles.append(trazo(pared(ang[1:-1], altura[1:-1]-.032, -1.2),
                                          f"material_mimbre_canto_{fila}_{col}", escala))
                vertical = np.linspace(y-.056, y+.035, 5)
                detalles.append(trazo(pared(fase-paso*.48+(vertical-y)*.33, vertical, -1.8),
                                      f"material_montante_{fila}_{col}", escala))
        for i in range(12):
            angulo = (i+np.linspace(-.34, .34, 7))*2*np.pi/12
            u = .83+.008*np.cos(angulo*3)
            detalles.append(trazo(pared(angulo, u, 12.2), f"material_fibra_interior_{i}", escala))
    anillos = [tapa(exterior[0], 0), *exterior, *interior, tapa(interior[-1], niveles[2]*h)]
    return [superficie("mimbre", anillos, escala, detalles)], {"profundidad_interior_mm": h*(1-niveles[2])}


def bolsa(p, escala, material=True):
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    t = np.arange(48)*2*np.pi/48
    niveles = np.array([0., .06, .18, .46, .73, .88, .96, 1.])
    ancho = np.array([.89, .96, 1., .999, .96, .88, .80, .73])
    fondo = np.array([.76, .94, .99, 1., .93, .75, .51, .21])

    def piel(t, u, holgura=0.):
        c, s = np.cos(t), np.sin(t)
        x = (w/2+holgura)*np.interp(u, niveles, ancho)*np.sign(c)*np.sqrt(abs(c))
        z = (d/2+holgura)*np.interp(u, niveles, fondo)*np.sign(s)*np.sqrt(abs(s))
        y = u*h + np.asarray(u)**2*9*(c*c-.48) + 3.5*np.asarray(u)*c
        return np.stack((x, y, z), axis=-1)

    aros = [piel(t, u) for u in niveles]
    detalles = [trazo(piel(t, u, 1.4), f"junta_bolsa_{i}", escala, True)
                for i, u in enumerate((.11, .885))]
    xz = np.linspace(-1.49, -1.64, 10)
    detalles.append(trazo(piel(xz, np.full(len(xz), .968), 1.4), "junta_cierre", escala))
    if material:
        for lado in (-1, 1):
            for i, angulo in enumerate(np.arange(.10, np.pi-.07, .128)):
                tacha = lado*np.linspace(angulo, angulo+.072, 4)
                detalles.append(trazo(piel(tacha, np.full(4, .845), 2.3), f"material_puntada_{lado}_{i}", escala))
            for i, (a, b, u0, u1) in enumerate(((.31, .95, .78, .61), (2.86, 2.22, .71, .52),
                                                (.53, 1.12, .31, .27), (2.6, 2.19, .36, .29))):
                s = np.linspace(0, 1, 16)
                ang = lado*(a+(b-a)*s)
                relieve = .045*np.sin(s*np.pi)
                altura = u0+(u1-u0)*s-relieve
                detalles.append(trazo(piel(ang, altura, 2.), f"material_arruga_{lado}_{i}", escala))
                detalles.append(trazo(piel(ang[2:-3], altura[2:-3]-.049, 2.),
                                      f"material_arruga_fina_{lado}_{i}", escala))
    cuerpo = superficie("cuero", [tapa(aros[0], 0), *aros, tapa(aros[-1], h-.6)], escala, detalles)
    asas = []
    for lado in (-1, 1):
        for i, centro in enumerate((1.22, np.pi-1.22)):
            borde = lado * np.array([centro-.06, centro-.055, centro-.04, centro,
                                     centro+.04, centro+.055, centro+.06])
            altura = np.array([.82, .745, .722, .71, .722, .745, .82])
            detalles.append(trazo(piel(borde, altura, 1.5), f"junta_anclaje_{lado}_{i}", escala))
    for lado in (-1, 1):
        u = np.linspace(0., np.pi, 26)
        c = np.column_stack((.27*w*np.cos(u), .76*h+.52*h*np.sin(u), np.full_like(u, lado*d*.39)))
        normal = np.column_stack((.52*h*np.cos(u), .27*w*np.sin(u), np.zeros_like(u)))
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        t_asas = np.arange(10)*2*np.pi/10
        aros_asa = c[:, None, :] + normal[:, None, :]*7*np.cos(t_asas)[None, :, None] + \
            np.array([0., 0., 3.2])*np.sin(t_asas)[None, :, None]
        cierres = [np.repeat(c[j][None, :], len(t_asas), axis=0) for j in (0, -1)]
        asas.append(superficie(f"asa_{lado}", [cierres[0], *aros_asa, cierres[1]], escala, []))
    return [cuerpo, *asas], {"asas": len(asas), "alto_nominal_cuerpo_mm": h}


CONSTRUCTORES = {"caja_carton": caja, "canasta_mimbre": canasta, "bolsa_cuero": bolsa}


def construir(guion, escala):
    p = guion["parametros"]
    if not all(np.isfinite(p[k]) and 0 < p[k]/escala <= 10 for k in ("ancho", "fondo", "alto")):
        raise ValueError("Las medidas del objeto deben ser positivas.")
    return CONSTRUCTORES[guion["id"]](p, escala)


def peso(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if etiqueta.startswith(("material_", "junta_")):
        grueso = 1.45 if etiqueta.startswith("material_arruga_") and "_fina_" not in etiqueta else 1.0
        detalle = not etiqueta.startswith("junta_canto_")
        return Peso(grueso, detalle, .22)
    return Peso(2.2, False, .29)
