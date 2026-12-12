"""Modelos 3D propios de la prueba (encargo 34). Medidas en mm.

Convención del catálogo: y hacia arriba, el frente del mueble mira a -z, centro en x = 0.
Cada irregularidad tiene una causa escrita al lado (peso, uso, material o armado).
`v` es la versión: 1 = primer intento; 2 y 3 = correcciones después de mirar a tamaño completo.
"""
import numpy as np

from motor import (CajaBlanda, Linea, Parte, almohada, caja, lamina, poliedro, prisma, rect_redondo,
                   revolucion, rot_x, rot_y, rot_z, tronco, tubo, unit)


# ----------------------------------------------------------------------------- deformaciones

def inflar(P, h, A, canto=1.0):
    """Bulto del relleno: cada cara empuja hacia afuera, más en el centro que en los cantos.
    canto < 1: los cantos también se comban (cojín bien relleno: el vivo deja de ser recto)."""
    Q = P.copy()
    for (eje, s), a in A.items():
        o1, o2 = [e for e in range(3) if e != eje]
        f = (np.clip(1 - canto * (P[:, o1] / h[o1]) ** 2, 0, 1)
             * np.clip(1 - canto * (P[:, o2] / h[o2]) ** 2, 0, 1))
        w = np.clip(s * P[:, eje] / h[eje], 0, 1) ** 2
        Q[:, eje] += s * a * f * w
    return Q


def hundir(P, h, x0, z0, prof, sx, sz):
    """Hundimiento del asiento donde se sienta la gente. Solo baja la cara de arriba."""
    w = np.clip((P[:, 1] + h[1]) / (2 * h[1]), 0, 1) ** 1.5
    g = np.exp(-((P[:, 0] - x0) ** 2 / (2 * sx ** 2) + (P[:, 2] - z0) ** 2 / (2 * sz ** 2)))
    Q = P.copy()
    Q[:, 1] -= prof * g * w
    return Q


