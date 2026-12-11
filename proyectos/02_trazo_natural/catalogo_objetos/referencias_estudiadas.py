"""Objetos del catálogo sacados de la reconstrucción 3D de dibujos de referencia.

Las medidas salen de `estudio_referencias/reconstruccion_v1/<id>/modelo.json`. La ficha de cada
entrada dice cuáles se midieron en el dibujo, cuáles son suposiciones y cuáles se decidieron aquí.
Todo va en milímetros. El frente de los muebles mira a −Z y el asa de las tazas a +X.
Se dibujan con la línea digital v2 (cantos redondeados) y la mano del catálogo.
"""
import numpy as np

import vistas_recamara  # noqa: F401  (deja listas las rutas de la línea v2)
from ensambles import Superficie, anillo, curva
from geometria import Malla as MallaIndexada
from geometria_volumen import malla_con_guia
from profundidad import Guia
from trazo_tinta_digital import Peso


# ---------------------------------------------------------------------------
# Piezas
# ---------------------------------------------------------------------------
def barra(nombre, alturas, centros, escalas, mitad_xz, radio, escala, detalles=()):
    """Pieza de cantos redondeados que sigue una línea quebrada.

    `alturas` son niveles y (crecientes). En cada nivel se fija el centro (x, z) de la sección y cuánto
    se escala. Entre niveles todo se interpola. Las tapas de arriba y abajo quedan horizontales: así las
    patas pisan parejo aunque se abran y los postes inclinados se cortan a nivel.
    """
    alturas = np.asarray(alturas, dtype=float)
    centros = np.asarray(centros, dtype=float)
    escalas = np.asarray(escalas, dtype=float)
    medio = (alturas[0]+alturas[-1])/2
    mitad = np.array([mitad_xz[0], (alturas[-1]-alturas[0])/2, mitad_xz[1]], dtype=float)
    r = float(radio)
    if not 0 < r < mitad.min() or np.any(np.diff(alturas) <= 0) or np.any(escalas <= 0):
        raise ValueError(f"Medidas inválidas para {nombre}.")
    nucleo = mitad-r
    grilla = [np.r_[-m, -n-.5*r, -n, n, n+.5*r, m] for m, n in zip(mitad, nucleo, strict=True)]
    cortes = alturas[1:-1]-medio
    grilla[1] = np.unique(np.r_[grilla[1], cortes[np.abs(cortes) < nucleo[1]-1e-6]])
    vertices, caras, registro = [], [], {}
    for eje in range(3):
        i, j = (eje+1) % 3, (eje+2) % 3
        for lado, val in ((-1, -mitad[eje]), (1, mitad[eje])):
            indice = np.zeros((len(grilla[i]), len(grilla[j])), dtype=int)
            for a, x in enumerate(grilla[i]):
                for b, y in enumerate(grilla[j]):
                    p = np.zeros(3)
                    p[eje], p[i], p[j] = val, x, y
                    clave = tuple(p)
                    if clave not in registro:
                        base = np.clip(p, -nucleo, nucleo)
                        delta = p-base
                        registro[clave] = len(vertices)
                        vertices.append(base+r*delta/np.linalg.norm(delta))
                    indice[a, b] = registro[clave]
            for a in range(len(grilla[i])-1):
                for b in range(len(grilla[j])-1):
                    a0, a1, a2, a3 = indice[a, b], indice[a+1, b], indice[a+1, b+1], indice[a, b+1]
                    tira = ((a0, a1, a2), (a0, a2, a3))
                    caras.extend(tira if lado > 0 else (t[::-1] for t in tira))
    local = np.asarray(vertices)
    y = local[:, 1]+medio
    s = np.interp(y, alturas, escalas)
    mundo = np.column_stack((np.interp(y, alturas, centros[:, 0])+local[:, 0]*s, y,
                             np.interp(y, alturas, centros[:, 1])+local[:, 2]*s))
    malla = MallaIndexada(mundo/escala, np.asarray(caras))
    pieza = malla_con_guia(nombre, malla.vertices, malla.caras)
    borde = pieza.guias
    pieza.guias = lambda vista: [*borde(vista), *detalles]
    return pieza


