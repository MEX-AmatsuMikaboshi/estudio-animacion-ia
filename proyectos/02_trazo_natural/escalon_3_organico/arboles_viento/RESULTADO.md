# T81 · Tres árboles con el mismo viento

En el pino quedan visibles los huecos entre las ramas inclinadas. Las puntas de las agujas tiemblan y el tronco apenas se mueve. El árbol de hoja ancha de T59 se inclina por grupos de follaje. En el sauce, los brazos curvos sostienen ramillas de distinta longitud. Las puntas tardan en llegar al extremo de la ráfaga y todavía se mueven al empezar el regreso de la copa. En la tira conviene comparar 0,00 s, 1,58 s y 1,92 s. [Video](arboles_viento.mp4) · [Imagen a 1080p](arboles_viento.png) · [Tira de ocho dibujos](tira.png).

[DECISIÓN DE DISEÑO] El plano conserva la secuencia de hoja ancha de T59, encuadrada al centro y con un refuerzo leve de la tinta para que se lea al lado de los nuevos árboles. El pino y el sauce comparten la señal de viento de ese ejercicio. Las agujas reciben un temblor local y las ramillas del sauce tienen más recorrido y más demora hacia la punta. Las amplitudes y la duración se eligieron para leer el contraste en pantalla. [Fuentes de dibujo, animación y botánica](FUENTES.md).

## Comprobaciones

**Exportación APROBADA.** [MEDIDO] El video dura 4,08 s y contiene 98 cuadros a 24 cuadros por segundo en 1920 × 1080. Se conservaron 49 pares de cuadros idénticos con croma neutro en todo el video.

**Apoyo y respuesta APROBADOS.** [MEDIDO] En 193 instantes, los apoyos del pino y del sauce se mantuvieron fijos y sus guías quedaron al nivel del suelo o por encima. Para comparar el movimiento conjunto, se siguió el centro horizontal de la tinta en la parte superior de cada árbol. Los tres centros volvieron al valor inicial.

| Árbol | Mayor desplazamiento del centro en pantalla | Instante |
|---|---:|---:|
| Pino | 5,7 px | 1,17 s |
| Hoja ancha | 26,4 px | 1,83 s |
| Sauce | 13,7 px | 1,42 s |

[CÁLCULO] En las guías de la animación, el temblor adicional de las agujas del pino llegó a 8,9 px. La punta más móvil del sauce se apartó 67,8 px. [Medidas, controles y coordenadas por dibujo](medidas.json).

**Comparación con dibujos humanos.** En el pino de David Johnson, algunas ramas se abren en varias ramitas y el peso del trazo cambia entre el tronco, las puntas y el follaje. El pino de esta lámina concentra el detalle en menos grupos y aún se ve más regular. En el estudio de Coignet las masas de hojas tienen más variación de densidad que en la copa de T59. **Naturalidad temporal frente a referencias humanas equiparables BLOQUEADA.** Las referencias humanas consultadas son dibujos fijos. La mano del estudio guio 757 de 766 trazos planeados en el pino y 214 de 596 en el sauce. La tinta del sauce se apoya con más frecuencia en las guías de las hojas pequeñas. [Pino de Johnson](https://www.clevelandart.org/art/1996.369.a) · [Estudio de Coignet](https://www.clevelandart.org/art/2009.459) · [Referencias locales del escalón 3](../referencia_humana/RESULTADO.md).

## Regeneración en CPU

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/escalon_3_organico/arboles_viento/generar.py
```