def curva_xz(puntos, y, n=40):
    """Curva suave (Catmull-Rom) por puntos (x, z) a la altura y."""
    P = np.asarray(puntos, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n // (len(P) - 3) + 1)[:-1]:
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                             + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    out = np.array(out)
    return np.stack([out[:, 0], np.full(len(out), y), out[:, 1]], 1)


def cortar(P, condicion):
    """Tramos de una curva donde se cumple la condición (para dejar solo parte de un vivo)."""
    m = condicion(P)
    tramos, actual = [], []
    for p, ok in zip(P, m):
        if ok:
            actual.append(p)
        elif actual:
            tramos.append(np.array(actual))
            actual = []
    if actual:
        tramos.append(np.array(actual))
    return [t for t in tramos if len(t) > 2]


def colocar(partes, R=None, t=(0, 0, 0)):
    for p in partes:
        p.transformar(R, t)
    return partes


# ----------------------------------------------------------------------------- sofá

def sofa(v=3):
    """Sofá de tres plazas de una sala mexicana donde vive una familia.
    Armado: patas de madera -> base tapizada (riel del frente) -> dos brazos y respaldo fijo ->
    tres cojines de asiento sueltos -> tres cojines de respaldo sueltos -> cojines decorativos."""
    partes = []
    ANCHO, FONDO = 1900, 900
    PATA = 110
    # patas: tarugo de madera que se adelgaza, metido 55 mm de la orilla [DECISIÓN DE DISEÑO]
    for i, (x, z) in enumerate([(-880, -385), (880, -385), (-880, 385), (880, 385)]):
        partes.append(tronco(f"pata_{i}", 34, 46, 0, PATA, cx=x, cz=z))

    # base: el riel del frente y la plataforma donde descansan los cojines
    base = CajaBlanda((1540, 190, 760), (28, 30, 28))
    p = base.parte("base")
    h = base.h
    vivo = base.lazo(1, 1, .5)
    for tramo in cortar(vivo, lambda P: P[:, 2] < -h[2] + 40):
        p.lineas.append(Linea(tramo, "costura", 1.1, True))
    p.deformar(lambda P: inflar(P, h, {(2, -1): 6}))
    p.transformar(None, (0, PATA + 95, -450 + 380))
    partes.append(p)

    # brazos: bloque tapizado con panel al frente rodeado de vivo
    for lado, nombre in ((-1, "brazo_izq"), (1, "brazo_der")):
        br = CajaBlanda((185, 515, 760), (55, 60, 45))
        p = br.parte(nombre)
        hb = br.h
        p.lineas.append(Linea(br.lazo(2, -1, .5), "costura", 1.1, False, cerrada=True))
        # costura larga del brazo: donde la tela de arriba se une con la del costado de afuera
        larga = np.stack([np.full(40, lado * (hb[0] - 18)), np.full(40, hb[1] - 22), np.linspace(-hb[2] + 50, hb[2] - 10, 40)], 1)
        if v == 2:   # v3: se quitó, corría casi sobre la silueta y no explicaba nada
            p.lineas.append(Linea(larga, "costura", .9, True))
        p.deformar(lambda P, hb=hb: inflar(P, hb, {(1, 1): 16, (2, -1): 12, (0, -lado): 6}))
        p.transformar(None, (lado * (950 - 92.5), PATA + 257.5, -450 + 380))
        partes.append(p)

    # respaldo fijo: va detrás, a todo lo ancho, más alto que los brazos
    rf = CajaBlanda((1900, 590, 170), (50, 60, 50))
    p = rf.parte("respaldo")
    hr = rf.h
    p.deformar(lambda P: inflar(P, hr, {(1, 1): 10, (2, 1): 8}))
    p.transformar(None, (0, PATA + 295, 450 - 85))
    partes.append(p)

    # cojines de asiento: el de la izquierda es el más usado (frente a la tele)
    uso = [(46, -14, 1.5), (14, 0, 0.0), (28, 6, -1.0)] if v >= 2 else [(30, -10, 1.0), (10, 0, 0.0), (20, 5, -1.0)]
    ancho_c = (1540 - 8) / 3
    for i, (prof, adelante, giro) in enumerate(uso):
        cb = CajaBlanda((ancho_c - 2, 150, 600), (44, 58, 44) if v >= 2 else (38, 42, 38))
        p = cb.parte(f"asiento_{i}")
        hc = cb.h
        p.lineas.append(Linea(cb.lazo(1, 1, .5), "costura", 1.15, False, cerrada=True))
        p.lineas.append(Linea(cb.lazo(1, -1, .5), "costura", 1.0, False, cerrada=True))
        x0, z0 = (25 if i == 0 else 0), 40
        if v >= 2 and prof > 15:
            # arrugas del hundimiento: salen del hueco hacia las esquinas de enfrente, donde la funda
            # se queda corta al bajar el relleno [DECISIÓN DE DISEÑO, causa: peso de quien se sienta]
            y = hc[1] + 1
            arrugas = [[(x0 - 150, z0 - 70), (x0 - 190, z0 - 170), (x0 - 205, z0 - 255)],
                       [(x0 + 140, z0 - 80), (x0 + 175, z0 - 175), (x0 + 200, z0 - 245)],
                       [(x0 - 60, z0 - 175), (x0 - 70, z0 - 260)],
                       [(x0 - 120, z0 + 130), (x0 - 40, z0 + 175), (x0 + 60, z0 + 170)]]
            if prof < 25:
                arrugas = arrugas[:2]
            for a in arrugas:
                p.lineas.append(Linea(curva_xz(a, y), "detalle", 1.0, True))

        def f(P, hc=hc, prof=prof, x0=x0, z0=z0):
            if v >= 2:
                Q = inflar(P, hc, {(1, 1): 24, (2, -1): 18, (0, -1): 9, (0, 1): 9, (1, -1): 4},
                           canto=.78 if v >= 3 else 1.0)
                return hundir(Q, hc, x0, z0, prof, 170, 215)
            Q = inflar(P, hc, {(1, 1): 14, (2, -1): 9, (0, -1): 5, (0, 1): 5})
            return hundir(Q, hc, x0, z0, prof, 150, 200)
        p.deformar(f)
        x = -1540 / 2 + ancho_c / 2 + i * (ancho_c + 4)
        p.transformar(rot_y(giro), (x, PATA + 190 + 75 + 2, -450 + 300 - 12 + adelante))
        partes.append(p)

    # cojines del respaldo: recargados 12°, el de la izquierda ya vencido por el uso
    poses = ([(30, 3.0, 7, 0), (8, .5, 1, -8), (16, -2.0, 3, 0)] if v >= 3
             else [(26, 1.5, 4, 0), (8, 0, 0, 0), (14, -1.0, 2, 0)])
    for i, (vencido, giro, extra, baja) in enumerate(poses):
        cb = CajaBlanda((ancho_c - 4, 480, 190), (70, 90, 62) if v >= 2 else (55, 75, 55))
        p = cb.parte(f"respaldo_c_{i}")
        hc = cb.h
        p.lineas.append(Linea(cb.lazo(2, -1, .5), "costura", 1.1, False, cerrada=True))
        p.lineas.append(Linea(cb.lazo(2, 1, .5), "costura", 1.0, False, cerrada=True))
        if v >= 2 and vencido > 20:
            # el relleno se bajó: pliegue horizontal donde se dobla la funda [causa: uso]
            y = 40
            pts = np.stack([np.linspace(-hc[0] + 70, hc[0] - 90, 30), np.full(30, y), np.full(30, -hc[2] - 1)], 1)
            pts[:, 1] += 18 * np.sin(np.linspace(0, np.pi, 30))
            p.lineas.append(Linea(pts, "detalle", 1.0, True))
        if v >= 3 and vencido > 20:
            # abajo, el cojín del asiento lo empuja: dos arrugas cortas que suben en diagonal
            for x0, dx in ((-120, -35), (110, 40)):
                pts = np.stack([np.linspace(x0, x0 + dx, 12), np.linspace(-hc[1] + 70, -hc[1] + 165, 12),
                                np.full(12, -hc[2] - 1)], 1)
                p.lineas.append(Linea(pts, "detalle", .95, True))

        def f(P, hc=hc, vencido=vencido):
            Q = inflar(P, hc, {(2, -1): 42, (2, 1): 12, (1, 1): 18, (0, 1): 8, (0, -1): 8} if v >= 2
                       else {(2, -1): 24, (2, 1): 8, (1, 1): 12}, canto=.8 if v >= 3 else 1.0)
            # vencido: la parte de arriba baja y la de abajo sale hacia adelante
            arriba = np.clip(P[:, 1] / hc[1], 0, 1) ** 2 * np.clip(1 - (P[:, 0] / hc[0]) ** 2, 0, 1)
            abajo = np.clip(-P[:, 1] / hc[1], 0, 1) * np.clip(1 - (P[:, 0] / hc[0]) ** 2, 0, 1)
            Q[:, 1] -= vencido * arriba
            Q[:, 2] -= .6 * vencido * abajo
            return Q
        p.deformar(f)
        x = -1540 / 2 + ancho_c / 2 + i * (ancho_c + 4)
        R = rot_y(giro) @ rot_x(12 + extra)
        p.transformar(R, (x, PATA + 190 + 240 + 10 + baja, 450 - 170 - 95 + 5))
        partes.append(p)

    # cojín decorativo de la derecha: metido en la esquina, apachurrado contra el brazo
    if v >= 2:
        cj = almohada("cojin_d", 440, 440, 200, arrugas=True)
        # se dobla un poco al recargarse en la esquina (brazo + respaldo) [causa: peso]
        for q in cj:
            q.deformar(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 1], 45 * (P[:, 0] / 220) ** 2], 1))
        R = rot_y(208) @ rot_x(-22) @ rot_z(11)
        colocar(cj, R, (585, PATA + 190 + 150 + (105 if v >= 3 else 150), 70 if v < 3 else 85))
        partes += cj
        # segundo cojín, recostado en el brazo izquierdo: alguien se acostó ahí [causa: uso]
        cj2 = almohada("cojin_i", 420, 420, 185, arrugas=True)
        for q in cj2:
            q.deformar(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 1], -30 * (P[:, 1] / 210) ** 2], 1))
        R = rot_y(128) @ rot_x(-50) @ rot_z(-14)
        colocar(cj2, R, (-610, PATA + 190 + 150 + 120, -40))
        partes += cj2
    else:
        cj = almohada("cojin_d", 430, 430, 150, arrugas=False)
        for q in cj:
            q.deformar(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 1], 35 * (P[:, 0] / 215) ** 2], 1))
        R = rot_y(212) @ rot_x(-16) @ rot_z(14)
        colocar(cj, R, (560, PATA + 190 + 150 + 175, 30))
        partes += cj
    return partes


