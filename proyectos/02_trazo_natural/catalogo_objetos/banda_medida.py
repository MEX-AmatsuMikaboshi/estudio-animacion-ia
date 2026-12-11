"""Banda del labio medida en el dibujo (aprobada por el usuario el 2026-12-08, prueba E-01).

Con `banda_pareja` = 2, en cada vista se busca cuánto aplastar la elipse de adentro midiendo el dibujo
terminado, hasta que la banda de enfrente mida 0.65 de la más angosta de los lados (como se midió en
G0339A/B). Viene de `estudio_referencias/prueba_regla_taza/probar.py`. Solo procesador.
"""
import numpy as np

TINTA = 140


def aplastado_por_vista(objeto, p, giro, altura):
    """Aplastado con el que, ya proyectada, la banda de enfrente mide 0.65 de la de un lado. [CÁLCULO]"""
    from referencias_estudiadas import BANDA_FRENTE_ENTRE_LADO, APLASTAR_MINIMO
    vista = vista_de(objeto, giro, altura)
    cuerpo, e = objeto.piezas[0], objeto.escala
    ojo = vista.ojo*e
    eje = np.arctan2(ojo[2], ojo[0])
    u = np.array([np.cos(eje), 0, np.sin(eje)])
    w = np.array([-np.sin(eje), 0, np.cos(eje)])
    r_in, r_out, y = cuerpo.orillas["labio_adentro"][0], cuerpo.boca, cuerpo.alto
    centro = np.array([0, y, 0])

    def px(punto):
        return vista.proyectar(punto[None]/e)[0]

    lado = np.linalg.norm(px(centro+r_out*w)-px(centro+r_in*w))
    meta = BANDA_FRENTE_ENTRE_LADO*lado

    def frente(f):
        return np.linalg.norm(px(centro+r_out*u)-px(centro+f*r_in*u))
    if frente(1.0) >= meta:
        return 1.0
    bajo, alto_f = APLASTAR_MINIMO, 1.0
    for _ in range(40):
        f = (bajo+alto_f)/2
        if frente(f) < meta:
            alto_f = f
        else:
            bajo = f
    return float((bajo+alto_f)/2)


def calibrar_en_dibujo(objeto, taller, pincel, p, giro, altura, pasos=12, tolerancia=.03):
    """Busca el aplastado midiendo el dibujo terminado: banda de enfrente / banda más angosta de los lados = 0.65.

    Empieza sin aplastar y ajusta por bisección sobre lo que mide el dibujo, que es
    como se midió la regla en G0339A/B (px en el dibujo). Cada intento es un dibujo completo, sin retoque."""
    from referencias_estudiadas import BANDA_FRENTE_ENTRE_LADO, APLASTAR_MINIMO
    cuerpo = objeto.piezas[0]
    cuerpo.f_vista = 1.0  # sin aplastar: la línea de adentro siempre cae en la zona que se mide
    bajo, alto_f, mejor = APLASTAR_MINIMO, 1.0, None
    for _ in range(pasos):
        salida = objeto.dibujar(giro, altura, taller, pincel)
        imagen = salida[0]
        b = medir_banda(imagen, objeto, p, giro, altura)
        razon = b.get("frente_entre_lado") if b else None
        if razon is None:
            return salida
        error = razon-BANDA_FRENTE_ENTRE_LADO
        if mejor is None or abs(error) < abs(mejor[0]):
            mejor = error, cuerpo.f_vista, salida
        if abs(error) <= tolerancia or cuerpo.f_vista >= 1 and error > 0:
            break
        if error > 0:  # banda de enfrente demasiado ancha: aplastar menos
            bajo = cuerpo.f_vista
        else:
            alto_f = cuerpo.f_vista
        cuerpo.f_vista = (bajo+alto_f)/2
    cuerpo.f_vista = mejor[1]
    cuerpo.ultimo_aplastado = mejor[1]
    return mejor[2]


def vista_de(objeto, giro, altura):
    from vistas_recamara import cocina
    return cocina.v.Vista(objeto.vertices, giro, altura)


