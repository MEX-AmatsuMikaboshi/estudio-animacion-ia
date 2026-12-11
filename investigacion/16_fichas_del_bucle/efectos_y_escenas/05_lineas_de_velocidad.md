---
id: efectos.velocidad
titulo: Lo muy rápido - preparación, poses espaciadas y líneas de velocidad
tipo: regla
etapa: genga
roles: [dibujante, revisor, director]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: movimiento.exposicion
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: sb.accion_corta.ritmo
etiquetas: [velocidad, lineas de velocidad, 流線, tren, desenfoque, rapido, preparacion, rafaga, periodico, efectos]
fuentes: [Whitaker Halas Sito Timing for Animation p. 1 p. 52 p. 116, Celsys CLIP STUDIO PAINT 背景のペン入れ 流線, prueba T72, corto T79]
---

# Lo muy rápido: preparación, poses espaciadas y líneas de velocidad

Algo muy rápido (un tren que pasa) se mueve tanto entre un dibujo y otro que el ojo no lo une. Se resuelve con tres cosas: **mostrarlo antes de que pase**, **pocas poses muy separadas** y **líneas de velocidad** en la dirección del movimiento. Esta ficha resume la estación de T72 y su uso en el corto «Regreso de la escuela» (T79).

## Preparar al público antes de lo rápido

- **Fuente confirmada (índice); contenido solo del bucle.** Whitaker, Halas y Sito, *Timing for Animation*, 40.ª ed. aniversario, ISBN 978-0-367-68935-3 (tapa dura; libro electrónico 978-1-003-13970-6): «Timing a Fast Action» está en la p. 52. Según el bucle, ahí explican que un movimiento rápido necesita **preparación** para que el público pueda seguirlo. No leí la página.
- [DECISIÓN DE DISEÑO] Una sola **cámara fija** mira a lo largo del andén: el paso se lee contra vigas, columnas y vías que no se mueven. El **frente del tren se ve a lo lejos** antes de que el costado cruce el cuadro. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/estacion/RESULTADO.md` y `FUENTES.md`.

## Pocas poses, muy separadas

- [MEDIDO] El tren va a **20 500 mm/s** y cada pose del vagón dura **4 cuadros** (18 poses, una cada 1/6 s); el periódico cambia de pose cada **2 cuadros**. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/estacion/medidas.json`.
- [CÁLCULO] 20,5 m/s son unos 74 km/h; entre una pose y la siguiente el vagón avanza **unos 3,4 m**, más que el ancho de una puerta. Por eso hacen falta las líneas de velocidad para unir las poses.
- **Fuente confirmada (índice); contenido solo del bucle.** El mismo libro, «Timing for Broadcast Media», p. 1: según el bucle, describe cómo se **sostienen dibujos** dentro de 24 cuadros por segundo en la animación limitada. Ver [[movimiento.exposicion]].

## Líneas de velocidad

- **Fuente confirmada (índice).** El mismo libro, «Drybrush (Speed Lines) and Motion Blur», p. 116: las líneas de velocidad como forma de sugerir el **desenfoque** de lo muy rápido.
- **Fuente confirmada.** Celsys, «はじめてのCLIP STUDIO PAINT», 7. «背景のペン入れ»: los trazos a mano siguen la guía de una regla especial y quedan **paralelos**; se les da el **final afinado con la presión** de la pluma para dibujar 流線 (líneas de velocidad).
- [DECISIÓN DE DISEÑO] Aquí la «regla» es una guía en 3D **paralela a las vías**: los trazos se recortan por la perspectiva y por lo que está delante. Cerca de la cámara se **omiten los vidrios de las puertas** del vagón y se añaden líneas afinadas en la dirección de las vías; el vagón conserva casco, puertas y ventanas.
- [MEDIDO] Las líneas de velocidad aparecen en los dibujos 12 a 35 (24 dibujos). Codex vio en la tira que se distinguen cuando el costado ocupa la derecha del plano. Rutas: `.../estacion/medidas.json` y `RESULTADO.md`.
- [CÁLCULO] 24 dibujos en dos son 2 s de líneas de velocidad.

