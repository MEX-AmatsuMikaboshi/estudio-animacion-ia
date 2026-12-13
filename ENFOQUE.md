# Enfoque actual (desde el 2026-12-08)

> **Chat nuevo: lee este archivo primero.**
> - Aquí está qué estamos haciendo y qué queda en pausa.
> - La meta a largo plazo está en `VISION_DEL_ESTUDIO.md`.
> - Este archivo es **el plan** de la metodología (`docs/METODOLOGIA.md`). Si hay una tarea abierta, su estado está en `RUN_ACTIVE.md`; las decisiones del usuario, en `HUMAN_DECISIONS.md`; el mapa, en `INDEX.md`.
> - `PROGRESO.md` es la bitácora hasta el 2026-12-08: ya no hace falta leerla para empezar.

## Entregas

Estados: PENDIENTE, EN_CURSO, BLOQUEADA, HECHA y DESCARTADA. Solo una va EN_CURSO a la vez, y nada pasa a HECHA sin pruebas de que cumple.

| ID | Resultado | Cuándo está hecha | Estado | Depende de |
|---|---|---|---|---|
| E-01 | Prueba de una regla en una taza nuestra (abajo, "Primera tarea del paso 1") | Lámina con las 4 versiones a 0°, ~20° y ~45°, medidas, ficha breve y opinión del usuario | HECHA (H-016): la unión del asa se reutiliza; la banda, medida en el dibujo | — |
| E-02 | Paso 1: cinco formas de profesionales | Lo que dice "Cuándo está terminado" del paso 1 | PENDIENTE: pausada por H-021; la forma 3 ya tiene referencias | E-01 |
| E-03 | Paso 2: catálogo de la casa por cuartos | `CASA.md`, una lámina en línea por cuarto y los objetos nuevos en el catálogo con su ficha (H-022) | EN_CURSO (H-021): los nueve lugares ya están dibujados; 61 objetos con ficha en `catalogo_casa/`, con sus fallas principales corregidas (encargo 45); falta el visto bueno del usuario | — |
| E-04 | Paso 3: los demás lugares | Se define al cerrar E-03 | PENDIENTE | E-03 |
| T11 | Naturalidad de la mano (bucle de Codex) | Examen formal de nivel 2 con el juez en 60 % o menos | EN PAUSA (H-015): Codex pasa a buscar dibujos legales | — |

El paso 4 (corto de inspiración) es una idea para después, no una entrega comprometida.

## Cambio del 2026-12-11 (H-019 a H-021)

- La forma de dibujar ahora es la de `docs/COMO_DIBUJAMOS.md`. Sustituye a la receta que iba a salir del paso 1.
- El paso 2 (la casa por cuartos) se adelanta y se hace con esa regla: Astra lleva la recámara (encargo 33) y Claude por CLI lleva la sala y parte de la cocina (encargo 34).
- El paso 1 sigue sirviendo como estudio de referencias, pero ya no detiene al paso 2.
- La animación sigue en pausa después de la prueba de la hoja de papel.

## Por qué existe este archivo

El usuario, el 2026-12-08: "siento que ya nos estamos abriendo de más y no estamos centrándonos en algo".

- Se trabaja en **una sola línea**, en el orden de abajo.
- Lo que no aparece aquí queda **en pausa** hasta que él diga otra cosa.
- Todavía **no se anima nada**. Primero se dibujan bien todos los elementos.
- El usuario está pensando en voz alta y pidió que Claude también proponga. Lo marcado como **[PROPUESTA DE CLAUDE]** espera su visto bueno.

## Paso 1 · Cómo dibujan los profesionales: cinco formas (lo que sigue)

**Qué:**
- Tomar dibujos de profesionales y sacar de ellos cómo está dibujada cada forma:
  - qué líneas ponen y cuáles omiten;
  - qué grosor y qué redondeo usan;
  - qué simplifican.
- Solo material **legal y gratis**.

**Para qué:** tener una **receta estándar** para dibujar bien cualquier objeto, en vez de inventar cada uno desde cero.

**El método ya probado.** Se usó el 2026-12-07 con 3 sillas, la mesa de Porco y 3 tazas:
1. Se busca el dibujo legal.
2. Se reconstruye el objeto en 3D: medidas, piezas e inclinaciones.
3. Se compara su dibujo con el nuestro en una lámina.
4. Se sacan reglas, cada una con su cita.
5. El objeto pasa al catálogo con nuestra mano. Solo van las medidas y las reglas, nunca los píxeles. Las trampas de perspectiva de una sola toma tampoco se copian al modelo que gira.

