# T11 · Qué pasa al separar más los puntos en los giros

[MEDIDO] El peso 64 redujo de 234 a 12 los pasos de 1 a menos de 5 px en los giros. De los 234 pasos originales de esa longitud, 162 quedaron por debajo de 1 px y 61 pasaron a medir al menos 5 px. El peso 32 redujo el conteo a 211, a la vez que aparecieron 19 pasos cortos más en los lados. Las dos variantes fallaron el criterio conjunto de validación. [Criterio previo](criterio.md) · [Mediciones y cruces por zona](medicion.json).

## Conteos en 60 hexágonos de cada origen

| Origen o variante | Giros de 1 a <5 px | Giros de <1 px | Lados de 1 a <5 px | Extremos de 1 a <5 px | Todo el hexágono de 1 a <5 px |
|---|---:|---:|---:|---:|---:|
| Personas | 29/222 (13,06 %) | 0 | 138/4 839 | 61/283 | 4,24 % |
| Control 64/16 | 234/563 (41,56 %) | 11 | 151/3 725 | 67/290 | 9,80 % |
| Peso 32 en giros | 211/563 (37,48 %) | 13 | 170/3 725 | 67/290 | 9,71 % |
| Peso 64 en giros | 12/563 (2,13 %) | 175 | 179/3 725 | 69/290 | 5,64 % |

[MEDIDO] Al aplicar las tasas humanas a la misma cantidad de pasos de la mano, el exceso en giros pasó de 160,5 pasos a 137,5 con peso 32 y a un déficit de 61,5 con peso 64. El exceso de los lados creció de 44,8 a 63,8 y 72,8, respectivamente. El intervalo del 95 % del cambio en giros fue de −5,63 a −2,33 puntos porcentuales con peso 32 y de −48,14 a −29,92 con peso 64. En la franja de 5 a menos de 5,1 px aparecieron 84 pasos del control, 90 con peso 32 y 119 con peso 64. En los giros humanos fueron 57, sobre un total de 222 pasos. [Salida](salida.txt) · [Bandas y tasas](medicion.json).

[MEDIDO] La distancia al frenado humano quedó en 0,157 en los tres en el hexágono. El error medio de forma fue 0,65865 % en el control, 0,65867 % con peso 32 y 0,65755 % con peso 64. El juez fijo dio 51,74 % al mirar solo hexágonos y 54,72 % en las cinco figuras, con los tres pesos. Reproduje sus 814 puntuaciones del control en CPU, 600 dibujos de validación. Los pesos 32 y 64 movieron 49 y 313 puntos, respectivamente, en 13 y 35 de los 95 trazos de hexágonos de la mano. El programa comprobó el límite de 5 px desde la mezcla, los puntos fuera de los giros, los extremos, los tiempos y las pausas. Las siete salidas del programa coincidieron byte por byte en dos corridas consecutivas. [Puntuaciones por trazo](por_trazo.csv) · [Programa](medir.py).

## Qué se ve

[MEDIDO] En el ejemplo con mayor reducción, se conservan el contorno abierto a la izquierda y las esquinas del lado derecho. Con peso 64 desaparecen las marcas gruesas de los pasos de 1 a menos de 5 px en los giros y quedan 17 pasos menores de 1 px, señalados con círculos que se superponen. Con el control había un solo paso menor de 1 px en esos giros. A ciegas distinguí 14 de 24. Clasifiqué como humano el remate cruzado del 20, dibujado por la mano. El contorno abierto del 8 me pareció de la mano y era humano. La hoja muestra el peso 64, elegido para ilustrar el mayor descenso en giros. [Comparación](comparacion.png) · [Hoja a ciegas](hoja_a_ciegas.png) · [Lectura](lectura_ciega.txt) · [Hoja rotulada](hoja_rotulada.png).

**Integridad del control y reducción de pasos de 1 a menos de 5 px en giros APROBADAS en validación. Criterio conjunto FALLIDO para ambos pesos. Examen formal y revisión externa NO EJECUTADOS.** El último examen formal del nivel 2 dio 69,47 % frente a la meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] En la siguiente ronda, probar los mismos pesos con dos restricciones emparejadas por índice: si un paso medía al menos 1 px en el control, debe seguir midiendo al menos 1 px. Si medía al menos 5 px y cae fuera de un giro, debe seguir midiendo al menos 5 px. El control cumple ambas restricciones. La prueba medirá cuánto exceso se puede quitar en giros con las mismas posiciones disponibles, sin trasladarlo a esos intervalos.

## Cómo repetirlo

Desde la raíz del estudio.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_giros_hexagono/medir.py