def recta(nombre, abajo, arriba, mitad_xz, radio, escala, detalles=(), adelgaza=1.0):
    """Barra entre dos centros (x, y, z): el de abajo y el de arriba."""
    (x0, y0, z0), (x1, y1, z1) = abajo, arriba
    return barra(nombre, [y0, y1], [(x0, z0), (x1, z1)], [adelgaza, 1.0], mitad_xz, radio, escala, detalles)


def marca(escala, nombre, puntos, cerrada=False):
    return curva(np.asarray(puntos, dtype=float)/escala, nombre, cerrada, "arista")


def vetas_planas(prefijo, x0, x1, y, z0, z1, escala, filas, semilla):
    """Vetas de madera sobre una cara horizontal: líneas largas, un poco onduladas, que no llegan a la orilla."""
    rng = np.random.default_rng(semilla)
    u = np.linspace(0, 1, 19)
    for i, (fila, inicio, largo) in enumerate(filas):
        x = x0+(x1-x0)*(inicio+largo*u)
        z = z0+(z1-z0)*fila+(z1-z0)*.012*np.sin(rng.uniform(0, 6)+5*u)+(z1-z0)*.006*u*u
        yield marca(escala, f"veta_{prefijo}_{i}", np.column_stack([x, np.full_like(x, y+.25), z]))


# ---------------------------------------------------------------------------
# Silla de comedor rústica de respaldo alto e inclinado (reconstrucción G0319)
# ---------------------------------------------------------------------------
def silla_respaldo_alto(p, escala):
    W, D, Y, ts, H = (p[k] for k in ("ancho_asiento", "fondo_asiento", "alto_asiento", "grueso_asiento",
                                     "alto_total"))
    vuelo, pf, k, kp = p["vuelo_asiento"], p["pata_delantera"], p["adelgaza_patas"], p["adelgaza_postes"]
    ptx, ptz = p["pata_trasera"]
    abre = p["abre_atras_pata_trasera"]
    pendiente = np.tan(np.radians(p["inclinacion_respaldo_grados"]))
    faldon, gf = p["alto_faldon"], p["grueso_faldon"]
    if not (300 < W < 700 and 300 < D < 700 and 300 < Y < 700 and Y+300 < H < 1500
            and 0 <= p["inclinacion_respaldo_grados"] < 25 and faldon < Y-150):
        raise ValueError("Las medidas de la silla están fuera de lo razonable.")
    yb = Y-ts                                   # cara de abajo del asiento
    ancho_patas = W-2*vuelo
    xf, zf = ancho_patas/2-pf/2, -D/2+vuelo+pf/2
    xr, zr = ancho_patas/2-ptx/2, D/2-ptz/2

    def z_poste(y):
        return zr+(y-yb)*pendiente

    piezas = [barra("silla_asiento", [yb, Y], [(0, 0), (0, 0)], [1, 1], (W/2, D/2), 8, escala,
                    list(vetas_planas("asiento", -W/2+30, W/2-30, Y, -D/2+40, D/2-60, escala,
                                      ((.18, .05, .62), (.46, .30, .55), (.74, .12, .48)), 1)))]
    for lado in (-1, 1):
        piezas.append(recta(f"silla_pata_delantera_{lado}", (lado*xf, 0, zf), (lado*xf, yb+ts/2, zf),
                            (pf/2, pf/2), 5, escala, adelgaza=k))
        # La pata de atrás y el poste son una sola pieza: se dobla bajo el asiento.
        piezas.append(barra(f"silla_pata_trasera_{lado}", [0, yb, H], [(lado*xr, zr+abre), (lado*xr, zr),
                            (lado*xr, z_poste(H))], [k, 1, kp], (ptx/2, ptz/2), 6, escala))
        # Faldón del costado, metido 6 mm respecto a la cara de las patas.
        x = lado*(ancho_patas/2-6-gf/2)
        z0, z1 = zf+pf/2-4, zr-ptz/2+14   # la pata de atrás se abre: el faldón entra más en ella
        piezas.append(recta(f"silla_faldon_lado_{lado}", (x, yb-faldon, (z0+z1)/2), (x, yb+4, (z0+z1)/2),
                            (gf/2, (z1-z0)/2), 4, escala))
    for nombre, z, medio_ancho in (("frente", zf-pf/2+6+gf/2, xf-pf/2+4),
                                   ("atras", zr+ptz/2-6-gf/2, xr-ptx/2+4)):
        piezas.append(recta(f"silla_faldon_{nombre}", (0, yb-faldon, z), (0, yb+4, z), (medio_ancho, gf/2), 4, escala))

    # Respaldo: tabla de arriba, riel y tablilla. Siguen la inclinación de los postes.
    poste_arriba = ptx*kp/2

    def pieza_respaldo(nombre, y0, y1, medio_ancho, grueso, radio, detalles=()):
        return barra(nombre, [y0, y1], [(0, z_poste(y0)), (0, z_poste(y1))], [1, 1], (medio_ancho, grueso/2),
                     radio, escala, detalles)

    tabla0 = H-p["alto_tabla"]
    frente_tabla = -p["grueso_tabla"]/2-.3
    vetas_tabla = []
    for i, (fila, inicio, largo) in enumerate(((.30, -.40, .62), (.68, -.18, .55))):
        u = np.linspace(0, 1, 17)
        x = (xr-poste_arriba)*(inicio*2+largo*2*u)
        y = tabla0+p["alto_tabla"]*(fila+.05*np.sin(2+i+4*u))
        vetas_tabla.append(marca(escala, f"veta_tabla_{i}", np.column_stack([x, y, z_poste(y)+frente_tabla])))
    piezas.append(pieza_respaldo("silla_tabla_respaldo", tabla0, H, xr, p["grueso_tabla"], 7, vetas_tabla))
    riel0, riel1 = p["centro_riel"]-p["alto_riel"]/2, p["centro_riel"]+p["alto_riel"]/2
    piezas.append(pieza_respaldo("silla_riel_respaldo", riel0, riel1, xr, p["grueso_riel"], 5))
    piezas.append(pieza_respaldo("silla_tablilla", riel1-10, tabla0+10, p["ancho_tablilla"]/2,
                                 p["grueso_tablilla"], 4))
    medidas = dict(alto_total_mm=H, respaldo_inclinacion_grados=p["inclinacion_respaldo_grados"],
                   respaldo_sobre_asiento_mm=H-Y, poste_retrocede_arriba_mm=float(z_poste(H)-zr),
                   pata_trasera_abre_atras_grados=float(np.degrees(np.arctan2(abre, yb))))
    return piezas, medidas


