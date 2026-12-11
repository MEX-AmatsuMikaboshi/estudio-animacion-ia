"""Una ráfaga recorre una cortina anclada a la parte de arriba del marco."""
import numpy as np

from cama import ESCALA, bloque, curva, plano_fijo
from tela import Tela, borde_de_malla, caras_de_malla, dobladillo
from apoyos import HZ, claves, instantes, tinta

CLAVES = [0, .31, .61, .93, 1.28, 1.57, 1.88, 2.22, 2.52]
RAFAGA = claves(CLAVES, [0., 0., .28, 1., .41, .75, .14, .20, 0.])
ANCHO, LARGO = 684., 1010.
CABECERA = 2118.
Z_CARRIL = -79.


def cruz(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def preparar(cuadro):
    u, v = np.meshgrid(np.linspace(0, 1, 27), np.linspace(0, 1, 23))
    fase = 8*np.pi*u + .29*np.sin(11*u) + .33*v
    x_quieta = -605+ANCHO*u+8*np.sin(3*np.pi*u)
    z_quieta = Z_CARRIL-22-19*v+(13+20*v)*np.cos(fase)
    caida = LARGO + 9*np.sin(3.1*np.pi*u+.3) + 7*np.cos(fase)
    dy = -caida[:-1]/(v.shape[0]-1)
    tramos_y = np.hypot(dy, np.diff(z_quieta, axis=0))
    dx_quieta, dz_quieta = np.diff(x_quieta, axis=1), np.diff(z_quieta, axis=1)
    y_quieta = CABECERA + np.r_[np.zeros_like(dy[:1]), np.cumsum(dy, axis=0)]
    tramos_x = np.sqrt(dx_quieta**2+dz_quieta**2+np.diff(y_quieta, axis=1)**2)
    angulo_quieto = np.arctan2(dz_quieta, dx_quieta)

    def malla(t):
        retraso = .63*v
        empuje = RAFAGA(t-retraso)
        viaje = 2*np.pi*(t-.41*v)
        giro = .22*v*empuje*np.cos(fase-viaje+2.1*u) + .17*v**2*empuje*np.sin(viaje+2.8*u)
        angulo = angulo_quieto+.5*(giro[:, 1:]+giro[:, :-1])
        y = y_quieta
        medio_x = (x_quieta[:, :1]+x_quieta[:, -1:])/2
        medio_z = z_quieta.mean(1, keepdims=True)-250*v**1.55*empuje
        cos, sin = np.cos(angulo), np.sin(angulo)
        for _ in range(10):
            cuerda = np.sqrt(np.maximum(tramos_x**2-np.diff(y, axis=1)**2, 0.))
            x = np.c_[np.zeros(len(v)), np.cumsum(cuerda*cos, axis=1)]
            z = np.c_[np.zeros(len(v)), np.cumsum(cuerda*sin, axis=1)]
            x += medio_x-x[:, -1:]/2
            z += medio_z-z.mean(1, keepdims=True)
            avance = np.sqrt(np.maximum(tramos_y**2-np.diff(z, axis=0)**2-np.diff(x, axis=0)**2, 0.))
            y = CABECERA - np.r_[np.zeros_like(avance[:1]), np.cumsum(avance, axis=0)]
        return np.stack((x, y, z), -1)

    marco = [bloque(f"ventana_jamba_{i}", [i*605, 1608, 32], [50, 1017, 62], 3, ESCALA) for i in (-1, 1)]
    marco += [bloque(f"ventana_travesaño_{i}", [0, y, 32], [1160, 50, 62], 3, ESCALA)
              for i, y in enumerate((1125, 2091))]
    marco += [bloque("ventana_cruz_vertical", [0, 1608, 37], [36, 916, 49], 3, ESCALA),
              bloque("ventana_cruz_horizontal_d", [299, 1560, 37], [562, 33, 49], 3, ESCALA),
              bloque("ventana_cruz_horizontal_i", [-299, 1560, 37], [562, 33, 49], 3, ESCALA),
              bloque("ventana_alfeizar", [0, 1083, 28], [1322, 26, 128], 5, ESCALA),
              bloque("ventana_carril", [0, CABECERA+12, Z_CARRIL-21], [1330, 24, 53], 5, ESCALA)]
    for s in (-1, 1):
        marco.append(bloque(f"ventana_soporte_{s}", [s*630, CABECERA+16, -28], [27, 15, 91], 3, ESCALA))

    def escena(t):
        xyz = malla(t)
        guias = [dobladillo(xyz, ESCALA, .28)]
        for i, (columna, desde, hasta) in enumerate(((3, 2, 20), (6, 6, 18), (9, 1, 21), (12, 4, 19),
                                                    (15, 2, 21), (18, 5, 18), (21, 1, 20), (24, 3, 21))):
            guias.append(curva(xyz[desde:hasta, columna]/ESCALA, f"pliegue_cortina_{i}", False, "arista"))
        return [*marco, Tela("cortina", xyz, guias, ESCALA)], []

    def medir(fin):
        inicio = malla(0)
        registros = []
        z_ventana = min(float(p.vertices[:, 2].min()*ESCALA) for p in marco
                        if p.pieza.nombre.startswith("ventana_") and p.pieza.nombre not in
                        ("ventana_carril", "ventana_soporte_-1", "ventana_soporte_1"))
        ids = caras_de_malla(*u.shape)
        borde = borde_de_malla(*u.shape)
        a, b = np.triu_indices(len(borde), 2)
        pares = ~((a == 0) & (b == len(borde)-1))
        a, b = a[pares], b[pares]
        for t in instantes(fin, CLAVES):
            xyz = malla(t)
            longitudes_y = np.linalg.norm(np.diff(xyz, axis=0), axis=-1)
            largo_x = np.linalg.norm(np.diff(xyz, axis=1), axis=-1)
            xy = xyz.reshape(-1, 3)[:, :2]
            caras = xy[ids]
            areas = -cruz(caras[:, 1]-caras[:, 0], caras[:, 2]-caras[:, 0])/2
            puntas = xy[borde]
            siguientes = np.roll(puntas, -1, axis=0)
            p, q, r, s = puntas[a], siguientes[a], puntas[b], siguientes[b]
            cerca = (np.maximum(np.minimum(p, q), np.minimum(r, s)) <=
                     np.minimum(np.maximum(p, q), np.maximum(r, s))).all(axis=1)
            corte = cerca & (cruz(q-p, r-p)*cruz(q-p, s-p) <= 0) & (cruz(s-r, p-r)*cruz(s-r, q-r) <= 0)
            registros.append([t, float(abs(xyz[0]-inicio[0]).max()), z_ventana-xyz[:, :, 2].max(),
                              float(areas.min()),
                              float((inicio[-1, :, 2]-xyz[-1, :, 2]).max()),
                              float((xyz[-1, :, 1]-inicio[-1, :, 1]).max()),
                              float(abs(longitudes_y-tramos_y).max()),
                              float(abs(largo_x/tramos_x-1).max()*100), int(corte.sum())])
        a = np.array(registros)
        # Una frontera simple y caras de la misma orientación descartan un cruce en la proyección x-y.
        assert a[:, 3].min() > 0 and a[:, 8].max() == 0, (a[:, 3].min(), a[:, 8].max())
        assert a[:, 1].max() < 1e-8 and a[:, 2].min() > 0 and a[:, 6].max() < 1e-8
        assert a[:, 7].max() < .05, a.max(axis=0)
        return dict(instantes=len(a), frecuencia_hz=HZ, cruces_propios=0, cruces_marco=0, malla=list(u.shape),
                    holgura_minima_marco_mm=float(a[:, 2].min()), error_anclaje_mm=float(a[:, 1].max()),
                    avance_maximo_dobladillo_mm=float(a[:, 4].max()), alza_maxima_mm=float(a[:, 5].max()),
                    error_maximo_tramo_vertical_mm=float(a[:, 6].max()),
                    cambio_maximo_tramo_horizontal_pct=float(a[:, 7].max()),
                    area_minima_proyectada_mm2=float(a[:, 3].min()),
                    columnas=["s", "error_anclaje_mm", "holgura_marco_mm", "area_minima_mm2", "vuelo_mm",
                              "alza_mm", "error_vertical_mm", "cambio_horizontal_pct", "cruces_borde"],
                    datos=a.tolist())

    plano = plano_fijo([1685, 1775, -2390], [0, 1600, -58], 50, cuadro)
    return plano, escena, tinta, medir
