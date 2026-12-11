# T11 · Separar los puntos con un coste gradual

Los pasos diminutos bajaron del 4,65 % al 1,36 %. Los pasos de 1 a menos de 5 píxeles apenas bajaron, del 14,38 % al 14,19 %. En los dibujos de personas fueron del 0,03 % y del 2,22 %, respectivamente. Los topes de la ronda anterior dejaron un reparto más cercano al de las personas.

## Qué se probó

[DECISIÓN DE DISEÑO] Comparé doce variantes en CPU, con los mismos dibujos de validación que en la prueba anterior. La penalización aumenta al acercarse dos puntos. Cada punto solo podía moverse hasta 5 px por el recorrido original. Conservé los tiempos de la mezcla del 25 % y elegí para la lámina la combinación que dejó los dos porcentajes de pasos más cerca de los humanos en conjunto. [Criterio](criterio.md) · [Programa](medir.py).

[MEDIDO] Se conservaron los 25 358 puntos de los 386 trazos de la mano, sus extremos y sus 129 pausas finales. El mayor desplazamiento fue de 4,99993 px en la variante elegida. El juez dio las mismas puntuaciones a los 428 trazos de personas en todas las variantes. [Medidas](medicion.json) · [Puntuaciones por trazo](por_trazo.csv) · [Salida](salida.txt).

| Variante | Menos de 1 px | De 1 a menos de 5 px | Diferencia conjunta (pp) | Distancia al frenado humano | Juez fijo |
|---|---:|---:|---:|---:|---:|
| Personas | 0,03 % | 2,22 % | 0,00 | — | — |
| Filtro con pausa final | 0,00 % | 0,79 % | 1,46 | 0,101 | 68,20 % |
| Mezcla del 25 % | 4,65 % | 14,38 % | 16,78 | 0,123 | 54,34 % |
| Tope anterior de 5 px | 5,92 % | 2,67 % | 6,35 | 0,098 | 54,59 % |
| Tope anterior de 10 px | 4,25 % | 1,45 % | 5,00 | 0,085 | 55,24 % |
| Coste gradual con peso 256 | 1,36 % | 14,19 % | 13,30 | 0,108 | 55,37 % |

[MEDIDO] Con el coste gradual, el frenado en curvas se acercó al reparto humano de 0,123 a 0,108. La variación de velocidad se alejó de 0,042 a 0,075. Ambas distancias van de 0 a 1 y un valor menor indica un parecido mayor. El error medio de forma quedó en 0,744 %. El juez fijo ganó 1,04 puntos frente a la mezcla, con un intervalo del 95 % de 0,12 a 2,09 puntos al remuestrear por dibujo. El AUC pasó de 0,549 a 0,570. [Medidas](medicion.json) · [Comparación anterior](../prueba_separacion_minima/RESULTADO.md).

## Lo que se ve

[MEDIDO] El hexágono fue la figura con más pasos positivos de 1 a menos de 5 px en la variante elegida. Pasó de 16,78 % a 18,77 %, frente a 4,24 % en los hexágonos de personas. En el círculo de la lámina, los pasos de menos de 1 px bajan de dos a cero y los de 1 a menos de 5 px siguen siendo tres. En la estrella pasan de dos a cero y de once a nueve, respectivamente. En ambos se mantiene el recorrido irregular. [Lámina comparativa](comparacion.png) · [Medidas por figura](medicion.json).

[MEDIDO] En la hoja mezclada acerté 18 de 24. Los cortes del hexágono 3 me hicieron atribuirlo a la mano, aunque lo dibujó una persona. Atribuí a una persona el hexágono 8 por su pequeño repaso arriba y era de la mano. [Hoja mezclada](hoja_a_ciegas.png) · [Hoja con rótulos](hoja_rotulada.png) · [Lectura previa](lectura_ciega.txt).

**Integridad del control APROBADA. Mejora frente a los topes anteriores FALLIDA. Examen formal y revisión externa NO EJECUTADOS.** El juez ya había usado estos dibujos para elegir su mejor época. El último examen del nivel 2 quedó en 69,47 % frente a una meta de 60 %. [Último examen](../prueba_pausa_final/RESULTADO.md).

## Reproducción y desglose

[MEDIDO] Repetí la prueba en CPU: coincidieron las cifras de las 12 variantes, las puntuaciones por trazo, la clave y las dos hojas del ejercicio a ciegas. La lámina comparativa se regeneró con otros dos ejemplos del mismo conjunto. [Programa](medir.py) · [Medidas](medicion.json).

[MEDIDO] De los 1 161 pasos de menos de 1 px de la mezcla, 331 siguieron en ese grupo, 810 pasaron a entre 1 y menos de 5 px y 20 llegaron a 5 px o más. A la vez, 1 165 pasos del tramo intermedio llegaron a 5 px o más. Los pasos positivos entre 4,9 y menos de 5 px aumentaron de 122 a 562, frente a 60 en los dibujos de personas. El recuento conserva los 24 843 pasos positivos de la mano y excluye las 129 pausas. [Histograma y transiciones](medicion.json).

[DECISIÓN DE DISEÑO] La siguiente prueba ampliaría las posiciones candidatas a ambos lados de cada punto de la mezcla sobre el recorrido original. Mantendría el tope de 5 px, los tiempos y el mismo coste. Así se puede medir cuánto pesa la restricción actual, que solo busca posiciones entre la mezcla y el filtro con pausa.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_gradual/medir.py
```
