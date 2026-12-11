# T20 · Una calcomanía que gira con el cubo

**[DECISIÓN DE DISEÑO]** Para T21, agregar una lista opcional `calcomanias` al guion de una copia de `trazo_director.py`. Cada entrada indica el nombre de la pieza, el nombre estable de su cara, la posición y dimensiones de la marca en esa cara, y sus trazos. Los dos ojos y la boca de la marca solicitada se guardan como tres trazos independientes. El guion mantiene la marca durante todo el giro, incluso en los cuadros donde queda completamente oculta.

## Cómo fijar el dibujo a la cara

**[CÁLCULO]** Cada cara tiene un centro `P0`, dos direcciones locales `U` y `V` para medir sobre ella, y una normal `N` que sale hacia afuera. Definir derecha y arriba mirando la cara desde afuera. Para una posición `(u, v)` medida desde el centro y normalizada por el ancho `a` y alto `b` de la cara, el punto local del trazo es `P = P0 + u·a·U + v·b·V`. Con esta convención los bordes van de `−0,5` a `+0,5` en cada coordenada. La pieza lleva `P` y `N` al mismo sistema de la cámara que usa su contorno. Usar el centro y las dimensiones que ya calcula el director. Guardar una marca asimétrica en una prueba auxiliar ayuda a detectar una inversión de izquierda y derecha.

**[DECISIÓN DE DISEÑO]** La mano humaniza los tres trazos completos sobre la cara, con una semilla fija para cada uno. Se guardan sus puntos locales, presión y orden. En cada cuadro se vuelve a proyectar ese dibujo y a calcular cuánto se ve. Esto conserva los rasgos y la irregularidad del trazo al reaparecer, incluso tras un tapado parcial. La mano sigue dibujando el cubo cuadro por cuadro con las guías de T18. Una alternativa es volver a pasar la marca por la mano en cada vista. Habría que mantener la variación anclada en la cara, porque los cambios de longitud al recortar un trazo pueden hacer que cambie el dibujo al reaparecer.

## Cuándo va firme, tenue o se omite

1. **[CÁLCULO] Orientación.** Con `P0` y `N` en el sistema de la cámara, calcular `N · (C − P0)`, donde `C` es la posición de la cámara. Un resultado positivo significa que la cara mira hacia la cámara. Uno negativo indica una cara de espaldas. A cero, la cara está de canto y su área proyectada es cero.
2. **[CÁLCULO] Tapado.** Para cada punto del trazo, comprobar si un rayo desde `C` atraviesa otra pieza antes de llegar al punto. Puede reutilizarse `tapados()` del director. Dividir el trazo donde cambia la visibilidad, como hace el director con las aristas. Probar también puntos intermedios para detectar una pieza que tape la mitad aunque los dos extremos se vean. Para T21, muestrear con un paso no mayor de un píxel en el papel y afinar los cortes. Registrar ese paso en el criterio y fijar un máximo de muestras acorde al lienzo.
3. **[DECISIÓN DE DISEÑO] Tinta.** La parte de frente que queda libre va firme. La parte de espaldas o tapada se omite en modo normal. En modo construcción puede ir tenue y delgada, antes de la tinta firme, como las aristas de atrás de T18. Omitir la marca cuando su cara queda de canto dentro de la tolerancia numérica definida para el examen.

En una unión de dos tramos, recortar también la tinta que sobresaldría por el grosor del pincel. **[DECISIÓN DE DISEÑO]** Para la prueba de dos cubos, pintar la marca en una capa de trabajo y recortar esa capa con una máscara de la parte de la cara que queda libre. Así el resto de un trazo humanizado no invade el cubo que está delante.

## Cómo comprobar T21

| Prueba | Qué tiene que pasar |
|---|---|
| Giro completo y nueva vuelta subiendo la cámara | La marca aparece de frente, se estrecha con la perspectiva y desaparece al quedar de espaldas. Al repetir la misma cámara, los puntos vuelven a su posición con error ≤ 1 % del lado proyectado del cubo. Comparar los puntos homólogos de los tres trazos, incluyendo los extremos. |
| Dos cubos y tapado parcial | Se ven los fragmentos de la marca que quedan libres. Comprobar al menos un cuadro totalmente libre, uno con el centro del trazo interrumpido y uno totalmente tapado. |
| Modo normal y modo construcción | El modo normal no emite tinta de la marca detrás de un cubo. En construcción, lo oculto va tenue y la marca visible queda firme. |
| Comprobación independiente | Probar el frente con la normal calculada a partir de tres esquinas de la cara y comprobar el tapado por pasos dentro del otro cubo, usando `adentro()` de `director/revisar_tapado.py`. Comparar además la capa de tinta con una máscara de las caras proyectadas a distintas profundidades para detectar fugas debidas al grosor del pincel. |

**[DECISIÓN DE DISEÑO]** Fijar `criterio.md` de T21 antes de dibujar. Guardar por cuadro el estado de frente o de espaldas, la longitud visible, el error al volver y los casos de desacuerdo. Entregar una tira que muestre ambos tipos de tapado, junto con el GIF y el MP4. Esta propuesta queda **NO EJECUTADA** hasta T21. Referencias de investigación en [fuentes.md](fuentes.md).
