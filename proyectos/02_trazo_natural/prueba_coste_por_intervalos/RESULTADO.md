# T11 · Separar los puntos con un coste por intervalos

El coste por intervalos acercó las distancias entre puntos a las de las personas. En el hexágono bajaron casi a la mitad los pasos de 1 a menos de 5 px. El frenado en curvas se alejó del patrón humano y aparecieron más pasos justo por encima de 1 px.

## Qué se probó

[DECISIÓN DE DISEÑO] Comparé doce penalizaciones por intervalos sobre los mismos 600 dibujos de validación. Elegí los pesos 64 para cada paso de menos de 1 px y 16 para cada paso de 1 a menos de 5 px porque redujeron más la diferencia conjunta frente a los porcentajes humanos. Con pesos 16 y 4, el resultado quedó cerca, a 4,48 puntos de las personas frente a 4,45. [Criterio previo](criterio.md) · [Programa](medir.py) · [Salida de las doce variantes](salida.txt).

[MEDIDO] El gradual de peso 256 reprodujo las 814 puntuaciones del juez fijo, trazo por trazo. En las nuevas variantes, las puntuaciones de los 428 trazos humanos coincidieron. Los 386 trazos de la mano conservaron sus 25 358 puntos, tiempos, extremos y 129 pausas. El desplazamiento máximo desde la mezcla quedó dentro de los 5 px. Tras hacer configurable la penalización en el programa compartido, regeneré los siete archivos de la ronda anterior y coincidieron byte por byte. [Mediciones](medicion.json) · [Puntuaciones por trazo](por_trazo.csv) · [Salida de la reproducción](reproduccion_anterior.txt).

| Variante | Menos de 1 px | De 1 a menos de 5 px | Distancia conjunta (pp) | Distancia al frenado humano | Juez fijo |
|---|---:|---:|---:|---:|---:|
| Personas | 0,03 % | 2,22 % | 0,00 | — | — |
| Gradual en ambos sentidos | 0,42 % | 13,60 % | 11,77 | 0,074 | 55,24 % |
| Tope de 5 px con penalización adicional | 0,95 % | 8,77 % | 7,48 | 0,111 | 55,11 % |
| Tope de 10 px | 4,25 % | 1,45 % | 5,00 | 0,085 | 55,24 % |
| Coste por intervalos 64/16 | 0,28 % | 6,42 % | 4,45 | 0,108 | 54,72 % |

[MEDIDO] La distancia conjunta suma cuánto se apartan de las personas los dos porcentajes de pasos. La distancia para el frenado y la de variación de velocidad van de 0 a 1. Una cifra menor indica mayor parecido en ese rasgo. La variación de velocidad mejoró de 0,070 a 0,060 y el error medio de forma pasó de 0,739 % a 0,742 %. [Mediciones](medicion.json).

## Qué ocurrió cerca de 1 y 5 px

[MEDIDO] Los pasos de 1 a menos de 1,1 px pasaron de 21 a 430 (0,08 % a 1,73 % de los pasos en movimiento). En las personas fueron 32 (0,11 %). Los pasos de 4,9 a menos de 5 px pasaron de 740 a 1. Justo por encima de 5 px aumentaron de 983 a 1 409 (3,96 % a 5,67 %), frente al 10,55 % humano en esa misma franja. La diferencia más clara con las personas aparece justo por encima de 1 px. [Conteos por franja y figura](detalle.json).

[MEDIDO] En los hexágonos, los pasos de 1 a menos de 5 px bajaron del 19,53 % al 9,80 %. Los de personas quedaron en 4,24 %. El hexágono de la lámina conserva el pequeño hueco de arriba y el lado derecho casi vertical. Baja de 14 a 6 pasos cortos. El círculo de la otra lámina conserva su contorno ovalado y la estrella conserva sus puntas. [Hexágono](hexagono.png) · [Círculo y estrella](comparacion.png).

[MEDIDO] A ciegas acerté 16 de 24. El hexágono 11 me pareció de la mano por el corte arriba y los lados rectos, y lo dibujó una persona. La estrella 22 me pareció humana por el remate largo y cruzado, y salió de la mano. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

**Integridad del control, mejora del reparto conjunto y reducción de pasos cortos del hexágono APROBADAS dentro de validación. Frenado y control de la acumulación cerca de 1 px FALLIDOS. Examen formal y revisión externa NO EJECUTADOS.** El juez fijo se escogió con este conjunto. El último examen formal del nivel 2 sigue en 69,47 %, con meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] Añadir al coste 64/16 una penalización cuadrática que disminuya hasta cero a 2 px. Comparar pesos de 0,25, 1, 4 y 16 con el peso 0 de control, con los mismos candidatos, tiempos y juez fijo en CPU. Medir si baja la acumulación justo por encima de 1 px, si aparece otra cerca de 2 px y si mejora el frenado.

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_por_intervalos/medir.py
