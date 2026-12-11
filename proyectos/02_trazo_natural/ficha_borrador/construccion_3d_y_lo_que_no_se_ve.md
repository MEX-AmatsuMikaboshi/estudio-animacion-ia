---
id: trazo.construccion_3d
titulo: Construcción en 3D y lo que no se ve
tipo: procedimiento
etapa: diseno
roles: [dibujante, revisor, director]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: sb.perspectiva
  - se_relaciona_con: trazo.mano_natural
  - se_relaciona_con: cabeza.giro_maniqui_3d
etiquetas: [figuras, perspectiva, contorno, oclusión, calcomanías]
fuentes: [Robertson y Bertling ISBN 978-1-933492-73-5, Irshad Karim Drawabox reto de 250 cajas, "Gryaditskaya et al. DOI 10.1145/3355089.3356533", "Baillargeon et al. DOI 10.1016/0010-0277(85)90008-3", T20, T21, T23, T24, T11]
---

# Construcción en 3D y lo que no se ve

**Gira la construcción y vuelve a dibujar la vista.** Arma el objeto con volúmenes sencillos. Al girarlo o mover la cámara, proyecta esos volúmenes para obtener las guías de ese ángulo [CÁLCULO]. La mano dibuja la vista a partir de esas guías. [MEDIDO] Una caja y una pirámide bastaron para probar una casita en 24 vistas. [Robertson y Bertling, *How to Draw*, ISBN 978-1-933492-73-5](https://designstudiopress.com/products/how-to-draw) · [T18, prueba de vistas nuevas](../nivel_4_3d/vistas_nuevas/RESULTADO.md).

## De la construcción al contorno

1. **Arma cada pieza en el espacio.** Ponle nombre, tamaño, posición y giro. Guarda con qué otras piezas se une. Calcula desde la misma cámara ejes, silueta y aristas. Un cilindro inclinado conserva su forma en el espacio y el borde circular cambia de abertura en la hoja. [CÁLCULO] [Guía de perspectiva del estudio](../../../conocimiento/02_storyboard/perspectiva_basica.md) · [Guion del director](../director/GUION.md) · [T17, prueba de cilindro, cono y pirámide](../nivel_4_3d/solidos/RESULTADO.md).
2. **Dibuja primero las guías suaves y después el contorno firme.** En el boceto, completa la caja por detrás para comprobar el tamaño de la cara lejana y adónde van sus aristas. Pinta las líneas traseras tenues y delgadas en modo construcción. En el dibujo final, usa tinta firme en los contornos y aristas que quedan a la vista. [DECISIÓN DE DISEÑO] [Drawabox, reto de 250 cajas, 05:05](https://www.youtube.com/watch?v=86g7QL7gOWg&t=305s) · [OpenSketch, artículo, §3.2](https://repo-sam.inria.fr/d3/OpenSketch/Gryaditskaya_OpenSketch_AuthorsVersion.pdf#page=4) · [T17, aristas ocultas](../nivel_4_3d/solidos/RESULTADO.md).
3. **Reserva los repasos para tramos útiles.** En contornos largos y aislados, un repaso breve y suave permite conservar el gesto. Evita agregar peso donde ya coinciden dos aristas. [MEDIDO] T23 detectó solapamiento compatible con un repaso en el 43,2 % de los trazos de contorno de los bocetos profesionales de presentación de OpenSketch. La separación mediana fue el 0,137 % del tamaño del boceto. El método puede contar aristas cercanas como repasos. [DECISIÓN DE DISEÑO] En el ensayo de tinta final, el planeador acotó el traslape de empalme a 2 px y usó un tope del 8 % de repasos respecto de los trazos base y el 55 % de la presión del trazo original. [MEDIDO] En 72 vistas iguales de la taza, el balón y el libro, pasaron de 312 a 208 repasos y de 34 771 a 23 696 píxeles oscuros a más de 2 px de la guía. El tope corresponde a este ensayo. [T23, medición humana y comparación](../nivel_4_3d/contorno_limpio/RESULTADO.md).
4. **Afina la punta secundaria en una unión cargada.** Conserva el peso de la línea que sigue de largo y reduce gradualmente el ancho de la que llega o sale. [MEDIDO] En 1 676 puntas profesionales detectadas en OpenSketch, 721 se pasaron del cruce estimado, 721 se quedaron cortas y 234 llegaron al margen de 0,1 % del tamaño del dibujo. El pincel opcional del estudio se inspiró en la caída de presión de esas puntas. En T11, la carga de las uniones bajó un 14,09 % en el libro, un 14,02 % en la silla y un 10,33 % en el carrito con el borde secundario más tenue. El movimiento conservó su puntuación. Algunos aros de las ruedas aún dejan arcos dobles y aumentaron los cortes sin tinta oscura. Comprueba de cerca tanto la mancha como la continuidad. [T11, datos y hoja comparativa](../nivel_4_3d/uniones/RESULTADO.md).

## Lo que se oculta sigue en el objeto

La permanencia del objeto es la idea de que un objeto sigue existiendo cuando queda fuera de la vista. En el director se aplica manteniendo guardadas las piezas, sus posiciones y sus marcas durante todo el giro. Baillargeon, Spelke y Wasserman estudiaron esa expectativa con una caja tras una pantalla. Guardar la escena es una [DECISIÓN DE DISEÑO] del director. [Baillargeon et al., 1985, resumen y experimento 1](https://labs.psychology.illinois.edu/infantlab/articles.old/baillargeon_spelke_wasserman1985.pdf.pdf) · [T20, propuesta de calcomanías](../../../investigacion/14_trazo_natural/permanencia/propuesta_director.md).

1. **Fija la marca a su superficie.** En una cara plana, guarda el nombre de la pieza y la cara, y cada punto como una posición medida a lo ancho y a lo alto de esa cara. Haz que la mano dibuje la marca una vez y guarde el trazo. En cada cuadro, gira esos puntos con la pieza y proyéctalos con la cámara actual. Si la pieza y la cámara vuelven a la misma posición y orientación, los puntos vuelven al mismo lugar de la hoja. [DECISIÓN DE DISEÑO] [CÁLCULO] [T21, guion y convención de coordenadas](../nivel_4_3d/lo_que_no_se_ve/GUION_V2.md).
2. **Calcula qué se ve en cada cuadro.** Comprueba primero si la cara mira hacia la cámara. Si mira hacia ella, sigue el camino desde la cámara a cada tramo de la marca. Cuando una superficie está más cerca en ese camino, recorta el fragmento tapado. Comprueba el ancho de la tinta y los puntos intermedios. Así pueden verse las dos puntas de una línea mientras su centro queda detrás. [CÁLCULO] [T21, criterio de recorte](../nivel_4_3d/lo_que_no_se_ve/criterio.md) · [T24, comprobación de profundidad](../nivel_4_3d/escena_permanencia/profundidad.py).
3. **Comprueba el regreso y el movimiento.** Repite la posición de cámara y objeto y compara dónde caen los mismos puntos. Si el objeto se mueve detrás de otro, verifica el lado y el cuadro en que reaparece con otro cálculo de visibilidad. [DECISIÓN DE DISEÑO] [T21, criterio de retorno](../nivel_4_3d/lo_que_no_se_ve/criterio.md) · [T24, criterio de la escena](../nivel_4_3d/escena_permanencia/criterio.md).

![La marca del cubo en giros y durante un tapado parcial](../nivel_4_3d/lo_que_no_se_ve/tira.png)

- **T21, marca del cubo.** [MEDIDO] En 199 cuadros hubo acuerdo en 72 765 muestras de la marca. El mayor error al repetir el ángulo fue 2,4 × 10⁻¹⁴ % del lado proyectado. En cinco cuadros del ensayo con dos cubos quedaron visibles los dos extremos de un trazo con su centro tapado. [T21, resultado y recorte de cerca](../nivel_4_3d/lo_que_no_se_ve/RESULTADO.md).
- **T24, pelota detrás de una caja.** [MEDIDO] Con cámara fija, la pelota estuvo totalmente tapada de los cuadros 29 a 53 y reapareció en el 54. Con cámara orbital reapareció a la derecha en el 43 y el 90. Las dos comprobaciones coincidieron en 7 115 334 consultas de las tres escenas, incluida la vuelta de la mesa con el libro y la taza. Los cuadros se cuentan desde el 0. [T24, resultado, tiras y videos](../nivel_4_3d/escena_permanencia/RESULTADO.md).

## Para el agente

- SI te piden una vista nueva ENTONCES proyecta la misma construcción desde el ángulo pedido y vuelve a trazar sus guías visibles. [CÁLCULO] [T18, vistas nuevas](../nivel_4_3d/vistas_nuevas/RESULTADO.md).
- SI una arista está detrás ENTONCES usa tinta tenue en modo construcción u omítela en el contorno final. [DECISIÓN DE DISEÑO] [T17, aristas traseras](../nivel_4_3d/solidos/RESULTADO.md).
- SI una marca desaparece y vuelve ENTONCES comprueba la cara de anclaje y el recorte por profundidad. [CÁLCULO] [T21, datos y control de orientación](../nivel_4_3d/lo_que_no_se_ve/RESULTADO.md).
- SI dos líneas cercanas forman una mancha ENTONCES prueba un repaso menos o una punta secundaria más fina y compara con la misma cámara y semilla. [MEDIDO] [T23, contorno limpio](../nivel_4_3d/contorno_limpio/RESULTADO.md) · [T11, uniones](../nivel_4_3d/uniones/RESULTADO.md).

## Pendiente de verificar

- Cuánto afinado y cuánto contraste entre guía y contorno prefiere el usuario para la tinta final [SIN VERIFICAR] [DATO NO VERIFICADO]. T11 mide la reducción de carga y muestra el costo visual en las ruedas. [T11, ampliación lateral](../nivel_4_3d/uniones/ruedas_de_costado.png).
- El parecido visual con un boceto humano sigue abierto. En T17, la forma, la perspectiva y la medida de naturalidad pasaron sus pruebas, con 84,2 % en el juez frente al máximo del 60 %. En T21 y T24, juez y revisión externa quedaron NO EJECUTADOS. [MEDIDO] [T17, examen](../nivel_4_3d/solidos/RESULTADO.md) · [T21, alcance](../nivel_4_3d/lo_que_no_se_ve/RESULTADO.md) · [T24, alcance](../nivel_4_3d/escena_permanencia/RESULTADO.md).
