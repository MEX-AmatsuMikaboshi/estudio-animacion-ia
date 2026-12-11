"""T15 · EXAMEN, INTENTO 4 (el último) del nivel 4a. Criterio fijo en criterio.md (no se baja).
Es EXACTAMENTE el examen del intento 3 (examen_intento3.py: misma semilla 1515, semillas de mano 5000, planeador v2,
repasos medidos 0,85, hoja a ciegas con el mismo recorte) con UN solo cambio: la mano v15
(herramientas/trazo_mano_v15.py: la misma red, pero aprendida DESDE CERO solo con trazos de diseñador al ritmo de la
tableta). Se carga con la clase ManoV14 y otra ruta. Salida en examen_intento4/.
(Dentro de examen.json, el campo "_como" sigue diciendo examen_intento3.py: es el mismo código, llamado desde aquí.)

Comando (desde proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/):
  MANO_PT=mano_v15_c3.pt python -I ../../nivel_2_figuras/cpu.py examen_intento4.py
"""
import os
import sys

os.environ.setdefault("MANO_PT", "mano_v15_c3.pt")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import examen_intento3 as ex  # noqa: E402

ex.SALIDA = ex.cm.CARPETA / "examen_intento4"
ex.SALIDA.mkdir(exist_ok=True)

if __name__ == "__main__":
    print("mano:", ex.PT.name, "-> salida:", ex.SALIDA, flush=True)
    ex.main()
