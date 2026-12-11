# T11 · De 16 a 32 divisiones en los giros del hexágono

[DECISIÓN DE DISEÑO] Comparar las dos mallas en CPU sobre los mismos 60 hexágonos de la mano en validación. Conservar las posiciones anteriores y su orden, los dos pisos de distancia, el tope de 5 px desde la mezcla, la zona móvil ampliada, los tiempos de grabación, los extremos y las pausas. Usar el mismo juez fijo.

- Reproducir los 234 pasos cortos del control 64/16, el mínimo conjunto de 227 y los 140 pasos que quedan por debajo de 5 px con 16 divisiones. Cotejar los registros por paso y las 814 puntuaciones de la malla de 16 divisiones con sus archivos guardados.
- Comparar el nuevo mínimo y contar cuántos de los 140 pasos siguen cortos. Si un paso ahora puede alargarse, ilustrar un recorrido con ese paso y medir el total de pasos cortos de dicho recorrido.
- Para evaluar la malla de 32, conservar la solución de 16 en los trazos cuyo mínimo no baja. En los demás, elegir un recorrido que alcance el mínimo y reduzca la suma de los desplazamientos al cuadrado frente al control 64/16. Medir distancias por zona, forma, frenado y exactitud balanceada del juez en ambas mallas. Abrir la lámina en gris y la hoja de 24 figuras a ciegas.
- Proponer 32 para el examen si baja el mínimo y cumple [las ocho condiciones de validación](../prueba_pisos_giros_hexagono/criterio.md) frente al control 64/16 y a la malla de 16. Mantener la propuesta previa si la mejora adicional no cumple esas condiciones. El examen formal y la revisión externa quedan NO EJECUTADOS.

[Referencia de la ronda anterior](../prueba_malla_giros_hexagono/RESULTADO.md).
