# T11 · Los trazos que hacía el motor

## Dónde entra el respaldo

[MEDIDO] Se reprodujeron los **5 073 trazos de respaldo entre 33 211** de T26. Son 24 vistas de hoja y 190 dibujos de cámara por objeto. Como girar los tres perfiles alrededor de su eje conserva la proyección, hay 46 alturas distintas por objeto. El inventario verificó los recuentos de cada vista contra los archivos de T26 y ponderó las alturas repetidas para reconstruir esos totales. [Inventario por guía](diagnostico.json) · [Salida](diagnostico.txt) · [Informe de T26](../revolucion/RESULTADO.md).

| Objeto | Construcción | Silueta firme | Elipse firme | Respaldo total |
|---|---:|---:|---:|---:|
| Florero | 1 215 / 3 627 | 1 167 / 7 070 | 0 / 1 239 | 2 382 / 11 936 |
| Vaso | 2 009 / 2 514 | 226 / 7 656 | 0 / 1 941 | 2 235 / 12 111 |
| Foco | 400 / 1 775 | 56 / 6 266 | 0 / 1 123 | 456 / 9 164 |
| **Total** | **3 624 / 7 916** | **1 449 / 20 992** | **0 / 4 303** | **5 073 / 33 211** |

[MEDIDO] Los **4 148 fragmentos demasiado cortos** tenían una mediana de **1,20 px**. El programa los enviaba al respaldo por estar debajo de su mínimo de longitud. Los otros **925** sí llegaron a la mano y fallaron en el último intento. En 912 el dibujo se alejó más de 4 px, en 2 quedó por debajo del 95 % del recorrido y en 11 fallaron ambos controles. El límite superior de longitud del programa dejó fuera 0 guías. Las rechazadas por la mano tenían una mediana de **405,80 px** recorridos y **863°** de cambio acumulado de dirección. Un trazo puede superar los 360° si da varias vueltas o cambia de sentido. Los 925 rechazos estaban en guías de construcción y en una silueta firme del florero. [Auditoría de las entradas y los rechazos](medir_respaldo.py) · [Comprobaciones del dibujante original](../../../../herramientas/trazo_espacio3d.py#L603).

[MEDIDO] En la silueta firme, el trazo de respaldo típico recorría **1,81 px** y cambiaba de dirección **0,51°**. En construcción, las medianas eran **1,21 px** y **179,81°**. Allí coexistían fragmentos diminutos que casi daban media vuelta y guías largas que podían dar varias. El 10 % más largo de los respaldos de construcción empezaba en **613 px** recorridos. [Inventario por guía](diagnostico.json).

## Qué se probó

[DECISIÓN DE DISEÑO] Con la misma mano v15 c3, se reintentan únicamente guías que usaron el respaldo. Las cortas se amplían hasta un objetivo del 10 % de la escala de entrada de la mano, con un máximo de 16 veces, y se devuelven a su tamaño original. Las rechazadas que recorren al menos el 20 % del tamaño de la figura se parten en arcos como en T16. Solo se recupera un trazo largo si la mano completa todos sus arcos. El empalme se hace en las puntas internas y cuenta como un solo trazo. El planeador conserva guías, orden y presión. [Cambio experimental](../../../../herramientas/trazo_respaldo_motor.py) · [Empalme de T16](../pelota/examen_intento2/arcos.py).

Se mantuvieron las pruebas de forma y continuidad de T26. Se comparó el respaldo por objeto y la puntuación de naturalidad con los bocetos de control de OpenSketch, en las 46 alturas distintas para que las dos órbitas repetidas no dominen esa puntuación. Se puntuó también la tinta firme por separado. [Criterio de T26](../revolucion/criterio.md) · [Comparación](comparar.py) · [Datos locales de OpenSketch](../../datos/opensketch/LEEME.md).

## Antes y después

[MEDIDO] El respaldo bajó de **5 073 a 4 de 33 211 trazos**, del **15,28 % al 0,012 %**. La mano recuperó **4 145 de 4 148** guías cortas ampliadas y **924 de 925** guías partidas en arcos. De los cuatro respaldos restantes, tres son puntas de silueta que miden entre 1,46 y 3,27 px. El otro es una guía de construcción larga del florero a 4,07° de altura. [Datos de comparación](comparacion.json) · [Salida de la prueba](comparacion.txt).

| Objeto | Uso del respaldo | Peor error medio de forma | Naturalidad del dibujo completo | Naturalidad de la tinta firme |
|---|---:|---:|---:|---:|
| Florero | 19,96 % → 0,017 % | 0,220 % → 0,221 % | 83,1 → 83,8 | 81,5 → 81,5 |
| Vaso | 18,45 % → 0,017 % | 0,202 % → 0,202 % | 83,2 → 84,4 | 81,8 → 81,7 |
| Foco | 4,98 % → 0 % | 0,259 % → 0,259 % | 82,7 → 82,8 | 81,4 → 81,4 |

[MEDIDO] **APROBADAS** las comprobaciones internas de forma, continuidad y visibilidad de las guías en los 138 pares de alturas. El peor error medio global fue **0,259 %** en ambas variantes. El perímetro quedó a **4 px o menos** de tinta firme y no hubo desacuerdos en **2 449 561** comprobaciones de visibilidad por variante al contar las vistas repetidas. El juez de naturalidad y la revisión externa quedaron **NO EJECUTADOS**. La puntuación de naturalidad se informa sobre 100 y sale de la comparación de medidas con OpenSketch.

En la hoja completa, las líneas tenues del florero y el vaso de frente dejan de cruzar el interior con diagonales largas y siguen mejor la curva. La tinta firme cambia poco a ese tamaño. En los recortes a ciegas, la base del florero en B tiene un pequeño quiebre que no se distingue en E. Las parejas del vaso y del foco se ven muy parecidas. [Hoja comparativa](antes_y_despues.png) · [Recortes sin indicar la variante](detalle_a_ciegas.png) · [Clave](clave_detalle.json).

[DECISIÓN DE DISEÑO] El rescate queda como opción para el próximo ensayo. Los videos publicados en T26 conservan la primera versión. Propongo probar la opción en la vuelta de la taza con asa para revisar si desaparecen líneas rectas de construcción y si el asa se sigue ocultando y reapareciendo en los cuadros que tocan.

## Cómo reproducirlo

Desde la raíz del estudio, en CPU.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/respaldo_motor/medir_respaldo.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/respaldo_motor/comparar.py
```
