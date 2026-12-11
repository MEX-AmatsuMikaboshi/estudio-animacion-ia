# T11 · Director v6, contorno de la pelota y esquinas del cubo

Se probaron los cambios contra el director v5 con la misma mano, las mismas semillas y los mismos dibujos de movimiento. El criterio se fijó antes. [Criterio](criterio.md) · [Director v6](../../../../herramientas/trazo_director_v6.py).

## Pelota que rebota

**FORMA Y CIERRE APROBADOS en las cuatro tomas.** [DECISIÓN DE DISEÑO] El director divide las siluetas redondas cerradas en dos guías abiertas antes de dibujar. Comprime suavemente los desvíos grandes de la mano respecto de la curva completa. La corrección empieza cuando el desvío supera el 0,25 % del diámetro proyectado. La silueta tridimensional sigue siendo la referencia de la prueba.

| Toma | Naturalidad, de 0 a 100 | Error de forma medio | Peor error medio de un dibujo |
|---|---:|---:|---:|
| Fija A | 74,8 → 80,9 | 0,224 % → 0,188 % | 0,249 % → 0,233 % |
| Fija B | 75,6 → 79,9 | 0,233 % → 0,197 % | 0,294 % → 0,240 % |
| Órbita A | 76,0 → 80,8 | 0,230 % → 0,190 % | 0,249 % → 0,233 % |
| Órbita B | 76,5 → 80,3 | 0,242 % → 0,194 % | 0,306 % → 0,233 % |

- [MEDIDO] Los **144 dibujos** conservaron el contorno completo con el radio de 2,5 px fijado antes de la prueba. En los empalmes, el punto más alejado de la tinta quedó a 1,98 px con v6 y 1,34 px con v5. El peor percentil 95 del error de forma bajó de 0,825 % a 0,498 %. La mano produjo los 2 588 trazos de contorno de v6.
- **FORMA FALLIDA en las dos primeras variantes.** [MEDIDO] Los arcos por sí solos mejoraron el promedio en las cuatro tomas, con un aumento del peor cuadro en tres. El primer ajuste suave todavía dejó peores cuadros en A. La versión final redujo el peor error en las cuatro. [Arcos sin ajuste](comparacion_pelota_arcos_sin_acotar.json) · [Primer ajuste](comparacion_pelota_arcos_primer_ajuste.json) · [Medidas finales por dibujo](comparacion_pelota.json).
- [MEDIDO] Trayectoria, volumen, área, contacto, visibilidad y exposición en dos **APROBADOS en T27** con la v6. Hubo **295 200 muestras de visibilidad sin desacuerdos**, con los mismos cuadros y muestras visibles de la marca. En órbita vuelve a verse en el 48. Cada MP4 conserva 72 cuadros a 24 cuadros por segundo y 36 parejas idénticas. [Comprobaciones de los MP4](pelota/examen.json).
- [MEDIDO] El mismo juez de T27 dio entre 83,7 % y 85,0 % de acierto equilibrado con v6. La medida de movimiento subió y este juez distinguió los trazos cada vez un poco mejor. Se conserva como diagnóstico.
- En la hoja, el borde superior se ve más parejo con v6 y todavía se nota un empalme fino arriba en algunos dibujos. En B se conserva la diferencia de ancho durante el golpe.

**Videos** · [Fija A](pelota/fija_A.mp4) · [Fija B](pelota/fija_B.mp4) · [Órbita A](pelota/orbita_A.mp4) · [Órbita B](pelota/orbita_B.mp4) · [Hoja de antes y después](pelota/comparacion.png).

## Cubo que rueda

[DECISIÓN DE DISEÑO] Se comprime a lo largo de la arista lo que pasa más de un píxel del extremo. Se aplica a las aristas visibles de una caja sola y mantiene el comienzo del gesto fuera de la esquina. La medida también incluye la curva que interpola el pintor entre puntos.

| Toma | Máximo de salida de la punta | Puntas que pasan de 2 px | Naturalidad, de 0 a 100 |
|---|---:|---:|---:|
| Fija | 16,96 → 2,15 px | 283 → 180 | 84,7 → 83,9 |
| Órbita | 16,11 → 2,10 px | 259 → 166 | 83,8 → 83,5 |

- [MEDIDO] Se midieron **1 300 puntas**. En ambas cámaras quedaron iguales las cuentas de muestras de las puntas sin tinta a 3 px. El error medio de forma bajó de 0,435 % a 0,267 % en fija y de 0,441 % a 0,264 % en órbita. [Medidas de cada punta](comparacion_cubo.json).
- [MEDIDO] Apoyo, visibilidad, regreso y exposición en dos **APROBADOS en T28** con la v6. La carita regresó con **0 px** de error y hubo **23 497 muestras de visibilidad sin desacuerdos**. Cada MP4 conserva 74 cuadros y 37 parejas idénticas a 24 cuadros por segundo. El juez que se usó en T28 dio 88,4 % y 88,0 % como diagnóstico con la v6. [Comprobaciones de los MP4](cubo/examen.json).
- En la hoja, las cruces de tinta visibles en las esquinas de fija 62 y 64 y de órbita 72 y 38 se quedan en salientes cortos con v6. Se mantiene el temblor de las líneas largas.

**Videos** · [Cámara fija](cubo/fija.mp4) · [Cámara en órbita](cubo/orbita.mp4) · [Hoja de antes y después](cubo/comparacion.png).

## Regeneración

Desde la raíz del estudio, en CPU.

```powershell
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/comparar.py pelota --arcos sin-acotar
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/comparar.py pelota --arcos primer-ajuste
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/comparar.py pelota
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/comparar.py cubo
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/regenerar.py pelota
python -I proyectos/02_trazo_natural/nivel_5_movimiento/ajustes_t11/regenerar.py cubo
```
