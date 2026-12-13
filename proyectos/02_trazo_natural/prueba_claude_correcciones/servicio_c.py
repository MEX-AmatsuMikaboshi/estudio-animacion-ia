"""Taza con plato y cucharita, corregida (encargo 45).

Usa `prueba_astra_comedor/servicio.py` y `loza.py` (Astra, encargo 41) con su pluma. Cambia
solo la punta de arriba del asa de la taza (`taza` copiada aquí, «45»).

La falla: a 270° y 38° (y en otras vistas desde arriba) quedaban pedacitos de línea sueltos
dentro de la taza, junto a la cucharita. `buscar_sueltos.py` y `quien_dibuja.py` los
encontraron: eran las dos puntas del asa, que asomaban por dentro de la pared. Ahora terminan
dentro de la pared. La cucharita no tenía la culpa: no atraviesa la taza
(`revisar_cuchara.py`) y queda igual.
"""
import base45
base45.preparar('prueba_astra_comedor/tinta.py', 'prueba_astra_comedor')
from tinta import np
S = base45.original('prueba_astra_comedor', 'servicio')
L = base45.original('prueba_astra_comedor', 'loza')
PAPEL = S.PAPEL


def taza(k):
    o = L.Dibujo()
    o.material = 'cuenco'
    o.torno(0, 0, [(0, 25), (5, 27), (11, 34), (24, 40), (54, 45), (73, 47), (76, 45),
                   (75, 42), (52, 41), (24, 36), (12, 25), (11, 2)], 1.9, [(5, 1.17), (6, L.Fino(1.41))], 66, suave=True)
    # 45: las dos puntas del asa terminan dentro de la pared. La de arriba empieza en 45.5 mm
    # (antes en 43). La de abajo llega casi de lado a 38.5 mm (antes llegaba inclinada a 38 y
    # su tapa asomaba 1 mm por dentro: era la "lente" junto a la cucharita).
    o.tubo(L.curva([(45.5, 62.4, 0), (66, 66 - k * 2, 0), (73, 51, 0), (62, 33, 0), (47, 25, 0), (38.5, 23, 0)]),
           5.7, 1.68, eje=L.Z)
    if k != 2:
        o.trazo(L.aro([0, 56, 0], 45.6), 1.1, 0)
    return o


S.taza = taza


def modelo():
    # La cucharita, el plato y el arreglo son los de Astra; solo cambia la taza.
    return S.modelo()
