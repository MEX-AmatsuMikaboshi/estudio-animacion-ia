# T24 · La pelota, la caja y la mesa en movimiento

| Escena | Video | Tira de cuadros | Datos por cuadro |
|---|---|---|---|
| Pelota y caja con cámara fija | [MP4](fija/vuelta.mp4) · [GIF](fija/vuelta.gif) | [PNG](tira_fija.png) | [JSON](fija_mediciones.json) |
| Pelota y caja con cámara orbital | [MP4](orbital/vuelta.mp4) · [GIF](orbital/vuelta.gif) | [PNG](orbital/tira.png) | [JSON](orbital/mediciones.json) |
| Vuelta de la mesa con el libro y la taza | [MP4](mesa/vuelta.mp4) · [GIF](mesa/vuelta.gif) | [PNG](mesa/tira.png) | [JSON](mesa/mediciones.json) |

## Resultado del examen de la escena

Los cuadros se cuentan desde el 0. Cada MP4 tiene 97 cuadros a 12 por segundo. Las comparaciones cuentan cada consulta a un sólido que puede tapar una guía o un píxel. Un mismo punto puede consultarse contra varios sólidos. [MEDIDO]

| Prueba | Estado | Resultado medido |
|---|---|---|
| Cámara fija | APROBADA | La pelota se oculta del cuadro 29 al 53 y reaparece en el 54. Avanza como máximo 3,18 px por cuadro. Los cálculos coinciden en las 86 274 muestras. |
| Cámara orbital | APROBADA | La pelota se oculta del 25 al 42 y del 86 al 89. Reaparece a la derecha en el 43 y el 90. Tapa la caja del 58 al 66. La trayectoria conserva pasos iguales en el espacio. Los dos cálculos coinciden en 128 562 comparaciones de guías y 413 904 de tinta. |
| Vuelta de la mesa | APROBADA | El tablero, las cuatro patas, el libro y la taza conservan sus apoyos. La taza tapa trazos del libro y de la mesa en los 97 cuadros y el libro tapa trazos de la mesa en 91. El primer y el último cuadro coinciden píxel por píxel. Los dos cálculos coinciden en 2 703 630 comparaciones de guías y 3 782 964 de tinta. |

La cámara orbital inicia con un giro lento para que se vea cómo la pelota se esconde por primera vez. Acelera después y completa 360°. El centro de la pelota avanza 0,046875 unidades de la escena por cuadro y, por el movimiento conjunto de pelota y cámara, hasta 14,69 px en pantalla. La franja visible reaparece por el lado derecho en los mismos cuadros en ambos cálculos y en el dibujo. [DECISIÓN DE DISEÑO] [MEDIDO]

En la mesa, la cámara sube de 24° a 40° y vuelve a 24° al cerrar la vuelta. Los cinco bloques de la mesa salen del guion. El libro y la taza reutilizan su construcción de T22. Durante toda la vuelta quedan a la vista partes de los tres objetos. [DECISIÓN DE DISEÑO] [MEDIDO] [Guion de la mesa](mesa.json)

## Cómo se recorta lo que queda detrás

Se comprueba cada línea visible y después el grosor del trazo. Un cálculo cruza rayos con los sólidos del director o con los triángulos de la taza. El otro comprueba la profundidad desde la proyección en el papel. Para revisar la tinta, se toma la profundidad del tramo de guía más cercano a cada píxel y se elimina la parte del pincel que quedaría detrás. Ambos cálculos usan el margen de profundidad del examen. [CÁLCULO] [Código de la comprobación](profundidad.py) · [Criterio previo](criterio.md)

La mano v15 c3 y el planeador de T23 se ejecutaron en CPU. El tope de 8 % de repasos se respetó en cada cuadro orbital y de la mesa. La mano generó 3 244 de 3 247 trazos en la orbital y 10 619 de 11 357 en la mesa. El pintor del director resolvió los toques más cortos. El mayor error medio de forma por cuadro fue 0,273 % en la orbital y 0,170 % en la mesa, respecto al tamaño dibujado. [MEDIDO]

En la tira de la caja vi un arco fino en la primera reaparición y vi que la pelota corta la esquina inferior de la caja cuando pasa delante. En la mesa se leen los apoyos y las patas del fondo se pierden según el ángulo. El asa queda reducida a líneas cortas cuando se ve casi de canto. Las tapas y las páginas del libro aún se ven cargadas en algunas vistas. El juez de naturalidad y la revisión externa quedaron en estado NO EJECUTADA.

## Regenerar desde la raíz del estudio

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/escena_permanencia/fija.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/escena_permanencia/orbital.py
```

Al segundo comando se le puede añadir `orbital` o `mesa` para regenerar una sola escena.
