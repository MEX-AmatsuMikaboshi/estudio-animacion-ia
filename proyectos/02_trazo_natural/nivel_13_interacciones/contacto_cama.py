"""Una zona de apoyo plana se hunde y arrastra los pliegues del paño."""
import numpy as np

from apoyos_t52 import ESCALA, bloque, celular, curva_de_malla, libro, medir_margenes, parametros, pesos, suave, traslado
from cama import almohada, carcasa, plano_fijo
from apoyos import HZ, claves, instantes
from tela import Tela, caras_de_malla, dobladillo

LIBRO = (-120., -325., 101., 128., 110.)
CELULAR = (666., 386., 42., 83., 62.)
T_LIBRO = (0., .25, .36, .49, .58, .74, .93, 1.14, 1.35)
T_CELULAR = (0., 1.58, 1.70, 1.91, 2.08, 2.23, 2.45, 2.70)
CAIDA = claves(T_LIBRO, [(281, 0), (281, 0), (209, 0), (0, 0), (0, 49),
                       (0, 26), (0, 36), (0, 31), (0, 32)])
APOYO = claves(T_CELULAR, [(122, 0), (122, 0), (116, 0), (45, 0), (0, 0),
                           (0, 9.5), (0, 5.8), (0, 7)])


def zona(x, z, huella):
    cx, cz, wx, wz, salida = huella
    dx = np.maximum(abs(x-cx)-wx, 0)
    dz = np.maximum(abs(z-cz)-wz, 0)
    return 1-suave(np.hypot(dx, dz)/salida)


