# T11 · Los pasos cortos se acumulan en los giros del hexágono

[MEDIDO] Medimos 60 hexágonos de personas y 60 de la mano. En los giros, de cada 100 pasos, entre 41,6 y 42,3 miden de 1 a menos de 5 px en la mano, frente a 13,1 en los dibujos humanos. En los lados, las tasas son de 4,1 a 4,3 en la mano y 2,9 en las personas. Al aplicar a la mano la tasa humana de cada zona, los giros explican del 73,7 al 76,5 % del exceso con la regla principal. Al cambiar la regla, el intervalo completo va del 66,6 al 76,5 %. [Criterio](criterio.md) · [Gráfica](tasas_por_zona.png).

## Tasas por zona

Cada celda muestra el porcentaje de pasos de 1 a menos de 5 px y, entre paréntesis, el conteo sobre el total de esa zona. La columna final incluye las pausas.

| Origen | Giros | Lados | Extremos | Hexágono completo |
|---|---:|---:|---:|---:|
| Personas | 13,06 % (29/222) | 2,85 % (138/4 839) | 21,55 % (61/283) | 4,24 % |
| Control 64/16 | 41,56 % (234/563) | 4,05 % (151/3 725) | 23,10 % (67/290) | 9,80 % |
| ±0,10 px | 42,27 % (238/563) | 4,19 % (156/3 725) | 23,10 % (67/290) | 9,99 % |
| ±0,25 px | 42,10 % (237/563) | 4,30 % (160/3 725) | 23,10 % (67/290) | 10,06 % |

[MEDIDO] En los giros, la franja de 1 a menos de 1,1 px bajó de 55 pasos con el control a 5 con ±0,10 px y a 3 con ±0,25 px. El pico más alto en esa zona pasó a la franja de 1,1 a menos de 1,2 px (47 pasos) y de 1,3 a menos de 1,4 px (45 pasos), respectivamente. En los lados también bajó la primera franja, de 45 a 4 y 1 pasos. La tasa del intervalo completo de 1 a menos de 5 px subió en ambas zonas. [Conteos por décima y zona](medicion.json) · [Salida](salida.txt).

## Qué se ve

En el hexágono humano de la lámina, el borde superior y la mitad inferior son más redondeados. Su único paso corto marcado cae en el extremo izquierdo. En las tres versiones de la mano, las marcas se superponen en el vértice superior y en las dos uniones altas. Los tres ajustes dejan 14 pasos cortos en ese mismo ejemplo. La lámina muestra un dibujo de cada origen, elegido con semilla fija entre hexágonos de un solo trazo con al menos un giro. [Lámina de recorridos](recorridos_por_zona.png).

## Comprobaciones y siguiente paso

[MEDIDO] Se reprodujeron las 814 puntuaciones del juez fijo en 600 dibujos de validación en CPU. Su exactitud balanceada fue 54,72 % para el control y 54,85 % para cada transición. Los conteos totales y las franjas publicadas coincidieron con la ronda anterior. Dos corridas dieron los mismos tres archivos numéricos. El criterio para localizar la zona dominante quedó APROBADO en validación. Examen formal y revisión externa **NO EJECUTADOS**. El último examen formal del nivel 2 registró 69,47 % frente al máximo de 60 %. [Puntuaciones por trazo](por_trazo.csv) · [Último examen formal](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] Los giros se definieron con un umbral de ángulo y una distancia sobre el recorrido. El diagnóstico localiza dónde se acumulan los pasos en esta muestra. La causa del exceso queda por probar. En la siguiente ronda, usar el control 64/16 como base y probar en validación un coste de pasos cortos 2 y 4 veces mayor solo en los giros del hexágono. Fijar los puntos del control que no tocan pasos etiquetados como giro. Comparar por zona, con el mismo juez, y vigilar los pasos menores de 1 px, el frenado y la forma.

## Cómo repetirlo

Ejecuta desde la raíz del estudio.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_zonas_hexagonos/medir.py
