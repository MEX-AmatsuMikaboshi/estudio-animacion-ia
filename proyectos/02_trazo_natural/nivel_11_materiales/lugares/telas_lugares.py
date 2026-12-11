"""Poses asentadas de toalla, mantel y cortina con la simulación de T45."""
import numpy as np

from cama import bloque
from ensambles import curva
from tela import Obstaculo, Tela, caras_de_malla, cruces_de_tela, dobladillo, enlaces_de_malla, malla_de_tela


def barra(nombre, x, y, z, pared, ancho, radio, escala):
    barra_central = bloque(nombre + "_barra", [x, y, z], [ancho, 2*radio, 2*radio], radio*.85, escala)
    largo = pared-z
    soportes = [bloque(f"{nombre}_soporte_{i}", [x+i*(ancho/2-12), y, z+largo/2],
                       [24, 27, largo], 5, escala) for i in (-1, 1)]
    return [barra_central, *soportes]


def pared_trasera(z, y, escala):
    return bloque("pared_fisica", [0, y, z+50], [7000, 4000, 100], 5, escala)


def auditar(tela, piezas, escala):
    caras = tela.triangulos*escala
    caja = np.array([caras.min(axis=(0, 1)), caras.max(axis=(0, 1))])
    pruebas = {}
    for pieza in piezas:
        xy = pieza.vertices*escala
        lo, hi = xy.min(0), xy.max(0)
        distancia = np.linalg.norm(np.maximum(np.maximum(lo-caja[1], caja[0]-hi), 0))
        if distancia > 0:
            pruebas[pieza.pieza.nombre] = dict(triangulos_interiores=0, cota_por_cajas_mm=float(distancia))
        else:
            pruebas[pieza.pieza.nombre] = Obstaculo(xy).auditar(caras)
    return pruebas


def asentar(nombre, posiciones, reposo, fijados, apoyos, escala, pliegues, flexion, *, nivel_fijo=False):
    obstaculos = {p.pieza.nombre: Obstaculo(p.vertices*escala) for p in apoyos}
    malla, medida = malla_de_tela(posiciones, reposo, fijados, obstaculos, flexion=flexion, margen=2.5)
    if nivel_fijo:
        # El suavizado de T45 puede arrastrar los nodos anclados cerca del borde.
        medida['ajuste_max_anclas_mm'] = float(np.linalg.norm(malla[fijados]-posiciones[fijados], axis=1).max())
        malla[fijados] = posiciones[fijados]
        nodos = malla.reshape(-1, 3)
        triangulos = nodos[caras_de_malla(*malla.shape[:2])]
        medida['cruces_propios'] = cruces_de_tela(triangulos)
        estiramiento = np.concatenate([np.linalg.norm(nodos[j]-nodos[i], axis=1)/largo - 1
                                       for i, j, largo, _, flex in enlaces_de_malla(reposo) if not flex])
        medida.update(estiramiento_p95_pct=float(np.quantile(estiramiento, .95)*100),
                      estiramiento_maximo_pct=float(estiramiento.max()*100))
    guias = [dobladillo(malla, escala, .32)]
    guias.extend(curva(puntos/escala, f"pliegue_tela_{i}", False, "arista")
                 for i, puntos in enumerate(pliegues(malla)))
    tela = Tela(nombre, malla, guias, escala)
    medida.update(triangulos=len(tela.triangulos), altura_mm=float(np.ptp(malla[:, :, 1])),
                  contactos=auditar(tela, apoyos, escala))
    return tela, medida


def toalla(plano, escala):
    x, y, z = -725., 385., plano["pared_z"]-64.
    soporte = barra("toallero", x, y, z, plano["pared_z"], 466, 12, escala)
    u, t = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(-220, 388, 31))
    radio = 19.
    arco = np.clip(t/radio, -np.pi/2, np.pi/2)
    largo = np.maximum(abs(t)-np.pi/2*radio, 0)
    vuelo = np.minimum(largo/125, 1)
    xx = x+198*u + (4*u+6*np.sin(3*t/170))*vuelo
    yy = y+radio*np.cos(arco)-largo + (10*np.sin(4*u)+5*u)*vuelo**2
    zz = z-radio*np.sin(arco)-np.sign(t)*vuelo*(8+5*np.cos(10*u+.2)+4*np.sin(16*u-.5))
    fijos = abs(t) < 20

    def pliegues(m):
        return [m[16:-3, 4], m[19:-5, 9], m[14:-2, 14], m[20:-4, 19],
                m[-3, 1:-1], m[-4, 1:-1]]

    planos = [*soporte, pared_trasera(plano['pared_z'], 700, escala)]
    tela, datos = asentar("toalla", np.stack((xx, yy, zz), -1), np.stack((198*u, t), -1),
                         fijos, planos, escala, pliegues, .24)
    datos["caida_bajo_la_barra_mm"] = float(y-tela.vertices[:, 1].min()*escala)
    return [*soporte, tela], datos


