# Director v4 · Consolidación de los giros

La versión v4 usa por defecto el límite de repasos de T23, el afinado de uniones de T11 y el rescate de fragmentos cortos y largos con la misma mano v15 c3. Se comparó en CPU contra la versión de cada video anterior, con el mismo guion, cámara, tamaño y semilla. El criterio quedó fijado antes de dibujar. [Director v4](../../../../herramientas/trazo_director_v4.py) · [Criterio](criterio.md) · [Programa de comparación](comparar.py).

## Giros prioritarios

[MEDIDO] El porcentaje del motor cuenta los trazos que terminó el respaldo. El error de forma es el mayor error medio de un cuadro, como porcentaje del tamaño del dibujo. La naturalidad sobre 100 mide cuánto se parece el movimiento a los contornos de OpenSketch. En el cubo y los tres objetos construidos a partir de un perfil abarca el contorno firme. En el balón abarca la silueta.

| Giro | Cuadros dibujados | Trazos del motor, anterior → v4 | Forma, anterior → v4 | Naturalidad, anterior → v4 | Muestras de visibilidad en v4 | Archivos |
| --- | ---: | --- | --- | --- | ---: | --- |
| Cubo con carita | 61 | 176/5 676 (3,101 %) → 1/3 756 (0,027 %) | 1,094 % → 0,932 % | 84,5 → 83,5 | 41 109 | [MP4](cubo/vuelta.mp4) · [GIF](cubo/vuelta.gif) · [Comparación](cubo/comparacion.png) · [Mediciones](cubo/mediciones.json) |
| Taza | 190 | 149/8 554 (1,742 %) → 14/8 554 (0,164 %) | 0,292 % → 0,292 % | 82,8 → 82,8 | 801 503 | [MP4](taza/vuelta.mp4) · [GIF](taza/vuelta.gif) · [Comparación](taza/comparacion.png) · [Mediciones](taza/mediciones.json) |
| Balón | 190 | 0/13 388 → 0/13 388 (0 %) | 0,165 % → 0,165 % | 74,7 → 74,7 | 2 581 720 | [MP4](balon/vuelta.mp4) · [GIF](balon/vuelta.gif) · [Comparación](balon/comparacion.png) · [Mediciones](balon/mediciones.json) |
| Pelota detrás de la caja, cámara orbital | 97 | 3/3 247 (0,092 %) → 0/3 247 (0 %) | 0,273 % → 0,273 % | 80,7 → 80,7 | 534 952 | [MP4](orbital/vuelta.mp4) · [GIF](orbital/vuelta.gif) · [Comparación](orbital/comparacion.png) · [Mediciones](orbital/mediciones.json) |
| Silla | 190 | 442/16 495 (2,680 %) → 0/16 495 (0 %) | 0,247 % → 0,247 % | 85,5 → 85,5 | 2 358 329 | [MP4](silla/vuelta.mp4) · [GIF](silla/vuelta.gif) · [Comparación](silla/comparacion.png) · [Mediciones](silla/mediciones.json) |

[MEDIDO] En los 728 cuadros prioritarios, el respaldo bajó de 770/47 360 trazos (1,626 %) a 15/45 440 (0,033 %). El cubo tiene menos trazos porque también se limitaron los repasos. Coincidieron las pruebas independientes de visibilidad en 6 317 613 muestras de la versión v4.

## Lo que se ve en papel

