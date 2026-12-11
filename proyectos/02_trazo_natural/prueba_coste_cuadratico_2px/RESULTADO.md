# T11 · ¿Sirve repartir los pasos cortos entre 1 y 2 px?

Los cuatro pesos redujeron la acumulación de pasos justo por encima de 1 px. Los cuatro aumentaron la acumulación justo por debajo de 2 px. El peso 16 produjo el mayor cambio y acercó el frenado al patrón humano. El ensayo queda cerrado con un resultado fallido para el criterio conjunto. [Criterio previo](criterio.md) · [Lámina de las franjas](franjas.png).

## Qué se midió

[MEDIDO] Comparamos los mismos 600 dibujos de validación en CPU, con el mismo juez fijo. El control de peso 0 reprodujo 814 puntuaciones trazo por trazo. Coincidieron las puntuaciones de los 428 trazos humanos para cada peso. Los 386 trazos de la mano conservaron sus 25 358 puntos, tiempos, extremos y 129 pausas. El desplazamiento desde la mezcla quedó dentro de 5 px. Una segunda corrida reprodujo byte por byte las mediciones, las puntuaciones, la salida, la clave y las dos hojas de lectura. [Programa](medir.py) · [Salida](salida.txt) · [Puntuaciones por trazo](por_trazo.csv) · [Mediciones](medicion.json).

| Peso añadido | Pasos de 1 a <1,1 px | Pasos de 1,9 a <2 px | Pasos de 2 a <2,1 px | Distancia al frenado humano | Juez fijo |
|---:|---:|---:|---:|---:|---:|
| Personas | 32 (0,11 %) | 0 (0,00 %) | 25 (0,09 %) | — | — |
| 0, control 64/16 | 430 (1,73 %) | 19 (0,08 %) | 13 (0,05 %) | 0,1085 | 54,72 % |
| 0,25 | 333 (1,34 %) | 23 (0,09 %) | 13 (0,05 %) | 0,1082 | 54,59 % |
| 1 | 237 (0,95 %) | 51 (0,21 %) | 24 (0,10 %) | 0,0997 | 54,98 % |
| 4 | 107 (0,43 %) | 110 (0,44 %) | 80 (0,32 %) | 0,0997 | 55,11 % |
| 16 | 84 (0,34 %) | 181 (0,73 %) | 156 (0,63 %) | 0,0980 | 55,11 % |

[MEDIDO] Los porcentajes de la tabla usan los pasos en movimiento. La distancia al frenado humano va de 0 a 1, y más cerca de cero indica un patrón más parecido. El porcentaje de pasos de 1 a menos de 5 px se mantuvo en 6,42 % en conjunto y 9,80 % en hexágonos, donde las personas registraron 4,24 %. La distancia conjunta anterior siguió en 4,45 puntos porcentuales. Con peso 16, el error de forma pasó de 0,742 % a 0,741 % y la distancia en variación de velocidad subió de 0,060 a 0,067. [Franjas por grupo](detalle.json) · [Mediciones](medicion.json).

## Qué se ve

[MEDIDO] A ciegas acerté 14 de 24 con el peso 0,25, el primero de los cuatro pesos empatados en distancia conjunta. La estrella 16 me pareció humana por sus puntas largas y la trazó la mano. El cuadrado 11 me pareció de la mano por sus lados rectos y lo dibujó una persona. En la comparación con la mezcla del 25 %, el círculo conserva el óvalo inclinado. La estrella conserva sus puntas y pierde la mayoría de los segmentos negros que marcan pasos cortos. [Comparación](comparacion.png) · [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

**Integridad del control, reducción de la acumulación sobre 1 px y mejora numérica del frenado APROBADAS en validación. Control de la acumulación junto a 2 px y criterio conjunto FALLIDOS. Examen formal y revisión externa NO EJECUTADOS.** Último examen formal del nivel 2, 69,47 %, con meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

## Siguiente prueba

[DECISIÓN DE DISEÑO] Suavizar directamente el salto de coste de 64 a 16 alrededor de 1 px mediante una transición cúbica centrada en 1 px, con semianchos de 0,10, 0,25 y 0,50 px. Retirar el término cuadrático hasta 2 px. Comparar con 64/16 en la misma validación y CPU, con las mismas posiciones candidatas y tiempos. Medir el frenado y las franjas de décimas de píxel de 0,5 a 2,5 px para detectar si la acumulación se desplaza.

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_cuadratico_2px/medir.py
