# T11 · Qué permiten las distancias mínimas en el hexágono

[MEDIDO] Los pesos 32 y 64 devolvieron exactamente las posiciones del control en los 95 trazos de los 60 hexágonos de la mano. Con las dos distancias mínimas, el menor conteo que permiten los candidatos actuales es **234 pasos de 1 a menos de 5 px en giros**, el mismo del control. La tasa queda en **41,56 %**, frente a **13,06 %** en los 60 hexágonos de personas. [Criterio](criterio.md) · [Medición](medicion.json) · [Salida](salida.txt).

| Comparación | Giros de 1 a <5 px | Giros de <1 px | Lados de 1 a <5 px | Extremos de 1 a <5 px |
|---|---:|---:|---:|---:|
| Personas | 29/222 | 0 | 138/4 839 | 61/283 |
| Control 64/16 y ambos pesos con restricciones | 234/563 | 11 | 151/3 725 | 67/290 |
| Peso 32 de la ronda anterior | 211/563 | 13 | 170/3 725 | 67/290 |
| Peso 64 de la ronda anterior | 12/563 | 175 | 179/3 725 | 69/290 |

[MEDIDO] El exceso ajustado a la cantidad de pasos de la mano quedó en 160,45 pasos en giros, 44,77 en lados y 4,49 en extremos. En todo el hexágono, el 9,80 % de los pasos midió de 1 a menos de 5 px, frente al 4,24 % en personas. Cada variante respetó los 4 560 pasos protegidos a 1 px y los 3 790 protegidos a 5 px fuera de giros. El intervalo del 95 % del cambio en los giros fue de 0 a 0 puntos porcentuales. El juez fijo reprodujo las 814 puntuaciones del control y se mantuvo en 54,72 % total y 51,74 % para hexágonos. La distancia al frenado humano se mantuvo en 0,157 y el error medio de forma en 0,658645 %. Las siete salidas de cada modo coincidieron byte por byte al repetir los modos con y sin restricciones. [Puntuaciones](por_trazo.csv) · [Ronda anterior](../prueba_coste_giros_hexagono/RESULTADO.md).

## Cuánto margen dejan los candidatos actuales

El cálculo cuenta los pasos cortos en giros, manteniendo los candidatos, el orden, las posiciones fijas y el tope de desplazamiento. Permite aislar el efecto de cada distancia mínima. [Programa](../prueba_coste_giros_hexagono/medir.py).

| Restricción en el cálculo | Mínimo de pasos de 1 a <5 px en giros |
|---|---:|
| Solo conservar 1 px en pasos que ya lo medían | 211 |
| Solo conservar 5 px fuera de giros en pasos que ya lo medían | 0 |
| Conservar ambas distancias | 234 |

[CÁLCULO] El cero con la segunda restricción es un mínimo sobre las posiciones disponibles. Ese cálculo permite pasos menores de 1 px y no evalúa la naturalidad, la forma ni el frenado. Con ambas restricciones, aumentar los pesos por sí solo carece de margen para reducir ese conteo. [Salida del cálculo](salida.txt).

## Qué vi en las láminas

En las tres columnas se conservan el mismo borde superior y el mismo grupo de marcas oscuras en las esquinas. En el segundo ejemplo se ve la misma abertura pequeña arriba. A ciegas acerté **14 de 24**. Los huecos del 2 y el 14 me parecieron de una persona y eran de la mano. Los lados rectos del 16 y el 17 me hicieron atribuirlos a la mano y eran de personas. [Comparación](comparacion.png) · [Hoja a ciegas](hoja_a_ciegas.png) · [Lectura](lectura_ciega.txt) · [Hoja rotulada](hoja_rotulada.png).

**Integridad de la comparación y de las dos restricciones APROBADA en validación. Criterio conjunto FALLIDO para los dos pesos. Examen formal y revisión externa NO EJECUTADOS.** El último examen formal del nivel 2 dio 69,47 % frente a la meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] En la siguiente ronda, permitir que se mueva un punto vecino adicional a cada lado de cada giro, con los candidatos actuales, los dos pisos y los extremos y pausas fijos. Medir primero si el mínimo baja de 234. Pasar una variante por el juez fijo solo si el cálculo muestra margen.

## Cómo repetirlo

Desde la raíz del estudio.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_giros_hexagono/medir.py --restringir
