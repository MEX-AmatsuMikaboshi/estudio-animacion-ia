# T11 · Un segundo punto vecino en los giros del hexágono

[DECISIÓN DE DISEÑO] Comparar un punto vecino por lado del giro con dos, usando la misma malla de 32 divisiones. Mantener los 600 dibujos de validación y el control 64/16. Conservar los dos pisos de distancia, el tope de 5 px desde la mezcla, los tiempos de grabación, los extremos, las pausas y las zonas de medida. La prueba va en CPU.

- Reproducir el mínimo de 223 pasos de 1 a menos de 5 px en giros y los 133 que quedan por debajo de 5 px en cualquier recorrido. Cotejar los 234 registros del control con el archivo de la ronda previa.
- Ampliar la zona móvil en un punto más por lado. Contar los puntos y trazos que se habilitan, el mínimo nuevo y cuántos de los 133 pasos siguen por debajo de 5 px en cualquier recorrido.
- Si el mínimo baja, conservar el recorrido de la ronda previa en los trazos con igual mínimo. En los demás, escoger un recorrido que alcance el mínimo y minimice la suma de los desplazamientos al cuadrado frente al control 64/16. Comparar las ocho condiciones de validación frente al control y a un vecino con 32 divisiones. Reproducir las 814 puntuaciones de la variante previa con el juez fijo y revisar la hoja a ciegas antes de cotejar la clave.
- Actualizar la propuesta de examen solo si baja el mínimo y se cumplen las ocho condiciones frente a ambas referencias. Abrir la lámina del giro para comprobar qué cambió. Examen formal y revisión externa NO EJECUTADOS.

[Ronda previa](../prueba_malla_giros_hexagono_32/RESULTADO.md) · [Condiciones de validación](../prueba_pisos_giros_hexagono/criterio.md).
