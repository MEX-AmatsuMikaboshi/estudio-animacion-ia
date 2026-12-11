# T11 · El instante original recupera el frenado de la mano

[MEDIDO] En los mismos **32 giros** de validación, conservar el instante original en una marca sobre el recorrido posterior redujo la velocidad del centro en **28 de 32**. En la gráfica gris, el cuadrado de la versión con marca queda a la izquierda del círculo en esos casos. En cuatro se desplaza a la derecha. Las líneas punteadas muestran que los giros humanos aún frenan más. [Gráfica](frenado_virtual.png) · [Medición](medicion.json).

| Versión | Mediana de velocidad del centro respecto a los lados | Pasos de 1 a menos de 5 px en los giros |
|---|---:|---:|
| Mano antes de retirar el punto | 69,75 % | 219 de 563 (38,90 %) |
| Mano después de retirar el punto | 85,62 % | 186 de 530 (35,09 %) |
| Mismo recorrido posterior con marca de tiempo | 69,74 % | 186 de 530 (35,09 %) |
| Personas | 32,73 % | 29 de 222 (13,06 %) |

[MEDIDO] Al comparar cada giro consigo mismo sobre el recorrido posterior, el cociente entre la velocidad del centro y la de los lados bajó una mediana de **19,23 %** relativa. El intervalo del 95 %, al reagrupar por dibujo, va del 16,01 % al 23,66 % de reducción. Las **32 proyecciones** quedaron dentro de su tramo. Las pruebas con trazos construidos también comprobaron la pausa cuando la marca coincide con el inicio o el final. [Pares y tiempos](pares.csv) · [Criterio](criterio.md).

[MEDIDO] El juez fijo reprodujo **814 puntuaciones** del recorrido guardado. Dio **54,72 %** de exactitud balanceada en todas las figuras y **51,74 %** en hexágonos. El juez recibe los puntos guardados y la medición de frenado interpola también el tiempo de la marca. Los 32 pares sirven para comparar el cambio de tiempo. El recuento de pasos usa todos los giros de validación de cada versión. [Salida del programa](salida.txt).

## Decisión de esta ronda

La recuperación del frenado previo alcanzó el criterio de validación de esta comparación. [DECISIÓN DE DISEÑO] Propongo que el examen formal use la retirada con la marca de tiempo aplicada al movimiento entre puntos. La marca se probó como parte de la medición. Para llevarla al examen hace falta guardarla y aplicarla durante el dibujo. El examen formal y la revisión externa quedan **NO EJECUTADOS**. [Decisión pendiente](../bucle/REVISAR_EN_LA_MANANA.md).

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_tiempo_virtual_hexagono/medir.py

[MEDIDO] Las dos corridas completas produjeron el mismo CSV, JSON, PNG y registro por SHA-256. La primera ejecución se detuvo al consultar un encabezado de los recuentos. Las corridas completas usan el encabezado corregido. [Huellas](regeneracion.txt).