# ---------------------------------------------------------------------------
# Mesita de terraza con faldón alto (reconstrucción G1129)
# ---------------------------------------------------------------------------
def mesa_terraza(p, escala):
    W, D, H, t = (p[k] for k in ("ancho_tablero", "fondo_tablero", "alto", "grueso_tablero"))
    vuelo, pata, k = p["vuelo_tablero"], p["pata"], p["adelgaza_pata"]
    faldon, remetido, gf = p["alto_faldon"], p["remetido_faldon"], p["grueso_faldon"]
    if not (300 < W < 1400 and 300 < D < 1400 and 400 < H < 1100 and 2*vuelo+2*pata < min(W, D)
            and faldon+t < H-200):
        raise ValueError("Las medidas de la mesa están fuera de lo razonable.")
    yb = H-t
    px, pz = W/2-vuelo-pata/2, D/2-vuelo-pata/2
    filas = ((.14, .04, .58), (.33, .36, .52), (.55, .08, .44), (.78, .30, .62))
    piezas = [barra("mesa_tablero", [yb, H], [(0, 0), (0, 0)], [1, 1], (W/2, D/2), 10, escala,
                    list(vetas_planas("tablero", -W/2+35, W/2-35, H, -D/2+40, D/2-40, escala, filas, 2)))]
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        piezas.append(recta(f"mesa_pata_{i}", (sx*px, 0, sz*pz), (sx*px, yb+t/2, sz*pz), (pata/2, pata/2), 6,
                            escala, adelgaza=k))
    cara_z, cara_x = pz+pata/2-remetido-gf/2, px+pata/2-remetido-gf/2
    frente = -cara_z-gf/2-.3
    vetas_faldon = []
    for i, (fila, inicio, largo) in enumerate(((.38, -.30, .42), (.66, .02, .30))):
        u = np.linspace(0, 1, 15)
        x = px*(inicio*2+largo*2*u)
        vetas_faldon.append(marca(escala, f"veta_faldon_{i}", np.column_stack(
            [x, yb-faldon*(1-fila)+faldon*.03*np.sin(1+i+5*u), np.full_like(x, frente)])))
    for nombre, centro, mitad, detalles in (("frente", (0, -cara_z), (px-pata/2+4, gf/2), vetas_faldon),
                                            ("atras", (0, cara_z), (px-pata/2+4, gf/2), ()),
                                            ("izquierdo", (-cara_x, 0), (gf/2, pz-pata/2+4), ()),
                                            ("derecho", (cara_x, 0), (gf/2, pz-pata/2+4), ())):
        piezas.append(recta(f"mesa_faldon_{nombre}", (centro[0], yb-faldon, centro[1]),
                            (centro[0], yb+4, centro[1]), mitad, 5, escala, detalles))
    medidas = dict(alto_mm=H, tablero_mm=[W, D, t], ancho_entre_patas_mm=float(2*px+pata),
                   faldon_sobre_alto=float(faldon/H))
    return piezas, medidas


