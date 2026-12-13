"""Regla 24 en los muebles que más brincaban al girar (encargo 45, punto 6).

Cada función devuelve el mismo modelo del original, sin tocarlo, y solo cambia la pluma:
- las marcas con normal se adelgazan antes de quedar de canto (RECETA_8.md);
- las marcas sin normal (vetas, bisagras, jaladeras dibujadas) reciben la de la cara plana que
  tienen debajo (`base45.dar_normales`), para que también se adelgacen.

Ropero: `prueba_astra_recamara/ropero.py` con `tinta_recamara45.py`.
Librero y alacena: `prueba_claude_cuarto/repisa.py` y `tarja.py` con `tinta_claude38.py`
(esa pluma además no deja pedacitos de línea de menos de 6.5 px; ver su encabezado).
El lavabo está en `lavabo_c.py` (`lavabo_r24` para medir, `lavabo` para el catálogo).

Cada mueble necesita su propia pluma; por eso este módulo carga la que toca según la función
que se pida (`ropero`, `repisa` o `alacena`) y no se pueden mezclar en un mismo proceso.
"""
import sys
import base45


def ropero(*args):
    base45.preparar('tinta_recamara45.py', 'prueba_astra_recamara')
    O = base45.original('prueba_astra_recamara', 'ropero')
    o = O.ropero(*args)
    base45.dar_normales(o)
    return o


def repisa(v=3):
    base45.preparar('tinta_claude38.py', 'prueba_claude_cuarto')
    O = base45.original('prueba_claude_cuarto', 'repisa')
    o = O.repisa(v)
    base45.dar_normales(o)
    return o


def alacena(v=3):
    base45.preparar('tinta_claude38.py', 'prueba_claude_cuarto')
    O = base45.original('prueba_claude_cuarto', 'tarja')
    o = O.alacena(v)
    base45.dar_normales(o)
    return o
