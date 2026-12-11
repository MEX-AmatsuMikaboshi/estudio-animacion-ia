# T11 · Penalización por intervalos de distancia

[DECISIÓN DE DISEÑO] Comparo el coste gradual de peso 256 con un coste fijo por cada paso positivo de menos de 1 px y por cada paso de 1 a menos de 5 px. Pruebo pesos de 0,25, 1, 4 y 16 para el segundo grupo. Para el primero uso pesos iguales, cuatro veces mayores o cuatro veces menores. Mantengo las mismas posiciones candidatas, el límite de desplazamiento de 5 px desde la mezcla, los extremos, el orden, la cantidad de puntos, los tiempos y las pausas finales. Uso la tolerancia de 0,0001 px de las medidas anteriores para asignar los pasos a cada grupo. [Prueba de referencia](../prueba_coste_gradual_bidireccional/criterio.md).

Reproduzco las cifras y las puntuaciones por trazo del control gradual. Mido únicamente en validación y con el juez fijo de la época 13 en CPU. Para elegir una variante por intervalos, conservo la menor suma de diferencias absolutas respecto a los dos porcentajes de personas. Si hay empate, elijo la menor penalización total de los dos grupos.

Compruebo por separado si mejora la distancia conjunta frente al control gradual y a los dos topes anteriores, si el hexágono se acerca al porcentaje humano de pasos de 1 a menos de 5 px y si el frenado sigue igual de cerca de las personas o mejora. Cuento pasos a ambos lados de los umbrales, entre 0,9 y 1,1 px y entre 4,9 y 5,1 px, para detectar si la acumulación solo cambia de lado. Registro también la forma, la variación de velocidad y el juez fijo. Para la hoja mezclada uso ejemplos distintos a los de las hojas de separación y coste gradual.

La meta formal del nivel sigue en 60 %. Esta comparación solo mide diferencias dentro de validación.
