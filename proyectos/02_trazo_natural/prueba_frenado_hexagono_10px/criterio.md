# T11 · Frenado en las esquinas del hexágono

[DECISIÓN DE DISEÑO] Medir en CPU y solo en validación los mismos 32 pares completos y los mismos 205 giros humanos de la [vuelta anterior](../prueba_doblez_hexagono_10px/criterio.md). Recuperar los mismos centros y comprobar las 814 puntuaciones del juez fijo.

- Usar los 4 px centrales, de −2 a +2 px desde el centro. Los tramos exteriores son de −10 a −6 y de +6 a +10 px. Las distancias se miden por el recorrido de la línea.
- Repartir el tiempo entre los puntos de cada tramo móvil en proporción a la distancia recorrida. Contar íntegra cada pausa cuya posición caiga en la franja, incluido el borde inicial y excluido el final. Se conservan los tiempos de los puntos que quedaron después de retirar el punto interior.
- Dividir la velocidad del centro (4 px entre su tiempo) entre la velocidad conjunta del exterior (8 px entre la suma de ambos tiempos). Un cociente menor que 1 indica que el centro fue más lento. Guardar también los tiempos y las velocidades por franja.
- Comparar la mediana, la distancia entre distribuciones y el número de giros por encima del percentil 90 humano, donde típicamente queda poco frenado. Guardar también el percentil 10 y los giros por debajo. Para medir el cambio de cada par, dividir el cociente posterior entre el anterior. Usar el método de la vuelta anterior para calcular el intervalo del 95 % de la mediana, con 10 000 remuestreos por dibujo.
- Tomar un intervalo entero por encima de 1 como señal de menor frenado tras la retirada. Para detectar si la discrepancia con personas aumentó, contrastar también la distribución, los extremos y la selección de las esquinas. Esta comparación describe los giros modificados en validación.
