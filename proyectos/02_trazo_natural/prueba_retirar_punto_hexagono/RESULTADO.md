# T11 · Retirar un punto interior en los giros del hexágono

[MEDIDO] Retirar como máximo un punto por trazo bajó los pasos de 1 a menos de 5 px en los giros de **219 de 563 a 186 de 530**, del **38,90 % al 35,09 %**. La reducción fue de 3,80 puntos porcentuales. El intervalo del 95 % fue de 2,85 a 5,18 puntos de reducción al reagrupar por dibujo y usar el total de pasos de cada versión. En los dibujos humanos, 29 de 222 pasos en giros fueron cortos (13,06 %). [Medición](medicion.json) · [Criterio](criterio.md).

[DECISIÓN DE DISEÑO] Entre 105 puntos admisibles, se retiró uno en cada uno de 33 trazos, repartidos en 32 de los 60 hexágonos de la mano. La regla prioriza quitar más pasos cortos y luego reducir el recorte de la curva. Cada par se sustituyó por un solo paso de al menos 5 px. Se conservaron los extremos, los puntos de pausa y cada posición y tiempo que quedó. El desvío del punto retirado al tramo recto nuevo fue de 0,17 px en la mediana y 1,45 px como máximo. [Detalle de cada retirada](puntos_retirados.csv).

## Validación en CPU

| [MEDIDO] | Control 64/16 | Dos vecinos | Retirar un punto |
|---|---:|---:|---:|
| Pasos cortos en los giros | 234 de 563 | 219 de 563 | 186 de 530 |
| Pasos cortos en el hexágono completo | 452 de 4 614 | 437 de 4 614 | 404 de 4 581 |
| Pasos positivos menores de 1 px | 18 | 18 | 18 |
| Pasos de 1 a menos de 1,1 px | 123 | 139 | 127 |
| Distancia al frenado humano (KS) | 0,15722 | 0,15591 | 0,15591 |
| Error medio de forma | 0,658645 % | 0,658459 % | 0,657412 % |
| Exactitud balanceada del juez fijo, todas las figuras | 54,72 % | 54,72 % | 54,72 % |
| Exactitud balanceada del juez fijo, solo hexágonos | 51,74 % | 51,74 % | 51,74 % |

[MEDIDO] La variante cumplió las ocho condiciones frente a ambas referencias. La reproducción recuperó 234 registros del control y las 814 puntuaciones previas. El primer intento de puntuar la variante falló porque el juez reorganiza los lotes según la longitud de los trazos. El cambio de relleno afectó las puntuaciones de trazos intactos y cambió dos clasificaciones. [DECISIÓN DE DISEÑO] Usé los mismos lotes y el mismo ancho de relleno que para dos vecinos. Así coincidieron las 781 puntuaciones de trazos intactos. [Puntuaciones](por_trazo.csv) · [Medición completa](medicion.json).

## Qué vi en las láminas

En la ampliación se ve que dos segmentos que formaban una punta se convierten en uno recto. Los pasos de 1,53 y 5,04 px pasan a uno de 5,30 px. En el hexágono completo, la abertura conserva su posición y la diferencia se ve pequeña. [Comparación](comparacion.png).

[MEDIDO] Distinguí 20 de 24 en la hoja a ciegas, con 10 aciertos de cada grupo. Tomé como humanos los hexágonos de la mano 7 y 16 por la asimetría y la abertura. La lámina contiene cinco dibujos modificados y usa una selección distinta de las rondas previas. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

## Propuesta y siguiente prueba

Propongo para el examen formal del nivel 2 la variante de dos vecinos con la retirada de un punto. El examen formal y la revisión externa quedaron **NO EJECUTADOS**.

[DECISIÓN DE DISEÑO] En la siguiente vuelta, probar un recorte máximo de 0,5 px. Comparar con dos vecinos y con la retirada sin ese límite en la misma validación. Medir cuánto se conserva de la reducción y volver a revisar la forma, el frenado y el juez con lotes fijos.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_retirar_punto_hexagono/medir.py

[MEDIDO] La prueba de selección, extremos y pausas quedó APROBADA. Los ocho archivos generados coincidieron por SHA-256 en dos corridas. [Salida](salida.txt) · [Huellas](regeneracion.txt).
