# T11 · Hasta dónde puede alargarse cada paso del giro

[DECISIÓN DE DISEÑO] Usar los mismos hexágonos de validación, el control 64/16 y la zona móvil ampliada. Mantener las posiciones candidatas, los dos pisos de distancia por paso, el tope de 5 px desde la mezcla, el orden del movimiento, los tiempos guardados, el inicio, el final y las pausas. CPU. [Ronda anterior](../prueba_ampliacion_giros_hexagono/RESULTADO.md).

1. Reproducir el control y los mínimos de la ronda anterior. Comprobar que existe un recorrido completo para cada trazo y que su mínimo con ambos pisos coincide con el control.
2. Para cada paso de giro que mide de 1 a menos de 5 px en el control, calcular la mayor distancia posible entre candidatos que se puedan unir al inicio y al final del trazo. Si puede alcanzar 5 px, calcular el menor total de pasos cortos entre los recorridos que alargan ese paso.
3. Para los pasos que queden limitados, comparar el máximo cuando se conserva cada piso por separado y cuando se retiran los dos. Conservar el resto de las condiciones. Esta comparación sirve para ubicar el límite, y sus recorridos pueden incumplir las distancias del control.
4. Guardar los resultados por paso, un resumen y una lámina en gris. Comprobar el cálculo por enumeración en un caso pequeño y contrastarlo con los mínimos ya medidos. Ver un ejemplo de recorrido completo si existe un paso que llegue a 5 px.

La forma, el frenado, el juez fijo, el examen formal y la revisión externa quedan NO EJECUTADOS en este diagnóstico.
