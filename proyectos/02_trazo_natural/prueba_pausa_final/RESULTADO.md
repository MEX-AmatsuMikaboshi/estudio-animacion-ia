# T11 · La pausa al final del trazo

**4 de diciembre de 2026.** El filtro de 5 píxeles del [ensayo anterior](../prueba_grabacion_5px/RESULTADO.md) borraba algunas pausas antes de levantar la punta. Esta ronda usa el mismo conjunto de figuras del nivel 2 para ver cuánto recupera la pausa y si cambia lo que distingue el juez.

## Qué medimos

[DECISIÓN DE DISEÑO] Si los dos últimos puntos ocupan la misma posición y el filtro descartó el penúltimo, se reincorpora ese punto con su tiempo original. Los dos extremos de cada trazo, las guías y los dibujos de las personas quedan iguales. Los datos del juez usan el mismo respaldo que la ronda anterior. Si el filtro deja menos de tres puntos, se conserva el trazo original. Ocurrió en uno de los 661 trazos de la mano del examen con ambos filtros. [Comprobación del conjunto](salida_comprobacion.txt).

[MEDIDO] Se reprodujeron las medidas de la ronda anterior en las tres particiones. Estas cifras de examen muestran los puntos tal como quedan al filtrar, antes del respaldo del juez.

| Medida en el examen | Personas | Mano original | Piso de 5 px | Piso con pausa |
|---|---:|---:|---:|---:|
| Trazos que terminan con la punta quieta | 216 de 662 (32,63 %) | 247 de 661 (37,37 %) | 175 de 661 (26,48 %) | 247 de 661 (37,37 %) |
| Mediana del último intervalo con la punta quieta | 18 ms | 20 ms | 20 ms | 20 ms |
| Pasos de 1 a menos de 5 px | 1,99 % | 25,85 % | 0,77 % | 0,77 % |
| Puntos guardados | 48 695 | 49 663 | 40 976 | 41 048 |

Las **72 pausas recuperadas** tienen tiempo positivo y todas quedan dentro de la parte del trazo que lee el juez. Volver al porcentaje original acerca el cierre al promedio de las personas. En el hexágono, el filtro solo ya estaba cerca de las personas (21,51 % frente a 20,86 %) y añadir la pausa volvió a dejarlo en 31,98 %. [MEDIDO] [Conteos por grupo y figura](medicion.json).

En la lámina, el círculo recupera un tramo horizontal de 13 ms y la estrella uno de 19 ms. Ese tramo muestra que la punta se detuvo antes de levantarse. La línea del filtro solo baja hasta el último instante. [Comparación de los mismos trazos](comparacion.png).

## Qué distinguió el juez

[MEDIDO] Los tres jueces se entrenaron desde cero en CPU con la semilla 740 y 16 épocas. Cada uno se evaluó con el punto de control que mejor distinguió los trazos de validación. La variante con pausa usó el de la época 13. Los tres se midieron con los mismos 1 323 trazos de examen, de 1 000 dibujos. [Registro del entrenamiento](salida_entrenamiento.txt) · [Medición del juez](cpu/medicion.json).

| Versión | Acierto balanceado del juez | Naturalidad sobre 100 | Error medio de forma |
|---|---:|---:|---:|
| Mano original | 68,10 % | 91,5 | 0,76 % |
| Piso de 5 px | 72,41 % | 91,9 | 0,76 % |
| Piso con pausa | 69,47 % | 91,9 | 0,76 % |

Añadir la pausa bajó el acierto del juez **2,94 puntos** frente al filtro solo. El intervalo del 95 % del cambio va de **−5,25 a −0,57 puntos**. Frente a la mano original, el cambio fue **+1,37 puntos** y su intervalo va de **−1,92 a +4,81 puntos**. Los intervalos se calcularon remuestreando juntos los mismos dibujos en 5 000 réplicas. Miden la variación entre dibujos para estos jueces. Queda por medir la variación entre semillas. [MEDIDO] [Comparaciones emparejadas](cpu/comparacion.json).

La variante quedó **FALLIDA** en el umbral del juez del 60 %. Cumplió los umbrales de naturalidad (mínimo 80) y forma (máximo 5 % de error medio). En la hoja mezclada acerté **16 de 24**. Identifiqué como humana la estrella de puntas suaves de la casilla 2. Las marcas extra del cuadrado 16 me hicieron clasificarlo como humano y era de la mano. La hoja contiene figuras diferentes a las de la lectura anterior. [MEDIDO] [Hoja a ciegas](cpu/hoja_a_ciegas.png) · [Hoja rotulada](cpu/hoja_rotulada.png) · [Respuestas](cpu/lectura_ciega.txt).

[DECISIÓN DE DISEÑO] Para acotar qué le ayuda al juez a distinguir los trazos, la siguiente ronda puede comparar en validación el filtro con pausa frente a un muestreo uniforme por tiempo. Ambas versiones guardarían la misma cantidad de puntos por trazo y mantendrían los mismos extremos y pausas. Así se puede medir el efecto de elegir los puntos por distancia.

## Cómo repetirlo

Desde la raíz del estudio y en CPU. Cada etapa guarda su resultado en esta carpeta o en `cpu/`.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_pausa_final/medir.py
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_pausa_final/juez.py comprobar
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_pausa_final/juez.py entrenar
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_pausa_final/juez.py evaluar
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_pausa_final/juez.py comparar
```

Si el entrenamiento se detiene por tiempo antes de la época 16, `entrenar --continuar` retoma el último punto guardado. Los dos jueces de control se leen de la carpeta de la ronda anterior.