# ----------------------------------------------------------------------------- objetos chicos

def taza(nombre, giro=0.0, en=(0, 0, 0), alto=95, radio=41):
    """Taza de cerámica con asa en "D" (lo aprendido en reconstruccion_v1: el asa no es un arco)."""
    r, h = radio, alto
    perfil = [(0, 0), (r - 5, 0), (r - 1, 4), (r, h - 8), (r + .5, h), (r - 4.5, h), (r - 5.5, 12), (0, 12)]
    cuerpo = revolucion(nombre + "_cuerpo", perfil, n=56, vivas=(1, 4, 5))
    camino = np.array([(r - 2, h - 18, 0), (r + 22, h - 20, 0), (r + 27, h - 36, 0), (r + 20, h - 60, 0),
                       (r + 6, h - 70, 0), (r - 2, h - 72, 0)])
    from motor import marcos  # noqa: F401
    t = np.linspace(0, 1, 30)
    idx = np.linspace(0, len(camino) - 1, 30)
    cam = np.stack([np.interp(idx, np.arange(len(camino)), camino[:, k]) for k in range(3)], 1)
    from scipy.ndimage import gaussian_filter1d
    cam = np.stack([gaussian_filter1d(cam[:, k], 1.5, mode="nearest") for k in range(3)], 1)
    del t
    asa = tubo(nombre + "_asa", cam, 5.5, n=12, tapas=False)
    partes = [cuerpo, asa]
    return colocar(partes, rot_y(giro), en)


def control_tele(nombre, giro=0.0, en=(0, 0, 0)):
    cb = CajaBlanda((48, 20, 185), (9, 8, 9), paso=20, k=4)
    p = cb.parte(nombre)
    y = cb.h[1] + .6
    # botones: los que más se usan, arriba; el resto no se dibuja [DECISIÓN DE DISEÑO]
    for cx, cz, rr in ((0, -62, 7), (-11, -32, 4.5), (11, -32, 4.5), (-11, -14, 4.5), (11, -14, 4.5)):
        a = np.linspace(0, 2 * np.pi, 25)
        p.lineas.append(Linea(np.stack([cx + rr * np.cos(a), np.full(25, y), cz + rr * np.sin(a)], 1),
                              "detalle", .9, False, cerrada=True))
    p.lineas.append(Linea(np.array([(-14, y, 10), (14, y, 10)]), "detalle", .8, True))
    return colocar([p], rot_y(giro), en)