- **Cubo.** En las esquinas inferiores se acumula menos tinta y la carita conserva su posición. Se oculta del cuadro 15 al 47 y vuelve en el 48. El giro cierra con un error medido de 0 píxeles para la carita. Quedan líneas de construcción largas en los bordes superiores. [Tira](cubo/tira.png).
- **Taza.** Desde arriba se distinguen el borde y el fondo. El asa sigue oculta del cuadro 42 al 57 y vuelve en el 58. Se ve una parte del fondo desde el cuadro 88 y su centro desde el 94. El borde superior conserva pequeños cortes de trazo. [Tira](taza/tira.png).
- **Balón.** Las costuras y el contorno se ven iguales en la comparación. Coinciden los 190 cuadros de dibujo y los 232 del MP4 decodificado, incluido el dibujo inicial y la pausa final. El resumen enlaza el video anterior. [Tira](balon/tira.png).
- **Órbita.** La pelota se esconde por completo dos veces y vuelve en los cuadros 43 y 90, igual que antes. Se distingue el arco a la derecha de la caja cuando sale y vuelve a verse la marca al rodar. [Tira](orbital/tira.png).
- **Silla.** Se siguen leyendo los bordes del asiento, el respaldo y las cuatro patas. Las patas se ocultan y reaparecen en los mismos cuadros que antes. Los dos giros volvieron a sus posiciones iniciales con un error de 0 %. [Tira](silla/tira.png).

## Otros giros comparados

| Giro | Cuadros dibujados | Trazos del motor, anterior → v4 | Forma, anterior → v4 | Naturalidad, anterior → v4 | Muestras de visibilidad en v4 | Archivos |
| --- | ---: | --- | --- | --- | ---: | --- |
| Cubo con cámara que sube | 61 | 253/4 866 (5,199 %) → 0/3 295 (0 %) | 0,866 % → 1,010 % | 84,8 → 84,0 | 40 145 | [MP4](cubo_subiendo/vuelta.mp4) · [GIF](cubo_subiendo/vuelta.gif) · [Comparación](cubo_subiendo/comparacion.png) · [Mediciones](cubo_subiendo/mediciones.json) |
| Dos cubos | 77 | 185/8 669 (2,134 %) → 0/5 924 (0 %) | 0,991 % → 0,737 % | 83,5 → 82,6 | 46 281 | [MP4](dos_cubos/vuelta.mp4) · [GIF](dos_cubos/vuelta.gif) · [Comparación](dos_cubos/comparacion.png) · [Mediciones](dos_cubos/mediciones.json) |
| Libro | 190 | 406/13 178 (3,081 %) → 41/13 178 (0,311 %) | 0,4965 % → 0,4965 % | 83,5 → 83,5 | 979 074 | [MP4](libro/vuelta.mp4) · [GIF](libro/vuelta.gif) · [Comparación](libro/comparacion.png) · [Mediciones](libro/mediciones.json) |
| Pelota detrás de la caja, cámara fija | 97 | 1/5 213 (0,019 %) → 0/5 213 (0 %) | 0,301 % → 0,301 % | 66,3 → 66,3 | 86 274 | [MP4](fija/vuelta.mp4) · [GIF](fija/vuelta.gif) · [Comparación](fija/comparacion.png) · [Mediciones](fija/mediciones.json) |
| Mesa con libro y taza | 97 | 738/11 357 (6,498 %) → 2/11 357 (0,018 %) | 0,170 % → 0,172 % | 84,9 → 85,0 | 6 228 801 | [MP4](mesa/vuelta.mp4) · [GIF](mesa/vuelta.gif) · [Comparación](mesa/comparacion.png) · [Mediciones](mesa/mediciones.json) |
| Botella | 190 | 188/6 491 (2,896 %) → 3/6 491 (0,046 %) | 0,308 % → 0,308 % | 82,6 → 82,6 | 2 334 671 | [MP4](botella/vuelta.mp4) · [GIF](botella/vuelta.gif) · [Comparación](botella/comparacion.png) · [Mediciones](botella/mediciones.json) |
| Carrito | 190 | 152/9 577 (1,587 %) → 0/9 577 (0 %) | 0,246 % → 0,247 % | 84,8 → 84,8 | 2 508 344 | [MP4](carrito/vuelta.mp4) · [GIF](carrito/vuelta.gif) · [Comparación](carrito/comparacion.png) · [Mediciones](carrito/mediciones.json) |
| Florero | 190 | 2 014/10 528 (19,130 %) → 2/10 528 (0,019 %) | 0,220 % → 0,221 % | 79,0 → 79,0 | 791 460 | [MP4](florero/vuelta.mp4) · [GIF](florero/vuelta.gif) · [Comparación](florero/comparacion.png) · [Mediciones](florero/mediciones.json) |
| Vaso | 190 | 2 043/10 943 (18,669 %) → 2/10 943 (0,018 %) | 0,202 % → 0,202 % | 80,1 → 80,1 | 820 569 | [MP4](vaso/vuelta.mp4) · [GIF](vaso/vuelta.gif) · [Comparación](vaso/comparacion.png) · [Mediciones](vaso/mediciones.json) |
| Foco | 190 | 344/7 948 (4,328 %) → 0/7 948 (0 %) | 0,259 % → 0,259 % | 80,0 → 80,0 | 569 644 | [MP4](foco/vuelta.mp4) · [GIF](foco/vuelta.gif) · [Comparación](foco/comparacion.png) · [Mediciones](foco/mediciones.json) |

