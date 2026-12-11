# T11 · Límite de 0,5 px al retirar un punto del giro

[MEDIDO] Con el límite, quedaron **192 pasos cortos de 536 (35,82 %)** en los giros. Con dos vecinos eran 219 de 563 (38,90 %) y con la retirada sin límite quedaron 186 de 530 (35,09 %). El límite conservó el 80,9 % de la reducción de la tasa y bajó el recorte máximo de 1,45 a 0,41 px. Las figuras humanas tuvieron 29 pasos cortos de 222 (13,06 %). [Medición](medicion.json) · [Criterio](criterio.md).

## Comparación en validación

| [MEDIDO] | Dos vecinos | Retirada sin límite | Retirada con límite |
|---|---:|---:|---:|
| Trazos con un punto retirado | 0 | 33 | 27 |
| Pasos de 1 a menos de 5 px en giros | 219 de 563 | 186 de 530 | 192 de 536 |
| Pasos de 1 a menos de 5 px en todo el hexágono | 437 de 4 614 | 404 de 4 581 | 410 de 4 587 |
| Pasos positivos menores de 1 px en todo el hexágono | 18 | 18 | 18 |
| Distancia al frenado humano (KS) | 0,15591 | 0,15591 | 0,15591 |
| Error medio de forma | 0,658459 % | 0,657412 % | 0,657995 % |
| Exactitud balanceada del juez fijo, todas las figuras | 54,72 % | 54,72 % | 54,72 % |
| Exactitud balanceada del juez fijo, solo hexágonos | 51,74 % | 51,74 % | 51,74 % |

[MEDIDO] De 105 candidatos quedaron 56 dentro del límite. En seis trazos se conservó el punto que la otra variante retiraba. Los otros 27 conservaron la misma elección. Al remuestrear por dibujo, el intervalo del 95 % fue de 2,21 a 4,25 puntos de reducción frente a dos vecinos y de 0,23 a 1,45 puntos de aumento frente a la retirada sin límite. [Detalle de las retiradas](puntos_retirados.csv).

[MEDIDO] Las ocho condiciones de validación se cumplieron frente a dos vecinos y al control 64/16. Frente a la retirada sin límite, el criterio conjunto quedó **FALLIDO**. Aumentaron la tasa de pasos cortos en giros y el exceso respecto de la muestra humana. El error medio de forma aumentó 0,00058 puntos porcentuales. Se reprodujeron las 33 retiradas anteriores y las 814 puntuaciones del juez de referencia. Los 787 trazos intactos conservaron sus puntuaciones con los lotes fijos. [Puntuaciones](por_trazo.csv).

## Revisión visual

En la ampliación, el punto retirado hacía un quiebre entre pasos de 1,11 y 5,07 px. El segmento de 6,08 px endereza ese quiebre. En el hexágono completo, la abertura sigue en el mismo sitio y el cambio de la esquina apenas se aprecia. [Ampliación](comparacion.png).

[MEDIDO] A ciegas acerté 8 de 24, cuatro de cada grupo. Tomé el garabato quebrado del 5 por un dibujo humano y las aberturas del 14 y el 23 por trazos de la mano. La muestra incluye seis hexágonos modificados y usa una selección distinta de la ronda anterior. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

## Propuesta

[DECISIÓN DE DISEÑO] Mantengo como propuesta para el examen formal de nivel 2 la retirada de un punto sin el límite de 0,5 px. Conserva la menor tasa de pasos cortos en los giros y el menor error medio de forma de las dos variantes. El examen formal y la revisión externa quedan **NO EJECUTADOS**.

[DECISIÓN DE DISEÑO] La siguiente ronda puede revisar los seis giros donde el límite conservó el punto. Comparar cada par a escala completa y ampliada y medir cuánto cambia el ángulo del giro con la retirada. Así se puede valorar si merece la pena proteger alguna esquina en particular.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_limite_retiro_hexagono/medir.py

[MEDIDO] La prueba del límite de 0,5 px, extremos y pausas quedó APROBADA. Las ocho salidas coincidieron por SHA-256 en dos corridas. [Salida](salida.txt) · [Huellas](regeneracion.txt).
