# T11 · Localizar los pasos cortos en los hexágonos

[DECISIÓN DE DISEÑO] Reproducir en CPU el control 64/16 y las transiciones de ±0,10 y ±0,25 px. Usar los mismos 600 dibujos de validación y el juez fijo. Medir por zona solo los hexágonos.

- En cada paso, localizar su punto medio por distancia recorrida. En los dibujos humanos, usar el trazo original. En la mano, localizar los índices de la mezcla del 25 % sobre el recorrido original anterior al ajuste. Usar las mismas etiquetas por índice para las tres variantes de la mano.
- Medir el cambio de dirección entre los tramos de 8 px a ambos lados del punto medio. Etiquetar como giro desde 35°. Los demás pasos con recorrido suficiente a ambos lados cuentan como lado. Registrar aparte los extremos con menos de 8 px disponibles y las pausas sin desplazamiento. Repetir con 6 px y 30°, y con 10 px y 40°, para comprobar cuánto depende el diagnóstico de la regla.
- Contar los pasos de 1 a menos de 5 px y las franjas de décimas, de 0,5 a 5 px. Usar la tolerancia anterior de 0,0001 px. Las franjas se expresan como porcentaje de los pasos en movimiento de cada zona. Para reproducir el porcentaje publicado de cada variante, incluir las pausas en el total del hexágono.
- Calcular cuántos pasos cortos sobran por zona después de aplicar a la mano el porcentaje humano de esa zona. Esto controla por el distinto número de pasos en lados, giros y extremos. Considerar dominante una zona que explique más de la mitad de la suma de los excesos positivos en las tres variantes y con las tres reglas. Registrar también cualquier déficit.
- Antes de interpretar las zonas, comprobar que las sumas coinciden con la medición anterior y que se reproducen sus puntuaciones del juez trazo por trazo. Examinar una muestra visual en gris.

Examen formal y revisión externa **NO EJECUTADOS**. Criterio fijado antes de medir.