def preparar(cuadro):
    p = parametros('cama')
    w, largo = p['ancho_colchon']/2, p['largo_colchon']
    piso, alto = p['apoyo_colchon'], p['grosor_colchon']
    y0 = piso+alto
    pie, cabeza = -27-largo/2, -27+largo/2
    archivo_libro, v_libro = libro()
    archivo_cel, v_cel = celular()
    base = carcasa(p)
    base += [almohada(s*354.5, p['largo']/2-54, y0, *p['almohada'], i)
             for i, s in enumerate((-1, 1), 1)]
    base += [bloque('marco_pared', [0, 695, 1136], [2180, 1390, 50], 2, ESCALA),
             bloque('marco_zoclo', [0, 67, 1105], [2180, 72, 13], 3, ESCALA)]

    x = np.unique(np.r_[np.linspace(-w+45, w-45, 25), -w, w, -w+16, w-16,
                         LIBRO[0]-LIBRO[2], LIBRO[0]+LIBRO[2],
                         CELULAR[0]-CELULAR[2], CELULAR[0]+CELULAR[2]])
    z = np.unique(np.r_[np.linspace(pie+48, 245, 20),
                         np.linspace(262, cabeza-48, 14), pie, pie+17, cabeza-17, cabeza,
                         LIBRO[1]-LIBRO[3], LIBRO[1]+LIBRO[3],
                         CELULAR[1]-CELULAR[3], CELULAR[1]+CELULAR[3]])
    n = np.searchsorted(z, 245., side='right')
    xt = np.r_[-w-113, -w-71, -w-37, x, w+40, w+79, w+116]
    zt = np.r_[pie-107, pie-63, pie-30, z[:n]]
    xx, zz = np.meshgrid(x, z)
    xtt, ztt = np.meshgrid(xt, zt)

    def esquinas(a, b):
        punta = np.maximum(pie+87-b, b-(cabeza-87))
        factor = suave(punta/87)*suave((abs(a)-(w-82))/82)
        return a - np.sign(a)*28*factor

    bordes = np.maximum(1-suave((w-abs(xx))/41),
                         1-suave(np.minimum(zz-pie, cabeza-zz)/43))
    # La última hilera forma el canto inferior. El borde superior baja en varios pasos.
    forma = y0-(alto-20)*bordes
    mx, tx = esquinas(xx, zz), esquinas(xtt, ztt)
    colch_libro, colch_cel = zona(xx, zz, LIBRO), zona(xx, zz, CELULAR)
    cob_libro = zona(xtt, ztt, LIBRO)
    caida_cobija = np.hypot(np.maximum(abs(xtt)-(w-29), 0)*.90,
                            np.maximum((pie+31)-ztt, 0)*.96)
    drape = y0 + 4-caida_cobija
    bajo = np.maximum(abs(xtt)-w+6, pie+7-ztt)
    drape += suave(bajo/82)*(12*np.sin(xtt/85+ztt/103)+5*np.sin(xtt/29-ztt/112))
    inter = (slice(3, None), slice(3, -3))
    respiro = 14*(np.sin(xtt/138+ztt/82)**2)*suave((1-cob_libro)*6)
    # En la meseta se conserva el espesor de 4 mm. Alrededor nacen crestas bajas.
    radio = np.arctan2((ztt-LIBRO[1])/1.2, xtt-LIBRO[0])
    pliegues = np.sin(4*radio+.45+.003*(ztt-LIBRO[1]))**4
    anillo = np.sin(np.pi*cob_libro)**2

    def superficies(baja_libro, baja_cel):
        yy = forma-baja_libro*colch_libro-baja_cel*colch_cel
        colch = np.stack((mx, yy, zz), -1)
        yt = np.maximum(drape, piso+47)-baja_libro*cob_libro+respiro
        yt[inter] = np.maximum(yy[:n]+4+respiro[inter], yt[inter])
        yt += .30*baja_libro*anillo*pliegues
        ropa = np.stack((tx, yt, ztt), -1)
        return colch, ropa

    planos = (plano_fijo([1290, 1510, -1830], [-62, 594, -283], 48, cuadro),
              plano_fijo([2280, 1430, -265], [662, 594, 363], 26, cuadro))

    def escena(t):
        aire_l, baja_l = CAIDA(t)
        aire_c, baja_c = APOYO(t)
        colch, ropa = superficies(baja_l, baja_c)
        largo_guia = np.arange(colch.shape[0])
        costura = [curva_de_malla(colch, np.c_[largo_guia, np.full(len(largo_guia), s)],
                                 f'junta_colchon_{i}')
                   for i, s in enumerate((.72, colch.shape[1]-1.72))]
        arropado = [dobladillo(ropa, ESCALA)]
        for i, (r, u) in enumerate(((7, 1), (12, -1), (17, 1), (22, -1))):
            ancho = ropa.shape[1]-1
            c = np.linspace(.4, 5.3, 21)
            arropado.append(curva_de_malla(ropa, np.c_[r+.038*c**2, c if u < 0 else ancho-c],
                                           f'pliegue_caida_{i}'))
        if baja_l > 1:
            u = np.linspace(0, 1, 45)
            for i, (a, longitud, comba) in enumerate(((-2.60, 102, -.18), (-1.88, 75, .18),
                    (-.83, 143, .22), (.52, 91, -.20), (2.66, 92, .22))):
                raiz = 1/max(abs(np.cos(a))/LIBRO[2], abs(np.sin(a))/LIBRO[3])
                r = raiz+7+longitud*min(baja_l/35, 1)*u
                direccion = a+comba*u**1.6
                xg = np.interp(LIBRO[0]+r*np.cos(direccion), xt, np.arange(len(xt)))
                zg = np.interp(LIBRO[1]+r*np.sin(direccion), zt, np.arange(len(zt)))
                arropado.append(curva_de_malla(ropa, np.c_[zg, xg], f'pliegue_presion_{i}'))
        if baja_c > 1:
            r = np.linspace(0, 1, 28)
            for i, (sentido, longitud) in enumerate(((1, 39), (-1, 29))):
                alcance = min(baja_c/9.5, 1)
                px = CELULAR[0]-25-28*alcance*r
                pz = CELULAR[1]+sentido*(CELULAR[3]+longitud*alcance*r+.20*longitud*r**2)
                c = np.interp(px, x, np.arange(len(x)))
                f = np.interp(pz, z, np.arange(len(z)))
                costura.append(curva_de_malla(colch, np.c_[f, c], f'pliegue_colchon_celular_{i}'))
        piezas = [*base, Tela('cama_colchon_blando', colch, costura, ESCALA),
                  Tela('cama_cobija', ropa, arropado, ESCALA)]
        piezas += traslado(archivo_libro, (LIBRO[0], y0+4-baja_l+aire_l, LIBRO[1]))
        if t >= 1.58:
            piezas += traslado(archivo_cel, (CELULAR[0], y0-baja_c+aire_c, CELULAR[1]))
        return planos[int(t >= 1.58)], piezas, []

    def candidatos(malla, verts, huella):
        ids = caras_de_malla(*malla.shape[:2])
        xz = malla.reshape(-1, 3)[ids][:, :, [0, 2]]
        bajo, alto_p = xz.min(1), xz.max(1)
        lados = verts[:, [0, 2]]+huella[:2]
        cruza = ((alto_p >= lados.min(0)) & (bajo <= lados.max(0))).all(1)
        if not cruza.any():
            raise ValueError('La huella quedó fuera de su apoyo.')
        return ids[cruza]

    normal, tendida = superficies(0, 0)
    huella_libro = candidatos(tendida, v_libro, LIBRO)
    huella_cel = candidatos(normal, v_cel, CELULAR)

    def medir(fin):
        datos, cargas = [], []
        for t in instantes(fin, [*T_LIBRO, *T_CELULAR]):
            aire_l, baja_l = CAIDA(t)
            aire_c, baja_c = APOYO(t)
            colch, ropa = superficies(baja_l, baja_c)
            sep_l = y0+4-baja_l+aire_l-ropa.reshape(-1, 3)[huella_libro, 1].max()
            sep_c = y0-baja_c+aire_c-colch.reshape(-1, 3)[huella_cel, 1].max()
            capa = (ropa[inter][..., 1]-colch[:n, :, 1]).min()
            paso_x = min(np.diff(colch[..., 0], axis=1).min(), np.diff(ropa[..., 0], axis=1).min())
            paso_z = min(np.diff(colch[..., 2], axis=0).min(), np.diff(ropa[..., 2], axis=0).min())
            holgura_base = ropa[..., 1].min()-(piso+28)
            datos.append([t, sep_l, sep_c, capa, paso_x, paso_z, holgura_base])
            cargas.append([baja_l, baja_c])
        cargas = np.asarray(cargas)
        return medir_margenes(datos, ['s', 'libro_cobija_mm', 'celular_colchon_mm', 'cobija_colchon_mm',
                                      'paso_x_mm', 'paso_z_mm', 'cobija_base_mm'],
                              dict(frecuencia_hz=HZ, contacto_libro_s=T_LIBRO[3], contacto_celular_s=T_CELULAR[4],
                                   hundimiento_maximo_mm=cargas.max(0).tolist(),
                                   hundimiento_final_mm=cargas[-1].tolist(),
                                   orden_hundimientos=['libro', 'celular'], huella_libro_caras=len(huella_libro),
                                   huella_celular_caras=len(huella_cel), registros_hundimiento_mm=cargas.tolist()))

    return escena, pesos, medir
