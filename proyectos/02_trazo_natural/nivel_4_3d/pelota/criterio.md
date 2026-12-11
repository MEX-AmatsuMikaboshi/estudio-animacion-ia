# T16 · Criterio del examen de la pelota (escrito ANTES de ver resultados; no se baja después)

Claude, 2026-11-28 18:56 (reloj de la PC). Las cifras son **[DECISIÓN DE DISEÑO]** salvo donde se dice otra cosa. Nada está aprobado: es propuesta para el usuario.

## Qué se dibuja

- Una **pelota con su cruz**: el círculo de la silueta (suave y luego firme), el eje que sale por los polos, el **ecuador** y el **meridiano** (las dos líneas de la cruz del atari), cada uno como una elipse entera dibujada "a través" de la pelota, como se construye en Loomis. Todo lo calcula `herramientas/trazo_espacio3d.py` (`Figura("pelota")`) [CÁLCULO]; el orden lo pone el planeador v2 de T15 (con los repasos medidos, 0,85) y la línea la mano **v15 c3** (la del examen 4 de T15).
- Hacia dónde mira la cara de la pelota (−z propio): `yaw > 0` = a la izquierda, `pitch > 0` = arriba [CÁLCULO, de `_rot`].
- Cinco direcciones, 6 pelotas de cada una (30 en el examen): **izquierda** y **derecha** (yaw 20–60°, pitch 10–18° hacia arriba o abajo), **arriba** y **abajo** (pitch 20–45°, yaw 10–18° a un lado) y **diagonal** (yaw 25–50°, pitch 20–40°, signos al azar). Nunca menos de 10° en un eje, para que ninguna elipse quede de canto (una línea), donde la abertura no se puede medir.
- Tamaños: diámetro de 0,7 a 1,6 y centro corrido hasta ±0,4 (cámara a 5 de distancia, sin inclinar): cambia cuánta perspectiva tiene cada pelota.
- Semillas: examen **1616** (escenas) y mano desde **6000**; el juez entrena con escenas **2626** y mano desde **9000**; el GIF usa la mano desde **7000**. Ninguna se usó en T15.

## Las cinco pruebas (las mismas de T15, adaptadas a la pelota)

1. **Forma.** Distancia media de los puntos de la mano a su línea exacta (silueta, ecuador, meridiano y eje; el eje contra su recta infinita), entre el tamaño del dibujo. **Aprueba si** el promedio es **≤ 2 %** y ningún dibujo pasa de **5 %**.
2. **Perspectiva (la cruz gira bien).**
   - (2a) **Ecuador → pitch**: a todos los trazos del ecuador se les ajusta una elipse (Fitzgibbon et al. 1999, DOI 10.1109/34.765658) y su abertura (arcoseno de eje menor / mayor) se compara con la misma medida sobre el ecuador exacto. **Aprueba si** en al menos el **90 %** de las pelotas la diferencia es **≤ 5°**.
   - (2b) **Meridiano → yaw**: lo mismo con el meridiano. **Aprueba** con el mismo umbral.
   - (2c) **Eje**: ángulo entre la recta ajustada al eje dibujado y el eje exacto. **Aprueba si** en al menos el **90 %** es **≤ 5°**.
3. **Naturalidad contra diseñadores** (`trazo_naturalidad.calificar`, referencia OpenSketch igual que en T15). **Aprueba si** la nota es **≥ 80**.
4. **Juez reentrenado** (`juez_cpu.py` de T15, en CPU, `--epocas 4`, con los trazos de la mano rehechos con las pelotas). **Aprueba si** acierta **≤ 60 %**.
5. **Hoja a ciegas** (12 recortes de la mano y 12 de diseñadores del control, misma regla de recorte que T15) y revisión externa con `"revisor": "astra"`.

Además (no es prueba, lo pide la tarea): **GIF de la pelota volteando**, yaw de −60° a 60° y de regreso con pitch 15°, dibujada por la mano en cada cuadro, y una tira PNG de esos cuadros.

## Estados

APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA por prueba. El nivel pasa solo si pasan las cinco. Hasta 4 intentos. Se sabe desde T15 que la prueba 4 es la difícil con esta mano (87,0 %); aquí se mide igual y no se baja.