# ---------------------------------------------------------------------------
# Tazas: cuerpo de revolución con labio redondo y asa de tubo sobre una curva de Bézier
# ---------------------------------------------------------------------------
def esquina_redonda(anterior, esquina, siguiente, radio, n=9):
    """Arco tangente a los dos tramos que llegan a la esquina (en el plano radio-altura)."""
    esquina = np.asarray(esquina, dtype=float)
    a, b = np.asarray(anterior, dtype=float)-esquina, np.asarray(siguiente, dtype=float)-esquina
    a /= np.linalg.norm(a)
    b /= np.linalg.norm(b)
    angulo = np.arccos(np.clip(a @ b, -1, 1))
    centro = esquina+radio/np.sin(angulo/2)*(a+b)/np.linalg.norm(a+b)
    retiro = radio/np.tan(angulo/2)
    bordes = np.array([esquina+retiro*a, esquina+retiro*b])-centro
    fase = np.arctan2(bordes[:, 1], bordes[:, 0])
    arco = (fase[1]-fase[0]+np.pi) % (2*np.pi)-np.pi
    t = np.linspace(fase[0], fase[0]+arco, n)
    return centro+radio*np.column_stack([np.cos(t), np.sin(t)]), centro


def perfil_taza(p):
    """Perfil (radio, altura) cerrado: fondo de afuera, pared, labio, pared de adentro y fondo de adentro."""
    Rb, Rt, H, e = p["radio_base"], p["radio_boca"], p["alto"], p["pared"]
    fondo = p["grueso_fondo"]
    adentro_abajo = Rb-e+(Rt-Rb)*fondo/H
    esquinas = [(Rb, 0), (Rt, H), (Rt-e, H), (adentro_abajo, fondo)]
    radios = [p["redondeo_base"], p["redondeo_labio_afuera"], p["redondeo_labio_adentro"], p["redondeo_fondo_adentro"]]
    if p["redondeo_labio_afuera"]+p["redondeo_labio_adentro"] >= e-.5 or p["redondeo_base"] >= min(Rb, H)/2:
        raise ValueError("Los redondeos no caben en la pared de la taza.")
    puntos = [(0., 0.), *esquinas, (0., fondo)]
    arcos, centros = [], []
    for i in range(1, 5):
        arco_i, centro_i = esquina_redonda(puntos[i-1], puntos[i], puntos[i+1], radios[i-1],
                                           17 if i == 1 and radios[0] > 6 else 9)
        arcos.append(arco_i)
        centros.append(centro_i)
    perfil = np.vstack([[(0., 0.)], *arcos, [(0., fondo)]])
    # La pared de adentro no debe acercarse a la de afuera a menos de 2 mm (pasa con mucho redondeo abajo).
    afuera = np.vstack([[(0., 0.)], arcos[0], arcos[1][:1]])
    adentro = np.vstack([arcos[2][-1:], arcos[3], [(0., fondo)]])
    t = np.linspace(0, 1, 40)[:, None, None]
    tramos = afuera[:-1][None]+t*(afuera[1:]-afuera[:-1])[None]
    cerca = np.linalg.norm(tramos.reshape(-1, 1, 2)-adentro[None], axis=2).min()
    if cerca < 2:
        raise ValueError(f"La pared de la taza queda de {cerca:.1f} mm: sube el fondo o baja los redondeos.")
    return perfil, arcos, centros


