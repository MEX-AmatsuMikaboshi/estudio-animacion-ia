# T22 · Cuatro primeras vistas de la taza

La taza sale de un cuerpo hueco y un tubo curvo. El cálculo obtiene la silueta del cuerpo y del asa, proyecta los dos bordes de la boca y corta las partes que tapa la propia taza. El planeador y la mano v15 c3 del director convierten esas guías en trazos. [CÁLCULO] [Geometría](geometria.py) y [dibujo](dibujar.py).

- **Construcción APROBADA en la prueba preliminar.** [MEDIDO] El cuerpo y el asa están cerrados, con sus caras orientadas hacia fuera. Los dos extremos del asa quedan dentro de la pared. Los rayos de prueba alcanzan el fondo desde arriba y el asa desde delante. Desde los lados opuestos, el cuerpo los intercepta primero. [Medidas](geometria.json).
- **Forma APROBADA en 4 vistas de desarrollo.** [MEDIDO] El peor error medio fue 0,412 % del tamaño proyectado frente al límite de 2 %. La mano dibujó 247 de 251 trazos. Se usaron cuatro toques del respaldo habitual del director. [Medidas](desarrollo.json).
- **Lectura visual.** En la [hoja](hoja_desarrollo.png) los dos bordes se distinguen en la vista de tres cuartos. Desde casi arriba se ve el fondo. En la vista con el asa detrás, esta queda oculta. De frente y a baja altura, los bordes superiores se juntan y los repasos engrosan algunas partes.
- **Alcance de esta prueba.** Esta página recoge las cuatro vistas iniciales. La hoja de 24 vistas, los giros y la comprobación cuadro por cuadro se documentan en el [resultado de T22](../RESULTADO.md). [Criterio](criterio.md).

Para repetir este desarrollo desde la raíz del estudio:

```powershell
python -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/taza/geometria.py
python -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/taza/dibujar.py
```
