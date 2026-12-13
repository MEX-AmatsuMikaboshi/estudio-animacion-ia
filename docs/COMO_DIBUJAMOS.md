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

Lo que se aprendió con el baño de Astra (encargo 37, 2026-12-12) [DECISIÓN DE DISEÑO]:

14. **La tela recogida mide lo mismo que estirada.** Una cortina se comprueba siguiendo sus ondas: si no alcanza a cubrir su tubo, le falta tela en los dobleces.
15. **En el cuarto se tiene que poder caminar.** Un círculo de 60 cm debe pasar de la puerta a cada lugar que se usa.
16. **Dos líneas distintas no corren pegadas.** Si un tubo o una orilla se encima con otra línea del fondo, se mueve la pieza o la cámara.

Lo que se aprendió con el comedor de Astra (encargo 41, 2026-12-12) [DECISIÓN DE DISEÑO]:

17. **Lo que se jala de un lado de la tela se descuenta del otro.** El mantel se mide completo, orilla por orilla; la cenefa se dibuja con la tela extendida y se dobla junto con ella.
18. **El vidrio mueve las líneas largas del fondo, no rompe las cosas chicas.** Asas, tazas y orillas detrás del vidrio se dibujan enteras. Si el desvío deja escalones o rayitas, se quita ahí.
19. **Debajo del lazo, la cortina cae derecha.** Sin viento no se abre en punta ni forma un hueco redondo en la ventana. Arriba del lazo baja floja y se recoge al final.
20. **Cada doblez es una sola línea: la orilla de la tela que queda adelante.** Se calcula dónde se voltea la tela vista desde la cámara. No se saca de diferencias de profundidad entre píxeles, porque sale en puntitos. Ejemplo en [`prueba_comedor_cortinas`](../proyectos/02_trazo_natural/prueba_comedor_cortinas/RESULTADO.md).

Lo que se aprendió al juntar el catálogo de la casa (encargos 42 y 43, 2026-12-12) [DECISIÓN DE DISEÑO]:

21. **El objeto se modela también por atrás.** Va a un catálogo que lo enseña en 16 vistas. Un espejo necesita su tapa y una sábana, sus pliegues del otro lado. Si algo cuelga de un muro, la ficha lo dice.
22. **Cables, mangueras y telas se doblan en curva, nunca en pico.**
23. **Piso y bardas no se quedan vacíos.** Pocas marcas con causa que junten los objetos: una junta completa, humedad, hojas caídas. Un patio con puros blancos se siente sin terminar.
24. **Antes de quedar de canto, la línea se suelta poco a poco.** Las marcas de adentro adelgazan conforme su cara se voltea; la silueta no cambia. Así esas marcas no se apagan de golpe al girar. No arregla el brinco del contorno. La fórmula está en [`RECETA_8.md`](../proyectos/02_trazo_natural/prueba_astra_cocina/RECETA_8.md) (encargo 44).

## Límites

- La línea no tiembla cuando el objeto gira: se midió en 45 objetos, con 72 cuadros por vuelta ([`PRUEBA_VUELTA.md`](../proyectos/02_trazo_natural/catalogo_casa/PRUEBA_VUELTA.md)). Lo plano sí se apaga de un cuadro a otro cuando queda de canto, y la tela gana y pierde líneas. La regla 24 suaviza las marcas chicas, pero en el ropero, el librero y la alacena el peor brinco casi no bajó, porque lo hace el contorno (encargo 45). Eso y las telas se resuelven antes de animar. Falta también probar la cámara moviéndose dentro de un cuarto.
- El catálogo anterior no se borra. Cada objeto se cambia cuando el usuario aprueba su versión nueva.
