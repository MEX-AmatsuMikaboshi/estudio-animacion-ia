# T29 · ¿Se nota el peso en el tiempo?

Fijado el 1 de diciembre de 2026, antes de dibujar. Las pruebas están **NO EJECUTADAS**.

Richard Williams sitúa el estudio del tiempo y del espaciado en el capítulo que empieza en la p. 35 de *The Animator’s Survival Kit* (ISBN 978-0-86547-897-8). Thomas y Johnston tratan el tiempo en el capítulo 3 de *The Illusion of Life* (p. 47 en el índice, ISBN 978-0-7868-6070-8). Lasseter explica explícitamente cómo dos objetos del mismo tamaño pueden sugerir pesos distintos mediante el tiempo y el espaciado (§2.2, p. 37). La página exacta del pasaje sobre tiempo en la edición de Thomas y Johnston queda [DATO NO VERIFICADO]. [Índice de Williams](https://books.google.com/books/about/The_Animator_s_Survival_Kit.html?id=w1ADDQAAQBAJ) · [Índice editorial de Thomas y Johnston](https://prhcomics.com/book/?isbn=9780786860708) · [Lasseter](https://users.cs.northwestern.edu/~animation/Lasseter_1987.pdf#page=3).

## Plano

[DECISIÓN DE DISEÑO] Tres pelotas de diámetro original (D), con el mismo color, trazo, tamaño y altura de partida `49/72 D` medida desde el borde inferior al suelo. Cámara fija de frente, tres carriles sobre el mismo piso, sin cruzarse. El video tiene 120 cuadros a 24 cuadros por segundo. Cada dibujo dura dos cuadros. La media toma el ritmo vertical de T27 B. La pesada casi no se deforma. La ligera tarda más en caer y el primer rebote alcanza más altura.

| Pelota | Cuadros de contacto, desde cero | Factor vertical en el golpe | Asentamiento |
|---|---|---:|---|
| Pesada | 14, 18 | 0,99 | En el piso desde el 18 |
| Media | 14, 38, 56, 70 | 0,92 | En el piso desde el 70 |
| Ligera | 20, 56, 88, 116 | 0,94 | En el piso desde el 116 |

[DECISIÓN DE DISEÑO] Fuera de los golpes, la pesada usa factor 1. La media estira a 1,08 y la ligera a 1,06 en el dibujo que precede y en el que sigue a cada golpe que tenga otro vuelo. En el dibujo final de contacto se conserva el factor de golpe y luego vuelve a 1. Las tres tienen el mismo volumen. [Criterio de T27](../pelota_rebota/criterio.md).

## Cuenta del movimiento

[CÁLCULO] Con altura `h` sobre el piso, pesada y media siguen las parábolas de T27 con aceleración `g = 4 D/s²`. En un rebote de duración `T`, `h(t) = g·t·(T − t)/2` y la cima es `g·T²/8`. El primer rebote de la pesada alcanza `1/72 D` y el de la media, `1/2 D`.

[DECISIÓN DE DISEÑO] La ligera usa una aceleración efectiva `gₗ = 2 D/s²` y un freno lineal en el aire. Estos parámetros se eligieron para la animación. [CÁLCULO] Su trayectoria cumple `h'' = −gₗ − k·h'`. Ajustar el único `k > 0` que haga llegar la primera caída desde reposo al suelo tras `20/24 s`. En cada vuelo posterior, elegir la velocidad inicial que devuelve la altura a cero al final de su tramo. Para un tramo de duración `T` esa velocidad es `gₗ·T/(1 − exp(−k·T)) − gₗ/k`. Comprobar que en cada choque la velocidad de salida es menor que la rapidez de llegada y que la primera cima supera `1/2 D`.

[CÁLCULO] Si el factor vertical es `s`, los dos radios horizontales se multiplican por `1/√s`. El centro queda a `h + s·D/2` del piso y el producto de las tres escalas vale 1.

## Examen

- **Trayectoria y contacto.** Calcular la altura esperada en un programa separado y compararla con los centros y radios usados para dibujar. Error máximo del centro ≤ 2 % de `D`. Contactos en los cuadros de la tabla y asentamiento desde el último. La superficie no atraviesa el piso dentro de una tolerancia de `10⁻⁹ D`.
- **Volumen y visibilidad.** Volumen 3D relativo dentro de `10⁻⁹` de 1. Comprobar con rayos independientes qué queda visible en los contornos y en las zonas próximas al suelo, con cero desacuerdos. Registrar también la forma del trazo y mirar los cuadros de contacto.
- **Exposición.** Verificar 120 cuadros a 24 cuadros por segundo y 60 parejas decodificadas idénticas. La hoja de espaciado muestra en cada carril las posiciones de los centros, con la misma escala y tiempo.
- **Peso a ciegas.** Hacer cinco hojas con las tres trayectorias en órdenes distintos, con el mismo color, escala, símbolos y encuadre. Identificar los carriles solo por su posición. Guardar el orden verdadero en un archivo aparte y pedir a Gemma 4, en cinco consultas independientes, que indique el orden de más pesada a más ligera. Registrar las respuestas literales y el número de órdenes completos acertados sobre cinco.

Entregables de la vuelta de producción: un MP4, la hoja de espaciado, las cinco hojas de prueba con su clave y `RESULTADO.md`.
