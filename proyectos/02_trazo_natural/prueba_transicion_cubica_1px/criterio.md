# T11 · Transición cúbica alrededor de 1 px

[DECISIÓN DE DISEÑO] Suavizar el salto de 64 a 16 con una curva cúbica centrada en 1 px y semianchos de 0,10, 0,25 y 0,50 px. Dentro de cada intervalo, el coste es 64 − 48 × (3u² − 2u³), donde u va de 0 a 1 según la longitud del paso. Se mantienen el coste 64 a la izquierda, el coste 16 a la derecha y el corte previo a 5 px. El control usa el salto original 64/16.

- Usar los mismos 600 dibujos de validación, las mismas posiciones candidatas, los mismos tiempos y el mismo juez fijo en CPU. Comprobar las puntuaciones del control trazo por trazo y la conservación de extremos, tiempos y pausas. Mantener el tope de 5 px de desplazamiento desde la mezcla del 25 %.
- Medir franjas de 0,1 px entre 0,5 y 2,5 px en el conjunto y en hexágonos. Los porcentajes usan los pasos en movimiento. Registrar también el frenado, la variación de velocidad, la forma y el juez fijo.
- Considerar favorable una variante que reduzca la distancia a las personas en [1; 1,1) px, reduzca la suma de las distancias en las 20 franjas, no cree en otra franja una distancia tan grande como el pico del control en [1; 1,1) y acerque el frenado al humano. Estos criterios solo se aplican a esta comparación.
- Usar el criterio de selección de la hoja a ciegas anterior, la menor distancia a las personas en los dos grupos de pasos cortos, con desempate a favor del menor semiancho. La lectura de la hoja y el juez fijo son diagnósticos.

Examen formal y revisión externa **NO EJECUTADOS**. Criterio fijado antes de medir.
