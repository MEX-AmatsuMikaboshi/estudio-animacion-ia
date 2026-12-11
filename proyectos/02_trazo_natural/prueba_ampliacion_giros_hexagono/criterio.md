# T11 · Un punto móvil más a cada lado del giro

[DECISIÓN DE DISEÑO] Comparar la zona móvil anterior con una que añade un punto contiguo por cada lado de cada bloque de giro. Mantener la etiqueta de cada paso, los mismos candidatos, los tiempos guardados, los dos pisos por índice, el límite de 5 px desde la mezcla, el inicio y el final del movimiento y las pausas. Se usan los mismos 600 dibujos de validación en CPU. Solo se modifican los 60 hexágonos de la mano. [Prueba anterior](../prueba_pisos_giros_hexagono/criterio.md).

1. Calcular primero el mínimo de pasos de 1 a menos de 5 px en giros con ambas restricciones. Compararlo con 234, el mínimo de la zona anterior. Contar también cuántos puntos se habilitan y dónde acaban los pasos que cambian de intervalo.
2. Si el mínimo baja, medir las variantes de peso 32 y 64 con la forma, el frenado y el juez fijo. Aplicar los mismos requisitos que en la ronda anterior para decidir si se propone el examen formal. Si el mínimo se mantiene, dejar esas tres mediciones como NO EJECUTADAS en esta ronda.
3. Abrir una lámina emparejada y una hoja a ciegas con 12 hexágonos humanos y 12 de la variante elegida. Mantener los ejemplos de la lámina emparejada si los conteos coinciden. [DECISIÓN DE DISEÑO] Usar una semilla nueva para la hoja a ciegas. La bitácora ya identifica parte de las figuras en la mezcla anterior.

El examen formal y la revisión externa quedan **NO EJECUTADOS**.