**Las cinco formas (aprobadas, H-015).** Se eligieron porque con ellas se arma casi todo lo que hay en una casa.

| # | Forma | Objetos de la casa que cubre | Estado |
|---|---|---|---|
| 1 | Barras y armazones | sillas, mesas, cama, escalera, tendedero | Empezada: sillas G0254, G0256, G0319 y mesa G1129 |
| 2 | Cuerpos que giran sobre su eje | tazas, vasos, ollas, botellas, macetas | Empezada: tazas G0267, G0339A y G0339B |
| 3 | Cajas con cantos | ropero, cómoda, refrigerador, microondas, cajas | Referencias elegidas por Codex: 24 (`investigacion/17_referencias_anime/forma3_cajas/`) |
| 4 | Telas y cosas blandas | cobija, almohada, cortina, toalla, ropa, peluche | Nueva |
| 5 | Formas orgánicas | planta en maceta, fruta | Nueva |

- La forma 4 responde a lo que el usuario pidió el 2026-12-03: la cobija parecía "un colchón chiquito" y las almohadas, bloques duros.
- Si la forma 5 le parece muy pronto, se cambia por **objetos chicos con detalle**: llaves, grifo, control remoto.

**Cuándo está terminado:**
- Cada forma tiene:
  - de 2 a 3 dibujos de referencia, reconstruidos;
  - su lámina de comparación;
  - sus reglas con fuente;
  - al menos un objeto nuevo en el catálogo.
- Al final, una sola ficha de **receta para dibujar un objeto**, que junta todas las reglas. Va a la biblioteca `conocimiento/`, en un módulo nuevo de dibujo de objetos.

### Primera tarea del paso 1: probar una regla en una taza nuestra

**[PROPUESTA DEL USUARIO, 2026-12-08]** Aprobada para arrancar el 2026-12-08 (H-015).
- Viene de un encargo que el usuario armó con ChatGPT. Claude lo revisó y lo ve viable.
- Va **antes que las cinco formas**: si la regla no se puede reutilizar, hay que ajustar el plan antes de seguir.

**La pregunta:** ¿una regla que vimos en dibujos profesionales sirve para dibujar una taza nuestra desde distintos ángulos?

**El encargo:**
1. Diseñar una **taza original**, con proporciones y asa distintas de las estudiadas.
   - Antes de dibujar, anotar qué se espera que mejore con la regla del borde de la boca.
   - La unión del asa se evalúa aparte, porque es una decisión de diseño nuestra y no algo observado.
2. Dibujar la misma taza con cada regla **encendida y apagada por separado**, sin cambiar el modelo, las cámaras ni lo demás. Son 4 versiones:
   - sin reglas;
   - solo la banda del labio, la regla observada en Ghibli (G0339A/B);
   - solo la unión del asa;
   - las dos.
   - Debe haber una vista elevada donde se vea la boca y otra con el asa hacia la cámara donde se vean sus uniones.
   - Las vistas se generan sin retocarlas a mano.
3. Hacer una **lámina comparativa** con rótulos claros y explicar en palabras sencillas en qué ángulos mejora el dibujo, dónde empeora y dónde apenas cambia.
4. Guardar todo en una **carpeta nueva**: `proyectos/02_trazo_natural/estudio_referencias/prueba_regla_taza/`.
   - El catálogo y los resultados anteriores no se tocan.
   - Va una ficha breve con la referencia de cada regla, los pasos para repetir la prueba y cuándo conviene reutilizarla.
   - No se arranca el bucle.
   - Al final se le dice al usuario qué archivo abrir primero y qué detalle mirar.

**Ajustes de Claude (aprobados con el encargo, H-015):**
- **Cámaras.** La banda del labio solo cambia el dibujo cuando el ojo está un poco arriba de la boca, de poco más de 0° a unos 40°. A 0° no se ve la boca y desde unos 40° la regla ya no aplasta nada.
  - La lámina debe tener 0°, unos 20° y unos 45°. Que en alguna altura no cambie nada también es un resultado.
- **Pared.** Con pared delgada el efecto casi no se nota. La taza original debería llevar un labio medio, de unos 8 mm.
- **Un interruptor nuevo.** Hay que agregar `union_asa` al guion; la banda ya tiene `banda_pareja`. Así la unión se apaga sin cambiar el modelo.
  - Ya se comprobó el 2026-12-08 que, al agregar la unión, las demás líneas salen idénticas. La comparación queda limpia.
