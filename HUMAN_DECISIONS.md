# Decisiones del usuario

Aquí va lo que **decidió el usuario**, con fecha y de dónde sale, para que ningún agente lo reinterprete. No es la lista de pedidos de cada día.

- Estados: PENDIENTE (todavía no autoriza nada), CONFIRMADA, SUSTITUIDA (enlaza a la nueva) y RETIRADA.
- Lo que propone Claude no se anota como decisión del usuario hasta que él lo apruebe.
- Las preguntas que esperan respuesta están en `ENFOQUE.md`, sección "Lo que el usuario tiene que decidir al empezar". No se copian aquí.
- Registro armado el 2026-12-08 a partir de `VISION_DEL_ESTUDIO.md`, `ENFOQUE.md`, `CLAUDE.md` y la memoria de Claude. Las citas vienen de esos archivos; la conversación original no se conserva.

## Vigentes (resumen)

| ID | Decisión | Desde |
|---|---|---|
| H-021 | Nueva forma de dibujar: `docs/COMO_DIBUJAMOS.md`. Seguir con toda la casa y usar la cuota de Codex y de Claude. | 2026-12-11 |
| H-018 | Subir a GitHub una copia desde el reinicio del 2026-11-28. | 2026-12-11 |
| H-010 | Una sola línea de trabajo: lo que no está en `ENFOQUE.md` queda en pausa. | 2026-12-08 |
| H-011 | No se arranca nada de `ENFOQUE.md` hasta que el usuario termine de auditar el proyecto. | 2026-12-08 |
| H-012 | Se adopta la metodología local (`docs/METODOLOGIA.md`). | 2026-12-08 |
| H-009 | Referencias de anime: solo material legal y gratis; reconstruir el modelo 3D del objeto de ellos. | 2026-12-05 |
| H-006 | Línea final de persona en computadora, con bordes redondeados. Sin color por ahora. | 2026-12-02 |
| H-008 | Las cosas deben verse de lo que están hechas y con peso. | 2026-12-03 |
| H-005 | Lunes, miércoles y viernes, Codex libre al 100 % a las 9:30. | 2026-12-02 |
| H-004 | Tarjeta gráfica en modo suave, con tope de 120 W. | 2026-11-28 |
| H-003 | Nada de caras ni cosas humanas hasta el escalón 5. | 2026-11-28 |
| H-007 | Las referencias humanas salen de fuentes públicas con licencia. | 2026-12-02 |
| H-002 | La meta es hacer series y películas, con una biblioteca de instrucciones de cómo dibujar. | 2026-11-22 y 2026-12-01 |
| H-013 | Codex hace el trabajo pesado; las imágenes las mira la visión local. | sin fecha |
| H-014 | "Ustedes descubran todo": Claude dirige, Codex investiga y los dos proponen. | 2026-12-01 |
| H-001 | Si el usuario se va a dormir, Claude resuelve sin preguntar y deja un resumen. | 2026-11-19 |

## Registro

### H-001 — Trabajo autónomo de noche
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-11-19, memoria de Claude `trabajo-autonomo-de-noche`.
- Decisión: "no me preguntes más nada porque me voy a dormir, resuelve tú lo que tengas que resolver".
- Motivo: prefiere encontrar el trabajo hecho y un resumen claro al despertar.
- Alcance y límites: decisiones técnicas razonables mientras duerme. No autoriza gastos, publicar, borrar datos valiosos ni abrir frentes fuera de `ENFOQUE.md` (H-010).

### H-002 — La meta: series y películas, con instrucciones de cómo dibujar
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-11-22 (biblioteca de instrucciones, no de partes sueltas) y 2026-12-01 ~10:20 (series y películas, escalera de niveles). `VISION_DEL_ESTUDIO.md`.
- Decisión: hacer series y películas con agentes locales que dibujan trazo por trazo. Por ahora solo lo visual. Se sube por escalones: figuras, objetos, cosas complejas, animales, personas anime y anime más realista.
- Afecta a: `VISION_DEL_ESTUDIO.md`.

### H-003 — Nada de caras ni cosas humanas por ahora
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-11-28 ~20:45, `VISION_DEL_ESTUDIO.md` y memoria `escuela-trazo-natural`.
- Decisión: mientras no se llegue al escalón 5, no se dibujan caras ni cosas humanas; solo se investigan. "No comerse el mundo de una mordida."
- Alcance: incluye los ojos del anime (van con el escalón 5).

### H-004 — Tarjeta gráfica en modo suave
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-11-28, memoria `pc-se-apaga-con-carga-gpu`. El usuario eligió "gráfica más suave" y corrió `nvidia-smi -pl 120` como administrador.
- Decisión: tope de 120 W en la tarjeta. Se borra al reiniciar y hay que pedírselo de nuevo.
- Motivo: la PC se apagó de golpe tres veces con carga de la tarjeta.
- Nota: la regla de usar **solo el procesador** aparece en `ENFOQUE.md` como regla vigente, pero no se encontró la frase textual del usuario [DATO NO VERIFICADO como decisión suya]. Se aplica como regla de prudencia del agente.

