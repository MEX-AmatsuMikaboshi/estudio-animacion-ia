# T20 · Lo que no se ve pero sigue ahí

Una marca pintada en una cara del cubo se mueve con esa cara. Al girar el cubo, la marca primero se estrecha, luego queda oculta y vuelve a aparecer cuando la cara vuelve a mirar hacia la cámara. Si otra pieza se pone delante, puede tapar solo una parte del dibujo. Podemos resolver ambos casos con la misma construcción 3D. [CÁLCULO]

## Cómo se estudia en las personas

- **Permanencia del objeto.** Es entender que la caja sigue detrás de una pantalla. Piaget estudió cómo se desarrolla esa idea. Baillargeon y sus colegas midieron el tiempo de mirada, una respuesta distinta a buscar la caja con la mano. Los bebés de su estudio miraron más cuando la pantalla parecía atravesar el lugar de la caja. [Piaget, capítulo 1](https://www.routledge.com/The-Construction-Of-Reality-In-The-Child/Piaget/p/book/9781315009650) y [Baillargeon, Spelke y Wasserman](https://doi.org/10.1016/0010-0277(85)90008-3).
- **Rotación mental.** Es imaginar la misma figura cambiando de orientación. Shepard y Metzler observaron que al aumentar el ángulo entre dos figuras de bloques también aumentaba el tiempo para reconocer si eran la misma. [Shepard y Metzler](https://doi.org/10.1126/science.171.3972.701).
- **Memoria de trabajo visoespacial.** Es mantener y manejar durante un rato información como «la marca estaba hacia el lado izquierdo de esa cara». En el modelo de Baddeley, esa información tiene un lugar dentro de la memoria de trabajo. El ejemplo del cubo aplica la idea al estudio. [Baddeley](https://doi.org/10.1126/science.1736359).

## Cómo lo resuelven quienes dibujan

**Dibujar a través** es completar el volumen, incluidas las esquinas del otro lado, como ejercicio de construcción. Drawabox lo usa para revisar la relación entre la cara que se ve y la que queda atrás. Robertson y Bertling enseñan perspectiva para construir objetos imaginados. Loomis aplica la construcción con volúmenes y ejes a los giros de la cabeza. En nuestro boceto las líneas de atrás pueden quedar tenues para ayudar a entender el volumen. [Drawabox](https://drawabox.com/r/artfundamentals/post/2xiqdt), [Robertson y Bertling](https://designstudiopress.com/products/how-to-draw) y [Loomis](https://www.penguinrandomhouse.com/books/209826/drawing-the-head-and-hands-by-andrew-loomis/).

Una **hoja de giro** (*turnaround*) reúne vistas del mismo diseño. Una **hoja de modelo** (*model sheet*) también puede guardar notas de proporciones, construcción o poses. Esto permite que alguien que trabaje la vista de atrás sepa qué detalle pertenece ahí. Aplicado al cubo, basta etiquetar sus caras y fijar la posición de la marca con respecto a sus bordes. [Guía de Disney, lección 4](https://impact.disney.com/app/uploads/2022/01/Jungle-Book-Educators-Guide.pdf#page=42).

En tres cuartos, Dodson pide observar qué parte del ojo más lejano queda detrás del puente de la nariz. [Ejercicio 1-D y texto previo de Dodson](https://openlab.citytech.cuny.edu/woolley-comd1103fa17/files/2017/09/CH-1-the-drawing-process.pdf#page=7).

**[CÁLCULO]** Si el volumen de delante tapa todos los puntos del ojo lejano, desaparece su último segmento visible. El ángulo depende de la forma y de la cámara.

## Cómo lo calcula una computadora

**[CÁLCULO]** La escena guarda las piezas, sus dimensiones y lo que va pegado a ellas. La cámara cambia qué parte de la escena se proyecta. Una cara de cubo se ve de frente cuando su normal, la flecha que sale hacia afuera, apunta hacia el ojo de la cámara. Si apunta hacia la cámara, todavía puede haber otra pieza más cerca en esa misma dirección. El director de T18 ya comprobó esa segunda condición con rayos.

**[CÁLCULO]** Una calcomanía o *decal* guarda cada punto a cierta distancia de dos bordes de su cara. La misma transformación gira la cara y los puntos. La perspectiva los estrecha según el ángulo. El recorte conserva lo que el ojo puede alcanzar desde la cámara. El cálculo se repite en cada cuadro, mientras las coordenadas de la marca sobre el cubo se conservan. [Resultado del director en T18](../../../proyectos/02_trazo_natural/nivel_4_3d/vistas_nuevas/RESULTADO.md).

Los generadores de video pueden producir un regreso con un objeto cambiado aun cuando reciben el recorrido de la cámara. MemoBench prueba justamente retornos tras dejar de ver un objeto. En otra comparación, guardar un mapa 3D ayudó a que volvieran elementos como una mesa y un cuadro. PERSIST conserva un estado 3D durante el video, con límites de alcance y degradación documentados por sus autores. [MemoBench](https://arxiv.org/abs/2606.27537), [Learning 3D Persistent Embodied World Models](https://arxiv.org/abs/2505.05495) y [Beyond Pixel Histories](https://arxiv.org/abs/2603.03482).

**[DECISIÓN DE DISEÑO]** En el cubo conocemos de antemano su forma y los trazos de la marca. Podemos guardar ese dibujo explícitamente en la cara y usar la mano del estudio para darle su irregularidad. La [propuesta para T21](propuesta_director.md) describe cómo probarlo.
