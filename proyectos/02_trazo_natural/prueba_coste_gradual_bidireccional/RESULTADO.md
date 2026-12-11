# T11 · Separar los puntos en ambos sentidos

En validación, al dar más opciones para mover los puntos, los pasos de menos de 1 píxel bajaron del 1,36 % al 0,42 % y el frenado en curvas se acercó al de las personas. Todavía hubo demasiados pasos de 1 a menos de 5 píxeles, sobre todo en los hexágonos.

[DECISIÓN DE DISEÑO] Conservé las 17 opciones por punto del coste gradual anterior y añadí hasta 16 fuera del intervalo previo. Repetí los doce costes con el mismo límite de 5 px, los tiempos fijos y el juez fijo en CPU. El criterio previo eligió el peso 256 sin penalización adicional. [Criterio](criterio.md) · [Programa](medir.py).

| Variante | Menos de 1 px | De 1 a menos de 5 px | Distancia conjunta (pp) | Distancia al frenado humano | Juez fijo |
|---|---:|---:|---:|---:|---:|
| Personas | 0,03 % | 2,22 % | 0,00 | — | — |
| Mezcla del 25 % | 4,65 % | 14,38 % | 16,78 | 0,123 | 54,34 % |
| Gradual anterior, peso 256 | 1,36 % | 14,19 % | 13,30 | 0,108 | 55,37 % |
| Gradual en ambos sentidos, peso 256 | 0,42 % | 13,60 % | 11,77 | 0,074 | 55,24 % |
| Tope anterior de 5 px con penalización adicional | 0,95 % | 8,77 % | 7,48 | 0,111 | 55,11 % |
| Tope anterior de 10 px | 4,25 % | 1,45 % | 5,00 | 0,085 | 55,24 % |

[MEDIDO] El control incluyó 814 trazos de 600 dibujos de validación. Se conservaron los 25 358 puntos, los tiempos, los extremos y las 129 pausas finales de los 386 trazos de la mano. El desplazamiento de cada punto quedó dentro de 5 px y se mantuvo su orden sobre el recorrido. El juez dio las mismas puntuaciones a las personas. El error medio de forma pasó de 0,744 % a 0,739 %, la distancia en variación de velocidad de 0,075 a 0,070 y el AUC de 0,570 a 0,569. En exactitud balanceada, la diferencia frente a la mezcla fue de 0,91 puntos, con un intervalo del 95 % de −0,24 a 2,02 al remuestrear por dibujo. [Medidas](medicion.json) · [Puntuaciones por trazo](por_trazo.csv) · [Salida](salida.txt).

[MEDIDO] Entre 4,9 y menos de 5 px hubo 740 pasos, frente a 562 con el coste gradual anterior y 60 en las personas. En los hexágonos, los pasos de 1 a menos de 5 px aumentaron del 18,77 % al 19,53 %, frente al 4,24 % de las personas. En los dos ejemplos de la lámina se conserva la forma irregular. El círculo baja de dos pasos cortos a cero y la estrella de diez a dos respecto a la mezcla. En la hoja a ciegas acerté 14 de 24. El hueco pequeño del hexágono 1 me llevó a atribuirlo a la mano, aunque era de una persona. El hueco grande del 4 me hizo pensar lo contrario y era de la mano. Las hojas de esta ronda y la anterior tienen ejemplos distintos. [Comparación](comparacion.png) · [Hoja mezclada](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

**Integridad del control APROBADA. Mejora del reparto frente al coste gradual anterior APROBADA según el criterio fijado. Reducción de la acumulación junto a 5 px y mejora del reparto frente a los topes anteriores FALLIDAS. Examen formal y revisión externa NO EJECUTADOS.** El último examen formal quedó en 69,47 % frente a la meta de 60 %. [Último examen](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] La siguiente comparación mantendría la búsqueda de esta ronda y sustituiría solo la penalización gradual por costes explícitos para los pasos menores de 1 px y los de 1 a menos de 5 px. El desglose del hexágono y la variación de velocidad servirían para detectar si solo se desplaza la acumulación a otro grupo.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_gradual_bidireccional/medir.py
