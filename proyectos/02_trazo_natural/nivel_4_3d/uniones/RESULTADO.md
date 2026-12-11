# T11 · Menos tinta en las uniones

## Lo que muestran los bocetos humanos

[MEDIDO] El programa encontró 1 308 posibles uniones entre extremos de contorno en los 107 bocetos de presentación de la primera vista de OpenSketch. En los 72 bocetos de los seis profesionales, detectó 838 uniones. De las 1 676 puntas profesionales, **721 se pasaron** del cruce estimado, **721 se quedaron cortas** y **234 llegaron** a menos del 0,1 % del tamaño del dibujo. En 162 uniones, ambas puntas quedaron cortas. La separación mediana entre las dos puntas fue del 0,61 % del tamaño del dibujo.

[MEDIDO] En los profesionales, la presión de la punta tuvo una mediana del **52 % al empezar** y del **59 % al terminar**, respecto del tramo interior del mismo trazo. En 1 439 de 1 676 puntas, la presión bajó por debajo del 90 % de la interior. Al variar la distancia máxima al cruce entre 0,8 % y 1,6 % del tamaño del dibujo, las medianas de presión se mantuvieron entre 51 % y 52 % al empezar y entre 56 % y 59 % al terminar. El cruce se estima prolongando los extremos según su dirección. Las cifras describen las esquinas que el programa pudo detectar. [Datos medidos](opensketch_uniones.json) · [Programa](medir_opensketch_uniones.py).

Los autores describen la captura de presión y publican el conjunto bajo CC0 en el artículo. Los archivos locales se usaron para medir. [Artículo de OpenSketch, DOI 10.1145/3355089.3356533](https://doi.org/10.1145/3355089.3356533) · [Formato de los datos](https://repo-sam.inria.fr/d3/OpenSketch/Data/sketches/downloads.html).

## Ajuste propuesto

[DECISIÓN DE DISEÑO] La prueba usa la mediana de entrada de los profesionales como factor de ancho mínimo del pincel secundario. Lo aplica gradualmente al aproximarse a esquinas cargadas y en tramos donde dos contornos casi paralelos quedan muy juntos. La línea continua o más larga mantiene más peso en la unión. Los puntos y tiempos de la mano se conservan. El ajuste queda disponible en el [pincel opcional](../../../../herramientas/trazo_uniones.py) y se activa en el [programa de comparación](comparar_uniones.py). Los [criterios del ensayo](criterio.md) fijan los márgenes de carga, dobles y cobertura.

## Antes y después

[MEDIDO] Se compararon 24 vistas por objeto con la mano v15 c3 en CPU, las mismas guías y cámaras, y las semillas 2224 (libro), 2531 (silla) y 2563 (carrito). En las 72 parejas coincidieron los puntos, los tiempos, el número de trazos y la medida de forma. Las dos variantes sumaron 1 495 272 comparaciones de visibilidad sin desacuerdos. [Datos por vista](comparacion.json) · [Datos del carrito con tonos suaves](comparacion_carrito_arcos.json).

| Objeto | Carga en las uniones | Píxeles oscuros en las uniones | Dobles aislados | Cortes sin tinta oscura | Naturalidad / 100 |
|---|---:|---:|---:|---:|---:|
| Libro | −14,09 % | 49 377 → 42 345 | 14,28 % → 14,23 % | 0,14 % → 0,22 % | 83,7 → 83,7 |
| Silla | −14,02 % | 41 252 → 35 350 | 4,62 % → 4,57 % | 0,33 % → 0,56 % | 84,5 → 84,5 |
| Carrito con aros en tono suave | −10,33 % | 17 808 → 15 912 | 3,90 % → 3,92 % | 0,56 % → 0,69 % | 84,4 → 84,4 |

El índice de naturalidad de T23 mide el movimiento y los tiempos, que el pincel conserva. Al contar también los cortes cercanos a dos aristas previstas, suben los dobles en las zonas de unión. Las bandas se separan en lugares donde antes formaban una sola mancha. El umbral de tinta oscura es un rojo menor que 140 sobre 255.

[MEDIDO] En cuatro vistas laterales del carrito, el ajuste de ancho bajó la carga de tinta, pero los cortes con dos bandas oscuras en la zona de las ruedas subieron de 560 a 702. [DECISIÓN DE DISEÑO] Probé también aclarar de forma gradual el borde secundario cuando los dos aros de la misma rueda casi se superponen. [MEDIDO] Así hubo 499 cortes dobles en las mismas vistas y 17,9 % menos carga de tinta que con el pincel vigente. Los cortes sin tinta oscura en la zona pasaron de 12 a 65 entre 2 284. La diferencia se concentra a 105°, donde el arco tenue se distingue aún en el PNG. En las 24 vistas, los cortes sin tinta oscura pasaron de 0,56 % a 0,69 %. [Ruedas de costado](ruedas_de_costado.png) · [Medidas por ángulo](ruedas_de_costado.json).

En la hoja numerada, antes de ver la clave, preferí los recortes 1, 3, 6, 7, 10 y 12 por la menor carga. Los seis son de la versión afinada en ancho. En la hoja rotulada, las tapas y las páginas se separan mejor y el poste del respaldo se distingue de su borde. A 90°, el arco trasero del carrito queda más tenue y sigue visible. En los otros tres giros laterales aún quedan arcos dobles cortos. [Hoja numerada](uniones_a_ciegas.png) · [Clave](clave.json) · [Comparación rotulada](antes_y_despues.png).

## Vueltas regeneradas

| Objeto | Animación | Tira | Datos |
|---|---|---|---|
| Libro | [MP4](libro/vuelta.mp4) · [GIF](libro/vuelta.gif) | [PNG](libro/tira.png) | [190 dibujos de cámara](libro/vuelta.json) |
| Silla | [MP4](silla/vuelta.mp4) · [GIF](silla/vuelta.gif) | [PNG](silla/tira.png) | [190 dibujos de cámara](silla/vuelta.json) |
| Carrito | [MP4](carrito/vuelta.mp4) · [GIF](carrito/vuelta.gif) | [PNG](carrito/tira.png) | [190 dibujos de cámara](carrito/vuelta.json) |

[MEDIDO] En 570 dibujos de cámara hubo 5 845 655 comprobaciones de visibilidad sin desacuerdos. La entrada trazo por trazo terminó en el mismo dibujo que abre la vuelta. Las dos órbitas de cada objeto cerraron con el mismo dibujo y 0 px de diferencia. Las cuatro patas de la silla y las cuatro ruedas del carrito se ocultaron por completo y reaparecieron. Se decodificaron los tres MP4 de 232 cuadros a 12 cuadros por segundo y los tres GIF de 19,33 s. Juez y revisión externa NO EJECUTADOS. [Registro del libro y la silla](videos_libro_silla.txt) · [Registro del carrito](video_carrito.txt).

## Cómo repetirlo

Desde la raíz del estudio, en este orden. Los tres primeros comandos escriben los datos de referencia, las 72 vistas comparadas y los controles de los aros del carrito. El cuarto regenera la ampliación lateral. Los dos últimos producen las animaciones.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/medir_opensketch_uniones.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/comparar_uniones.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/comparar_uniones.py --carrito-arcos
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/comparar_uniones.py --costado
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/comparar_uniones.py --videos libro silla
python -B -I proyectos/02_trazo_natural/nivel_4_3d/uniones/comparar_uniones.py --video-carrito-arcos
```
