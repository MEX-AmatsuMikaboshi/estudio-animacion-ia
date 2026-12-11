# T28 · Qué debe cumplir el cubo que rueda

Fijado el 1 de diciembre de 2026 antes de dibujar. Se retoma el tiempo y el espaciado de T27 y la carita de T21. [Fuentes de animación](../../../../investigacion/14_trazo_natural/movimiento/como_se_anima.md) · [Cubo de T21](../../nivel_4_3d/lo_que_no_se_ve/RESULTADO.md).

## Plano y movimiento

- [DECISIÓN DE DISEÑO] Cuatro vuelcos de 90° hacia la derecha hacen un giro completo. La carita empieza en la cara que cae hacia el piso en el primer vuelco. Se usa el director v5 con la mano v15 c3 en CPU y la carita de tres trazos de T21, pegada a la misma cara en todos los cuadros.
- [DECISIÓN DE DISEÑO] Cada vuelco dura 18 cuadros, con poses de asiento en 0, 18, 36, 54 y 72. Se exportan 74 cuadros a 24 por segundo, numerados desde cero. Cada par comparte dibujo y cámara. Son 37 dibujos por toma. Se hace primero la cámara fija y después una órbita completa alrededor del centro del recorrido.
- [CÁLCULO] La arista de apoyo es paralela al eje de profundidad. En cada vuelco permanece fija mientras el cubo gira sobre ella. Con `u` como fracción de tiempo del vuelco, el ángulo recorrido es `90°·(3u²−2u³)`. Los incrementos crecen hacia la mitad y decrecen al final. La velocidad angular es cero en los asientos. Cada asiento avanza exactamente un lado sobre el piso.

## Examen

- **Apoyo.** Comprobar los ocho vértices en cada dibujo. Los dos extremos de la arista prevista deben seguir en su sitio hasta el cambio de apoyo. Ningún vértice puede penetrar el piso. En los cinco asientos hay cuatro vértices a nivel de piso y entre asientos hay dos. Tolerancia `10⁻⁹` lados. Comparar también el ángulo de la pose y el avance entre asientos con el cálculo del espaciado. Inspeccionar la tinta del suelo y el cubo en la tira.
- **Visibilidad.** Comparar la clasificación del director con profundidad de triángulos proyectados de la caja y con la intersección de los rayos con el plano del piso. Muestrear los tres trazos con separación máxima de un píxel y comprobar la máscara de tinta. Exigir cero desacuerdos en el muestreo y cero píxeles firmes fuera de la cara visible más allá de un píxel de su borde, como en T21. La carita se ve al comienzo, se esconde durante el movimiento y reaparece antes de que termine. Su pose de abajo en el cuadro 18 queda oculta en ambas tomas.
- **Regreso.** Restar al cubo final los cuatro lados que avanzó. Comparar su orientación, los puntos homólogos de los tres trazos en 3D y su proyección contra el primer dibujo usando la cámara inicial. Los puntos vuelven a su sitio relativo con un error máximo de `10⁻⁹` lados y `10⁻⁶` px. Este regreso se mide sobre el cubo, que en pantalla acaba más adelante.
- **Exposición.** Verificar con los MP4 decodificados los 74 cuadros a 24 fps, tiempos consecutivos y 37 pares de imágenes idénticas. La tira etiqueta cuadros de entrada, ocultación, regreso y asientos.
- **Naturalidad.** Puntuar los trazos firmes de la caja contra OpenSketch con las medidas del estudio. Reportar la exactitud equilibrada del juez y el tamaño de los grupos. Indicar con qué negativos fue entrenado. Naturalidad y juez quedan como diagnóstico por indicación del director. Las pruebas de apoyo, visibilidad, regreso y exposición deciden el examen automático de esta animación.
