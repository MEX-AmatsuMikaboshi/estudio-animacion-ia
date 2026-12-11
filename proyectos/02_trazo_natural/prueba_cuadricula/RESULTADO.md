# T11 · Volver a la cuadrícula del dibujo

El redondeo a píxeles enteros casi no cambió la respuesta del juez fijo. El frenado en curvas se alejó más del de las personas. La prueba se hizo en CPU con los mismos dibujos de validación de nivel 2.

## Qué se cambió

[DECISIÓN DE DISEÑO] Recuperé la cuadrícula de cada dibujo con su escala y un punto original. Redondeé solo los puntos interiores interpolados. Los dos extremos, los tiempos, el número de puntos y toda la pausa final se conservaron. Cuando el último punto en movimiento quedaba en la celda final por el redondeo, lo puse en la celda vecina más cercana para conservar el instante de parada. [Cómo se construyó la cuadrícula](../nivel_2_figuras/hoja_figuras.py#L25) · [Prueba anterior](../prueba_muestreo_temporal/RESULTADO.md) · [Programa](medir.py).

[MEDIDO] El control conservó **25 358 puntos de la mano en 386 trazos**, incluidas **129 pausas finales**, en 300 dibujos. Otros 300 dibujos aportaron 428 trazos de personas. Se verificó la cuadrícula de los 300 dibujos de la mano. De 24 457 posiciones interiores, 64 requirieron usar una celda vecina para conservar el instante de parada. El desplazamiento medio fue **0,36 px** y el máximo, **0,91 px**. [Datos](medicion.json) · [Puntuación de cada trazo](por_trazo.csv).

## Qué pasó

| Qué se midió | Piso de 5 px con pausa | Tiempo parejo | Tiempo parejo en cuadrícula |
|---|---:|---:|---:|
| Acierto balanceado del juez | 68,20 % | 40,86 % | 40,60 % |
| Trazos de la mano identificados | 77,98 % | 23,32 % | 22,80 % |
| AUC del juez | 0,768 | 0,291 | 0,290 |
| Error medio de forma | 0,764 % | 0,757 % | 0,771 % |
| Pasos entre 1 y menos de 5 px | 0,79 % | 22,37 % | 28,93 % |
| Pasos quietos, incluida la pausa final | 129 | 129 | 1 496 |
| Distancia al frenado humano en curvas | 0,101 | 0,237 | 0,310 |

[MEDIDO] El cambio al redondear fue de **−0,26 puntos** en el acierto balanceado, con un intervalo del 95 % de **−0,80 a +0,25 puntos**, agrupando los trazos de un mismo dibujo. Los 428 trazos de personas recibieron exactamente las mismas puntuaciones. Con el tiempo parejo, el juez siguió dando puntajes de «persona» más altos a la mano en promedio, incluso después de quitar los pasos de menos de un píxel. El cambio grande del juez se mantuvo al recuperar la cuadrícula. [Medidas](medicion.json).

En la lámina, el círculo conserva el contorno y las puntas de la estrella conservan los grupos de puntos. La ampliación inferior muestra el salto de un punto entre píxeles a una intersección de la cuadrícula. [Lámina](comparacion.png).

**Integridad del control APROBADA.** El redondeo queda descartado como explicación principal de la caída del juez en esta muestra. **Examen formal y revisión externa NO EJECUTADOS.**

## Mezclar los tiempos para recuperar el frenado

[DECISIÓN DE DISEÑO] Probé tres mezclas. Una mezcla del 25 % mueve cada instante interior una cuarta parte del camino desde el ritmo del piso de 5 px hasta el tiempo parejo. Después se lee la posición correspondiente en el recorrido original. Se conservaron el número de puntos, los extremos y las 129 pausas finales. Para elegir la hoja exploratoria, di prioridad a la menor distancia de frenado entre las mezclas con AUC más cercano a 0,5 que el del tiempo parejo y error de forma de hasta 1 %. El 1 % es un filtro de esta comparación. [Programa](probar_intervalos.py).

| Tiempos de la mano | Juez fijo | AUC | Distancia al frenado humano | Error medio de forma | Pasos de 1 a menos de 5 px |
|---|---:|---:|---:|---:|---:|
| Piso de 5 px con pausa | 68,20 % | 0,768 | 0,101 | 0,764 % | 0,79 % |
| Mezcla del 25 % | 54,34 % | 0,549 | 0,123 | 0,744 % | 14,38 % |
| Mezcla del 50 % | 44,75 % | 0,391 | 0,174 | 0,741 % | 18,42 % |
| Mezcla del 75 % | 42,81 % | 0,318 | 0,202 | 0,748 % | 20,88 % |
| Tiempo parejo | 40,86 % | 0,291 | 0,237 | 0,757 % | 22,37 % |

[MEDIDO] La mezcla del **25 %** dejó el AUC del juez fijo más cerca de 0,5 y recuperó parte del parecido en el frenado. La distancia en la medida de frenado va de 0 a 1 y baja cuando las distribuciones se parecen más. Quedaron **1 161 pasos de menos de un píxel** y **14,38 %** de pasos entre uno y menos de cinco píxeles. Estos últimos fueron **2,22 %** en las personas de la misma validación. El juez fijo había usado estos dibujos para escoger su mejor época y aquí se usaron también para comparar las mezclas. [Medidas de las mezclas](intervalos.json) · [Puntuaciones por trazo](intervalos_por_trazo.csv) · [Medidas de personas](../prueba_muestreo_temporal/diagnostico.json) · [Medida de frenado](../../../herramientas/trazo_medidas.py#L159).

[MEDIDO] En la hoja de la mezcla del 25 %, acerté **18 de 24**. Tomé por humano el triángulo 1 por su base repasada y el hexágono 9 por su hueco ancho. Los dos eran de la mano. Los círculos 4 y 12, que se veían suaves en casi todo el perímetro, sí eran de la mano. [Hoja mezclada](intervalos_a_ciegas.png) · [Hoja rotulada](intervalos_rotulada.png) · [Lectura antes de ver la clave](lectura_ciega.txt).

**Integridad del control de mezclas APROBADA. Examen formal y revisión externa NO EJECUTADOS.** [DECISIÓN DE DISEÑO] La próxima prueba puede acercar la separación de los puntos a la de las personas en la mezcla del 25 %, conservando el número de puntos y la pausa final, y volver a medir el frenado con el juez fijo en la misma validación.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_cuadricula/medir.py
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_cuadricula/probar_intervalos.py
```