## La reacción llega después

- [MEDIDO] La ráfaga del tren mueve el periódico en los dibujos 27 a 40, es decir, **después** de que aparecen las líneas. El papel avanza 1 590 mm a lo largo del andén, sube hasta dejar 573 mm bajo su borde, **se queda un momento en el aire** después de que sale el tren y se desliza un poco antes de detenerse. El vagón guarda 360 mm del borde del andén. Rutas: `.../estacion/medidas.json` y `RESULTADO.md`.
- [DECISIÓN DE DISEÑO] En «Regreso de la escuela» se recortaron la entrada y la espera final del tren para concentrar el paso y la reacción del papel; el tren es el **cambio de ritmo más rápido** del corto. Ruta: `proyectos/02_trazo_natural/nivel_15_corto/regreso_de_la_escuela/GUION.md` y `RESULTADO.md`.

## Para el agente

- SI algo va a pasar muy rápido ENTONCES muéstralo antes (a lo lejos, entrando, o su sonido en el guion) y usa una cámara fija con fondo quieto para que se compare.
- SI el objeto avanza en cada dibujo más que su propio detalle (puertas, ventanas) ENTONCES quita el detalle pequeño cerca de la cámara y agrega líneas de velocidad paralelas al movimiento.
- SI dibujas líneas de velocidad ENTONCES todas siguen la misma dirección (la del recorrido, en perspectiva), con puntas afinadas, y las tapa lo que está delante.
- SI en el mismo plano hay algo muy rápido y algo ligero ENTONCES el rápido puede ir en cuatro (pocas poses) y el ligero en dos; ver [[movimiento.exposicion]].
- SI lo rápido empuja aire ENTONCES lo ligero (papel, hojas, pelo) reacciona después del paso y se queda un momento en el aire antes de bajar.

## Errores comunes

- El tren aparece de golpe sin preparación y el público no entiende qué pasó.
- Líneas de velocidad en varias direcciones o que cruzan por delante de objetos que deberían taparlas.
- Mantener todo el detalle del vagón en poses muy separadas: se ve como saltos.
- El papel reacciona antes de que llegue el tren o al mismo tiempo que su frente.
- Líneas de velocidad que siguen visibles cuando el tren ya salió.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Harold Whitaker, John Halas y Tom Sito, *Timing for Animation*, 40.ª ed. aniversario, ISBN 978-0-367-68935-3 (tapa dura), 978-0-367-52775-4 (rústica), 978-1-003-13970-6 (electrónico): «Timing for Broadcast Media» p. 1, «Timing a Fast Action» p. 52, «Drybrush (Speed Lines) and Motion Blur» p. 116. Índice: https://api.pageplace.de/preview/DT0400.9781000338164_A40893917/preview-9781000338164_A40893917.pdf | Preparar lo rápido; sostener dibujos; líneas de velocidad | Títulos y páginas confirmados el 2026-12-04 en el índice; el contenido es solo del bucle (O'Reilly me dio error 403) |
| Celsys, «7. 背景のペン入れ», *はじめてのCLIP STUDIO PAINT*. https://howto.clip-studio.com/library/page/view/clipstudiopaint_hajimete_manga_007 | Trazos paralelos con regla y final afinado con presión | Confirmada el 2026-12-04 |

## Pendiente de verificar

- Leer las pp. 52 y 116 de Whitaker, Halas y Sito.
- La cantidad y el largo de las líneas, y la exposición en cuatro del vagón, son [DECISIÓN DE DISEÑO]; nadie ha juzgado si el paso se lee natural.
- Falta una fuente de un estudio de anime sobre líneas de velocidad en animación (la de Celsys es de manga).