def revista(nombre, ancho, fondo, grueso, giro=0.0, en=(0, 0, 0), curva=0.0):
    """Revista: lomo de un lado; la esquina libre se levanta un poco (papel que ya se abrió)."""
    p = caja(nombre, (-ancho / 2, 0, -fondo / 2), (ancho / 2, grueso, fondo / 2))
    if curva:
        p.V = p.V.copy()
        # se sube la esquina libre con la caja ya subdividida: aquí basta mover los 2 vértices de esa esquina
        sel = (p.V[:, 0] > ancho / 2 - 1) & (p.V[:, 2] < -fondo / 2 + 1)
        p.V[sel, 1] += curva
        for l in p.lineas:
            s2 = (l.P[:, 0] > ancho / 2 - 1) & (l.P[:, 2] < -fondo / 2 + 1)
            l.P[s2, 1] += curva
    # el lomo: una línea paralela al canto del lado izquierdo, sobre la portada
    y = grueso + .5
    p.lineas.append(Linea(np.array([(-ancho / 2 + 12, y, -fondo / 2 + 4), (-ancho / 2 + 12, y, fondo / 2 - 4)]),
                          "costura", .9, False, N1=(0, 1, 0)))
    return colocar([p], rot_y(giro), en)


# ----------------------------------------------------------------------------- mesa de centro

def veta(x0, x1, z, y, amplitud=3.0, ondas=1.5, fase=0.0, n=40):
    x = np.linspace(x0, x1, n)
    zz = z + amplitud * np.sin(np.linspace(0, ondas * np.pi, n) + fase)
    return np.stack([x, np.full(n, y), zz], 1)


def nudo(cx, cz, y, rx=16, rz=7, n=30):
    a = np.linspace(0, 2 * np.pi, n)
    return np.stack([cx + rx * np.cos(a), np.full(n, y), cz + rz * np.sin(a)], 1)


def mesa_centro(v=3):
    """Mesa de centro de madera maciza, hecha por un carpintero: tablero de tres tablas,
    faldón, cuatro patas que se adelgazan por dentro y un entrepaño abajo."""
    partes = []
    A, F_, H = 960, 560, 440            # ancho, fondo, alto
    T = 30                              # grueso del tablero
    vuelo = 35                          # el tablero sale del faldón
    P_ = 48                             # pata arriba; abajo 34 (se adelgaza por dentro)
    # tablero: una pieza con las juntas de las tablas dibujadas; esquina del frente izquierda gastada
    radios = [3, 3, 18 if v >= 2 else 3, 3]
    top = prisma("tablero", rect_redondo(A, F_, 3, n=7, radios=radios), H - T, H)
    y = H + .5
    for zj in (-F_ / 2 + F_ / 3, -F_ / 2 + 2 * F_ / 3):
        top.lineas.append(Linea(np.array([(-A / 2 + 2, y, zj), (A / 2 - 2, y, zj)]), "costura", 1.0, False, N1=(0, 1, 0)))
        for sx in (-1, 1):   # la junta también se ve en el canto de los lados
            top.lineas.append(Linea(np.array([(sx * (A / 2 + .5), H - 1, zj), (sx * (A / 2 + .5), H - T + 1, zj)]),
                                    "costura", .9, False, N1=(sx, 0, 0)))
    if v >= 2:
        # veta: solo en dos tablas y agrupada, como la dibuja un entintador (no en toda la mesa)
        zc = -F_ / 2 + F_ / 6
        top.lineas += [Linea(veta(-430, -120, zc - 25, y, 4, 1.2), "detalle", 1.0, True),
                       Linea(veta(-400, -170, zc - 8, y, 5, 1.0, .5), "detalle", .95, True),
                       Linea(veta(-360, -230, zc + 8, y, 4, .8, 1.0), "detalle", .9, True)]
        zc2 = -F_ / 2 + 5 * F_ / 6
        top.lineas += [Linea(nudo(180, zc2, y), "detalle", .95, False),
                       Linea(veta(60, 175, zc2 - 14, y, 5, 1.0, 3.3), "detalle", .9, True),
                       Linea(veta(185, 330, zc2 - 15, y, 5, 1.0, 0.2), "detalle", .9, True),
                       Linea(veta(60, 330, zc2 + 16, y, 4, 1.4, 0.0), "detalle", .9, True)]
    partes.append(top)
    # faldón: cuatro tablas metidas bajo el tablero, entre las patas
    fy0, fy1 = H - T - 80, H - T
    ax, az = A / 2 - vuelo, F_ / 2 - vuelo
    g = 20
    partes += [caja("faldon_f", (-ax + P_ - 2, fy0, -az), (ax - P_ + 2, fy1, -az + g)),
               caja("faldon_t", (-ax + P_ - 2, fy0, az - g), (ax - P_ + 2, fy1, az)),
               caja("faldon_i", (-ax, fy0, -az + P_ - 2), (-ax + g, fy1, az - P_ + 2)),
               caja("faldon_d", (ax - g, fy0, -az + P_ - 2), (ax, fy1, az - P_ + 2))]
    # patas: caras de afuera rectas, se adelgazan por dentro
    ab = 34
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        cx, cz = sx * (ax - P_ / 2), sz * (az - P_ / 2)
        partes.append(tronco(f"pata_{i}", ab, P_, 0, H - T, cx=cx, cz=cz,
                             corrida=(sx * (P_ - ab) / 2, sz * (P_ - ab) / 2)))
    # entrepaño sobre dos travesaños de lado
    ey = 105
    for sx in (-1, 1):
        partes.append(caja(f"travesano_{'d' if sx > 0 else 'i'}", (sx * (ax - P_ / 2) - 11, ey - 40, -az + P_ - 6),
                           (sx * (ax - P_ / 2) + 11, ey, az - P_ + 6)))
    partes.append(caja("entrepano", (-ax + P_ / 2 + 11, ey, -az + P_ / 2), (ax - P_ / 2 - 11, ey + 18, az - P_ / 2)))
    # lo que hay encima: la vida de la casa
    if v >= 2:
        partes += taza("taza", giro=-35, en=(250, H, -95))
        partes += control_tele("control", giro=18, en=(-30, H + 10, -130))
        partes += revista("revista", 275, 210, 5, giro=-11, en=(-290, H, 60), curva=6 if v >= 3 else 0)
        # abajo, revistas y periódico apilados chuecos
        for k, (gx, dx, dz) in enumerate(((4, 0, 0), (-7, 12, -6), (9, -8, 10))):
            partes += revista(f"pila_{k}", 280 - 8 * k, 215 - 6 * k, 7, giro=gx, en=(-160 + dx, ey + 18 + 7 * k, dz))
    else:
        partes += taza("taza", giro=0, en=(250, H, -60))
        partes += revista("revista", 275, 210, 5, giro=0, en=(-250, H, 0))
    return partes


