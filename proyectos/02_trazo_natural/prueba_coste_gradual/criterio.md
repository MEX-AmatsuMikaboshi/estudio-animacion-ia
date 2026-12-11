# T11 · Prueba del coste gradual

[DECISIÓN DE DISEÑO] Solo dibujos de validación del nivel 2 y solo CPU. Se parte de la mezcla del 25 %. Cada punto tiene las mismas 17 posiciones candidatas de la prueba anterior, con un máximo de 5 px de desplazamiento desde la mezcla. Se conservan los instantes, el recorrido en orden, la cantidad de puntos, los extremos y las pausas finales. Las personas y el juez quedan fijos. [Prueba anterior](../prueba_separacion_minima/RESULTADO.md).

El coste suma el desplazamiento de cada punto al cuadrado, dividido entre 25, y una penalización para cada paso menor de 5 px. La penalización es el cuadrado de la fracción de separación que le falta para llegar a 5 px. Pruebo pesos de 0,25, 1, 4, 16, 64 y 256. Repito esos pesos con un término adicional para pasos menores de 1 px, cuatro veces el cuadrado de la fracción que les falta para llegar a 1 px.

Comparo los porcentajes de pasos positivos de menos de 1 px y de 1 a menos de 5 px con las personas, la mezcla y los topes anteriores. Para elegir la variante de la lámina y la hoja a ciegas uso la menor suma de ambas diferencias absolutas respecto a las personas, medida en puntos porcentuales. Compruebo si gana al mejor tope anterior de 5 px y al de 10 px. Mido el frenado en curvas, la variación de velocidad, la forma, la exactitud balanceada y el AUC del juez fijo. Una mejora del reparto de pasos que empeore el frenado frente a la mezcla queda como diagnóstico.

El examen formal sigue separado y conserva su meta. Se registra la lectura de la hoja mezclada antes de consultar su clave.
