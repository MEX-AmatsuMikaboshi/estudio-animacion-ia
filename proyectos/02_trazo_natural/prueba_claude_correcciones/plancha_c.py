"""Plancha en su burro, con la playera corregida (encargo 45).

Usa `prueba_astra_cocina/plancha.py` (Astra, encargo 44) con su pluma (que ya trae la regla
24). Solo cambia `camiseta`, copiada aquí con «45». El burro, la funda, la plancha y el cable
quedan iguales.

Fallas (revisión del director de la cocina, punto 1):
1. El cuello era un óvalo en medio de la tela. Una playera acostada tiene el escote en la
   orilla de arriba: el de enfrente baja en U desde los hombros y por el hueco se ve el de
   atrás, más alto. Ahora la orilla de arriba baja un poco en el escote de atrás, el escote de
   enfrente es una U que nace en esa orilla, y los dos llevan su resorte (dos líneas).
2. Las mangas parecían de papel: eran una hoja plana con orilla seca. Una manga acostada es
   un tubo aplastado: se abomba en medio y se redondea en los dobleces de las orillas. Ahora
   tienen ese grueso, dos arrugas que salen de la axila (de distinto largo en cada manga) y la
   boca de la manga se abre un poco: se ve la orilla de la tela de abajo.
"""
import base45
base45.preparar('prueba_astra_cocina/tinta.py', 'prueba_astra_cocina')
from tinta import np, pi
O = base45.original('prueba_astra_cocina', 'plancha')
PAPEL = O.PAPEL


def camiseta(o):
    tela, curva, Y, Z = O.tela, O.curva, O.Y, O.Z
    o.material = 'madera'
    cx = -100.

    def arriba(x):
        # 45: la orilla de arriba baja 13 mm en el escote de atrás.
        return 131 - 19 * (x / 183) ** 2 - 11 * np.exp(-(x / 68) ** 2) - 13 * np.exp(-(x / 54) ** 4)
    x = np.linspace(-183, 183, 158)
    alto = arriba(x)
    bajo = -418 + .104 * x + 7 * np.sin(.032 * x) + 3 * np.sin(.061 * x)
    z = np.linspace(0, 1, 145)[:, None] * (alto - bajo) + bajo
    pa = tela(cx + x, z)
    o.superficie(pa, 2.67)
    o.trazo(tela(cx + x, bajo + 16) - Z, 1.54, .06, -Z)
    o.trazo(tela(cx + x, bajo + 21) - Z, 1.06, .06, -Z)
    for s in (-1, 1):
        q = np.array([[168, 113], [211, 101], [299, 38], [249, -52], [185, -24], [167, -14]])
        if s < 0:
            q[2:5] = [[279, 57], [230, -39], [187, -31]]
        f = np.linspace(0, 1, 47)[:, None]
        a = curva(q[:3], 66)
        b = curva(q[:2:-1], 66)
        xx, zz = np.moveaxis(a[None] * (1 - f[:, :, None]) + b[None] * f[:, :, None], 2, 0)
        manga = tela(cx + s * xx, zz)
        # 45: tubo aplastado: se abomba en medio y se redondea en los dobleces de las orillas.
        tubo = 7.5 * np.clip(4 * f * (1 - f), 0, 1) ** .5
        manga[:, :, 1] += .6 + tubo + 3 * np.exp(-((xx - 217) / 30) ** 2)
        if s < 0:
            manga[:, :, 1] += 12 * np.exp(-((xx - 236 + f * 40) / 13) ** 2)
        o.superficie(manga, 2.45)
        o.trazo(manga[:, -8] + Y * .8, 1.52, .05, Y)
        o.trazo(manga[:, 0] + Y * .8, 1.49, .1, Y)
        o.trazo(manga[13, 1:38] + Y * .8, 1.31, .27, Y)
        # 45: boca de la manga: la orilla de la tela de abajo asoma por la abertura.
        abajo = manga[8:39, -1] - Y * (tubo[8:39] - .4)
        o.superficie(np.stack([manga[8:39, -1], abajo], axis=1), 1.2)
        o.trazo(abajo + (manga[8:39, -1] - manga[8:39, -3]) * .3, 1.05, (.25, .25))
        # 45: arrugas que salen de la axila hacia la boca, de distinto largo.
        largos = (.55, .34) if s > 0 else (.42, .62)
        for k, (f0, lg) in enumerate(zip((.62, .8), largos)):
            i0 = int(f0 * 46)
            j1 = int(lg * 65)
            camino = manga[i0 - np.linspace(0, 9 + 4 * k, j1).astype(int), np.arange(1, j1 + 1)]
            o.trazo(camino + Y * 1.2, 1.25 - .15 * k, (.15, .55), Y)
    # 45: escote. El de enfrente es una U que nace en la orilla de arriba; el de atrás sigue la
    # orilla. Cada uno con su resorte de 15 mm.
    u = np.linspace(-1, 1, 90)
    xe = 62 * u
    za = arriba(xe)
    frente = za - 72 * (1 - u * u) ** .8
    o.trazo(tela(cx + xe, frente) + Y, 2.0, (.04, .04), Y)
    o.trazo(tela(cx + xe * .8, arriba(xe * .8) - 15 - 58 * (1 - u * u) ** .8 * .97) + Y, 1.3, (.1, .1), Y)
    xb = 50 * u
    o.trazo(tela(cx + xb, arriba(xb) - 14) + Y, 1.25, (.2, .2), Y)
    bx = cx + 91
    for d, w in [(0, 1.82), (5, 1.08)]:
        p = np.array([(-38 + d, 18), (38 - d, 18), (36 - d, -57 + d), (2, -74 + d), (-37 + d, -57 + d), (-38 + d, 18)])
        o.trazo(tela(bx + p[:, 0], p[:, 1]) + Y, w, .05, Y)
    o.trazo(tela(np.linspace(bx - 38, bx + 38), 8) + Y, 1.49, .03, Y)
    for x_, z_, h in [(-213, -405, 152), (-53, -379, 112), (40, -183, -189), (-270, -173, -94), (-132, -212, -95)]:
        t = np.linspace(0, 1, 80)
        o.trazo(tela(x_ + 12 * np.sin(t * 2.7) + 7 * t, z_ + h * t) - Z * 1.1, 1.66, .34, -Z)
    for pts in [[(-273, -20), (-250, -48), (-235, -109)], [(-281, -41), (-253, -78), (-248, -111)],
                [(-265, 36), (-236, 12), (-213, -1)], [(83, -64), (64, -68), (44, -86)]]:
        q = curva(pts)
        o.trazo(tela(*q.T) + Y, 1.49, .3, Y)


O.camiseta = camiseta


def modelo():
    return O.modelo()
