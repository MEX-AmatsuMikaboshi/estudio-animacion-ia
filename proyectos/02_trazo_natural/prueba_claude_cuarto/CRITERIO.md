# Criterio (encargo 38), escrito antes de dibujar

## Qué hace Astra en la recámara que yo no hago en la cocina

Miré `recamara_1.png` y `recamara_2.png` a tamaño completo junto a mis `cocina_1.png` y `cocina_2.png`, y leí `recamara.py`, `carpinteria.py`, `rincon.py` y su `tinta.py`.

1. **Carpintería de verdad.** Cada mueble suyo está hecho de las piezas que tiene uno real: postes que se afinan hacia el piso, travesaños, tableros metidos en un marco, una cornisa de dos escalones, un faldón recortado en curva y tornillos en los postes. Los míos son cajas lisas con una jaladera. La alacena es una caja blanca grande.
2. **Curvas en todo lo que no es caja.** La cabecera es un arco, el faldón del ropero ondula, los tableros tienen la parte de arriba en arco y el espejo es ovalado. Mis muebles son todos rectos, y donde hay curva (la tapa de la olla, el hombro del garrafón) se ven los pedazos rectos. Su `torno(..., suave=True)` interpola el perfil para evitarlo.
3. **Cómo reparte el detalle.** Cada tabla grande lleva una o dos marcas cortas de veta (`veta`), un nudo de madera (`grano`) o un tornillo, nunca las mismas en dos tablas. Ninguna superficie grande queda vacía y ninguna se llena. En mi cocina, la pared, las puertas y la alacena están vacías y el detalle se junta en la estufa y la tarja.
4. **La tela se modela como tela.** La cobija se calcula desde el paño extendido: lo que pasa del canto del colchón primero da la vuelta y luego cae, y en la esquina se abre en abanico. La vuelta de arriba es una pieza aparte, para que su orilla salga sola. Los pliegues son líneas que van sobre la tela, 3 mm hacia afuera, y nunca quedan sueltas. Mi mantel se calculó con una regla de caja y los dobleces de las esquinas iban por fuera de la tela: por eso quedaban rayas en el aire.
5. **La presión de la pluma cambia con el material.** La madera tiene un trazo parejo, la tela carga y suelta, el barro se engruesa y el vidrio se afina. Yo usaba la misma presión para todo.
6. **Huellas con causa y sin explicación.** Las pantuflas en el tapete, los lentes en el buró y los libros abajo. Todo se entiende sin rótulo. Mi tortillero, mi salero y mi esponja necesitaban que alguien los explicara.

## Qué me llevo (todo copiado a esta carpeta)

- Su `tinta.py`: materiales y perfil suave. Lo junto con mi cámara dentro del cuarto. Agrego algo nuevo: en la tela sale línea también cuando un doblez tapa otra parte de la misma tela (salto de más de 3 cm), con lo que el doblez se ve sin tener que partir la cobija en piezas.
- La forma de calcular la tela desde el paño extendido (vuelta y caída) para el mantel y la cama.
- Una veta o un nudo por tabla, distintos entre sí; tableros con marco en las puertas.

## Parte 1: la cocina, qué voy a cambiar

1. **Mantel.** Será de tela de algodón, no de hule. Se calcula desde el paño extendido: arriba queda plano, en el canto da una vuelta redonda y luego cae. En cada esquina el sobrante cuelga como punta, con dos o tres pliegues que se abren en abanico. Los pliegues van sobre la tela, y la línea del doblez sale de la tela misma. Se quitan las rayas sueltas.
2. **Curvas.** La tapa de la olla, el garrafón, el comal, los platos y las demás piezas torneadas, con perfil suave y 96 lados o más. El garrafón se rehace con un perfil liso del cuerpo al cuello.
3. **Azulejo.** Piezas enteras de 15 cm, siete de ancho por cuatro de alto, con remate en los cuatro lados. Ninguna línea sin orilla.
4. **Puertas.** La alacena y el mueble de la tarja llevan puertas de tablero: un marco de cuatro piezas y un tablero metido, con veta. La puerta derecha de la alacena queda abierta a 35°: se ven la repisa y los frascos. La puerta vencida de la tarja baja más y abre más, para que la luz chueca se note.
5. **Tortillero, salero y esponja.** El tortillero se cambia por un chiquihuite (canasta tejida) con una servilleta de tela cuyas puntas cuelgan por fuera. El salero lleva tapa con agujeros, y va con su pimentero. La esponja lleva dos capas (la espuma y la fibra verde) y al lado la botella de jabón de trastes.
6. **Loseta cuarteada.** Una sola grieta limpia que cruza la loseta de orilla a orilla, con una rama corta, y la esquina despostillada con su pedazo faltante cerrado.
7. **Pared vacía de la derecha (regla de superficies vacías).** Le pongo un apagador junto a la puerta y unos utensilios colgados (espumadera y cucharón) de clavos junto a la estufa.