- **Medir, no solo opinar.** En la lámina se mide:
  - el ancho de la banda al frente y a los lados, en píxeles;
  - cuántas puntas del asa quedan abiertas.
  - La última palabra es del usuario al ver la lámina.
- **Límite honesto.** La regla de la banda sale de dos tazas de una sola película.
  - La prueba dice si se puede reutilizar, no que todos los profesionales lo hagan así.
  - Para llamarla regla general hay que verla en más dibujos.
- **Si funciona,** este formato de regla encendida y apagada en un objeto nuestro se vuelve el cierre de cada una de las cinco formas.
- **Costo:** unos 5 minutos de procesador por las 4 versiones, sin tarjeta gráfica.

### Fuentes legales que ya tenemos

Las reglas de uso están en `investigacion/17_referencias_anime/derechos_y_metodo.md` y `licencias.md`.
- **Galería oficial de Ghibli.** Tiene 1 278 imágenes, ya clasificadas por áreas en `investigacion/17_referencias_anime/indice_por_areas.csv`.
  - Se quedan en la carpeta de investigación.
  - No se publican ni sirven para entrenar.
- **Fondos y dibujos libres** en `investigacion/17_referencias_anime/libres/` (inventario en `investigacion/17_referencias_anime/fuentes_libres.csv`):
  - casa de novela visual de Spiral Atlas (CC BY 3.0, hay que darle crédito): baño, comedor, cocina, entrada, pasillo, sala, recámara principal, recámara individual y exterior;
  - cocinas de The Outlander (CC0);
  - salón de midnight68 (CC0);
  - un dibujo de silla de Nicholas Gorid, del *Index of American Design* de la National Gallery of Art (dominio público).
  - Esa colección tiene muchos más dibujos de muebles, cerámica y telas. Puede ser buena fuente para las formas 3 y 4 [SIN VERIFICAR cuántos hay y en qué condiciones se descargan].
- **OpenSketch** (CC0): bocetos de diseñadores profesionales junto con el modelo 3D de cada objeto. Ya se usa para medir la mano.

## Paso 2 · Catálogo por lugares de la vida: primero la casa

- Se arma un inventario: qué objetos van en cada cuarto, cuáles ya están en el catálogo y cuáles faltan. Está en `proyectos/02_trazo_natural/catalogo_casa/CASA.md`, más al día que la tabla de abajo.
- Los que faltan se dibujan con la receta del paso 1.
- Al cerrar cada cuarto, va una lámina del cuarto con sus objetos, solo en línea y sin color.

**Cuartos.**
- Los que dijo el usuario: cuarto del hijo, cuarto de la mamá, baño, cocina, lavandería y bodega.
- Claude agrega sala, comedor, y entrada y patio [PROPUESTA DE CLAUDE].

**Lo que ya hay.** De los 68 objetos del catálogo, 52 sirven para la casa. Reparto [PROPUESTA DE CLAUDE]:

| Cuarto | Ya en el catálogo | Ejemplos de lo que falta |
|---|---|---|
| Cocina (19) | estufa, refrigerador, fregadero, plato, cuchara, tenedor, vaso, tarro, botella, botella de vidrio, lata, botella PET, taza, jarro, taza de té, vaso térmico, taza en "D", taza de labio grueso, taburete | olla, sartén, cuchillo, tabla de picar, licuadora, microondas, alacena |
| Comedor (6) | mesa, silla, silla de barrotes, silla de respaldo alto, florero, vela | mantel, frutero, servilletero |
| Sala (4) | sofá, mesa de centro, alfombra, libro | televisión y su mueble, librero, cojines, cortina, ventana, planta |
| Cuarto de la mamá (7) | cama, buró, lámpara de buró, ropero, foco, bolsa de cuero, celular | cómoda con espejo, cortina, ganchos, peine |
| Cuarto del hijo (5) | mochila, lonchera, estuche de lápices, carrito, balón | cama individual, escritorio y silla, juguetes, peluche, repisa |
| Baño (3) | lavabo, cepillo de dientes, pasta de dientes | excusado, regadera, toalla y toallero, espejo, jabonera, papel |
| Lavandería (3) | lavadora, cesta de ropa, canasta de mimbre | tendedero, pinzas, plancha y burro, cubeta, escoba, trapeador |
| Bodega (2) | caja de cartón, anaquel de metal | escalera de tijera, caja de herramientas, bicicleta |
| Entrada y patio (3) | puerta, mesita de terraza, bote de basura | tapete, llaves, maceta, manguera |