### H-005 — Cuota de Codex: libre los lunes, miércoles y viernes a las 9:30
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-02 ~00:40 y ~00:55, memoria `codex-libre-a-las-930` y `VISION_DEL_ESTUDIO.md`.
- Decisión: lunes, miércoles y viernes la ventana de 5 h de Codex debe estar al 100 % a las 9:30, y el bucle vuelve desde las 14:30. Martes, jueves y fines de semana el bucle puede correr todo el día.
- Nota: la reserva del 30 % del semanal es una cifra puesta por Claude ("salvo que él diga otra"), no del usuario.

### H-006 — La línea final y el color
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-02 ~17:00, `VISION_DEL_ESTUDIO.md`.
- Decisión: la línea final debe parecer dibujo de una persona en computadora, con esquinas y bordes redondeados donde haga falta y con volumen. El trazo de libreta es solo para el boceto. **Colores, todavía no**: las escenas van solo en línea.

### H-007 — Referencias humanas
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-02 ~17:00, `VISION_DEL_ESTUDIO.md`.

### H-008 — Materiales y peso
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-03 ~01:20, `VISION_DEL_ESTUDIO.md`.
- Decisión: cada cosa debe verse de lo que está hecha (madera, metal, telas) y con peso: la cobija se escurre, la almohada se apachurra, el colchón se ve suave.

### H-009 — Estudiar anime solo con material legal y gratis
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-05 y aclaración del 2026-12-07, memoria `referencias-anime-legales`. Reglas en `investigacion/17_referencias_anime/derechos_y_metodo.md`.
- Decisión: "vámonos por todo el material legal y gratis que podamos encontrar". Se estudian objetos y fondos, no personajes ni diseños. Sin sitios piratas ni cuadros sacados de servicios con candado, y sin entrenar con anime ajeno. Desde el 12-07: reconstruir el modelo 3D completo del objeto de ellos y compararlo con el nuestro. Al catálogo van solo medidas y reglas.
- Alcance: lo dudoso se le pregunta. Los libros oficiales se le proponen para que él decida si los compra.

### H-010 — Una sola línea de trabajo
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, `ENFOQUE.md` y memoria `enfoque-una-sola-linea`.
- Decisión: "siento que ya nos estamos abriendo de más y no estamos centrándonos en algo". Orden: 1) cinco formas de profesionales; 2) catálogo por lugares, la casa primero; 3) los demás lugares; 4) más adelante, un corto como inspiración. Todavía no se anima nada.
- Alcance: lo que no está en `ENFOQUE.md` queda en pausa. Las cinco formas concretas y los cuartos extra son propuestas de Claude que esperan su aprobación.

### H-011 — Auditoría antes de arrancar
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, `ENFOQUE.md`.
- Decisión: el usuario va a auditar el proyecto completo primero. Hasta que termine, no se arranca nada de `ENFOQUE.md`.

### H-012 — Adoptar la metodología local
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, en el chat: "lee e implementa esta metodología en el proyecto", sobre `METODOLOGIA_LOCAL_LLM.docx.md`.
- Alcance: autoriza ordenar la documentación según el método y guardar el proyecto en Git **local**. No autoriza subirlo a un remoto ni arrancar tareas de `ENFOQUE.md` (H-011).
- Afecta a: `AGENTS.md`, `CLAUDE.md`, `INDEX.md`, `README.md`, este archivo y `docs/adr/ADR-001-git-local.md`.

### H-013 — Codex trabaja, la visión local mira
- Estado: CONFIRMADA.
- Fecha y fuente: sin fecha registrada; reglas 2 y 3 de `CLAUDE.md`.
- Decisión: el trabajo pesado (descargas, audio, video, transcripciones y búsquedas largas) lo hace Codex. Las imágenes las mira la visión local, no Claude.

### H-014 — "Ustedes descubran todo"
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-01, `VISION_DEL_ESTUDIO.md`.
- Decisión: Claude dirige y Codex investiga y diseña el método. Pueden proponer tareas; Claude decide las técnicas.
- Límite: desde el 2026-12-08, una tarea nueva fuera de `ENFOQUE.md` necesita la aprobación del usuario (H-010).

### H-015 — Fin de la auditoría y arranque del plan
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, en el chat: "Ya terminé" (la auditoría de H-011), y respuestas a las 4 preguntas de `ENFOQUE.md`.
- Decisión:
  1. Primero la prueba de la regla en una taza nuestra (E-01).
  2. Se aprueban las cinco formas tal como están: barras, cuerpos que giran, cajas, telas y formas orgánicas.
  3. Se aprueban los cuartos de la casa tal como están.
  4. T11 queda en pausa; Codex busca dibujos legales de cada forma y arma el inventario de la casa.
- Alcance: los ajustes de Claude a la prueba de la taza (cámaras de 0°, ~20° y ~45°, labio de ~8 mm, interruptor `union_asa`, medir) se toman como parte del encargo aprobado. No autoriza usar la GPU.

