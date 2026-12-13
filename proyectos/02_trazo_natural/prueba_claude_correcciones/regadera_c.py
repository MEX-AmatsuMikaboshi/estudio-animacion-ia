"""Regadera con cortina, corregida (encargo 45).

Usa `prueba_astra_bano/regadera.py` (Astra, encargo 37) tal cual, con su pluma.
La falla (regla 21): por atrás solo había dos muros de grueso cero, y sus juntas de azulejo
se veían por fuera. Ahora:
- Los dos muros tienen su grueso (10 cm) y se cierran en la esquina: por fuera se ve el muro
  liso, como es la cara de afuera de un baño.
- Las juntas del azulejo y las demás marcas que van sobre algo plano reciben la normal de su
  cara (`base45.dar_normales`): solo se dibujan del lado del azulejo.
Por dentro, la regadera queda igual.
"""
import base45
base45.preparar('prueba_astra_bano/tinta.py', 'prueba_astra_bano')
from tinta import np
O = base45.original('prueba_astra_bano', 'regadera')


def regadera():
    o = O.regadera()
    base45.dar_normales(o)
    o.material = 'muro'
    alto = 2300
    # Muro del fondo (plano z=0, el azulejo mira a -z) y muro del lado (plano x=1110, mira a -x).
    # Empiezan 1 mm detrás de la cara de azulejo, para que ésta siga mandando en el dibujo.
    o.caja((O.ANCHO / 2 + 50, alto / 2, 51), (O.ANCHO + 100, alto, 100), 2, 2.4, 0, bisel=1.5)
    o.caja((O.ANCHO + 51, alto / 2, -(O.FONDO - 1) / 2), (100, alto, O.FONDO + 1), 2, 2.4, 0, bisel=1.5)
    o.material = 'madera'
    return o