[MEDIDO] En las 15 comparaciones, con 2 200 cuadros dibujados, el respaldo pasó de 7 094/136 130 trazos (5,211 %) a 65/129 894 (0,050 %). Hubo 20 722 876 muestras de visibilidad en v4, con cero desacuerdos. El mayor error medio de forma de v4 fue 1,010 %, en el cuadro 20 del cubo con cámara que sube.

Al subir la cámara, la carita vuelve en el cuadro 49 y el contorno se ve menos repasado. Algunas líneas de construcción se abren más. Con dos cubos, la carita se oculta del cuadro 18 al 22 y se verificaron cinco cuadros con un corte dentro del trazo de la sonrisa. La superposición sigue siendo legible en la hoja. [Cámara que sube](cubo_subiendo/tira.png) · [Dos cubos](dos_cubos/tira.png).

El lomo y las páginas del libro siguen legibles. Persiste un doble borde debajo de la tapa en algunas vistas. [Libro](libro/comparacion.png).

Con cámara fija, la pelota se oculta del cuadro 29 al 53 y vuelve en el 54. La marca sigue el giro de la pelota al salir. [Tira de cámara fija](fija/tira.png).

La mesa regresa a la misma imagen al cerrar la vuelta. La taza sigue separándose del dibujo del libro en los ángulos oblicuos y se ven menos acumulaciones de tinta en algunas esquinas de la mesa. [Mesa](mesa/comparacion.png).

La etiqueta de la botella se estrecha al acercarse al borde y se vuelve a distinguir de frente. El cuello y la tapa conservan su forma en la vista alta. [Botella](botella/comparacion.png).

Las cuatro ruedas del carrito reaparecen en los mismos cuadros que antes. De costado todavía se distinguen líneas muy próximas donde se superponen los aros. [Carrito](carrito/comparacion.png).

En el florero y el vaso de frente, las líneas tenues siguen mejor la curva de las paredes y se reducen los cruces en diagonal. Los bordes de las bocas se distinguen al subir la cámara. En el foco, los aros posteriores del casquillo se mantienen tenues al quedar detrás de la forma principal. [Florero](florero/comparacion.png) · [Vaso](vaso/comparacion.png) · [Foco](foco/comparacion.png).

## Cómo repetir la comparación

Desde la raíz del estudio, con Python, FFmpeg y los datos que ya están instalados.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/version_noche_1dic/comparar.py cubo taza balon orbital silla cubo_subiendo dos_cubos libro fija mesa botella carrito florero vaso foco
```

El programa genera `comparacion.png`, `tira.png`, `vuelta.mp4`, `vuelta.gif` y `mediciones.json` por giro. Se abrieron las 15 hojas comparativas y se decodificaron los 15 MP4 y los 15 GIF. Las pruebas de forma y visibilidad quedaron APROBADAS en el alcance descrito. El juez y la revisión externa quedan NO EJECUTADOS. La entrada normal del director v4 también produjo dibujos de 480 × 480 píxeles del cubo y el florero con la configuración por defecto. El primer intento de la órbita se frenó al comparar el formato de los intervalos guardados. La comparación final normaliza esos intervalos y exige los mismos cuadros de ocultamiento y retorno. [Criterio](criterio.md).