Los otros 16 objetos ya hechos esperan su lugar en el paso 3:
- escuela: pupitre, silla escolar, pizarrón, borrador;
- parque: banca, columpio, poste de luz;
- calle: alcantarilla, rueda;
- estación: expendedora, banca de andén, letrero;
- tiendita: refrigerador de bebidas, mostrador, caja de producto;
- oficina: silla de oficina.

## Paso 3 · Los demás lugares (después de la casa)

- Lugares de trabajo de distintos tipos: oficina, taller, tienda, escuela, consultorio…
- Áreas verdes: parque y jardín.
- Áreas abiertas: calle, plaza y estación.
- Y así hasta cubrir "todo el mundo", poco a poco. "Nos vamos a tardar, pero así tenemos que hacerlo."

## Paso 4 · Más adelante (no ahora)

- **Un corto animado sencillo y gratuito como inspiración** para hacer uno propio. Candidatos que Claude conoce de memoria; hay que verificar su licencia antes de usarlos [SIN VERIFICAR]:
  - *Pepper&Carrot*, de David Revoy: cómic web con licencia CC BY y estilo cercano al anime;
  - los episodios animados de *Pepper&Carrot* del Morevna Project, que hace animación de estilo anime con programas libres;
  - *Hero* (Blender Studio, 2018), animación 2D hecha con Grease Pencil.
- Ya hay cuatro pruebas de corto en `proyectos/02_trazo_natural/nivel_15_corto/`. Quedan en pausa.
- **Guadalupe** (`proyectos/01_guadalupe/`) queda para cuando toque animar.

## En pausa (para no abrirnos)

- **T11, la naturalidad de la mano.** El examen formal de nivel 2 espera la autorización del usuario. El bucle de Codex está detenido desde el 2026-12-07 a las 18:58, porque se le acabó la cuota. Estado en `proyectos/02_trazo_natural/bucle/ESTADO_ACTUAL.md`.
- **T90, ajustar nuestro modelo a cada dibujo.** Queda absorbida por el paso 1: la reconstrucción 3D ya hace eso.
- **Otros frentes:** el reconocedor de partes y el etiquetador, la cabeza, el color, el cine, las interacciones, los personajes, la comida y los ojos.
- **Detalles chicos del catálogo:**
  - los postes de la silla de respaldo alto terminan en corte plano;
  - faltan el cuerpo facetado y el adorno de la taza de Arrietty.

## Decisiones del arranque

El usuario terminó su auditoría el 2026-12-08 y aprobó las 4 respuestas (H-015): primero la taza, las cinco formas, los cuartos tal como están, y Codex a buscar dibujos legales con T11 en pausa.

## Reglas que siguen igual

Resumen; la fuente es `AGENTS.md`, con las decisiones en `HUMAN_DECISIONS.md`.

- Material legal y gratis. Nada de personajes. No se entrena con anime ajeno. Al catálogo solo van medidas y reglas.
- Toda regla lleva fuente verificable. Si no la tiene, se marca [SIN VERIFICAR], [CÁLCULO] o [DECISIÓN DE DISEÑO].
- **Solo el procesador:** la PC se apaga con carga de la tarjeta gráfica.
- **La línea:** de persona en computadora, con bordes redondeados, materiales y peso. Sin color por ahora.
- **Codex:**
  - hace el trabajo pesado de buscar, descargar e inventariar;
  - la ventana de 5 h tiene que estar libre al 100 % los lunes, miércoles y viernes a las 9:30.
- **Claude:**
  - dirige y verifica;
  - las reconstrucciones del 2026-12-07 las hizo él mismo.
- Al usuario se le explica todo en palabras sencillas.

## Dónde está lo que ya sirve

- **Reconstrucción 3D:**
  - herramientas: `herramientas/reconstruir_silla.py` y `herramientas/reconstruir_taza.py`;
  - resultados: `proyectos/02_trazo_natural/estudio_referencias/reconstruccion_v1/README.md`.
- **Catálogo:**
  - `proyectos/02_trazo_natural/catalogo_objetos/INDICE.md`, con 68 entradas;
  - criterios: `FORMATO.md`;
  - para regenerar y comprobar: `generar.py` y `verificar_catalogo.py`;
  - constructor de lo aprendido de referencias: `referencias_estudiadas.py`.
- **Lo último del catálogo:**
  - `lamina_referencias.png`: los 4 objetos aprendidos de Ghibli;
  - `lamina_puntas_asa.png`: las puntas del asa cerradas.
