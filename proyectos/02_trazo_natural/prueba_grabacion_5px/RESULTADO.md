# T11 · Qué cambia al filtrar los pasos menores de 5 píxeles

**4 de diciembre de 2026.** Repetición sobre los dibujos guardados de los intentos 4 de los niveles 1 y 2. La propuesta afecta a cómo se guardan los puntos de la mano para el examen.

## Por qué probamos esto

En el [nivel 3](../nivel_3_rasgos/examen_intento4/RESULTADO.md), exigir un desplazamiento de al menos 5 píxeles para guardar el siguiente punto redujo los pasos muy cortos y el juez reentrenado pasó de 74,2 % a 68,1 % [MEDIDO]. Google describe el formato original con posición y tiempo y explica que la cantidad de puntos varía según el dispositivo. El umbral de 5 px es una decisión de este experimento basada en los datos del estudio. El uso de ese umbral exacto por el juego queda [DATO NO VERIFICADO]. [Documentación original de Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset#the-raw-moderated-dataset)

## Qué vimos en los dos niveles

[MEDIDO] Se aplicó la función `grabar` del nivel 3. El nivel 1 conserva los trazos previos a redondear a píxeles, así que el filtro se aplicó antes del redondeo. En el nivel 2 se aplicó a los puntos ya redondeados que guarda su examen.

| Medida de los dibujos de examen | Nivel 1 | Nivel 2 |
|---|---:|---:|
| Puntos guardados de la mano | 43 650 → 39 385 (−9,77 %) | 49 663 → 40 976 (−17,49 %) |
| Pasos de 1 a menos de 5 px | 13,74 % → 1,24 % (personas: 1,55 %) | 25,85 % → 0,77 % (personas: 1,99 %) |
| Trazos que acaban con la punta quieta | 11,53 % → 8,47 % (personas: 44,17 %) | 37,37 % → 26,48 % (personas: 32,63 %) |
| Naturalidad sobre 100 | 94,0 → 94,2 (personas: 95,8) | 91,5 → 91,9 (personas: 95,0) |
| Error medio de forma | 0,747 % → 0,742 % | 0,762 % → 0,759 % |
| Juez anterior, comparación diagnóstica | 75,42 % → 74,93 % | 68,74 % → 64,50 % |

El filtro aproxima la frecuencia de pasos cortos a la humana. Al saltarse el penúltimo punto, también puede borrar la señal de que la punta se detuvo antes de levantarse, aunque se conserve el último instante. En la [lámina comparativa](comparacion.png), el zigzag tiene menos puntos juntos cerca de los vértices. El círculo y la estrella conservan su silueta en los ejemplos de la lámina.

El redondeo original del nivel 1 se reprodujo punto a punto para los 720 trazos del examen y los 480 de validación. Hubo una diferencia entre los 2 600 trazos de entrenamiento al reconstruir desde el archivo de precisión reducida. Los dos puntajes diagnósticos se obtuvieron con el juez anterior y el mismo conjunto de trazos dentro de cada comparación. En el nivel 2 se excluyó un trazo de ambos brazos del diagnóstico del juez porque la versión filtrada solo tenía dos puntos. [Conteo por grupo](medicion.json) · [Forma, naturalidad y juez fijo](diagnostico.json)

## Repetición del nivel 2

Para repetirlo se conservaron personas, guías y grupos. [DECISIÓN DE DISEÑO] Cuando el filtro dejaba menos de tres puntos, se usó el trazo original para conservar el mismo conjunto del juez. Fueron tres trazos de entrenamiento, dos de validación y uno del examen. El guardián detuvo el entrenamiento en la gráfica tras dos épocas porque quedaban 3,5 GB de memoria virtual libre. Se conservó el punto de control y se reinició el juez desde cero en CPU con la misma receta. [Comprobación de los dibujos](nivel_2/salida_verificacion.txt) · [Registro de la gráfica](nivel_2/gpu_juez.csv)

[MEDIDO] El juez de la variante se completó en 16 épocas y acertó **72,41 %** en 1 323 trazos de examen (intervalo del 95 % de 69,86 a 74,97 %). **FALLIDA** en el umbral de 60 %. Las medidas de naturalidad (91,9/100, mínimo 80) y forma (0,76 % de error medio, máximo 5 %) cumplieron sus umbrales. El juez histórico, entrenado en la gráfica con el original, volvió a dar 69,00 %. [Variante, medición completa](nivel_2/cpu/medicion.json) · [Referencia histórica reproducida](nivel_2/base_medicion.json)

[MEDIDO] El control sin filtro, entrenado en CPU con la misma semilla, receta y 16 épocas, acertó **68,10 %**. El filtro elevó en **4,31 puntos porcentuales** la exactitud del juez en este examen. Remuestreando juntos los mismos 1 000 dibujos de las dos versiones en 5 000 réplicas, el intervalo del 95 % del cambio fue **+0,96 a +7,59 puntos**. Esa estimación mide la variación entre dibujos para estos dos jueces. Se usó una sola semilla de entrenamiento y la partición histórica. El círculo pasó de 56,05 % a 67,75 % y la estrella de 71,33 % a 80,06 %. [Control en CPU](nivel_2/base_cpu/medicion.json) · [Comparación emparejada](nivel_2/comparacion_cpu.json)

[MEDIDO] Acerté **14 de 24** figuras antes de abrir la clave. Clasifiqué como humanos un triángulo de la mano con una abertura y un hexágono de la mano con las esquinas desiguales. Para mostrar siluetas, la selección visual de círculos se limitó a dibujos de un solo trazo en ambos grupos. Se conservaron todos los trazos en las mediciones. [Hoja a ciegas](nivel_2/cpu/hoja_a_ciegas.png) · [Hoja rotulada](nivel_2/cpu/hoja_rotulada.png) · [Respuestas registradas](nivel_2/cpu/lectura_ciega.txt)

La prueba del nivel 1 quedó como diagnóstico con el juez anterior. El nivel 2 completó la repetición con juez nuevo y el filtro de 5 px queda como diagnóstico. En otra ronda de T11 conviene probar en CPU si conservar el penúltimo punto cuando la punta sigue quieta mantiene las pausas sin recuperar el exceso de pasos cortos.

## Cómo reproducirlo

Desde la raíz del estudio. Los registros de cada fase se guardan junto a sus resultados.

```powershell
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/medir.py
python -I -B proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/prueba_grabacion_5px/evaluar.py
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py preparar
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py verificar
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py entrenar_cpu
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py evaluar_cpu
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py entrenar_cpu --base --minutos 14
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py evaluar_cpu --base
python -I -B proyectos/02_trazo_natural/prueba_grabacion_5px/repetir_nivel_2.py comparar_cpu
```

Si se alcanza el tiempo antes de la época 16, se continúa con `entrenar_cpu --continuar`, con `--base` cuando corresponda al control. El comando `evaluar_base` mide el juez histórico y guarda el resultado en la carpeta de esta prueba.
