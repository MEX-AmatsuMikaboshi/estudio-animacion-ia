"""Lavabo de pedestal con espejo, corregido (encargo 45).

Usa `prueba_astra_bano/lavabo.py` (Astra, encargo 37) tal cual. La pluma es la de Astra del
baño con la regla 24 (`tinta_bano45.py`, hecha por `copiar_plumas.py`).

Fallas (RESULTADO.md del catálogo y PRUEBA_VUELTA.md):
1. El espejo flotaba en el aire: su pared no era parte del objeto. Ahora el lavabo viene con
   su tramo de muro (90 cm de ancho, 2 m de alto y 10 cm de grueso), con zoclo abajo y el
   remate del azulejo a 1.15 m. El espejo y la espalda del lavabo quedan pegados al muro.
   La ficha debe decir que es un mueble de pared (regla 21).
2. Por detrás se veían los reflejos del vidrio. Ahora las marcas que no traían normal la
   reciben de la cara que tienen debajo (`base45.dar_normales`); los reflejos solo se ven
   del lado del vidrio. Además, por detrás ya tapa el muro.
3. Regla 24: las marcas de adentro se adelgazan antes de quedar de canto.

`lavabo_r24` es el mismo lavabo, sin muro, solo con la regla 24: sirve para medir el
parpadeo antes y después con la misma forma (no es para el catálogo).
"""
import base45
base45.preparar('tinta_bano45.py', 'prueba_astra_bano')
from tinta import Dibujo, np
O = base45.original('prueba_astra_bano', 'lavabo')


def muro(o):
    o.material = 'muro'
    o.caja((0, 1000, 50), (900, 2000, 100), 3, 2.5, 0, bisel=2)
    # Zoclo y remate del azulejo: dos piezas que salen poco del muro.
    o.material = 'madera'
    o.caja((0, 45, -4), (900, 90, 8), 2, 2.0, 0, bisel=1.5)
    o.caja((0, 1150, -3.5), (900, 16, 7), 2, 1.8, 0, bisel=1.5)


def lavabo_r24(completo=True):
    o = O.lavabo(completo)
    base45.dar_normales(o)
    return o


def lavabo(completo=True):
    o = O.lavabo(completo)
    base45.dar_normales(o)
    muro(o)
    return o