# ----------------------------------------------------------------------------- mesa de comedor

def pata_torneada(nombre, alto_torno, bloque, alto_bloque, cx, cz):
    """Pata torneada: bloque cuadrado arriba (ahí entra el faldón) y torno abajo.
    Perfil propio inspirado en patas de comedor comunes [DECISIÓN DE DISEÑO]."""
    k = alto_torno / 600.0
    perfil = [(0, 0), (24, 0), (30, 10), (31, 30), (26, 52), (20, 66), (24, 76), (24, 84), (20, 94),
              (23, 160), (27, 300), (29, 385), (26, 432), (19, 450), (25, 466), (25, 476), (21, 488),
              (27, 540), (31, 572), (31, 600), (0, 600)]
    perfil = [(r, y * k) for r, y in perfil]
    vivas = (1, 6, 7, 14, 15, 18)
    torno = revolucion(nombre + "_torno", perfil, n=40, vivas=vivas)
    torno.transformar(None, (cx, 0, cz))
    b = bloque / 2
    cuadro = caja(nombre + "_bloque", (cx - b, alto_torno, cz - b), (cx + b, alto_torno + alto_bloque, cz + b))
    return [torno, cuadro]


def mesa(v=2):
    """Mesa de comedor de madera para seis, de las que hay en muchas casas: tablero de cuatro tablas,
    faldón con moldura abajo y patas torneadas. Encima, lo que queda después de comer."""
    partes = []
    A, F_, H, T = 1500, 850, 760, 32
    top = prisma("tablero", rect_redondo(A, F_, 6, n=7, radios=[6, 6, 22 if v >= 2 else 6, 6]), H - T, H)
    y = H + .5
    for k in (1, 2, 3):
        zj = -F_ / 2 + k * F_ / 4
        top.lineas.append(Linea(np.array([(-A / 2 + 3, y, zj), (A / 2 - 3, y, zj)]), "costura", 1.0, False, N1=(0, 1, 0)))
        for sx in (-1, 1):
            top.lineas.append(Linea(np.array([(sx * (A / 2 + .5), H - 1, zj), (sx * (A / 2 + .5), H - T + 1, zj)]),
                                    "costura", .9, False, N1=(sx, 0, 0)))
    if v >= 2:
        zc = -F_ / 2 + F_ / 8
        top.lineas += [Linea(veta(200, 620, zc - 20, y, 5, 1.3), "detalle", 1.0, True),
                       Linea(veta(250, 560, zc, y, 6, 1.1, .6), "detalle", .95, True),
                       Linea(veta(320, 520, zc + 18, y, 4, .9, 1.2), "detalle", .9, True)]
        zc2 = -F_ / 2 + 5 * F_ / 8
        top.lineas += [Linea(nudo(-420, zc2, y, 18, 8), "detalle", .95, False),
                       Linea(veta(-600, -435, zc2 - 16, y, 6, 1.0, 3.3), "detalle", .9, True),
                       Linea(veta(-405, -200, zc2 - 17, y, 6, 1.0, 0.2), "detalle", .9, True)]
    partes.append(top)
    vuelo, BL, AF, G = 60, 70, 100, 22
    ax, az = A / 2 - vuelo, F_ / 2 - vuelo
    fy0, fy1 = H - T - AF, H - T
    for nombre, lo, hi, cara in (("faldon_f", (-ax + BL - 2, fy0, -az), (ax - BL + 2, fy1, -az + G), (2, -1)),
                                 ("faldon_t", (-ax + BL - 2, fy0, az - G), (ax - BL + 2, fy1, az), (2, 1)),
                                 ("faldon_i", (-ax, fy0, -az + BL - 2), (-ax + G, fy1, az - BL + 2), (0, -1)),
                                 ("faldon_d", (ax - G, fy0, -az + BL - 2), (ax, fy1, az - BL + 2), (0, 1))):
        p = caja(nombre, lo, hi)
        # moldura: una línea a 14 mm del canto de abajo en la cara de afuera
        eje, s = cara
        if eje == 2:
            zf = (lo[2] if s < 0 else hi[2]) + s * .5
            p.lineas.append(Linea(np.array([(lo[0] + 2, fy0 + 14, zf), (hi[0] - 2, fy0 + 14, zf)]), "costura", 1.0, False, N1=(0, 0, s)))
        else:
            xf = (lo[0] if s < 0 else hi[0]) + s * .5
            p.lineas.append(Linea(np.array([(xf, fy0 + 14, lo[2] + 2), (xf, fy0 + 14, hi[2] - 2)]), "costura", 1.0, False, N1=(s, 0, 0)))
        partes.append(p)
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        partes += pata_torneada(f"pata_{i}", fy0 - 20, BL, fy1 - fy0 + 20, sx * (ax - BL / 2), sz * (az - BL / 2))
    if v >= 2:
        # servilletero al centro, salero y pimentero, tortillero, y un lugar donde alguien comió
        partes += servilletero("servilletero", giro=8, en=(-40, H, 30))
        partes += colocar([revolucion("salero", [(0, 0), (20, 0), (21, 4), (19, 60), (14, 74), (0, 78)], n=32, vivas=(1,))],
                          None, (90, H, 10))
        partes += colocar([revolucion("pimentero", [(0, 0), (20, 0), (21, 4), (19, 60), (14, 74), (0, 78)], n=32, vivas=(1,))],
                          None, (130, H, 55))
        partes += tortillero("tortillero", en=(-300, H, -40))
        partes += lugar_usado("lugar", giro=-9, en=(380, H, -230))
    return partes


