# Cómo dibujamos (regla vigente desde el 2026-12-11)

Es la forma de dibujar que más le ha gustado al usuario: "es un cambio abismal" (H-021). Sale de la prueba de GPT-6.3 Astra en [`prueba_astra_objetos`](../proyectos/02_trazo_natural/prueba_astra_objetos/RESULTADO.md). Vale para objetos nuevos y para rehacer los del catálogo.

## Qué cambió

| | Antes | Ahora |
|---|---|---|
| Modelo 3D | Pocas cajas lisas | Las piezas reales del mueble: postes, travesaños, empaque, bisagra, dobladillo |
| Telas | Bloques con esquinas redondas | Superficies que cuelgan, se hunden y se juntan en las esquinas |
| Línea | La red «mano» o la tinta digital sobre las aristas | Una pluma programada: contorno firme, líneas interiores más finas, puntas que se adelgazan |
| Detalle | El mismo en todos lados | Donde explica algo; lo demás descansa |
| Imperfección | Temblor al azar | Con causa: peso, uso, material o armado |
| Revisión | Pasar mediciones | Mirar el dibujo grande, anotar lo falso y corregir, por lo menos dos veces |

## Con qué se dibuja (para no confundirse)

- **No hay generador de imágenes.** Todo sale de código que escribe el agente.
- **No se usa la red «mano»** (`mano_v15_c3.pt`) ni el director. Es otro camino.
- El **contorno** lo calcula el programa a partir del modelo 3D: busca dónde termina una pieza y empieza otra.
- Las **líneas de adentro** (pliegues, vetas, costuras) sí las decide el agente una por una, sobre la superficie del objeto. Por eso se quedan en su lugar al girar la cámara.

## Pasos

1. **Mirar de 2 a 3 referencias** legales del objeto real. No se calca nada.
2. **Escribir antes de dibujar:** cómo está armado, qué lo hace reconocible, dónde pesa, dónde se usa y qué líneas no se van a poner.
3. **Modelar las piezas** siguiendo el peso hasta el piso.
4. **Dibujar en tres ángulos** con el mismo modelo.
5. **Verlo a tamaño completo, anotar lo que se ve falso y corregir.** Mínimo dos vueltas. Se guardan las versiones.
6. **Ponerlo en un cuarto** con otros objetos, para ver si son del mismo mundo.
7. **Decide el usuario.**

## Reglas

Las seis de la [receta](../proyectos/02_trazo_natural/prueba_astra_objetos/RECETA.md), que son [DECISIÓN DE DISEÑO] sacada de cuatro objetos:

1. Dibujar primero cómo se sostiene.
2. Dar a cada material su propia curva.
3. Probar las partes que se tocan.
4. Elegir una huella de uso que tenga una causa.
5. Decidir dónde termina la tinta.
6. Revisar en tres tamaños: lámina, tamaño completo y cuarto.

Lo que agregó el usuario al ver la recámara (2026-12-11):

7. **Si hay que explicar qué es, está mal dibujado.** Pasó con el tinaco tras la ventana y con las rayas de apoyo junto a las patas del buró.
8. **El fondo también se vive.** Un piso de cuadros exactos se ve demasiado perfecto.

Lo que se aprendió con la sala de Claude (encargos 34 y 35, 2026-12-11) [DECISIÓN DE DISEÑO]:

9. **La línea nunca se corta en guiones.** El contorno sale de qué pieza está adelante. Las líneas de adentro se separan de 3 a 5 mm de la superficie, hacia afuera; si no, en las curvas se esconden a ratos detrás de su propia tela.
10. **Lo secundario no pesa más que lo principal.** Muchos detalles chicos juntos, como los cortes de las hojas de una planta, forman una mancha negra que jala la vista. Ahí va menos línea y más fina.
11. **Dos piezas iguales no son clones.** Cojines, puertas o cajones del mismo mueble llevan cada uno su diferencia, con causa.
12. **La cámara no se abre de más.** Si los muebles de la orilla se ven estirados, la cámara se aleja o se cierra el encuadre.
13. **Si una falla se puede arreglar, se arregla antes de escribirla en el informe.**

## Límites

- Solo se ha probado con muebles y telas, en dibujo fijo. Falta comprobar que la línea no brinque al mover la cámara.
- El catálogo anterior no se borra. Cada objeto se cambia cuando el usuario aprueba su versión nueva.
