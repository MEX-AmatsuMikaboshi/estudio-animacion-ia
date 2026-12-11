# T16 · Intento 2

Se conservan las semillas, los umbrales y los controles de `../criterio.md`. La forma y la perspectiva se califican sobre las 30 pelotas enteras. La red del juez se vuelve a entrenar desde cero durante cuatro épocas, en CPU.

## Cambio que se pone a prueba

[MEDIDO] En la reproducción del intento 1 (`diagnostico.py`), el planeador dejó un meridiano fuera de tolerancia y el dibujo final dejó cuatro. Ninguno de los 30 meridianos llegó al papel desde la red. Se activó el respaldo de 16 puntos. En `../proporcion.json`, la variación relativa entre vueltas tiene una mediana de 7,89 % en las 71 elipses de construcción humanas y de 5,11 % en las 200 del planeador. Las aberturas de ambos grupos son diferentes. Esta comparación no justifica atar más los tamaños horizontal y vertical.

[DECISIÓN DE DISEÑO] Se conserva el planeador. Si la red rechaza un ecuador o meridiano completo, se le da la misma guía por arcos de hasta medio diámetro del dibujo. Se unen los puntos y los tiempos en un solo trazo. Se registran los arcos que aún necesitan respaldo. Se probará primero en cinco escenas de desarrollo (semillas 4141 y 41000), aparte de las 30 del examen. No se selecciona una variante a partir de las respuestas del juez.

## Comparación visual fijada antes del examen

[DECISIÓN DE DISEÑO] La hoja de pelotas enteras permite juzgar la construcción. Para comparar la línea a ciegas se extrae **una elipse entera por casilla**, tanto de la pelota como del boceto humano. Así un recorte de una cafetera no revela la respuesta. Esta comparación solo evalúa la línea de construcción.

- Se sortean 12 pelotas distintas con la semilla 1621 y se alterna entre ecuador y meridiano. En los bocetos del grupo humano de control se buscan trazos enteros de construcción con al menos 0,8 vueltas alrededor de su centro. Se emparejan por abertura y número de vueltas, sin repetir el mismo boceto. Si no hay 12 pares, se indica que la hoja quedó incompleta.
- Ambas fuentes se centran, giran y escalan del mismo modo para mostrar su eje mayor horizontal. Se conserva su proporción y se usa una sola tinta y el mismo pintor. Se mezclan y se guarda la clave aparte. La apuesta se escribe antes de consultar la clave o la hoja rotulada.
- La lectura a ciegas se comunica como aciertos sobre 24. [DECISIÓN DE DISEÑO] Con 12 apuestas por clase, se considera evidencia de distinción un resultado extremo en cualquiera de los dos sentidos en la prueba exacta bilateral por permutación (p < 0,05). Un resultado compatible con azar solo describe esta lectura. La revisión externa requiere que antes pasen todas las pruebas automáticas.