def cortina(plano, escala):
    y, z = 2090., plano["pared_z"]-66
    soporte = barra("cortinero", -710, y, z, plano["pared_z"], 1560, 10, escala)
    u, t = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 25))
    # Un paño corrido a la derecha deja libre más de la mitad de la ventana.
    fase = 7*np.pi*u+.42*np.sin(11*u) + .28*t
    xx = -493+532*u +(32*t**1.5)*(u-.18) + 6*np.sin(fase)*t
    yy = y+12-902*t + t**5*(11*np.sin(fase+.3)-13*u)
    zz = z-19+ (14+18*t)*np.cos(fase) - 16*t
    fijos = t == 0

    def pliegues(m):
        return [m[fra:-2, c] for c, fra in ((3, 1), (6, 4), (10, 2), (14, 5), (18, 1), (21, 3))]

    planos = [*soporte, pared_trasera(plano['pared_z'], 1600, escala)]
    reposo = np.stack((707*u, 909*t), -1)
    tela, datos = asentar("cortina", np.stack((xx, yy, zz), -1), reposo, fijos, planos,
                         escala, pliegues, .14)
    # Pasadores de tela desde el borde superior anclado hasta la barra.
    for c in (1, 5, 9, 13, 17, 21, 24):
        p = tela.vertices[c] * escala
        cumbre = np.array([p[0], y+12, z])
        tela.detalles.append(curva(np.array([p, cumbre, cumbre+[0, -11, 4]])/escala,
                                   f"presilla_{c}", False, "arista"))
    return [*soporte, tela], datos


def mantel(tablero, escala):
    limites = tablero.vertices*escala
    xi, _, zi = limites.min(0)
    xd, y, zd = limites.max(0)
    x0, z0 = (xi+xd)/2, (zi+zd)/2
    w, d = (xd-xi)/2, (zd-zi)/2
    abcisa = np.r_[np.linspace(-w-230, -w+2, 7)[:-1], np.linspace(-w+2, w-2, 25),
                   np.linspace(w-2, w+230, 7)[1:]]
    profundidad = np.r_[np.linspace(-d-255, -d+2, 8)[:-1], np.linspace(-d+2, d-2, 19),
                        np.linspace(d-2, d+105, 5)[1:]]
    x, z = np.meshgrid(abcisa, profundidad)
    u, v = x/(w+230), (z+d+255)/(2*d+360)
    dx = np.maximum(abs(x)-w, 0)
    dz = np.maximum(abs(z)-d, 0)
    fx, fz = np.minimum(dx/200, 1), np.minimum(dz/200, 1)
    xx = x-np.sign(x)*np.maximum(dx-25, 0)*.71 + fx*(15*np.sin(16*v+.2)+4*np.sin(31*v))
    zz = z-np.sign(z)*np.maximum(dz-25, 0)*.71 + fz*(13*np.sin(12*u+.7)+4*np.sin(26*u))
    yy = y+2.5-np.hypot(np.maximum(dx-28, 0), np.maximum(dz-28, 0))
    yy += fz*(8*np.sin(12*u)+7*u) + fx*9*np.sin(20*v)
    fijados = (abs(x) <= w-1) & (abs(z) <= d-1)

    def pliegues(m):
        return ([m[1:f, c] for c, f in ((4, 7), (10, 6), (16, 7), (22, 6), (29, 7), (33, 7))]
                + [m[f, -6:-1] for f in (7, 13, 20, 27)])

    tela, datos = asentar("mantel", np.stack((xx+x0, yy, zz+z0), -1), np.stack((x, z), -1),
                         fijados, [tablero], escala, pliegues, .19, nivel_fijo=True)
    datos['caida_bajo_tablero_mm'] = float(y-tela.vertices[:, 1].min()*escala)
    return tela, datos, y+2.5


def apoyos_en_mantel(tela, piezas, altura, escala):
    caras = tela.triangulos*escala
    u, v = (caras[:, 1:]-caras[:, :1])[:, :, [0, 2]].transpose(1, 0, 2)
    det = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]
    validos = abs(det) > 1e-9
    a, u, v, det = caras[validos], u[validos], v[validos], det[validos]
    maximo = 0.
    cantidad = 0
    for p in piezas:
        vertices = p.vertices*escala
        for punto in vertices[np.isclose(vertices[:, 1], altura, atol=1e-7, rtol=0)]:
            w = punto[[0, 2]]-a[:, 0, [0, 2]]
            s = (w[:, 0]*v[:, 1]-w[:, 1]*v[:, 0])/det
            t = (u[:, 0]*w[:, 1]-u[:, 1]*w[:, 0])/det
            dentro = (s >= -1e-7) & (t >= -1e-7) & (s+t <= 1+1e-7)
            y = (1-s-t)*a[:, 0, 1]+s*a[:, 1, 1]+t*a[:, 2, 1]
            if not dentro.any():
                raise ValueError(f"{p.pieza.nombre} queda fuera del mantel.")
            maximo = max(maximo, float(abs(y[dentro].max()-altura)))
            cantidad += 1
    if not cantidad:
        raise ValueError("No se midió ningún punto de apoyo sobre el mantel.")
    return dict(puntos=cantidad, error_max_mm=maximo)
