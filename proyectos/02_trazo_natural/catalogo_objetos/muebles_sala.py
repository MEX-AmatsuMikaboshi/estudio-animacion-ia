"""Muebles de la sala en milímetros. La cámara y las acciones viven aparte."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nivel_11_materiales"))
from cama import bloque, rectangulo_redondo
from ensambles import Superficie, curva
from tela import Tela, dobladillo


def punta(x, z, y, aro):
    return np.repeat([[x, y, z]], len(aro), axis=0)


def cojin_asiento(x, z, ancho, fondo, nivel, hundimiento, escala, indice):
    # Las dos últimas hileras y el centro comparten altura. Forman un apoyo
    # plano bajo la tapa del libro. La corona alrededor conserva su volumen.
    perfiles = [(0, .80, .80), (14, .95, .94), (42, 1, 1),
                (78, .99, .985), (105, .95, .90), (125, .80, .73),
                (126-.25*hundimiento, .55, .63),
                (125-hundimiento, .33, .49), (125-hundimiento, .29, .44)]
    aros = []
    for i, (y, ax, az) in enumerate(perfiles):
        a, b = ancho*ax/2, fondo*az/2
        xz = rectangulo_redondo(a, b, min(54*ax, a*.45, b*.45), z)
        ondula = (3.8*np.sin(np.linspace(0, 2*np.pi, len(xz), endpoint=False)*2+indice)
                  if 0 < i < 6 else 0)
        # El pespunte sigue las aristas del mismo anillo usado para la malla.
        aros.append(np.column_stack((x+xz[:, 0], nivel+y+np.zeros(len(xz))+ondula, xz[:, 1])))
    detalles = [curva(aros[3]/escala, "junta_pespunte", sub="arista")]
    for i, vertice in enumerate((17+indice, 22, 26-indice)):
        puntos = [aros[j][vertice+(j == 4 and i == 1)] for j in (3, 4, 5)]
        detalles.append(curva(np.array(puntos)/escala, f"pliegue_asiento_{i}", False, "arista"))
    if hundimiento > 8:
        for i, k in enumerate((15, 18, 23, 26)):
            puntos = np.array([aros[5][k], aros[6][k], aros[7][k]])
            detalles.append(curva(puntos/escala, f"pliegue_presion_{i}", False, "arista"))
    volumen = [punta(x, z, nivel, aros[0]), *aros,
               punta(x, z, nivel+125-hundimiento, aros[0])]
    return Superficie(f"sofa_asiento_{indice}", [v/escala for v in volumen], detalles)


def cojin_respaldo(x, z, ancho, inferior, superior, escala, indice):
    theta = np.linspace(0, 2*np.pi, 36, endpoint=False)
    ux, uy = (np.sign(v)*abs(v)**.55 for v in (np.cos(theta), np.sin(theta)))
    mitad = (superior-inferior)/2
    centro = inferior+mitad
    perfiles = [(-124, .27), (-110, .61), (-84, .85), (-54, .97),
                (-24, 1), (1, .95), (16, .70)]
    aros = []
    for avance, r in perfiles:
        xx = x + ancho/2*r*ux*(1+.023*uy) + 8*uy
        yy = centro + r*mitad*(uy+.026*ux) - 7*ux
        zz = z + avance + 37*uy*r + 6*np.sin(2*theta+indice)*r
        aros.append(np.column_stack((xx, yy, zz)))
    detalles = [curva(aros[4]/escala, "junta_funda", sub="arista")]
    for i, k in enumerate((5, 23) if indice == 0 else (14, 32, 34)):
        puntos = np.array([aros[j][k+(j == 1 and i == 0)] for j in (3, 2, 1)])
        detalles.append(curva(puntos/escala, f"pliegue_respaldo_{i}", False, "arista"))
    volumen = [np.repeat([[x, centro, z-132]], len(theta), axis=0), *aros,
               np.repeat([[x, centro, z+21]], len(theta), axis=0)]
    return Superficie(f"sofa_respaldo_{indice}", [v/escala for v in volumen], detalles)


def ubicacion_asientos(p):
    ancho, fondo = p["ancho"], p["fondo"]
    interior = ancho-2*p["brazo"]
    return interior/4, -fondo*.16, interior/2-16, fondo*.59


def sofa(p, escala, origen=(0, 0), hundimiento=0):
    ox, oz = origen
    w, d, h, brazo = (p[k] for k in ("ancho", "fondo", "alto", "brazo"))
    nivel = p["nivel_bastidor"]
    piezas = [
        bloque("sofa_bastidor", [ox, (nivel+58)/2, oz], [w, nivel-58, d], 36, escala),
        bloque("sofa_espaldar", [ox, (h+32+nivel)/2, oz+d/2-42],
               [w-2*brazo+18, h-32-nivel, 84], 26, escala),
        bloque("sofa_apoyo_respaldo", [ox, nivel+61.5, oz+d/2-116],
               [w-2*brazo-6, 123, 153], 31, escala),
    ]
    x, z, ancho, fondo = ubicacion_asientos(p)
    for i, signo in enumerate((-1, 1)):
        lateral = ox+signo*(w-brazo)/2
        piezas.append(bloque(f"sofa_brazo_{i}", [lateral, (h*.69+nivel)/2, oz],
                             [brazo, h*.69-nivel, d], 59, escala))
        for j, zz in enumerate((-d/2+91, d/2-91)):
            piezas.append(bloque(f"sofa_pie_{i}_{j}", [lateral, 29, oz+zz],
                                 [72, 58, 75], 5, escala))
        piezas.append(cojin_asiento(ox+signo*x, oz+z, ancho, fondo, nivel,
                                   hundimiento if i == 0 else 0., escala, i))
        piezas.append(cojin_respaldo(ox+signo*x, oz+d/2-141, ancho+4, nivel+123, h-10, escala, i))
    return piezas


def patas(p, origen):
    w, d, pata = (p[k] for k in ("ancho", "fondo", "pata"))
    return [(origen[0]+i*(w/2-pata/2-34), origen[1]+j*(d/2-pata/2-34))
            for i in (-1, 1) for j in (-1, 1)]


def mesa(p, escala, origen=(0, 0), apoyo=0):
    x, z = origen
    w, d, h, pata = (p[k] for k in ("ancho", "fondo", "alto", "pata"))
    grosor = p["tablero"]
    u = np.linspace(0, 1, 19)
    veta = []
    for i, (r, longitud, a) in enumerate(((-.33, .31, -.36), (-.29, .22, -.33), (.22, .34, .08))):
        puntos = np.column_stack((x+w*(a+longitud*u), np.full(len(u), apoyo+h+.25),
                                  z+d*(r+.012*np.sin(u*4+i))))
        veta.append(curva(puntos/escala, f"veta_{i}", False, "arista"))
    piezas = [bloque("mesa_tablero", [x, apoyo+h-grosor/2, z], [w, grosor, d], 16, escala, veta)]
    for i, (px, pz) in enumerate(patas(p, origen)):
        r = pata/2-7
        piso = curva(np.array([(px-r, apoyo, pz-r), (px+r, apoyo, pz-r),
                               (px+r, apoyo, pz+r)])/escala, "junta_apoyo", False, "arista")
        piezas.append(bloque(f"mesa_pata_{i}", [px, apoyo+(h-grosor)/2, pz],
                             [pata, h-grosor, pata], 7, escala, [piso]))
    return piezas


def malla_alfombra(p, origen=(0, 0), pata=None, alto=0):
    x, z = origen
    w, d, esp = (p[k] for k in ("ancho", "fondo", "espesor"))
    ex = np.array([-w/2, -w/2+9, w/2-9, w/2])+x
    ez = np.array([-d/2, -d/2+9, d/2-9, d/2])+z
    xs = np.linspace(ex[1], ex[2], 25)
    zs = np.linspace(ez[1], ez[2], 17)
    if pata is not None:
        xp, zp, r = pata
        # La cresta empieza después de la cara de avance de la pata. La
        # malla incluye esa cara y la anchura real de la huella.
        xs = np.r_[xs, xp+np.array([-r, r, r+24, r+54, r+92, r+140, r+182, r+230])]
        zs = np.r_[zs, zp+np.array([-190, -115, -r, 0, r, 115, 190])]
    xs = np.unique(np.clip(np.r_[xs, ex], ex[0], ex[-1]))
    zs = np.unique(np.clip(np.r_[zs, ez], ez[0], ez[-1]))
    xx, zz = np.meshgrid(xs, zs)
    interior = (xx > ex[0]) & (xx < ex[-1]) & (zz > ez[0]) & (zz < ez[-1])
    yy = np.where(interior, esp, 0.).astype(float)
    if pata is not None:
        u = (xx-xp-r)/230
        lateral = np.maximum(1-((zz-zp)/190)**2, 0)**2
        crestas = np.sin(np.pi*np.clip(u, 0, 1))**1.8
        crestas *= .71+.29*np.cos(2*np.pi*(np.clip(u, 0, 1)-.30))
        yy += alto*crestas*lateral*interior
    return np.stack((xx, yy, zz), -1)


def alfombra(p, escala, origen=(0, 0), pata=None, alto=0):
    malla = malla_alfombra(p, origen, pata, alto)
    detalles = [dobladillo(malla, escala, .85)]
    # Costura interior formada por aristas de la malla, también al arrugarse.
    interior = malla[2:-2, 2:-2]
    ribete = np.vstack([interior[0], interior[1:, -1], interior[-1, -2::-1], interior[-2:0:-1, 0]])
    detalles.append(curva(ribete/escala, "junta_ribete", sub="arista"))
    if pata is not None and alto > 0:
        x, z, r = pata
        xs, zs = malla[0, :, 0], malla[:, 0, 2]
        for i, (dx, rango) in enumerate(((92, 175), (140, 136), (54, 120))):
            rows = np.flatnonzero(abs(zs-z) < rango)
            col = int(np.argmin(abs(xs-(x+r+dx))))
            if len(rows) >= 2:
                detalles.append(curva(malla[rows, col]/escala, f"pliegue_alfombra_{i}", False, "arista"))
    return [Tela("alfombra_tejido", malla, detalles, escala)]


CONSTRUCTORES = {"sofa": sofa, "mesa_centro": mesa, "alfombra": alfombra}


def construir(guion, escala):
    p = guion["parametros"]
    if any(not np.isfinite(v) or v <= 0 for v in p.values()):
        raise ValueError("Las dimensiones del mueble deben ser positivas.")
    piezas = CONSTRUCTORES[guion["id"]](p, escala)
    vertices = np.vstack([e.vertices for e in piezas])*escala
    return piezas, {"extension_x_y_z_mm": np.ptp(vertices, axis=0).tolist(),
                    "apoyo_y_mm": float(vertices[:, 1].min())}
