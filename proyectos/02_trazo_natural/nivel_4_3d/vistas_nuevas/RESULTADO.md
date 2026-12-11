# T18 · Una casita y una torre desde 48 vistas nuevas

El director ubicó una pirámide sobre la caja de la casita, y un cono sobre el cilindro de la torre. Cada guion conserva las mismas medidas en todas sus vistas. Para cada cámara, el director volvió a proyectar las piezas, recortó los contornos que se tapan y pasó el dibujo a la mano v15 c3. Los bordes de atrás aparecen en gris azulado tenue, antes del contorno. La torre es redonda y gira sobre su eje, así que el cambio más claro aparece cuando sube la cámara.

- [Hoja con las 48 vistas](hoja_vistas.png). Ocho direcciones por altura y por objeto.
- Casita. [Video](casita_girando.mp4), [GIF](casita_girando.gif) y [tira de 10 cuadros](tira_casita.png).
- Torre. [Video](torre_girando.mp4), [GIF](torre_girando.gif) y [tira de 10 cuadros](tira_torre.png).

## Comprobaciones

| Prueba | Casita | Torre |
|---|---:|---:|
| [MEDIDO] Forma, media de las 24 vistas | 0,52 % | 0,38 % |
| [MEDIDO] Forma, vista con más error (límite 2 %) | 0,70 % | 0,49 % |
| [MEDIDO] Cobertura, peor percentil 95 de distancia del cálculo al trazo (límite 5 %) | 1,12 % | 0,65 % |
| [MEDIDO] Puntos de partida con acuerdo entre los dos cálculos de tapado | 13 960 de 13 960 | 10 482 de 10 482 |
| [MEDIDO] Puntos tapados en el contorno de partida | 2 820 | 2 041 |
| [MEDIDO] Puntos firmes finales que atravesaban otra pieza sobre el límite del criterio | 0 de 12 200 | 0 de 8 565 |
| [MEDIDO] Cuadros por GIF y por video | 90 en 7,5 s | 90 en 7,5 s |
| [MEDIDO] Trazos de la red durante el giro | 8 700 de 8 883 | 5 723 de 5 800 |

Cada animación se dibujó en 90 pasos de cámara, con 88 imágenes distintas tras convertir a GIF. Los cuadros restantes repiten la apariencia de otro ángulo. La red dibuja la gran mayoría de los trazos y el respaldo del director cubre los que no logra seguir. Los videos se decodificaron completos. Las comprobaciones de forma, tapado y tinta quedaron **APROBADAS** para el alcance de T18. [Registro de verificación](verificacion.json).

Los ángulos y las dimensiones de la hoja se sortearon con semilla 1818. [MEDIDO] No hubo coincidencias numéricas a cuatro decimales con los ángulos y tamaños registrados en 92 archivos anteriores de T14 a T17 y del director. Los ejemplos archivados y la lista exacta de cámaras están en [`vistas_sorteadas.json`](vistas_sorteadas.json).

La casita muestra el vuelo del techo por arriba y por abajo. En algunas vistas de la unión de los muros con el techo, los repasos producen líneas dobles o más gruesas. En la torre, la base se abre en una elipse firme al mirar desde abajo. El arco de atrás se mantiene tenue cuando queda tapado. [OBSERVACIÓN VISUAL]

[DECISIÓN DE DISEÑO] La taza con asa se deja para T22. El guion del director permite sólidos básicos y carece de un tubo curvo que forme un asa hueca. El juez de naturalidad y la revisión externa de un examen de nivel quedaron **NO EJECUTADOS** en T18. La medición de naturalidad de T17 conserva su propio alcance.

## Forma por vista [MEDIDO]

Los ángulos de cada celda son vuelta y altura, en grados. El error de cada vista toma la pieza con mayor distancia media del trazo firme a su guía, en porcentaje del lado mayor del objeto proyectado. [Mediciones por pieza y por vista](examen.json) y [criterio fijado antes de dibujar](criterio.md).

| Altura | Sector | Casita, ángulos | Error | Torre, ángulos | Error |
|---|---:|---:|---:|---:|---:|
| Arriba | 1 | 9,65 / 41,32 | 0,45 % | 22,64 / 30,33 | 0,35 % |
| Arriba | 2 | 70,62 / 30,78 | 0,50 % | 71,58 / 33,52 | 0,35 % |
| Arriba | 3 | 120,30 / 32,07 | 0,44 % | 114,66 / 37,88 | 0,36 % |
| Arriba | 4 | 153,40 / 36,35 | 0,46 % | 141,40 / 35,24 | 0,30 % |
| Arriba | 5 | 217,86 / 42,99 | 0,51 % | 218,69 / 35,18 | 0,30 % |
| Arriba | 6 | 245,73 / 41,33 | 0,45 % | 238,53 / 35,48 | 0,31 % |
| Arriba | 7 | 293,75 / 44,11 | 0,52 % | 306,95 / 46,53 | 0,31 % |
| Arriba | 8 | 324,50 / 40,52 | 0,53 % | 353,43 / 41,95 | 0,37 % |
| Ojos | 1 | 36,88 / −3,50 | 0,48 % | 26,73 / −2,30 | 0,49 % |
| Ojos | 2 | 71,69 / −1,34 | 0,48 % | 57,42 / −2,50 | 0,46 % |
| Ojos | 3 | 99,43 / 3,94 | 0,69 % | 120,46 / 2,95 | 0,46 % |
| Ojos | 4 | 161,02 / 2,17 | 0,48 % | 146,58 / −3,73 | 0,48 % |
| Ojos | 5 | 210,28 / −2,52 | 0,62 % | 187,99 / 0,15 | 0,47 % |
| Ojos | 6 | 255,52 / 0,08 | 0,59 % | 254,41 / 3,78 | 0,43 % |
| Ojos | 7 | 305,34 / 3,63 | 0,45 % | 304,36 / 0,43 | 0,48 % |
| Ojos | 8 | 342,31 / −0,49 | 0,70 % | 338,74 / 3,54 | 0,44 % |
| Abajo | 1 | 32,98 / −22,30 | 0,51 % | 32,78 / −33,09 | 0,36 % |
| Abajo | 2 | 74,77 / −36,11 | 0,48 % | 61,03 / −29,93 | 0,36 % |
| Abajo | 3 | 108,06 / −34,18 | 0,42 % | 100,54 / −37,22 | 0,35 % |
| Abajo | 4 | 153,41 / −33,41 | 0,52 % | 152,24 / −26,18 | 0,37 % |
| Abajo | 5 | 214,38 / −37,82 | 0,62 % | 216,46 / −35,34 | 0,31 % |
| Abajo | 6 | 246,75 / −35,80 | 0,60 % | 236,67 / −37,26 | 0,32 % |
| Abajo | 7 | 292,74 / −25,42 | 0,43 % | 307,36 / −24,66 | 0,35 % |
| Abajo | 8 | 338,62 / −29,21 | 0,56 % | 328,61 / −29,42 | 0,34 % |

## Cómo reproducirlo

Desde `proyectos/02_trazo_natural/nivel_4_3d/vistas_nuevas/`, con los datos, el modelo y FFmpeg del estudio. Todo el dibujo se ejecuta en CPU.

```powershell
python -I -B preparar.py
python -I -B dibujar.py todo
python -I -B verificar.py
```
