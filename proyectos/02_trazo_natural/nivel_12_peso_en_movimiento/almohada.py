"""Almohada con volumen constante y colchón con un hundimiento localizado."""
import numpy as np
from scipy.spatial import ConvexHull

from cama import ESCALA, PROYECTO, Superficie, almohada, carcasa, curva, leer, plano_fijo
from apoyos import HZ, apoyo, claves, distancia_a_huella, instantes, tinta

TIEMPOS = [0, .20, .37, .49, .58, .71, .84, .96, 1.08, 1.20, 1.42, 1.66]
# Aire bajo la almohada, escala vertical, inclinación y hundimiento del colchón.
GESTO = claves(TIEMPOS, [(580, 1, -19, 0), (580, 1, -19, 0), (435, 1.055, -15, 0),
                         (200, 1.13, -9, 0), (0, 1.04, -3, 0), (0, .66, 0, 45),
                         (5, .91, 2, 9), (26, 1.014, 3, 0), (0, .98, 1, 1),
                         (0, .87, 0, 18), (0, .93, 0, 9), (0, .92, 0, 11)])
HUELLA = (180., -295., 456., 343.)


def preparar(cuadro):
    p = leer(PROYECTO / "catalogo_objetos/cama/guion.json")["parametros"]
    base = carcasa(p)
    techo = p["apoyo_colchon"] + p["grosor_colchon"]
    ancho, fondo, alto = p["almohada"]
    modelo = almohada(0, fondo*.47, 0, ancho, fondo, alto*1.22, 2)
    originales = modelo.vertices*ESCALA
    aros_modelo = originales.reshape(-1, 40, 3)
    volumen = ConvexHull(originales).volume

    def pose(t):
        aire, sx, angulo, baja = GESTO(t)
        c, s = np.cos(np.deg2rad(angulo)), np.sin(np.deg2rad(angulo))
        giro = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
        factor = np.array([1/np.sqrt(sx), sx, 1/np.sqrt(sx)])
        y_minimo = (originales*factor @ giro)[:, 1].min()
        x = HUELLA[0]-65*np.clip((.71-t)/.51, 0, 1)
        traslado = [x, techo-baja+aire-y_minimo, HUELLA[1]]
        return lambda puntos: (puntos*factor @ giro) + traslado, aire, baja

    def escena(t):
        deformar, _, baja = pose(t)
        aros = (deformar(originales)/ESCALA).reshape(-1, 40, 3)
        detalles = [curva(deformar((g.puntos[:-1] if g.cerrada else g.puntos)*ESCALA)/ESCALA,
                          g.nombre, g.cerrada, "arista") for g in modelo.detalles]
        for i in (1, 11, 20, 30):
            puntos = aros_modelo[[4, 5, 6], [i, (i+1) % 40, (i+2) % 40]]
            detalles.append(curva(deformar(puntos)/ESCALA, f"pliegue_almohada_{i}", False, "arista"))
        cojin = Superficie("almohada", aros, detalles)
        colchon = apoyo("cama_colchon", [0., p["apoyo_colchon"], -27.], p["ancho_colchon"],
                        p["largo_colchon"], p["grosor_colchon"], HUELLA, baja)
        return [*base, colchon, cojin], []

    def medir(fin):
        datos = []
        for t in instantes(fin, TIEMPOS):
            deformar, aire, baja = pose(t)
            v = deformar(originales)
            distancia = v[:, 1].min()-(techo-baja)
            huella = distancia_a_huella(v, HUELLA)
            error_volumen = 100*(ConvexHull(v).volume/volumen-1)
            datos.append([t, aire, baja, distancia, huella, error_volumen, np.ptp(v[:, 1])])
        datos = np.array(datos)
        assert datos[:, 3].min() > -1e-7 and datos[:, 4].min() > 0
        assert abs(datos[:, 5]).max() < 1e-7
        return dict(instantes=len(datos), frecuencia_hz=HZ, penetraciones=0, contacto_s=.58,
                    hundimiento_maximo_mm=float(datos[:, 2].max()), hundimiento_final_mm=float(datos[-1, 2]),
                    rebote_maximo_mm=float(datos[datos[:, 0] >= .80, 1].max()),
                    holgura_minima_mm=float(datos[:, 3].min()), margen_minimo_huella_mm=float(datos[:, 4].min()),
                    error_volumen_max_pct=float(abs(datos[:, 5]).max()),
                    columnas=["s", "aire_mm", "hundimiento_mm", "separacion_mm", "margen_huella_mm",
                              "error_volumen_pct", "alto_almohada_mm"], datos=datos.tolist())

    plano = plano_fijo([2440, 1770, -2910], [80, 610, -140], 53, cuadro)
    return plano, escena, tinta, medir