def corridas(valores):
    """Centros de los tramos con tinta a lo largo de una línea de muestras."""
    centros, dentro = [], None
    for i, t in enumerate(valores):
        if t and dentro is None:
            dentro = i
        if not t and dentro is not None:
            centros.append((dentro+i-1)/2)
            dentro = None
    if dentro is not None:
        centros.append((dentro+len(valores)-1)/2)
    return centros


def muestrear(tinta, a, b, n):
    puntos = a[None]+np.linspace(0, 1, n)[:, None]*(b-a)[None]
    x = np.clip(np.round(puntos[:, 0]).astype(int), 0, tinta.shape[1]-1)
    y = np.clip(np.round(puntos[:, 1]).astype(int), 0, tinta.shape[0]-1)
    return tinta[y, x], np.linalg.norm(b-a)/(n-1)


def medir_banda(imagen, objeto, p, giro, altura):
    """Ancho de la banda del labio (entre las dos orillas de la boca), en px, al frente y a cada lado."""
    if altura <= 0:
        return None
    vista = vista_de(objeto, giro, altura)
    e = objeto.escala
    ojo = vista.ojo*e
    eje = np.arctan2(ojo[2], ojo[0])
    R, H = p["radio_boca"], p["alto"]

    def px(x, z):
        return vista.proyectar(np.array([[x, H, z]])/e)[0]

    centro = px(0, 0)
    tinta = np.asarray(imagen.convert("L")) < TINTA
    salida = {}
    frente = px(R*np.cos(eje), R*np.sin(eje))
    paso_frente = (frente-centro)/np.linalg.norm(frente-centro)
    linea, dpx = muestrear(tinta, centro+.05*(frente-centro), frente+6*paso_frente, 400)
    c = corridas(linea)
    salida["frente_px"] = round((c[-1]-c[-2])*dpx, 2) if len(c) >= 2 else None
    for nombre, signo in (("lado_izq_px", 1), ("lado_der_px", -1)):
        lado = px(R*np.cos(eje+signo*np.pi/2), R*np.sin(eje+signo*np.pi/2))
        paso = (lado-centro)/np.linalg.norm(lado-centro)
        linea, dpx = muestrear(tinta, lado+6*paso, centro+.6*(lado-centro), 400)
        c = corridas(linea)
        salida[nombre] = round((c[1]-c[0])*dpx, 2) if len(c) >= 2 else None
    lados = [v for k, v in salida.items() if k.startswith("lado") and v]
    if salida["frente_px"] and lados:
        salida["frente_entre_lado"] = round(salida["frente_px"]/min(lados), 3)
    return salida


def giro_limpio(objeto, altura):
    """Giro con el asa (+X) a 90° del ojo: el asa no cruza las líneas donde se mide la banda."""
    mejor = None
    for g in np.arange(0, 360, .5):
        o = vista_de(objeto, g, altura).ojo
        az = np.degrees(np.arctan2(o[2], o[0]))
        d = abs((az-90+180) % 360-180)
        if mejor is None or d < mejor[0]:
            mejor = d, float(g)
    return mejor[1]


class DibujoConBanda:
    """Envuelve el objeto del catálogo. El cuerpo es igual por todos lados, así que el aplastado depende solo de la
    altura: se calibra una vez por altura, con el asa de lado, y se usa igual en todos los giros."""

    def __init__(self, objeto, parametros):
        self.objeto, self.p = objeto, parametros
        self.por_altura = {}

    def __getattr__(self, nombre):
        return getattr(self.objeto, nombre)

    def dibujar(self, giro, altura, taller, pincel):
        cuerpo = self.objeto.piezas[0]
        if altura not in self.por_altura:
            calibrar_en_dibujo(self.objeto, taller, pincel, self.p, giro_limpio(self.objeto, altura), altura)
            self.por_altura[altura] = cuerpo.f_vista
        cuerpo.f_vista = cuerpo.ultimo_aplastado = self.por_altura[altura]
        return self.objeto.dibujar(giro, altura, taller, pincel)