def servilletero(nombre, giro=0.0, en=(0, 0, 0)):
    base = caja(nombre + "_base", (-80, 0, -32), (80, 14, 32))
    arco = [(x, 14 + 85 * np.sqrt(max(0, 1 - (x / 70) ** 2)), 0) for x in np.linspace(-70, 70, 25)]
    partes = [base]
    for k, z in enumerate((-22, 22)):
        cam = np.array(arco) + (0, 0, z)
        partes.append(tubo(f"{nombre}_aro{k}", cam, 3.0, n=8, tapas=False))
    # servilletas: un fajo que se abre arriba en abanico
    fajo = caja(nombre + "_servilletas", (-62, 14, -16), (62, 118, 16))
    fajo.V[fajo.V[:, 1] > 100, 0] *= 1.12
    for l in fajo.lineas:
        l.P[l.P[:, 1] > 100, 0] *= 1.12
    partes.append(fajo)
    return colocar(partes, rot_y(giro), en)


def tortillero(nombre, en=(0, 0, 0)):
    """Tortillero de palma tejida con tapa: el tejido se sugiere con unas pocas bandas."""
    cuerpo = revolucion(nombre + "_cuerpo", [(0, 0), (85, 0), (95, 10), (100, 70), (0, 70)], n=48, vivas=(1, 3))
    tapa = revolucion(nombre + "_tapa", [(0, 62), (103, 62), (104, 72), (90, 92), (30, 104), (14, 106), (14, 118),
                                         (0, 120)], n=48, vivas=(1, 2, 5, 6))
    for yb in (22, 44):
        a = np.linspace(0, 2 * np.pi, 120)
        rr = 95 + (yb - 10) / 60 * 5
        cuerpo.lineas.append(Linea(np.stack([rr * np.cos(a), np.full(120, yb), rr * np.sin(a)], 1), "costura", .9, False,
                                   cerrada=True))
    return colocar([cuerpo, tapa], None, en)


def lugar_usado(nombre, giro=0.0, en=(0, 0, 0)):
    """Mantel individual chueco con un plato y una cuchara: alguien acaba de comer."""
    mantel = caja(nombre + "_mantel", (-200, 0, -140), (200, 2, 140), sin_base=True)
    plato = revolucion(nombre + "_plato", [(0, 3), (60, 3), (66, 5), (105, 18), (112, 22), (108, 23), (62, 9), (0, 9)],
                       n=64, vivas=(1, 4, 5))
    plato.transformar(None, (-10, 0, 0))
    cuchara = tubo(nombre + "_cuchara", np.array([(80, 30, 70), (140, 5, 110), (175, 5, 130)]), 4, n=8)
    return colocar([mantel, plato, cuchara], rot_y(giro), en)


# ----------------------------------------------------------------------------- estufa

