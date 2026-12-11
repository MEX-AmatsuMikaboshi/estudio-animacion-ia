# Examen del nivel 1 · intento 1

**FALLIDA la prueba de naturalidad del nivel.** Con 720 dibujos reservados, el juez reconoció el origen en 1 345 de 1 440 trazos. La mano siguió bien la mayoría de las guías, pero sus tiempos de arranque y de parada dieron una pista al juez.

| Prueba | Meta | Resultado de la mano | Estado del intento |
|---|---:|---:|---|
| Aciertos del juez reentrenado | ≤ 60 % | 93,4 % (intervalo del 95 % entre 92,1 y 94,7 %) | FALLIDA |
| Naturalidad del movimiento | ≥ 80/100 | 82,6/100 (personas de control, 96,0) | APROBADA para este grupo |
| Error medio de forma | ≤ 5 % | 4,40 % (personas de control, 0,31 %) | APROBADA para este grupo |
| Revisión externa | Tras superar las tres pruebas | Pendiente | NO EJECUTADA |

[MEDIDO con `examen.py evaluar`, salida en `medicion.json`.] El juez reconoció 660 de 720 originales humanos y 685 de 720 trazos de la mano. Se usaron los pesos de la época 15 elegidos en validación. La mano continua obtuvo 82,8/100 y 4,39 % de error de forma. En las 50 guías inventadas de T05, la mano continua había obtenido 77,2/100 y 1,72 % de error. Esa última cifra de naturalidad sigue debajo de la meta. Fuente de las 50 guías: `../resultados.json`.

**Dónde falla la forma.** El error mediano fue de 0,38 %, pero 42 de los 720 trazos superaron el 5 %. El peor fue un garabato (dibujo `5126561705492480`) que produjo 19 347 puntos. Su error llegó a 23,1 veces el tamaño de la guía. Incluimos ese caso en el promedio. [MEDIDO en `medicion.json`.]

**Qué se ve a simple vista.** Abre primero [la hoja a ciegas](hoja_a_ciegas.png). Son cuatro filas de seis trazos, leídas de izquierda a derecha. El punto verde marca el inicio y el rojo señala los tramos más rápidos dentro de cada trazo. Codex acertó 16 de 24 antes de consultar la clave. Confundió, entre otros, el zigzag humano en la primera casilla y el círculo de la mano en la casilla 14. [Hoja con respuestas](hoja_rotulada.png) · [Elecciones registradas](lectura_ciega.py).

**Qué cambiar en el intento 2.** [MEDIDO] En el examen, la mediana del primer intervalo entre puntos fue de 54,5 ms en personas y 14 ms en la mano. En el último intervalo fue de 31 y 15 ms, respectivamente. En una comprobación aparte con 480 pares de validación se mantuvieron las posiciones y se sustituyeron solo esos dos intervalos por los de la persona que aportó la guía. El mismo juez pasó de llamar humanos a 23 trazos generados a llamar humanos a 188. El resto siguió siendo reconocible. El diagnóstico usa tiempos humanos conocidos y por sí solo no mejora la mano. [Resultado del diagnóstico](diagnostico.json).

[DECISIÓN DE DISEÑO] En la próxima vuelta, probar una mano que elija la cadencia de entrada y salida a partir de los extremos de trazos humanos **de entrenamiento**. Comparar primero en validación y repetir el examen con un juez reentrenado y dibujos reservados nuevos. Mantener las tres metas. El garabato que se alejó de su guía queda como caso de regresión para la forma.

**Pruebas técnicas.** Preparación de pares, carga del mejor juez, lectura del último modelo y su optimizador, evaluación y generación de hojas: APROBADAS en estos archivos. Cierre normal del entrenamiento: FALLIDA. El vigilante registró `0xC0000409` después de guardar la época 16, con 58 °C y 126 W de máximo y cero pausas para enfriar. La causa del fallo de cierre está [SIN VERIFICAR]. [Registro del entrenamiento](salida_entrenar.txt) · [CSV del vigilante](gpu_juez.csv).

## Qué se pone a prueba

[DECISIÓN DE DISEÑO] La salida principal es la misma variante que T05 exporta para el examen. Se redondea cada trazo de la mano a la resolución en píxeles del dibujo humano que aportó la guía. Se mide también la salida continua de la misma mano para ver cuánto influye ese redondeo.

Cada dibujo aporta un solo trazo. La persona y la mano siguen la misma forma y se quedan juntas en el mismo grupo. Antes de elegir un dibujo se comparan **todos sus trazos** con los que T05 usó para aprender o vigilar el entrenamiento. Si uno coincide, se descarta el dibujo entero. También se excluyen los identificadores y trazos repetidos entre dibujos elegidos. La separación es por dibujo. [DATO NO VERIFICADO] No conocemos la identidad de quienes dibujaron.

[DECISIÓN DE DISEÑO] Para cada categoría (línea, garabato, zigzag y círculo), se reservan 650 dibujos para enseñar al juez, 120 para elegir su mejor época y 180 para el examen final. Se vuelve a entrenar la arquitectura del juez de T04 desde cero, sin reutilizar sus pesos. Se elige la mayor exactitud de validación en 16 épocas y se usa el umbral fijo de 0,5. Cada predicción cuenta por igual. El intervalo de incertidumbre se calcula remuestreando dibujos enteros.

Las metas de T06 son un máximo de 60 % de aciertos del juez, al menos 80/100 de naturalidad y un error medio de forma de 5 % como máximo. La nota de movimiento usa la misma referencia de 300 dibujos por categoría que T05 y las funciones de `herramientas/trazo_naturalidad.py`. El error mide la distancia del trazo a la guía y de la guía al trazo, como fracción del tamaño de la guía. Las 50 guías inventadas de T05 se informan aparte, porque incluyen espirales y otras formas con una mezcla distinta de la referencia humana.

Datos de Google Creative Lab, *The Quick, Draw! Dataset*, formato raw con tiempos, licencia CC BY 4.0. [Repositorio y licencia](https://github.com/googlecreativelab/quickdraw-dataset).

## Cómo reproducir el examen

Desde la raíz del estudio, en PowerShell, ejecutar cada comando por separado. La preparación y el entrenamiento usan la GPU bajo el vigilante. La evaluación y las hojas usan la CPU.

```powershell
$d = 'proyectos/02_trazo_natural/nivel_1_mano/examen'
python -I herramientas/trazo_vigilante.py --csv "$d/gpu_preparar.csv" -- python -I "$d/preparar.py"
python -I herramientas/trazo_vigilante.py --csv "$d/gpu_juez.csv" -- python -I "$d/examen.py" entrenar
python -I "$d/examen.py" evaluar
python -I "$d/diagnostico.py"
python -I "$d/lectura_ciega.py"
```

Para reanudar el entrenamiento, conservar `pares.npz` y añadir `--continuar` al comando que termina en `entrenar`. Cada época guarda el modelo y el optimizador en `ultimo.pt`. El elegido en validación queda en `juez_t06.pt`.
