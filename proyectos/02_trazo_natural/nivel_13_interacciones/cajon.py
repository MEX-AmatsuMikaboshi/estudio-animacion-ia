"""Abre el buró del catálogo y calcula el deslizamiento dentro del cajón."""
import numpy as np

from apoyos_t52 import ESCALA, celular, libro, medir_margenes, parametros, pesos, traslado, utileria
from apoyos import HZ, instantes
from cama import bloque, curva, plano_fijo, Superficie
from muebles_recamara import buro

INICIO, DURACION, RECORRIDO = .42, .84, 235.
G = 9810.


def apertura(t):
    u = np.clip((t-INICIO)/DURACION, 0, 1)
    avance = RECORRIDO*u**3*(10+u*(-15+6*u))
    aceleracion = 60*RECORRIDO/DURACION**2*u*(1-u)*(1-2*u)
    return avance, aceleracion


def deslizar(t, estatica, cinetica):
    posiciones, velocidades = np.zeros(len(t)), np.zeros(len(t))
    for i in range(1, len(t)):
        paso = t[i]-t[i-1]
        # El cajón va hacia -z; su aceleración aparente en la bandeja va hacia +z.
        fuerza = apertura((t[i]+t[i-1])*.5)[1]
        vieja = velocidades[i-1]
        if vieja == 0 and abs(fuerza) <= estatica*G:
            posiciones[i] = posiciones[i-1]
            continue
        empuje = fuerza-np.copysign(cinetica*G, vieja if vieja else fuerza)
        nueva = vieja+paso*empuje
        if vieja*nueva < 0:
            nueva = 0.
        velocidades[i] = nueva
        posiciones[i] = posiciones[i-1]+.5*paso*(nueva+vieja)
    return posiciones, velocidades


def pluma():
    fase = np.arange(24)*(2*np.pi/24)
    aros = [np.column_stack((r*np.cos(fase), r*np.sin(fase), np.full(len(fase), z)))/ESCALA
            for z, r in ((-69., 0), (-65., 1.5), (-50., 5.), (33., 5.), (34., 6.1),
                         (63., 6.1), (66., 4.9), (66., 0))]
    brida = curva(np.array([[-1.7, 5.9, 60], [-1.7, 6.15, 40], [1.7, 6.15, 40], [1.7, 5.9, 60]])/ESCALA,
                  'junta_clip_pluma')
    return utileria([Superficie('pluma', aros, [brida])], np.eye(3), 'pluma')


def preparar(cuadro):
    p = parametros('buro')
    w, d, h = (p[k] for k in ('ancho', 'fondo', 'alto'))
    cerrado, chequeo_cerrado = buro(dict(p, apertura_cajon_mm=0.), ESCALA)
    abierto, chequeo_abierto = buro(dict(p, apertura_cajon_mm=RECORRIDO), ESCALA)
    fijos, bandeja = cerrado[:6], cerrado[6:]
    cotas_bandeja = np.concatenate([q.vertices for q in bandeja])*ESCALA
    interior = {q.pieza.nombre.rsplit('cajon_', 1)[-1]: q.vertices*ESCALA for q in bandeja}
    suelo = interior['fondo'][:, 1].max()
    frente = interior['interior_frente'][:, 2].max()
    fondo = interior['trasera'][:, 2].min()
    izquierdo = interior['lado_0'][:, 0].max()
    derecho = interior['lado_1'][:, 0].min()
    techo = fijos[2].vertices[:, 1].min()*ESCALA
    if len(bandeja) != len(abierto[6:]):
        raise ValueError('Cambió la construcción del cajón del catálogo.')
    for c, a in zip(bandeja, abierto[6:], strict=True):
        np.testing.assert_allclose(a.vertices*ESCALA, c.vertices*ESCALA+[0, 0, -RECORRIDO], atol=1e-6)

    dt = np.arange(4*HZ+1)/HZ
    objetos = [
        ('libro', libro(), -76., frente+146., .145, .105),
        ('celular', celular(), 58., frente+176., .181, .134),
        ('pluma', pluma(), 132., frente+138., .084, .061),
    ]
    pistas = [deslizar(dt, estatica, cinetica) for _, _, _, _, estatica, cinetica in objetos]
    fondo_escena = [bloque('marco_pared', [0, 350, d/2+55], [1210, 700, 30], 2, ESCALA),
                    bloque('marco_zoclo', [0, 32, d/2+34], [1210, 64, 12], 3, ESCALA)]
    planos = (plano_fijo([-546, 966, -1047], [0, 285, -112], 48, cuadro),
              plano_fijo([-196, 997, -828], [4, 369, -283], 42, cuadro))

    def escena(t):
        avance, _ = apertura(t)
        piezas = [*fondo_escena, *fijos, *traslado(bandeja, [0, 0, -avance])]
        for (_, (sólidos, _), x, z, _, _), (deriva, _) in zip(objetos, pistas, strict=True):
            piezas += traslado(sólidos, [x, suelo, z-avance+np.interp(t, dt, deriva)])
        return planos[int(t >= .57)], piezas, []

    def medir(fin):
        datos = []
        for t in instantes(fin, [INICIO, INICIO+DURACION]):
            avance = apertura(t)[0]
            minimos = []
            cajas = []
            for (_, (_, v), x, z, _, _), (deriva, _) in zip(objetos, pistas, strict=True):
                v = v + [x, suelo, z+np.interp(t, dt, deriva)]
                a, b = v.min(0), v.max(0)
                cajas.append((a, b))
                minimos.append([a[1]-suelo, a[2]-frente, fondo-b[2], a[0]-izquierdo,
                                derecho-b[0], techo-b[1]])
            seguridad_objetos = min(cajas[i+1][0][0]-cajas[i][1][0] for i in range(len(cajas)-1))
            guia = cotas_bandeja[:, 2].max()-avance+d/2
            datos.append([t, *np.min(minimos, axis=0), seguridad_objetos, guia])
        conservado = min(*chequeo_cerrado['holguras_recorrido_mm'].values(),
                         *chequeo_abierto['holguras_recorrido_mm'].values())
        if conservado <= 0:
            raise ValueError('El mueble no conserva su guía.')
        resumen = {}
        for (nombre, _, _, _, e, c), (deriva, velocidad) in zip(objetos, pistas, strict=True):
            moviendo = np.flatnonzero(abs(velocidad) > 1e-8)
            if not len(moviendo) or dt[moviendo[-1]] >= fin:
                raise ValueError(f'El {nombre} no desliza y asienta dentro del plano.')
            resumen[nombre] = dict(friccion_estatica=e, friccion_cinetica=c,
                                   maximo_mm=float(deriva.max()), minimo_mm=float(deriva.min()),
                                   asentado_mm=float(deriva[-1]), reposo_s=float(dt[moviendo[-1]+1]),
                                   max_velocidad_relativa_mm_s=float(abs(velocidad).max()))
        return medir_margenes(datos, ['s', 'objetos_suelo_mm', 'objeto_frente_mm', 'objeto_fondo_mm',
                                      'objeto_izquierda_mm', 'objeto_derecha_mm', 'objeto_techo_mm',
                                      'distancia_lateral_entre_objetos_mm', 'solape_riel_mm'],
                              dict(frecuencia_hz=HZ, apertura_maxima_mm=RECORRIDO,
                                   objetos=resumen, holguras_buro_cerrado_mm=chequeo_cerrado,
                                   holguras_buro_abierto_mm=chequeo_abierto))

    return escena, pesos, medir
