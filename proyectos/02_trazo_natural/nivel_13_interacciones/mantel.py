"""La silla mueve el borde del paño y éste vuelve con un pequeño retraso."""
import numpy as np

from apoyos import HZ, claves, instantes
from apoyos_t52 import ESCALA, curva_de_malla, medir_margenes, parametros, pesos, suave, traslado
from cama import bloque, plano_fijo
from muebles_recamara import perfil
from tela import Tela, caras_de_malla, dobladillo

CENTRO_SILLA = 170.
TIEMPOS = (0., .37, .77, 1.10, 1.48, 1.70, 1.92, 2.13, 2.38, 2.70, 2.96, 3.30)
MOVIMIENTO = claves(TIEMPOS, [(-720, -790), (-720, -790), (-594, -790), (-502, -690),
                             (-430, -510), (-430, -469), (-448, -454), (-524, -496),
                             (-673, -537), (-720, -582), (-720, -575), (-720, -722)])


def mueble_catalogo(id):
    piezas = parametros(id)['piezas']
    return [bloque(f'{id}_{p["nombre"]}', np.asarray(p['en'])+[0, p['tam'][1]/2, 0], p['tam'],
                   14 if p['nombre'] in ('asiento', 'respaldo') else 7, ESCALA) for p in piezas]


