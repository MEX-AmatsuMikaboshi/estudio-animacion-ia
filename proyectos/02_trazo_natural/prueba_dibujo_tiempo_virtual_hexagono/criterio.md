# T11 · Comprobar el instante de la esquina durante el dibujo

- Usar los mismos 32 pares de `prueba_tiempo_virtual_hexagono/pares.csv`. Reconstruir la variante de retirada en CPU y validación. Repetir la puntuación con el juez fijo.
- [DECISIÓN DE DISEÑO] Guardar aparte, por dibujo y trazo, el índice del segmento, la fracción proyectada y el instante original. La punta recorre el segmento en dos intervalos y mantiene los tiempos de los extremos. Cuando la fracción queda en un extremo, la punta se detiene allí durante el intervalo correspondiente.
- Verificar que la punta alcanza la proyección en el instante original. Comprobar las tres duraciones de cada giro a partir de instantes de llegada de la punta y reproducir su cociente de velocidades. Tolerancias numéricas de 10⁻⁸ ms y 10⁻⁸ px.
- Comprobar los puntos guardados y sus tiempos por igualdad exacta, el cierre del recorrido y los recuentos de pasos cortos. Abrir una tira gris con ambos ritmos para revisar la posición de la punta a los mismos instantes.
- El examen formal espera autorización.
