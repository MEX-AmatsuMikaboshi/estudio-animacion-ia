# T11 · Un punto móvil más a cada lado del giro

[CÁLCULO] El mínimo viable de pasos de 1 a menos de 5 px en los giros del hexágono siguió en **234 con ambas distancias mínimas**. [MEDIDO] La ampliación habilitó 420 puntos repartidos entre 72 de los 95 trazos de la mano. Los pesos 32 y 64 conservaron cada posición del control. Quedaron 234 de 563 pasos cortos en los giros de la mano (41,56 %), frente a 29 de 222 en los giros humanos (13,06 %). [Criterio](criterio.md) · [Medición](medicion.json) · [Salida](salida.txt).

| Restricción del cálculo | Zona anterior | Zona ampliada |
|---|---:|---:|
| Solo 1 px en los pasos que ya lo medían | 211 | 205 |
| Solo 5 px fuera de giros en los pasos que ya lo medían | 0 | 0 |
| Las dos distancias mínimas | 234 | 234 |

[CÁLCULO] Cada cifra es el mínimo sobre las posiciones candidatas del trazo original, con el mismo tope de desplazamiento. Usar solo el piso de 5 px fuera de los giros permite bajar pasos por debajo de 1 px. [Programa](../prueba_coste_giros_hexagono/medir.py) · [Zona anterior](../prueba_pisos_giros_hexagono/RESULTADO.md).

[MEDIDO] Cada variante conservó los 4 560 pasos protegidos a 1 px y los 3 790 protegidos a 5 px fuera de giros. El inicio y el final del movimiento, las pausas y los tiempos quedaron fijos. Ningún paso cambió de intervalo. Las seis salidas generadas coincidieron por SHA-256 al repetir el comando. [Medición](medicion.json).

## Qué vi en las láminas

Las tres columnas repiten las mismas acumulaciones de puntos en las esquinas y la pequeña abertura de arriba del segundo hexágono. En la mezcla acerté **16 de 24**. La figura 5, con un cruce en el interior, me pareció humana y salió de la mano. El trazo ya se veía así en el control. La figura 16, de lados bastante rectos, sí era de una persona. [Comparación](comparacion.png) · [Hoja a ciegas](hoja_a_ciegas.png) · [Lectura](lectura_ciega.txt) · [Hoja rotulada](hoja_rotulada.png).

**Comprobación de integridad APROBADA en CPU y validación. Reducción del mínimo con ambos pisos FALLIDA. Frenado, forma, juez fijo, examen formal y revisión externa NO EJECUTADOS en esta ronda.** El último examen formal de nivel 2 sigue en 69,47 % frente a la meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] En la próxima vuelta, comprobar uno por uno si los 234 pasos cortos en los giros pueden llegar a 5 px en algún recorrido que cumpla ambos pisos. Se conserva la zona ampliada. El conteo distinguirá cuántos pasos quedan cortos en cualquier recorrido y cuántos pueden alargarse individualmente aunque el total se mantenga.

## Cómo repetirlo

Desde la raíz del estudio.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_giros_hexagono/medir.py --restringir --ampliar-giro