### H-016 — La banda del labio se mide en el dibujo
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, en el chat: "Sí, pásala", después de ver `prueba_regla_taza/lamina_prueba_regla.png`.
- Decisión: el catálogo usa la banda del labio calibrada en el dibujo (`banda_pareja` = 2) en lugar de la fórmula fija. Se cierra E-01.

### H-017 — Claude decide los pasos operativos
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-08, en el chat: "encárgate tú de todo esto, para que no me estés preguntando".
- Decisión: dentro de las entregas de `ENFOQUE.md`, Claude decide y ejecuta sin pedir permiso en cada paso (encargos a Codex, revisiones, catálogo, commits) y luego informa.
- Alcance: no cambia los límites de `AGENTS.md`. Se sigue pidiendo permiso para usar la GPU, abrir frentes nuevos, publicar o gastar, y se pide la opinión del usuario cuando una entrega la exige.

### H-018 — Subir a GitHub desde el reinicio
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-11, en el chat: "quiero subir desde ese punto hasta ahorita al GitHub. Encárgate tú de eso".
- Decisión: subir a GitHub el proyecto a partir del reinicio (2026-11-28, líneas y figuras) para que lo revise la persona de Binaria Labs (BL_Alexandria).
- Alcance: lo aplica Claude con un repositorio **privado** aparte (`docs/adr/ADR-002-copia-en-github.md`). No autoriza hacerlo público ni subir imágenes ajenas. Falta que el usuario confirme a qué cuenta se invita.

### H-019 — Repositorio público y prueba con Astra
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-11, en el chat: "Ponle el repo en público" y mandar la llamada con ChatGPT Astra "en un esfuerzo de X High".
- Decisión: la copia de GitHub (H-018) pasa a ser pública. Se lanza la prueba de la hoja de papel con GPT-6.3 Astra en xhigh (`investigacion/04_cabeza/encargo_codex_31.md`).
- Alcance: es una prueba única de animación. No reanuda la animación en general ni cambia el orden de `ENFOQUE.md`.

### H-020 — La hoja se queda así; ahora, objetos más convincentes
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-11, en el chat, después de ver la hoja de papel de Astra.
- Opinión: "se ve mejor definitivamente, pero se sigue viendo raro", "demasiado robótico". Fluida, pero no natural.
- Decisión: la animación se queda como está por ahora. Sigue usar ChatGPT Astra con las cosas normales de cada parte de la casa y hacerlas "mucho más realistas", "sin llegar al realismo", porque "se siguen viendo no convincentes".
- Cómo lo aplica Claude: prueba con cama, buró, silla y refrigerador (`investigacion/04_cabeza/encargo_codex_32.md`). El catálogo no cambia hasta que él apruebe el resultado.

### H-021 — Nueva forma de dibujar y trabajo en paralelo de Astra y Claude
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-11, en el chat, después de ver `prueba_astra_objetos`.
- Opinión: "sin duda sí me gustaron. Es un cambio abismal". Faltan detalles: la cortina, lo que se ve tras la ventana (no se entiende qué es), una almohada demasiado abombada, el piso "demasiado perfecto" y las rayas negras junto a las patas del buró.
- Decisión:
  1. Esta es la nueva regla de cómo se dibuja, "la que más me ha gustado". Detalle en `docs/COMO_DIBUJAMOS.md`.
  2. Seguir dándole trabajo a Astra y gastar la cuota de Codex ("hay que acabarnos el códex entero") y la de Claude.
  3. Claude orquesta desde el chat y lanza por CLI una sesión de Claude Code con Opus 5.5 en esfuerzo extra, con las mismas instrucciones y otros objetos, para comparar.
  4. Al terminar el ciclo, subir todo a GitHub con esta regla como lo nuevo.
- Alcance: levanta para este ciclo la reserva del 30 % semanal de Codex, que era cifra de Claude. No cambia H-005 (Codex libre lunes, miércoles y viernes a las 9:30).
- Nota: cuando la aprobó, el usuario creía que se había hecho con «la mano». Claude le aclaró que no se usó esa red.

### H-022 — El comedor gusta, menos las cortinas; primero el catálogo y luego los animales
- Estado: CONFIRMADA.
- Fecha y fuente: 2026-12-12, en el chat, después de ver el comedor de Astra (encargo 41).
- Opinión: "Sin duda me agrada las nuevas imágenes, por ejemplo, el comedor". Lo único que no le gustó son las cortinas: "el arco de adentro del interior de las cortinas es demasiado circular". "Por lo demás todo bien".
- Decisión:
  1. Poner cortinas normales o arreglar ese problema. Claude hizo dos versiones; falta que elija (`proyectos/02_trazo_natural/prueba_comedor_cortinas/`).
  2. "Hay que seguirle": juntar "un buen catálogo de figuras, de objetos" y después pasar a los seres vivos. "Iniciamos con animales".
- Cómo lo aplica Claude: preguntó si cada objeto tiene su propia ficha. Los 68 del catálogo sí; los nuevos todavía no. Se les hace al terminar los cuartos de la casa [PROPUESTA DE CLAUDE].
- Alcance: no abre todavía el frente de los animales.