def estufa(v=2):
    """Estufa de piso de 76 cm con seis quemadores, horno y tapa de vidrio levantada, como las que
    se venden en México. Encima, un comal y una olla de peltre; en el jaladero, un trapo."""
    partes = []
    W2, D2 = 380, 310
    partes.append(caja("zoclo", (-W2 + 25, 0, -D2 + 25), (W2 - 25, 70, D2 - 10)))
    cuerpo = prisma("cuerpo", rect_redondo(2 * W2, 2 * D2, 10, n=5), 70, 880)
    partes.append(cuerpo)
    cub = prisma("cubierta", rect_redondo(2 * W2 + 4, 2 * D2 + 24, 16, n=6), 880, 898)
    partes.append(cub)
    partes.append(caja("respaldo", (-W2, 898, D2 - 30), (W2, 940, D2 + 12)))
    # tapa de vidrio levantada, recargada 8° hacia atrás (transparente: no tapa nada)
    tapa = caja("tapa_vidrio", (-W2 + 8, 0, 0), (W2 - 8, 520, 6), transparente=True)
    if v >= 2:
        for x0, x1, y0, y1 in ((-260, -120, 120, 330), (-200, -110, 120, 230)):
            tapa.lineas.append(Linea(np.array([(x0, y0, -.5), (x1, y1, -.5)]), "detalle", 1.0, True, N1=(0, 0, -1)))
    tapa.transformar(rot_x(8), (0, 940, D2 + 2))
    partes.append(tapa)
    # quemadores y parrillas: tres parrillas, cada una con dos quemadores
    QX, QZ = (-245, 0, 245), (-140, 135)
    for i, x in enumerate(QX):
        for j, z in enumerate(QZ):
            r = 44 if (i, j) in ((0, 0), (2, 1)) else 36
            q = revolucion(f"quemador_{i}{j}", [(0, 898), (r + 8, 898), (r + 8, 906), (r, 911), (r - 10, 916), (0, 917)],
                           n=40, vivas=(1, 2, 3))
            q.transformar(None, (x, 0, z))
            partes.append(q)
        partes += parrilla(f"parrilla_{i}", x, QZ)
    # tablero de perillas al frente, arriba de la puerta
    yk = 822
    for k, x in enumerate(np.linspace(-300, 300, 7)):
        partes += perilla(f"perilla_{k}", (x, yk, -D2), girada=(25 if (v >= 2 and k == 1) else 0))
    zf = -D2 - .5
    cuerpo.lineas.append(Linea(np.array([(-W2 + 12, 778, zf), (W2 - 12, 778, zf)]), "costura", 1.0, False, N1=(0, 0, -1)))
    # puerta del horno con ventana de doble canto
    puerta = caja("puerta", (-W2 + 15, 150, -D2 - 18), (W2 - 15, 765, -D2))
    for m, peso in ((0, 1.05), (16, .9)):
        C = rect_redondo(560 - 2 * m, 290 - 2 * m, 18, n=6)
        P = np.stack([C[:, 0], 455 + C[:, 1], np.full(len(C), -D2 - 18.5)], 1)
        puerta.lineas.append(Linea(np.vstack([P, P[:1]]), "costura", peso, False, N1=(0, 0, -1), cerrada=True))
    partes.append(puerta)
    jal = np.array([(-300, 712, -D2 - 18), (-300, 712, -D2 - 58), (300, 712, -D2 - 58), (300, 712, -D2 - 18)])
    jal = redondear_esquinas(jal, 14)
    partes.append(tubo("jaladero", jal, 10, n=14, tapas=False))
    # gaveta de abajo
    gav = caja("gaveta", (-W2 + 15, 78, -D2 - 12), (W2 - 15, 140, -D2))
    C = rect_redondo(160, 18, 8, n=5)
    gav.lineas.append(Linea(np.vstack([np.stack([C[:, 0], 112 + C[:, 1], np.full(len(C), -D2 - 12.5)], 1)] * 1 +
                                      [np.array([[C[0, 0], 112 + C[0, 1], -D2 - 12.5]])]), "costura", .9, False,
                            N1=(0, 0, -1), cerrada=True))
    partes.append(gav)
    if v >= 2:
        partes += comal("comal", (-245, 0, -140))
        partes += olla("olla", (245, 0, 135))
        partes += trapo("trapo", x0=40, ancho=230, barra=(712, -D2 - 58), radio=10)
    return partes


def redondear_esquinas(P, r, n=6):
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, w = unit(a - b), unit(c - b)
        p0, p1 = b + u * r, b + w * r
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t ** 2 * p1)
    out.append(P[-1])
    return np.array(out)


def parrilla(nombre, x, QZ):
    """Parrilla de hierro: marco y dedos que apuntan al quemador sin llegar al centro."""
    y = 930
    w, z0, z1 = 112, -280, 275
    marco = np.array([(x - w, y, z0), (x + w, y, z0), (x + w, y, z1), (x - w, y, z1), (x - w, y, z0)])
    partes = [tubo(nombre + "_marco", redondear_esquinas(marco, 14), 6, n=8, tapas=False)]
    zm = (QZ[0] + QZ[1]) / 2
    partes.append(tubo(nombre + "_medio", np.array([(x - w, y, zm), (x + w, y, zm)]), 6, n=8))
    for j, z in enumerate(QZ):
        for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            lejos = np.array([x + dx * w, y, z + dz * (abs(z - (z0 if dz < 0 else z1)) if dz else 0)])
            if dz:
                lejos[2] = (z0 if dz < 0 else z1) if j == (0 if dz < 0 else 1) else zm
            cerca = np.array([x + dx * 40, y + 4, z + dz * 40])
            partes.append(tubo(f"{nombre}_dedo{j}{k}", np.array([lejos, cerca]), 5, n=8))
    for k, (dx, dz) in enumerate(((-1, z0), (1, z0), (-1, z1), (1, z1))):
        partes.append(tubo(f"{nombre}_pie{k}", np.array([(x + dx * (w - 8), 898, dz + (12 if dz < 0 else -12)),
                                                          (x + dx * (w - 8), y, dz + (12 if dz < 0 else -12))]), 5, n=6))
    return partes