Lo que no voy a poner: rótulos, marcas, texto legible fuera de la lista del refri, ni sombras ni grises.

## Parte 2: el cuarto del hijo (escrito antes de dibujarlo)

**Referencias que solo se miran, sin calcar.**
- Spiral Atlas, *Visual Novel House Backgrounds*, "single bedroom", con licencia CC BY 3.0 (https://opengameart.org/content/visual-novel-house-backgrounds). Ya está en `investigacion/17_referencias_anime/libres/spiral_atlas/single bedroom.jpg`, ficha L0018 de `fuentes_libres.csv`. De ella tomo cómo se arma: cama individual con cabecera de barrotes y piecera baja, el edredón echado hacia los pies y cayendo de lado, un librero chico de cubos bajo la ventana y el escritorio contra la pared. No copio su póster ni su peluche, que son personajes.
- La recámara de Astra (`prueba_astra_recamara/`), por la carpintería y la tela.
- Las medidas [SIN VERIFICAR] son de uso común: colchón individual de 90 × 190 cm y 20 cm de alto; escritorio infantil de 72 cm de alto; balón de futbol número 4, de unos 20 cm. Las marco así porque no tengo la ficha.

**Quién vive aquí.** Un niño de primaria. Esta mañana se levantó tarde: aventó la cobija hacia los pies y hacia la salida, y la almohada quedó chueca contra la cabecera. La tarea de anoche quedó a medias en el escritorio. El cuaderno de la sala es suyo: en el escritorio hay otro igual (el mismo modelo), con la página a medio escribir, el lápiz encima y virutas del sacapuntas. La silla quedó jalada y girada hacia la puerta. La mochila está en el piso, recargada en la pata del escritorio, con el cierre abierto y un cuaderno asomándose. El balón se quedó atorado entre la piecera y la pared, donde paró de rodar. El carrito está en el piso junto a la cama, donde jugaba antes de dormir. El trompo está encima del librero con su cordón suelto. *(Cambió al revisar: arriba del librero no se entendía y quedó tirado en el piso; ver REVISION.md.)*

**Cómo está armada cada pieza.**
- **Cama.** Pino: cuatro postes, cabecera con travesaño arriba y siete barrotes, y piecera de tablero con remate. Los largueros van atornillados a los postes, con tapones. El colchón tiene el canto redondo y su ribete. La sábana bajera está estirada, pero una esquina del lado de los pies se zafó y deja ver el colchón. En la sábana queda el hueco del cuerpo, con arrugas que salen de él. La cobija se calcula desde el paño extendido: se dobla en diagonal hacia los pies, con un rollo en el doblez, y lo que pasa del colchón cae por el lado de la salida y se junta en el piso. La almohada está aplastada en medio y con una punta levantada contra los barrotes. Desgaste con causa: rayones de zapato abajo de la piecera, porque se sube por ahí.
- **Escritorio.** Cubierta de tabla, faldón, un cajón con jaladera de botón y patas que se afinan. Encima, la tarea, el lápiz, la goma y el sacapuntas, el estuche de lápices abierto y una lámpara de brazo.
- **Silla.** De madera, del mismo juego del escritorio: respaldo de dos travesaños y asiento de tabla.
- **Mochila.** Cuerpo de lona con fondo reforzado, bolsa de enfrente, dos cierres con jaladores, asa y tirantes acolchados que caen al piso por su peso. Se hunde arriba porque va medio vacía.
- **Librero chico.** Dos costados, tres entrepaños, zoclo y respaldo. Libros de alturas distintas, unos acostados y otros recargados, y una caja de cartón con colores.
- **Juguetes.** El balón lleva sus costuras de pentágonos y hexágonos (sin marca). El carrito es una camioneta de lámina con ruedas. El trompo es de madera, con su punta de metal y el cordón.

**Qué líneas no se ponen.** No hay sombras, rellenos ni textos legibles. La veta va en una o dos tablas por mueble, distinta en cada una. En la duela del piso no dibujo cada junta completa: dejo tramos, como Astra.

**Cuarto.** Pared del fondo con la ventana y su cortina, pared izquierda con la cama, pared derecha con el escritorio y la puerta. Piso de duela. Arriba del escritorio, el horario de clases y un dibujo del niño (una casa, un árbol y el sol) pegado con cinta. Contacto y apagador. Dos cámaras con el ojo a 1.45 m, de pie en la puerta y en la esquina de la cama, con el mismo modelo.
