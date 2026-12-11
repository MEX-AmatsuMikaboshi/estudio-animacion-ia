# El viento mueve un columpio vacío

El asiento gira en un arco con las dos cadenas sujetas a la misma viga. La gravedad tira de él hacia el centro y el frenado reduce cada vuelta. El cálculo comprueba que la fuerza radial que tensa las cadenas sigue siendo positiva. [OpenStax, péndulos, §15.4](https://openstax.org/books/university-physics-volume-1/pages/15-4-pendulums) · [OpenStax, amortiguamiento, §15.5](https://openstax.org/books/university-physics-volume-1/pages/15-5-damped-oscillations).

[DECISIÓN DE DISEÑO] Una ráfaga breve inicia el vaivén. La intensidad de la ráfaga y cuánto tarda el asiento en frenarse se eligieron para que se lean en una toma corta. El movimiento usa una banda con curvatura fija y un eje de giro de 1 796,95 mm. Las dos hojas del árbol conservan el planeo de T51 y reaccionan antes de que el asiento alcance su primer extremo. El plano general muestra el parque y el segundo acerca la banda y los eslabones. [Vuelo de las hojas en T51](../parque_viento/criterio.md).

[DECISIÓN DE DISEÑO] Se revisan los apoyos, el largo de las cadenas, la disminución de los extremos y las separaciones. Los volúmenes envolventes comprueban la distancia entre las patas y el asiento, entre el columpio y los muebles, y entre las dos hojas y los muebles. La salida de cada hoja se mide contra el plano tangente de la copa. Las uniones de viga, patas, anclajes y banda son puntos de contacto de la construcción. La tensión relativa se calcula para el péndulo del dibujo.

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/parque_columpio/generar.py
```
