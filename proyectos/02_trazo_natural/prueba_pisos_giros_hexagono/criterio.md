# T11 · Distancia mínima por paso en los giros del hexágono

[DECISIÓN DE DISEÑO] Repetir los pesos 32 y 64 sobre el control 64/16 con los mismos candidatos, tiempos y zonas. Si un paso positivo mide al menos 1 px en el control, debe mantener esa distancia mínima. Si mide al menos 5 px fuera de un giro, debe mantener al menos 5 px. Tomar ambas decisiones por índice del paso en el control y usar la misma tolerancia de 0,0001 px que en los conteos. Mantener el tope de 5 px desde la mezcla, los puntos que no tocan giros, los extremos y las pausas. [Ronda anterior](../prueba_coste_giros_hexagono/RESULTADO.md).

- Correr en CPU sobre los mismos 600 dibujos de validación y reproducir las 814 puntuaciones del juez fijo. Cambiar solo los 60 hexágonos de la mano y comparar con los 60 de personas y con cada peso de la ronda anterior.
- Comprobar las dos restricciones en todos los pasos emparejados tras reconstruir el trazo. Contar los cruces por intervalos y por zona, el exceso de pasos de 1 a menos de 5 px frente a la tasa humana y las acumulaciones junto a 1 y 5 px. Medir el frenado, la forma y el juez fijo.
- Para proponer el examen formal, mantener el [criterio de validación anterior](../prueba_coste_giros_hexagono/criterio.md) y exigir que la tasa de pasos cortos en giros quede más cerca de la humana. Entre variantes con igual número de condiciones cumplidas, preferir la más cercana a la tasa humana en giros y luego el peso menor.
- Abrir una lámina emparejada y una hoja en gris con 12 hexágonos humanos y 12 de la variante elegida. Cambiar la selección a ciegas con una semilla fija y guardar la clave aparte.

El examen formal y la revisión externa quedan **NO EJECUTADOS**. El director o el usuario decide si corre el examen. Criterio fijado antes de medir.

## Diagnóstico añadido después de la primera corrida

Como los dos pesos dejaron todas las posiciones intactas, calcular el menor número de pasos de 1 a menos de 5 px en giros que se puede conseguir con los candidatos actuales. Calcularlo con cada restricción por separado y con las dos juntas. Conservar las demás condiciones del recorrido y dejar la forma, el frenado y el juez fuera de esa cuenta. El mínimo indica qué permiten esas posiciones. El criterio de validación se mantiene.
