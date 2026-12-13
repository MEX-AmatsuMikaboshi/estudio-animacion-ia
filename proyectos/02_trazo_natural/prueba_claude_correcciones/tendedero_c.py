"""Tendedero con ropa, corregido (encargo 45).

Usa `prueba_astra_lavanderia/tendedero.py` (Astra, encargo 39) tal cual, con su pluma.
La falla (regla 21): por detrás, la sábana era una hoja lisa. La sábana de Astra ya tiene dos
hojas (la de enfrente y la de atrás, unidas por la vuelta de la cuerda) con las mismas bolsas
de aire, pero todos los pliegues estaban dibujados solo en la de enfrente.

Lo que se agrega, sobre la hoja de atrás (`sabana(u, t, cara=1)`), 0.83 mm hacia afuera:
- el dobladillo de abajo (dos costuras) y las dos orillas de los lados;
- el pliegue de tensión entre las pinzas, que en la hoja de atrás también cuelga;
- los pliegues verticales que salen de las pinzas y los del ruedo, recorridos un poco: la tela
  es la misma, pero vista por atrás no son clones de los de enfrente (regla 11).
"""
import base45
base45.preparar('prueba_astra_lavanderia/tinta.py', 'prueba_astra_lavanderia')
from tinta import np, curva
O = base45.original('prueba_astra_lavanderia', 'tendedero')
PAPEL = O.PAPEL


def atras(o):
    def r(pts, w=1.65, p=(.08, .34)):
        g = curva(pts, 106)
        o.trazo(O.sabana(*g.T, cara=1) + [0, 0, .83], w, p)
    for j, w in [(.941, 1.5), (.954, 1.25)]:
        r([(0, j), (1, j)], w, .014)
    r([(.013, .02), (.013, 1)], 1.4, .04)
    r([(.987, 0), (.987, 1)], 1.39, .02)
    for l, w in [
        ([(0, 0), (.04, .064), (.11, .125), (.25, .19), (.43, .215), (.61, .2), (.78, .15), (.93, .055), (.998, .004)], 2.2),
        ([(.012, .03), (.055, .2), (.075, .41), (.07, .66)], 2.2),
        ([(.985, .01), (.9, .12), (.858, .26), (.85, .43)], 2.2),
        ([(.97, .03), (.87, .13), (.74, .2), (.6, .25)], 2.0),
        ([(.86, .99), (.83, .86), (.835, .7)], 2.1),
        ([(.68, .985), (.67, .86), (.69, .74)], 2.0),
        ([(.29, .99), (.235, .92), (.19, .8), (.18, .68)], 2.1),
        ([(.07, .98), (.115, .88), (.12, .8)], 1.9)]:
        r(l, w, (.035, .45))


def modelo():
    o = O.modelo()
    atras(o)
    return o
