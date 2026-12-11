# T15 · Criterio del examen (escrito ANTES de ver resultados; no se baja después)

Claude, 2026-11-28 16:20 (reloj de la PC). Todas las cifras de este archivo son **[DECISIÓN DE DISEÑO]**, salvo donde se dice otra cosa. Nada está aprobado: es propuesta para el usuario.

## Qué se dibuja

- **Elipses**: círculos en 3D (un disco con su normal girada) vistos por la cámara de `herramientas/trazo_espacio3d.py`. Aberturas de 10° a 80° (ángulo entre el disco y la línea de la vista), tamaños de 0,6 a 1,4 y la cámara a varias alturas. Se dibujan como construcción (más de una vuelta, como en OpenSketch) y luego el contorno (una vuelta firme en tramos).
- **Cajas**: de 1 punto de fuga (yaw = 0, la caja corrida a un lado o arriba/abajo) y de 2 puntos (yaw de 10° a 80°), sin inclinar la cámara, tamaños y proporciones distintos, horizonte arriba, al medio y abajo de la caja.
- **Desarrollo y examen separados**: el desarrollo usa la semilla 15 y el examen la semilla **1515**. En el examen hay **24 elipses y 24 cajas** (12 de 1 punto y 12 de 2 puntos), con ángulos y tamaños sorteados con esa semilla. Las semillas de la mano también son distintas (desarrollo 0–99; examen desde 5000).

## Las cinco pruebas

1. **Forma.** Para cada dibujo: distancia media de los puntos que dibujó la mano a la línea exacta calculada (para las rectas de construcción, a la recta infinita, porque pasarse de la esquina es a propósito; para el contorno, al tramo exacto; para las elipses, a la elipse exacta). Se divide entre el tamaño del dibujo (lado mayor del contorno).
   - **Aprueba si** el promedio de todos los dibujos del examen es **≤ 2 %** y ningún dibujo pasa de **5 %**.
2. **Perspectiva.**
   - (2a) Cajas: cada trazo recto se asigna a la arista calculada más cercana; se le ajusta una recta (mínimos cuadrados). Para cada arista se mide el ángulo entre la recta dibujada y la recta que va de su punto medio al punto de fuga verdadero (o a la dirección verdadera, si esa familia no tiene punto de fuga). **Aprueba si** el ángulo medio es **≤ 2°**.
   - (2b) Cajas: con las rectas dibujadas de cada familia de aristas paralelas se calcula su punto de fuga (el punto más cercano a todas, por mínimos cuadrados). Desde el centro de la caja se mide el ángulo entre la dirección a ese punto y la dirección al punto de fuga verdadero (sin importar el sentido, módulo 180°). Si la familia no tiene punto de fuga, el ángulo entre la dirección media dibujada y la verdadera. **Aprueba si** en al menos el **90 %** de las familias el ángulo es **≤ 5°**.
   - (2c) Elipses: a la vuelta firme del contorno dibujada por la mano se le ajusta una elipse (mínimos cuadrados algebraicos). Su abertura (eje menor / eje mayor) da un ángulo = arcoseno de esa razón. Se compara con el mismo ajuste sobre la elipse exacta calculada (así la deformación propia de la perspectiva no cuenta como error). **Aprueba si** en al menos el **90 %** de las elipses la diferencia es **≤ 5°**.
3. **Naturalidad contra diseñadores**: `trazo_naturalidad.calificar` con las mismas 12 medidas, pero la referencia humana son trazos de **OpenSketch** y no de Quick, Draw!.
   - Referencia: los bocetos de `Professional1`, `Professional2`, `Professional3`, `student1` a `student5` (conceptos y presentaciones). Control: los de `Professional4` a `Professional6` y `student6` a `student9`, calificados contra la referencia; esa nota es lo que saca una persona.
   - Solo los trazos de construcción, ocultas y contorno (etiquetas 0–20, 24 y 25 de `etiquetas_tipos.txt`); se quitan sombreado (22), marcas, texto y fondo (21, 23, 26). Se usa cada boceto completo: tamaño normalizado con el lado mayor de sus trazos = 1, tiempo en ms, en el orden en que se dibujaron (las pausas, entre trazos seguidos no borrados).
   - Los dibujos de la mano se normalizan igual (lado mayor de todos sus trazos = 1).
   - **Aprueba si** la nota total es **≥ 80**.
4. **Juez reentrenado**: `herramientas/trazo_juez.py` entrenado con trazos de la mano (negativos) contra trazos de diseñadores (positivos) de las personas de la referencia, y probado con las personas del control y dibujos nuevos de la mano. **Aprueba si** acierta **≤ 60 %**. Va en la GPU, con el vigilante en modo suave.
5. **Hoja a ciegas** (24 dibujos mezclados, de la mano y de diseñadores recortados a una zona del mismo tamaño, clave aparte en `clave.json`) y **revisión externa** con `"revisor": "astra"`.

## Cuándo se entrena una "mano de diseñador"

Si la prueba 3 da menos de 80 con la mano v12 (que aprendió de Quick, Draw!, con ratón), se entrena una mano nueva continuando la v8 con trazos de OpenSketch de las personas de la referencia (GPU, vigilante, modo suave). Las personas del control no se usan para entrenar.

## Estados

Cada prueba queda APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA. El nivel pasa solo si pasan las cinco. Hasta 4 intentos, como en los otros niveles.
