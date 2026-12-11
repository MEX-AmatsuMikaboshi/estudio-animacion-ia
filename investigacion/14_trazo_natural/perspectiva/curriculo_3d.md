# Currículo para dibujar en 3D sobre el papel (T13)

Claude, 2026-11-28 16:25. Es una propuesta para el usuario: nada está aprobado. Cada ejercicio lleva su fuente, [MEDIDO] (de `habitos_opensketch.md`), [DECISIÓN DE DISEÑO] o [SIN VERIFICAR].

## Fuentes

| Id | Fuente | Verificación | Qué se usa |
|---|---|---|---|
| P1 | **Drawabox** (Irshad Karim, "Uncomfortable"), curso gratuito en línea. Lección 1: *Lines, Ellipses and Boxes*. https://drawabox.com/lesson/1 | Título de la lección y ejercicios verificados el 2026-11-28 en las páginas de la lección y en revisiones de la comunidad. El autor no se comprobó en esta vuelta: [SIN VERIFICAR] | Ejercicios: líneas superpuestas, líneas y planos con *ghosting*, tablas de elipses, elipses en planos, embudos, perspectiva trazada (*plotted*), perspectiva a ojo (*rough*), cajas giradas y cajas en perspectiva orgánica. Después viene el reto de las 250 cajas, que "se apoya en las cajas giradas y orgánicas" ([lección 1, paso 12](https://drawabox.com/lesson/1/12/step1)). |
| P2 | Drawabox, método de *ghosting*: lección 1, ejercicio *Ghosted Lines* y sus preguntas frecuentes (https://drawabox.com/lesson/1) | Visto en el resumen de la búsqueda del 2026-11-28; la página exacta de cada frase no se abrió: [SIN VERIFICAR] la cita literal | Cada trazo estructural se hace en pasos: planear, ensayar el movimiento en el aire y ejecutar de un tirón. "Usarlo en todos los trazos estructurales del curso." |
| P3 | Drawabox, revisiones de asistentes: dibujar a través de cada elipse **2 o 3 veces** ([ejemplo](https://drawabox.com/community/submission/FLLYB2NI)) y no dibujar desde la muñeca (otra revisión de la lección 1; enlace exacto no anotado) | Son revisiones de la comunidad, no texto de la lección: [SIN VERIFICAR] como regla oficial | Elipses en varias vueltas; trazo largo de brazo. |
| P4 | Scott Robertson con Thomas Bertling, *How to Draw: Drawing and Sketching Objects and Environments from Your Imagination*. Design Studio Press, 2013, 208 págs. ISBN 978-1-933492-73-5 (tapa dura: 978-1-933492-75-9) | ISBN verificado el 2026-11-28 en varias librerías ([Bookshop](https://bookshop.org/p/books/how-to-draw-drawing-and-sketching-objects-and-environments-from-your-imagination-scott-robertson/b9003d11b59992da)) | Descripción del editor: los primeros capítulos enseñan a trazar rejillas de perspectiva y elipses precisas, que después son la base de formas más complejas. Capítulos y páginas exactas: [SIN VERIFICAR]. |
| P5 | Andrew Loomis, *Drawing the Head and Hands*. Titan Books, 2011 (facsímil del original de 1956), ISBN 978-0-85768-097-6 | ISBN verificado el 2026-11-28 ([Bookshop](https://bookshop.org/p/books/drawing-the-head-and-hands-andrew-loomis/122dac6da4c7e909)) | La cabeza parte de una pelota con cortes a los lados y una cruz. Ya está en la biblioteca: `conocimiento/04_cabeza_expresion/loomis_anime_frente.md` (fuentes L1–4, L18–19) y `atari_cabeza.md`. |
| P6 | OpenSketch (Gryaditskaya et al., ACM ToG 2019): https://repo-sam.inria.fr/d3/OpenSketch/ | Medido por nosotros | Orden, velocidad, presión, sobrepaso y vueltas de los diseñadores: `habitos_opensketch.md`. |
| B1 | Biblioteca: `conocimiento/02_storyboard/perspectiva_basica.md` (horizonte, 1, 2 y 3 puntos de fuga) y `primitivas.md` (caja, horizonte, punto de fuga) | Son fichas en borrador, escritas sin fuentes (regla 1 del estudio) | Vocabulario y parámetros (`horizonte_y`, `pf`). |
| B2 | Biblioteca: `conocimiento/04_cabeza_expresion/giro_con_maniqui_3d.md` (aprobada por el usuario el 2026-11-21) | Aprobada | "Girar la construcción, no el dibujo." |

## Los ejercicios, en orden

Cada nivel se aprueba con el examen de su tarea (T15–T19). En todos, la **forma** sale del cálculo (`trazo_espacio3d.py`, T14) y el **trazo** lo hace la mano.

| # | Ejercicio | Qué se practica | De dónde sale |
|---|---|---|---|
| 0 | **Línea de construcción**: rectas largas de punto a punto, rápidas, suaves, que se pasan un poco | Trazo de brazo, de un tirón; sobrepasar ~5 % del largo en 2 de cada 3; presión ~0,24 | P1/P2 (líneas superpuestas y con *ghosting*); P6 [MEDIDO] |
| 1 | **Elipses en tabla**: varias aberturas y tamaños, cada una en 1 a 3 vueltas | Ángulo y abertura de la elipse; varias vueltas encima de sí misma | P1 (tablas de elipses); P3 (2–3 vueltas); P6 [MEDIDO: mediana de 1,5 vueltas; el 62 % da más de 1,2] |
| 2 | **Horizonte y puntos de fuga**: rejilla de piso en 1 y 2 puntos | Que las paralelas vayan al punto de fuga | P4 (rejillas primero); B1 |
| 3 | **Caja trazada** (*plotted*) y **caja a ojo** (*rough*) en 1 y 2 puntos | Aristas que van a su punto de fuga; ocultas en línea suave | P1; P4 |
| 4 | **Elipse dentro de un cuadro en perspectiva** (la tapa de un cilindro) | La elipse toca los 4 lados del cuadro; eje menor alineado con el eje del cilindro [cálculo] | P1 (elipses en planos); P6 (etiqueta 9, "cuadro para una elipse": mediana del momento 0,48) |
| 5 | **Cajas giradas y cajas sueltas** (*rotated* y *organic perspective*) de distintos tamaños | Girar en 3D sin perder el punto de fuga; tamaño menor = más lejos | P1 (y luego el reto de cajas, paso 12) |
| 6 | **Pelota con cruz** (ecuador y meridiano) mirando a varios lados | La elipse del ecuador da el pitch y la del meridiano el yaw [cálculo] | P5; B2 |
| 7 | **Cilindro, cono y pirámide** sobre cajas y elipses | Formas complejas a partir de las del 3–6 | P4 (formas complejas sobre rejilla y elipses); cuáles exactamente y en qué orden: [DECISIÓN DE DISEÑO] |
| 8 | **Vistas inventadas**: objetos de 2 o 3 figuras en ángulos nunca practicados | La vista sale de girar la construcción | B2; [DECISIÓN DE DISEÑO] |
| 9 | **Pelota → cabeza** (cortes laterales, cruz, quijada y alturas de los rasgos) | Las líneas de los rasgos caen bien en cada vista | P5; fichas `atari_cabeza.md` y `loomis_anime_frente.md` |

## Cómo se ve cada hoja (el planeador de T14)

Propuesta apoyada en P6 [MEDIDO] y P1–P3:
1. Primero la construcción: proporciones, ejes y líneas al punto de fuga. Trazos largos, rápidos y suaves que se pasan de la esquina.
2. Luego las elipses en su cuadro, con 1 a 3 vueltas.
3. Luego el contorno firme, en tramos cortos, lento, con más presión, parando cerca de la esquina y encima de la construcción.
4. Las ocultas, suaves; al final, la sombra si la hay.
5. Se puede traslapar: construir la parte siguiente mientras se cierra la anterior. Un tercio de los diseñadores empieza con una arista del objeto.

## Tensiones que el usuario puede decidir

- **Repasar.** Drawabox desalienta volver a trazar una línea (se ensaya en el aire y se ejecuta una vez: P2). En OpenSketch, en cambio, el 38 % de los trazos pasa casi encima de algo ya dibujado [MEDIDO]. Ojo: eso incluye el contorno encima de la construcción, que es normal. Propuesta [DECISIÓN DE DISEÑO]: una sola pasada por línea de construcción, el contorno encima de la construcción y repasos sueltos solo en el contorno.
- **Quick, Draw! contra diseñadores.** La mano v12 aprendió de garabatos hechos con el ratón (líneas cortas y lentas). Los diseñadores trazan la construcción 2,8 veces más rápido y más larga. T15 debe medir si hace falta una "mano de diseñador" entrenada con OpenSketch.