# Banda del labio que dibuja Ghibli en las tazas de Arrietty (G0339A/B): la banda clara entre las dos
# elipses de la boca mide casi lo mismo alrededor (5 a 9 px). Su elipse de adentro mide 11.75 px de alto
# donde la perspectiva daría 16.1 y 20.2 px (0.58 a 0.73), con las puntas en su lugar. [CÁLCULO]
# Aquí se pide que la banda de enfrente mida 0.65 de la de los lados (5/9 = 0.56 en el dibujo). Con el labio
# de 10.8 mm y la cámara de 18 a 20° eso aplasta la elipse a 0.63-0.70, como el 0.58-0.73 medido.
# Desde arriba (unos 40° o más) ya no aplasta nada: la banda de la perspectiva ya es pareja. [CÁLCULO]
BANDA_FRENTE_ENTRE_LADO = 0.65
APLASTAR_MINIMO = 0.5


class CuerpoTaza(Superficie):
    """Cuerpo de la taza. Desde arriba añade las orillas del labio que no son silueta:
    la de afuera del lado de la cámara y la de adentro, que con `banda_pareja` se dibuja completa y
    aplastada hacia su centro, como en el dibujo de referencia."""

    def __init__(self, nombre, p, escala):
        perfil, arcos, centros = perfil_taza(p)
        super().__init__(nombre, [anillo(r, y, 48)/escala for r, y in perfil])
        self.escala = escala
        self.alto, self.pared, self.boca = p["alto"], p["pared"], p["radio_boca"]
        self.banda_pareja = bool(p.get("banda_pareja", 0))
        # Pared de afuera (radio contra altura): del redondeo de la base al del labio.
        self.afuera = np.vstack([arcos[0], arcos[1]])
        self.orillas = {}
        for etiqueta, arco_i, centro_i in (("labio_afuera", arcos[1], centros[1]),
                                           ("labio_adentro", arcos[2], centros[2])):
            medio = arco_i[len(arco_i)//2]
            normal = (medio-centro_i)/np.linalg.norm(medio-centro_i)
            self.orillas[etiqueta] = medio+.3*normal
        self.ultimo_aplastado = None
        # banda_pareja = 2: el aplastado lo fija banda_medida.py midiendo el dibujo de cada vista.
        self.f_vista = None

    def radio_afuera(self, y):
        return np.interp(y, self.afuera[:, 1], self.afuera[:, 0])

    def normal_afuera(self, punto):
        """Normal de la pared de afuera en un punto (x, y, z) cercano a ella."""
        x, y, z = punto
        pendiente = (self.radio_afuera(y+.5)-self.radio_afuera(y-.5))/1.
        radial = np.array([x, 0., z])/np.hypot(x, z)
        n = radial-pendiente*np.array([0., 1., 0.])
        return n/np.linalg.norm(n)

    def es_labio_adentro(self, guia):
        p = guia.puntos*self.escala
        dentro = (np.hypot(p[:, 0], p[:, 2]) < self.boca-self.pared/2) & (p[:, 1] > self.alto-self.pared-2)
        return dentro.mean() > .5

    def aplastado(self, ojo):
        """Cuánto se aplasta la elipse de adentro para esta cámara (1 = como la da la perspectiva)."""
        if self.f_vista is not None:
            return self.f_vista
        r = self.orillas["labio_adentro"][0]
        rayo = ojo-np.array([0, self.alto, 0])
        seno = rayo[1]/np.linalg.norm(rayo)
        f = 1-self.pared*(BANDA_FRENTE_ENTRE_LADO/seno-1)/r
        return float(np.clip(f, APLASTAR_MINIMO, 1))

    def guias(self, vista):
        ojo = vista.ojo*self.escala
        arriba = ojo[1] > self.alto+.5
        for guia in super().guias(vista):
            if arriba and self.banda_pareja and self.es_labio_adentro(guia):
                continue
            yield guia
        if not arriba:
            return
        eje = np.arctan2(ojo[2], ojo[0])
        r, y = self.orillas["labio_afuera"]
        t = eje+np.linspace(-np.pi/2, np.pi/2, 61)
        yield Guia(np.column_stack([r*np.cos(t), np.full_like(t, y), r*np.sin(t)])/self.escala,
                   "elipse", "labio_afuera", False)
        r, y = self.orillas["labio_adentro"]
        if self.banda_pareja:
            f = self.ultimo_aplastado = self.aplastado(ojo)
            hacia_ojo = np.array([np.cos(eje), np.sin(eje)])
            lado = np.array([-np.sin(eje), np.cos(eje)])
            t = np.linspace(0, 2*np.pi, 121)
            xz = r*np.outer(np.cos(t), lado)+f*r*np.outer(np.sin(t), hacia_ojo)
            puntos = np.column_stack([xz[:, 0], np.full_like(t, self.alto+.3), xz[:, 1]])/self.escala
            yield Guia(puntos, "elipse", "labio_adentro", True)
        else:
            t = eje+np.linspace(np.pi/2, 3*np.pi/2, 61)
            yield Guia(np.column_stack([r*np.cos(t), np.full_like(t, y), r*np.sin(t)])/self.escala,
                       "elipse", "labio_adentro", False)


def bezier(controles, t):
    c = np.asarray(controles, dtype=float)
    t = np.asarray(t, dtype=float)[:, None]
    pos = (1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t**2*c[2]+t**3*c[3]
    der = 3*(1-t)**2*(c[1]-c[0])+6*(1-t)*t*(c[2]-c[1])+3*t**2*(c[3]-c[2])
    return pos, der/np.linalg.norm(der, axis=1, keepdims=True)


def controles_asa(p):
    """Puntos de control del eje del asa en su plano: (distancia al eje de la taza, altura)."""
    R = p["radio_boca"]+(p["radio_base"]-p["radio_boca"])*(1-p["union_arriba"]/p["alto"])
    Rl = p["radio_boca"]+(p["radio_base"]-p["radio_boca"])*(1-p["union_abajo"]/p["alto"])
    (c1, d1), (c2, d2) = p["control_arriba"], p["control_abajo"]
    return [(R, p["union_arriba"]), (R+c1, p["union_arriba"]+d1), (Rl+c2, p["union_abajo"]+d2),
            (Rl, p["union_abajo"])]


def punto_aro(centro, radio, tangente, angulo):
    """Punto del aro del tubo (en el plano del asa: x = u, y = v) y su dirección hacia afuera del tubo."""
    (u, v), (tu, tv) = centro, tangente
    hacia = np.cos(angulo)*np.array([-tv, tu, 0.])+np.sin(angulo)*np.array([0., 0., 1.])
    return np.array([u, v, 0.])+radio*hacia, hacia


def union_asa(nombre, aros, cuerpo, escala, lados=72, despegue=.3):
    """Orilla donde el tubo del asa sale de la pared de la taza.

    `aros` va de la punta hundida hacia afuera: (centro, radio, tangente) de cada aro del tubo. Para cada
    ángulo alrededor del tubo se busca dónde cruza la pared de afuera, entre dos aros seguidos (la malla
    del tubo es recta entre ellos). La orilla se despega `despegue` mm hacia el aire, entre la pared y el
    tubo, para que ninguna de las dos superficies la tape donde se ve.
    """
    puntos = []
    for angulo in np.linspace(0, 2*np.pi, lados, endpoint=False):
        anterior = None
        for centro, radio, tangente in aros:
            q, hacia = punto_aro(centro, radio, tangente, angulo)
            fuera = np.hypot(q[0], q[2])-cuerpo.radio_afuera(q[1])
            if fuera >= 0:
                if anterior is None:
                    raise ValueError(f"La punta de {nombre} no queda hundida en la pared.")
                qa, fa = anterior
                q = qa+(q-qa)*(-fa)/(fuera-fa)
                break
            anterior = q, fuera
        else:
            raise ValueError(f"El tubo de {nombre} no sale de la pared.")
        aire = cuerpo.normal_afuera(q)+hacia
        puntos.append(q+despegue*aire/np.linalg.norm(aire))
    return curva(np.asarray(puntos)/escala, nombre, True)


def asa_tubo(nombre, p, escala, cuerpo):
    """Tubo redondo sobre la curva del asa. Sus puntas se hunden en la pared y ahí se cierran.

    Lleva como detalle las dos orillas donde sale de la pared: sin ellas, cuando el asa mira a la cámara,
    los contornos del tubo se cortan en el aire contra el cuerpo."""
    controles = controles_asa(p)
    radio = p["grueso_asa"]/2
    pos, tan = bezier(controles, np.linspace(0, 1, 41))
    centros, radios, normales = [], [], []
    hundir = min(4.5, .75*p["pared"])
    for d, f in ((hundir, 0), (.72*hundir, .5), (.4*hundir, .85)):
        centros.append(pos[0]-tan[0]*d)
        radios.append(f*radio)
        normales.append(tan[0])
    centros += list(pos)
    radios += [radio]*len(pos)
    normales += list(tan)
    for d, f in ((.4*hundir, .85), (.72*hundir, .5), (hundir, 0)):
        centros.append(pos[-1]+tan[-1]*d)
        radios.append(f*radio)
        normales.append(tan[-1])
    theta = np.linspace(0, 2*np.pi, 16, endpoint=False)
    datos = list(zip(centros, radios, normales, strict=True))
    aros = [np.array([punto_aro(c, r, t, a)[0] for a in theta])/escala for c, r, t in datos]
    # `union_asa` = 0 apaga las dos orillas sin cambiar el tubo (prueba de la regla, E-01).
    orillas = (union_asa("union_asa_arriba", datos, cuerpo, escala),
               union_asa("union_asa_abajo", datos[::-1], cuerpo, escala)) if p.get("union_asa", 1) else ()
    return Superficie(nombre, aros, orillas)


def taza(p, escala, nombre):
    cuerpo = CuerpoTaza(f"{nombre}_cuerpo", p, escala)
    asa = asa_tubo(f"{nombre}_asa", p, escala, cuerpo)
    controles = controles_asa(p)
    eje, _ = bezier(controles, np.linspace(0, 1, 401))
    radio_cuerpo = p["radio_base"]+(p["radio_boca"]-p["radio_base"])*eje[:, 1]/p["alto"]
    sale = eje[:, 0]-radio_cuerpo
    arriba = int(np.argmax(sale))
    medidas = dict(alto_mm=p["alto"], diametro_boca_mm=2*p["radio_boca"], diametro_base_mm=2*p["radio_base"],
                   pared_mm=p["pared"], asa_sale_mm=float(sale.max()+p["grueso_asa"]/2),
                   asa_altura_de_lo_que_mas_sale_mm=float(eje[arriba, 1]),
                   asa_uniones_mm=[p["union_arriba"], p["union_abajo"]], asa_grueso_mm=p["grueso_asa"],
                   alto_entre_diametro=float(p["alto"]/(2*p["radio_boca"])))
    return [cuerpo, asa], medidas


def taza_asa_d(p, escala):
    return taza(p, escala, "taza_asa_d")


def taza_labio_grueso(p, escala):
    return taza(p, escala, "taza_labio_grueso")


CONSTRUCTORES = {"silla_respaldo_alto": silla_respaldo_alto, "mesa_terraza": mesa_terraza,
                 "taza_asa_d": taza_asa_d, "taza_labio_grueso": taza_labio_grueso}
# Medida que cambia la verificación del catálogo (variante del 10 %).
VARIANTE = {"silla_respaldo_alto": "alto_total", "mesa_terraza": "alto_faldon",
            "taza_asa_d": "alto", "taza_labio_grueso": "pared"}


def construir(guion, escala):
    piezas, propias = CONSTRUCTORES[guion["id"]](guion["parametros"], escala)
    vertices = np.vstack([pieza.vertices for pieza in piezas])*escala
    medidas = dict(parametros_mm=guion["parametros"], limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()],
                   apoyo_y_mm=float(vertices[:, 1].min()), **propias)
    return piezas, medidas


def peso(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if etiqueta.startswith("veta_"):
        return Peso(.89 if tamaño < 165 else 1.10, True, .23)
    if etiqueta.startswith(("labio_", "union_asa")):
        return Peso(1.25 if tamaño < 165 else 1.50, True, .30)
    if nombre.startswith("taza"):
        return Peso(1.95, False, .32)
    return Peso(1.54 if tamaño < 140 else 2.18, False, .26)