def perilla(nombre, en, girada=0.0):
    pf = [(0, 0), (20, 0), (20, 14), (18, 24), (0, 26)]
    p = revolucion(nombre, pf, n=32, vivas=(1, 2))
    aleta = caja(nombre + "_aleta", (-4, 22, -15), (4, 34, 15))
    partes = [p, aleta]
    colocar(partes, rot_x(-90) @ rot_y(girada), (0, 0, 0))
    return colocar(partes, None, en)


def comal(nombre, en):
    """Comal de lámina: disco casi plano con la orilla apenas levantada."""
    pf = [(0, 0), (150, 0), (156, 5), (154, 7), (147, 3), (0, 3)]
    p = revolucion(nombre, pf, n=72, vivas=(1, 2, 3))
    # se apoya sobre las puntas de la parrilla (que suben a 939 mm), no las atraviesa
    return colocar([p], None, (en[0], 941, en[2]))


def olla(nombre, en):
    """Olla de peltre con tapa y dos asas de alambre."""
    cuerpo = revolucion(nombre + "_cuerpo", [(0, 0), (95, 0), (104, 8), (106, 150), (112, 156), (108, 158), (101, 150), (0, 150)],
                        n=60, vivas=(1, 4, 5))
    tapa = revolucion(nombre + "_tapa", [(0, 150), (104, 150), (100, 158), (70, 176), (20, 184), (12, 186), (12, 200),
                                         (16, 204), (0, 206)], n=60, vivas=(1, 5, 6, 7))
    partes = [cuerpo, tapa]
    for s in (-1, 1):
        cam = np.array([(s * 104, 118, -22), (s * 126, 124, -20), (s * 132, 130, 0), (s * 126, 124, 20), (s * 104, 118, 22)])
        partes.append(tubo(f"{nombre}_asa{'d' if s > 0 else 'i'}", redondear_esquinas(cam, 6), 3.5, n=8))
    return colocar(partes, rot_y(20), (en[0], 930, en[2]))


def trapo(nombre, x0, ancho, barra, radio, largo_frente=270, largo_atras=230, n=30):
    """Trapo de cocina doblado sobre el jaladero. Cuelga por su peso: liso donde dobla en la barra,
    y los pliegues se abren hacia abajo [Hogarth: pliegues por caída desde un apoyo, ver fuentes]."""
    yb, zb = barra
    u = np.linspace(0, 1, n)
    partes_g = []
    # recorrido de la tela: atrás (entre barra y puerta) -> vuelta sobre la barra -> frente
    s_atras = np.linspace(largo_atras, 0, 26)
    ang = np.linspace(0, np.pi, 14)[1:-1]
    s_frente = np.linspace(0, largo_frente, 30)
    perfil = ([(yb - s, zb + radio + 3 + .06 * s) for s in s_atras]
              + [(yb + (radio + 3) * np.sin(a), zb + (radio + 3) * np.cos(a)) for a in ang]
              + [(yb - s, zb - radio - 3 - .10 * s) for s in s_frente])
    perfil = np.array(perfil)
    caida = np.concatenate([s_atras, np.zeros(len(ang)), s_frente])
    lado = np.concatenate([np.ones(len(s_atras)), np.zeros(len(ang)), -np.ones(len(s_frente))])
    G = np.zeros((n, len(perfil), 3))
    for i, uu in enumerate(u):
        x = x0 + uu * ancho
        onda = 9 * np.sin(uu * 3 * 2 * np.pi + .7) * np.clip(caida / 200, 0, 1) ** 1.2
        G[i, :, 0] = x - 6 * np.clip(caida / 250, 0, 1) * (uu - .5)
        G[i, :, 1] = perfil[:, 0] - 4 * np.sin(np.pi * uu) * np.clip(caida / 200, 0, 1)
        G[i, :, 2] = perfil[:, 1] + np.where(lado < 0, -onda, onda * .5)
    p = lamina(nombre, G, bordes=("u0", "u1", "v0", "v1"), dos_caras=True)
    # pliegues: crestas de la onda, solo en la parte que cuelga al frente
    for cresta in (.3 / 3 * 0 + (0.25 - .7 / (2 * np.pi)) / 3 + k / 3 for k in range(3)):
        if not 0 < cresta < 1:
            continue
        idx = np.nonzero(lado < 0)[0]
        idx = idx[caida[idx] > 60]
        i = int(round(cresta * (n - 1)))
        P = G[i, idx].copy()
        P[:, 2] -= 1
        p.lineas.append(Linea(P, "detalle", 1.0, True))
    partes_g.append(p)
    return partes_g


CONTACTOS = {
    "sofa": ("cojin", "asiento", "respaldo_c", "brazo", "respaldo", "base"),
    "mesa_centro": (),
    "mesa": (),
    "estufa": ("trapo",),
}