def preparar(cuadro):
    mesa, silla = mueble_catalogo('mesa'), mueble_catalogo('silla')
    silla = traslado(silla, [CENTRO_SILLA, 0, 0])
    respaldo = next(p for p in silla if p.pieza.nombre == 'silla_respaldo')
    superficie_silla = respaldo.vertices[:, 2].max()*ESCALA
    silla_verts = np.vstack([p.vertices for p in silla])*ESCALA
    silla_cotas = [(p.vertices.min(0)*ESCALA, p.vertices.max(0)*ESCALA) for p in silla]
    mesa_cotas = [(p.vertices.min(0)*ESCALA, p.vertices.max(0)*ESCALA) for p in mesa]
    respaldo_a, respaldo_b = respaldo.vertices.min(0)*ESCALA, respaldo.vertices.max(0)*ESCALA
    apoyo = mesa_cotas[0][1][1]+3

    vajilla = traslado([perfil('tazon', [(0, 0), (39, 0), (50, 4), (67, 17), (87, 46), (94, 60),
                                         (90, 64), (85, 60), (78, 43), (61, 19), (43, 9), (0, 9)],
                               ESCALA, [(6, 'junta_borde_tazon')])], [-276, apoyo, -56])
    cocina = [bloque('marco_pared', [0, 810, 1030], [2750, 1620, 42], 2, ESCALA),
              bloque('mueble_cubierta', [62, 853, 790], [1650, 36, 410], 9, ESCALA)]
    for i, x_panel in enumerate((-474, 60, 594)):
        cocina.append(bloque(f'mueble_panel_{i}', [x_panel, 440, 761], [525, 790, 340], 5, ESCALA))
        cocina.append(bloque(f'mueble_tirador_{i}', [x_panel, 751, 582], [126, 13, 22], 4, ESCALA))

    x = np.unique(np.r_[np.linspace(-732, 732, 37), -625, 625, -642, 642,
                        respaldo_a[0]-32, respaldo_b[0]+32])
    u = np.linspace(1., 0., 18)
    zt = np.r_[np.linspace(-405, 375, 19)[1:], 409, 438, 456]
    xx, uu = np.meshgrid(x, u)
    xp, zp = np.meshgrid(x, zt)
    lado = suave((abs(x)-625)/115)
    alto_union = apoyo - 63*lado
    hombros = suave((abs(xx-CENTRO_SILLA)-313)/178)
    ondas = np.sin(xx*.021+.67+uu*.83) + .35*np.sin(xx*.040+1.78-uu*.46)
    delante = -405 - 151*np.sin(uu*np.pi/2) - (17*ondas+3*uu)*uu
    caida = alto_union - 244*uu + (6*np.sin(xx*.013+.55)+4*np.sin(xx*.024))*uu**1.6
    posterior = np.minimum(apoyo-71*suave((zp-375)/86), alto_union)

    def malla(t):
        plano_silla, arrastre = MOVIMIENTO(t)
        # Restringe primero la franja del respaldo; a los lados cede progresivamente.
        guia = max(plano_silla, arrastre)
        recorrido = np.maximum(guia-delante, 0)*(1-hombros)
        compresion = suave(recorrido/132) * np.sin(uu*np.pi/2)
        pesos_x = .75+.25*np.sin(xx*.029+3.3*uu)
        y = caida + (49*uu+9*np.sin(8.3*uu+xx*.024))*compresion*pesos_x
        zz = delante+recorrido
        paño = np.concatenate((np.stack((xx, y, zz), -1), np.stack((xp, posterior, zp), -1)))
        return paño, plano_silla

    plano = plano_fijo([-1560, 1440, -2110], [-40, 570, -331], 43, cuadro)

    def escena(t):
        paño, z_resto = malla(t)
        detalle = [dobladillo(paño, ESCALA)]
        for i, (centro, ext, giro) in enumerate(((-550, 10, 1.1), (-399, 12, -1.3), (-227, 12, -1.2),
                                                 (-104, 10, -1.8), (63, 11, 1.35), (289, 9, -.9),
                                                 (470, 13, 1.55), (591, 13, 1.15))):
            v = np.linspace(0, 1, 42)
            fila = 1.15+ext*v
            c0 = np.interp(centro, x, np.arange(len(x)))
            columna = c0+giro*(v**1.7-.37*v)
            detalle.append(curva_de_malla(paño, np.c_[fila, columna], f'pliegue_mantel_{i}'))
        solo = 1 + 12*suave((z_resto+560)/127)
        if solo > 4:
            v = np.linspace(0, 1, 42)
            for i, (c0, sentido, f0) in enumerate(((-106, -1, 5.2), (-108, -1, 9.2), (449, 1, 7.1))):
                fila = f0+(.3+1.2*v)*v
                col = np.interp(c0+sentido*solo*5*v, x, np.arange(len(x)))
                detalle.append(curva_de_malla(paño, np.c_[fila, col], f'pliegue_contacto_{i}'))
        piezas_silla = traslado(silla, [0, 0, z_resto-superficie_silla])
        return plano, [*mesa, *piezas_silla, *cocina, *vajilla, Tela('mantel', paño, detalle, ESCALA)], []

    def fuera(minimos, maximos, a, b):
        # Una cara completa queda al otro lado de al menos un plano de la caja.
        return np.maximum(minimos-b, a-maximos).max(1).min()

    caras = caras_de_malla(len(u)+len(zt), len(x))
    reposo, _ = malla(0)
    def medir(fin):
        datos, contacto = [], []
        desplazamientos, retorno = [], []
        cruce_mesa_silla = min(a[2] - (silla_verts[:, 2].max()-superficie_silla-430.) for a, _ in mesa_cotas)
        for t in instantes(fin, TIEMPOS):
            paño, limite = malla(t)
            a = paño.reshape(-1, 3)[caras]
            bajos, altos = a.min(1), a.max(1)
            traslada = np.array([0, 0, limite-superficie_silla])
            holgura_silla = min(fuera(bajos, altos, f+traslada, d+traslada) for f, d in silla_cotas)
            holgura_mesa = min(fuera(bajos, altos, f, d) for f, d in mesa_cotas)
            elegibles = ((paño[..., 0] >= respaldo_a[0]+16) & (paño[..., 0] <= respaldo_b[0]-16)
                          & (paño[..., 1] >= respaldo_a[1]+16) & (paño[..., 1] <= respaldo_b[1]-16))
            toca = elegibles & (abs(paño[..., 2]-limite) < 1e-7)
            contacto.append((float(t), int(toca.sum())))
            indice = len(u)-1
            datos.append([t, holgura_silla, holgura_mesa, cruce_mesa_silla, np.diff(paño[..., 0], axis=1).min(),
                          np.diff(paño[:len(u), :, 1], axis=0).min(), np.diff(paño[indice:, :, 2], axis=0).min(),
                          (-405-paño[:indice, :, 2]).min(), paño[..., 1].min(), silla_verts[:, 1].min()])
            desplazamientos.append([float((paño[..., 2]-reposo[..., 2]).max()),
                                    float((paño[0, :, 1]-reposo[0, :, 1]).max())])
            retorno.append(float(abs(paño-reposo).max()))
        contactos = [(t, n) for t, n in contacto if n]
        if not contactos or retorno[-1] > 1e-6:
            raise ValueError('Falta contacto real o el mantel no regresó a su pose.')
        empuje, alza = np.max(desplazamientos, axis=0)
        reposo_tras_retirada = next(d for (t, _), d in zip(contacto, retorno, strict=True) if t >= 2.38)
        return medir_margenes(datos, ['s', 'tela_silla_mm', 'tela_mesa_mm', 'silla_mesa_mm', 'paso_x_mm',
                                      'paso_y_colgante_mm', 'paso_z_tablero_mm', 'separacion_de_ramas_mm',
                                      'tela_piso_mm', 'silla_piso_mm'],
                              dict(frecuencia_hz=HZ, primer_contacto_s=contactos[0][0],
                                   ultimo_contacto_s=contactos[-1][0], instantes_en_contacto=len(contactos),
                                   max_nodos_en_contacto=max(n for _, n in contactos),
                                   empuje_maximo_mm=float(empuje), alza_maxima_borde_mm=float(alza),
                                   deformacion_a_2_38_s_mm=reposo_tras_retirada,
                                   diferencia_final_mm=retorno[-1], cuentas_contacto=contacto))

    return escena, pesos, medir
