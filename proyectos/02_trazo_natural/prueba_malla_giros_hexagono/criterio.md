# T11 · Más posiciones entre puntos del giro

[DECISIÓN DE DISEÑO] Comparar, en CPU, 8 y 16 divisiones a cada lado sobre el mismo trazo original. Reusar los 60 hexágonos de la mano en validación y el control 64/16. Conservar la zona ampliada, las posiciones anteriores, los dos pisos de distancia, el tope de 5 px desde la mezcla, el orden del recorrido, los tiempos, los extremos y las pausas.

- Reproducir el mínimo de 234 pasos de 1 a menos de 5 px en los giros, incluidos los 167 que quedan cortos en cualquier recorrido completo.
- Con la malla de 16, comparar el mínimo conjunto y cuántos de los 234 pasos alcanzan 5 px por separado. Comprobar que las candidatas nuevas no quitan las opciones anteriores. Si se alcanza un paso nuevo, mostrar un recorrido posible y su total de pasos cortos.
- Contar como mejora local una reducción del mínimo conjunto con ambos pisos. Si solo mejora el alcance por separado, registrar el efecto como diagnóstico.
- Guardar los cálculos y una lámina en gris. El alcance por sí solo no mide la forma, el frenado ni la naturalidad. El examen formal requiere decisión del usuario o del director.

[Medición anterior](../prueba_alcance_giros_hexagono/RESULTADO.md).

## Validación si baja el mínimo conjunto

[DECISIÓN DE DISEÑO] Reconstruir el mínimo solo en los trazos que lo reducen. Entre recorridos que logren el mismo mínimo, elegir el que mueva menos los puntos respecto del control, medido por la suma de desplazamientos al cuadrado.

Medir forma, frenado, distancias por zona y el juez fijo en CPU. Para decidir si se propone el examen, usar [las mismas condiciones que en la ronda de ambos pisos](../prueba_pisos_giros_hexagono/criterio.md). Abrir la comparación y una hoja a ciegas con 12 hexágonos humanos y 12 de la mano. El examen formal y la revisión externa quedan NO EJECUTADOS.
