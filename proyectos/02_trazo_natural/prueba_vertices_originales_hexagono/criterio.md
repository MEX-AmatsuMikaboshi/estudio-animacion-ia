# T11 · Puntos del trazo original en los giros del hexágono

[DECISIÓN DE DISEÑO] Añadir a la malla de 32 divisiones con dos vecinos por lado las posiciones registradas en el trazo original que quedan a 5 px o menos de recorrido antes o después de cada punto de la mezcla. La ventana se limita al tramo que recorren los extremos de la mezcla. Cada punto nuevo también debe quedar a 5 px o menos en línea recta de la mezcla. Se mantienen los candidatos anteriores, los puntos móviles, los extremos, los tiempos de grabación, las pausas y ambos pisos de distancia.

- Usar los mismos 600 dibujos de validación en CPU. Reproducir el mínimo de 219 pasos de 1 a menos de 5 px en giros y cotejar los 234 registros de la comparación previa, incluidos los 129 pasos que quedan cortos en cualquier recorrido.
- Medir el nuevo mínimo conjunto, cuántos de los 129 pasos siguen cortos en cualquier recorrido y cuántos candidatos se agregan. Si el mínimo baja en un trazo, escoger un recorrido que lo alcance con la menor suma de desplazamientos cuadrados frente al control 64/16. En los otros trazos, conservar el recorrido previo.
- Si baja el mínimo, comparar las ocho condiciones frente al control y a la variante de dos vecinos, reproducir las 814 puntuaciones anteriores del juez fijo y revisar una hoja a ciegas antes de cotejar la clave. Proponer el examen solo si la variante cumple ambas comparaciones. Abrir la lámina de diagnóstico aunque el mínimo no baje.

[Ronda anterior](../prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md) · [Condiciones de validación](../prueba_pisos_giros_hexagono/criterio.md).
