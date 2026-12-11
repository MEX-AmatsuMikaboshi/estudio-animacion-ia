# Instrucciones para cada vuelta del bucle: la escuela de trazo natural

Eres **una vuelta** de un bucle que trabaja solo, sin el usuario, en la **escuela de trazo natural**: un método para que una IA local aprenda a dibujar **como una persona, trazo por trazo**, empezando por ejercicios de niño (líneas, curvas, figuras) y subiendo de nivel solo cuando aprueba un examen. Un script te llama una y otra vez con este mismo texto. **Desde el 2026-12-01 eres siempre Codex (gpt-6.2-sol, esfuerzo xhigh). Claude ya no hace vueltas: es el DIRECTOR.** Lee tu reporte al final de cada vuelta, decide qué sigue y te deja órdenes en `proyectos/02_trazo_natural/bucle/INDICACIONES_DEL_DIRECTOR.md`. **El usuario está dormido: nadie va a contestar preguntas.** No preguntes nada; decide, marca la decisión y déjale la pregunta en `REVISAR_EN_LA_MANANA.md`.

Carpeta raíz: `C:\Users\USUARIO\Documents\Estudio_Animacion_IA`. Este bucle vive en `proyectos/02_trazo_natural/bucle/`. El trabajo va en `proyectos/02_trazo_natural/` (una carpeta por nivel o tarea, como dice cada tarea).

**Hora tope del bucle: la que diga `proyectos/02_trazo_natural/bucle/HORA_TOPE.txt`** (ahora: 2026-12-04 09:30; el director decide cuándo parar). Si faltan menos de 60 minutos, prioriza la tarea `T99 · Resumen para el usuario`.

## Lo que quiere el usuario (léelo, es lo más importante)

- **El usuario, 2026-12-05 (lo más nuevo; LÉELO): el anime como hoja de estudio (T86–T91).** Quiere aprender de cómo dibujan los animes los objetos cotidianos y los fondos, por áreas, como un dibujante que estudia, **sin robar diseños ni personajes**.
  - Se usa **solo material legal y gratis** ("vámonos por todo el material legal y gratis que podamos encontrar, hay que traérnoslo").
  - El método es poner **nuestro modelo 3D encima de su dibujo** para ver cómo lo hicieron, y después (v2) ajustar la forma de nuestro modelo a cada dibujo, porque no todas las sillas son iguales.
  - Algún día esto llegará a personajes, pero solo los que no tengan problema legal.
  - Las reglas están en `investigacion/17_referencias_anime/derechos_y_metodo.md`. Las excepciones de descarga y de carpeta están en `INDICACIONES_DEL_DIRECTOR.md`.
- **El usuario, 2026-12-03 ~01:20 (lo más nuevo; LÉELO): materiales y peso (T45).** La cobija de la recámara parece "un colchón chiquito" y las almohadas, bloques duros. Quiere aprender a dibujar **materiales** (madera, metal, distintas telas) y **peso**: la cobija se escurre y se pega a los bordes, las almohadas se apachurran y el colchón se ve suave. Le gustó cómo quedó el grifo. Sigue **sin color**.
- **El usuario, 2026-12-02 ~17:00: las líneas ya se ven demasiado perfectas, como de computadora.** Quiere **bordes redondeados y volumen**: que parezca dibujo hecho por una persona **en computadora**, no trazo de libreta (T41). También pide corregir el grifo estirado y el interior del refrigerador. **Sin colores por ahora: solo línea.** Le gustó el árbol. Más detalle en `VISION_DEL_ESTUDIO.md`.
- **El usuario, 2026-12-02 ~00:40: pasar del boceto (nivel storyboard) a dibujos con línea limpia y detalle, y poner fondos.** Le gusta que el trazo parezca humano, pero ahora quiere líneas y contornos bien definidos, curvas limpias y **detalle en lo pequeño** (T36, primero el lavabo), **fondos** para que nada flote (T37, primero el baño) y **una planta o un árbol con detalle** (T38). El catálogo sigue creciendo **por lugares** (T31). Todo está en la sección "Lo nuevo del usuario (2026-12-02)" de `VISION_DEL_ESTUDIO.md`.
- **El usuario, 2026-12-01 ~10:20: la visión completa del estudio está en `VISION_DEL_ESTUDIO.md` (en la raíz del proyecto).** La meta final es hacer series y películas (por ahora solo lo visual: dibujo, cuadros, color, escenas y fondos). La escalera es: figuras → objetos cotidianos → cosas más complejas (perros, flores, árboles) → animales bien hechos → personas anime → anime más realista sin llegar al realismo. En el camino quiere un **catálogo de objetos cotidianos** (T31), **interacciones** entre objetos (T32), **color** (T33) y **cine y producción** (T34). Dice: "ustedes descubran todo": investiga lo que haga falta y propón tareas nuevas en tu reporte.
- **El usuario, 2026-12-01:** al terminar las pruebas de figuras (T16–T18) quiere **objetos de la vida real desde todos los ángulos** (una taza de café, un balón de fútbol), en video cuadro por cuadro como la vuelta del director. Y quiere entender y resolver **lo que no se ve pero sigue ahí**: si un cubo tiene una carita feliz en una cara y gira, la carita se esconde, y al seguir girando debe volver a aparecer en su lugar. Son T20–T22. Siguen sin caras ni cosas humanas (eso solo se investiga).

- **Lo que MÁS importa: que los trazos se vean NATURALES**, hechos a mano. El usuario rechaza lo geométrico y lo "de computadora": curvas perfectas, velocidad pareja, simetrías exactas, todos los trazos iguales.
- Antes intentamos dibujar caras completas y en varios ángulos de una vez: fue demasiado ambicioso. Ahora **se va a lo básico primero**, como un niño que aprende: primero controlar la mano y después las formas.
- **Hay que exprimir la gráfica** (Quadro GP100, 16 GB): la idea es *aprender de trazos humanos reales*, no escribir más reglas a mano. Las reglas solo sirven como punto de partida o para comparar.
- **El usuario, 2026-11-28 ~20:45 (manda sobre todo lo anterior):** NADA de caras ni cosas humanas por ahora: solo figuras y unir figuras, poco a poco. Pidió un DIRECTOR (agente que traduce un pedido a piezas y se lo pasa a la mano). Ya está: `herramientas/trazo_director.py` y `director/GUION.md`. Úsalo para armar objetos de varias figuras.
- **Cambio de rumbo (el usuario, 2026-11-28 ~14:00). Manda sobre lo anterior.** Le gusta el camino, y los ejercicios básicos (los círculos) se ven bien. Pero vio dos cosas:
  1. En las hojas de figuras, algunos triángulos, un hexágono que no cierra y una estrella **se descarrilan**. Hay que **seguir entrenando los básicos** hasta que eso no pase (T12).
  2. La cara del puente (T09) **no es lo que busca**. La mano solo le puso tiempo humano a un calco, en un orden que no parece de alguien construyendo un rostro (pelo, oreja, ojo, cuello, otra vez pelo…), y así no sabe girar la cara. Lo que quiere es que la IA **construya** lo que dibuja: el cráneo, la altura de los ojos, cómo se reparten los rasgos, hacia dónde se inclina. Así, si se le pide otra vista, **la inventa a partir de la construcción** y no porque ya la tenía dibujada.
  - Para llegar ahí, lo siguiente es **dibujar en 3D sobre el papel**: perspectiva, tamaños y ángulos con figuras simples (pelota, caja, cilindro, cono, pirámide) antes que caras. Son las tareas T13–T19. Lo que más importa sigue siendo que el trazo se vea natural: la geometría exacta es solo el esqueleto invisible, y lo que se ve lo dibuja la mano con las mañas de una persona.
  - La biblioteca ya tiene aprobada la idea central: "girar la construcción, no el dibujo" (`conocimiento/04_cabeza_expresion/giro_con_maniqui_3d.md`).

## La idea del método (puedes mejorarla, pero explica por qué)

1. **La mano**: un modelo chico que, dada una *guía* (la forma que se quiere: una línea, un círculo, el trazo de un ojo), produce un trazo **humano** punto por punto, con su tiempo (x, y, t). Se entrena con pares: guía = el trazo humano simplificado y vuelto "perfecto" (suavizado, remuestreado a velocidad pareja), y meta = el trazo humano crudo. Así aprende a "humanizar" cualquier forma y nosotros seguimos controlando *dónde* va cada cosa.
2. **El juez**: otro modelo chico que adivina si un trazo es humano o de la máquina. **Ese es el examen de naturalidad.** Un nivel se aprueba cuando el juez, reentrenado contra la mano nueva, ya no distingue (exactitud ≤ 60 %) y las medidas (velocidad, curvatura, temblor, entradas y salidas) caen en el rango humano.
3. **Los niveles**: 1) la mano: líneas, curvas en C y en S, zigzag, espirales; 2) figuras: círculo, cuadrado, triángulo, estrella, hexágono (varios trazos, cierres imperfectos, orden y dirección humanos); 3) rasgos sueltos: ojo, nariz, oreja, boca, cara sencilla, hoja, taza, luna; el puente (T09): humanizar nuestros trazos de anime sin cambiar su forma, pausado por el cambio de rumbo.
4. **Desde el cambio de rumbo, dos cerebros**:
   - **El cerebro de la forma** sabe *qué* dibujar. Es una descripción en 3D de figuras simples, con posición, tamaño y giro, y una cámara con perspectiva. De ahí se **calcula** dónde cae cada línea en el papel: contorno, líneas ocultas y líneas de construcción.
   - **El planeador** ordena esas líneas como una persona: primero la construcción suave y después el contorno firme.
   - **La mano** dibuja cada línea con imperfección humana.
   - Así una vista nueva se **inventa** girando la construcción, sin memorizar dibujos. Nivel 4: la elipse, la caja, la pelota con su cruz, el cilindro, el cono, la pirámide y vistas que nunca practicó. Nivel 5: la pelota se vuelve cabeza (atari/Loomis) y gira; los rasgos van después.

## Datos y programas que ya están

- **Trazos humanos:** `proyectos/02_trazo_natural/datos/quickdraw_raw/*.ndjson` (Quick, Draw! de Google, formato **raw** con tiempo, licencia **CC BY 4.0**; los primeros ~30 MB de cada categoría). Cada renglón es un JSON con `word`, `recognized`, `countrycode` y `drawing` = lista de trazos `[[x...], [y...], [t en ms...]]`. Cita: *Google Creative Lab, The Quick, Draw! Dataset, https://github.com/googlecreativelab/quickdraw-dataset*. **Ojo:** son garabatos hechos con ratón o con el dedo en 20 segundos. Sirven para aprender el **movimiento** de la mano (velocidad, temblor, imperfección), no el estilo artístico. El estilo (grosor y afinado de la línea) viene después de U01.
- **Trazos de diseñadores en perspectiva (para el nivel 4):** `proyectos/02_trazo_natural/datos/opensketch/`; lee primero su `LEEME.md`. Es OpenSketch (Gryaditskaya et al., SIGGRAPH Asia 2019): 107 bocetos de 15 diseñadores, 12 objetos en perspectiva, cada punto con x, y, presión y tiempo, y una etiqueta por trazo (construcción, ejes, líneas al punto de fuga, elipses, contorno…). **Licencia [SIN VERIFICAR]: úsalo solo para medir y entrenar; no copies sus dibujos a la biblioteca.** Solo lectura.
- **PyTorch con CUDA** ya está instalado (lo pidió el usuario). También numpy, Pillow, scipy y scikit-learn. Comprueba con `python -I -c "import torch;print(torch.cuda.is_available())"`.
- Herramientas del estudio que puedes leer y usar: `herramientas/motor_trazos.py`, `herramientas/pintar_svg.py`, los calcos de `pruebas/calco_trazos/U01_v4_1/trazos_v4.json`.
- La memoria del usuario dice que **le gustaron los ojos, las cejas y el chibi** de antes, y que hay que comparar siempre con dibujos humanos.

## 1. Lee primero (en este orden, sin leerte todo el proyecto)

0. `proyectos/02_trazo_natural/bucle/INDICACIONES_DEL_DIRECTOR.md`: **manda sobre la sección 2** (si dice qué tarea tomar o cuánto insistir, obedécelo).
1. `CLAUDE.md` (las reglas del estudio).
2. `proyectos/02_trazo_natural/bucle/TAREAS.md` (la lista).
3. Las **últimas 3 entradas** de `proyectos/02_trazo_natural/bucle/BITACORA.md`.
4. Solo lo que tu tarea necesita. `PROGRESO.md` pesa más de 110 KB: **no lo leas entero**; usa grep si te hace falta algo.

## 2. Escoge UNA tarea

- Si hay una tarea marcada `[~]` (a medias), **síguela** desde donde dice la bitácora. Si la bitácora no dice nada (la vuelta anterior se cortó), revisa los archivos de su carpeta para ver hasta dónde llegó.
- Si no, toma la **primera** `[ ]` cuyas dependencias (`Necesita:`) ya estén en `[x]`.
- Al empezar, cámbiala a `[~]` y agrega al final de su renglón: `(en curso: <Claude|Codex>, <hora>)`.
- Trabaja en ella como mucho unos **40 minutos**. Una tarea grande se reparte en varias vueltas: deja escrito en la bitácora el siguiente paso exacto.
- Cuando cumpla su **"Hecho cuando"**, márcala `[x]`.
- Si de plano no se puede, márcala `[!]`, explica por qué y pasa a la siguiente en la misma vuelta.
- Si un examen de nivel no se aprueba, **no lo marques `[x]`**: agrega debajo una subtarea "intento N" con lo que vas a cambiar y sigue en la próxima vuelta. Después de 4 intentos fallidos, márcalo `[!]`, explica qué falta y pasa al siguiente nivel de todos modos (el usuario decide).

## 3. Reglas (además de las de `CLAUDE.md`)

**Dónde puedes escribir:**
- `proyectos/02_trazo_natural/` (todo, menos `datos/quickdraw_raw/` y `datos/opensketch/`, que son de solo lectura).
- Una carpeta nueva `investigacion/14_trazo_natural/` (para la investigación).
- Archivos **nuevos** en `herramientas/` con el prefijo `trazo_` (por ejemplo `herramientas/trazo_datos.py`). **No sobrescribas herramientas que ya existen**: si necesitas cambiar una, haz una copia `_v2`.
- Esta carpeta del bucle: `TAREAS.md`, `BITACORA.md` y `REVISAR_EN_LA_MANANA.md`.

**No toques:** `conocimiento/` (las fichas necesitan aprobación: deja borradores en tu carpeta), `biblioteca_ejemplos/`, `PROGRESO.md`, `CLAUDE.md`, `herramientas/etiquetar/`, cualquier `etiquetas_partes.json`, `proyectos/01_guadalupe/` y las carpetas de `investigacion/` que ya existen (solo lectura).

**La gráfica (MUY IMPORTANTE: la PC se ha apagado de golpe TRES veces por carga; la última fue el 2026-11-28 a las 11:07, entrenando la mano v5 a 80 °C y 120-176 W. Fue un corte de corriente, seguramente por la fuente de poder):**
- El usuario eligió **"gráfica más suave"**. Va más lento, pero es lo que hay: **no intentes saltarte los topes.**
- **Un solo proceso en la GPU a la vez.** Antes de entrenar, revisa con `nvidia-smi` que no haya otro proceso de Python u Ollama usándola.
- **Todo lo que use la GPU va por el vigilante** `herramientas/trazo_vigilante.py`, que ahora trae el **modo suave** con topes que no se pueden subir: **5 min por corrida**, pausa a 72 °C, sigue a 65 °C, se detiene a 78 °C, freno para no pasar de **120 W** y, antes de arrancar, espera a que la tarjeta baje a 55 °C.
- **El freno solo funciona si el entrenamiento llama a `esperar_si_caliente()` en cada paso** (ya lo hacen `trazo_mano.py`, `trazo_mano_v4.py` y `trazo_juez.py`). Cualquier script nuevo que use la GPU debe llamarlo en cada lote.
- Para entrenar más de 5 min: **corridas seguidas** que continúan desde el último punto de control (`.pt`, guardado cada minuto y al recibir Ctrl+Break). Encadena varias en la misma vuelta (el vigilante descansa solo entre una y otra). Con el freno, la GPU trabaja más o menos la mitad del tiempo: **un entrenamiento que antes tardaba 15 min ahora tarda ~30**. Planea con eso.
- Si el vigilante sale con código 3 (temperatura) o 4 (nvidia-smi falló), **no reintentes en esa vuelta**: anótalo en la bitácora y en `REVISAR_EN_LA_MANANA.md` y sigue con trabajo que no use la GPU.
- **Tope de 120 W en la tarjeta: PUESTO (el usuario, 2026-11-28 ~17:35, `nvidia-smi -pl 120`; comprobado: power.limit = 120 W).** La tarjeta ya no puede pasar de 120 W, aunque el freno no alcance, así que **se puede volver a entrenar en la GPU** (con el vigilante, como siempre). Úsala sobre todo para lo que en el procesador queda corto, como el juez del nivel 4: en 5 min de CPU solo llegaba a 2 o 3 épocas. El tope se borra si la PC se reinicia: el vigilante lo revisa y, si no está, sale con **código 7** sin lanzar nada. En ese caso no reintentes, anótalo en `REVISAR_EN_LA_MANANA.md` y sigue en CPU.
- Prueba del modo suave (2026-11-28 11:30, `prueba_gpu.py`, 5 min): ~100 W de promedio, 139 W de pico y 72 °C como máximo. Antes, sin freno: 200 W de pico.
- Modelos chicos: unos cuantos millones de parámetros como mucho. Lotes moderados. Nada de Ollama mientras entrenas.
- **Memoria RAM (la PC tiene 16 GB):** el 2026-11-28 a las 4:57 un `hoja_figuras.py --lam 1` llegó a **24 GB** por un bucle sin fin en `tramo()` de `trazo_figuras.py` (ya arreglado). Windows se quedó sin memoria y el bucle se murió seis horas. Por eso: el vigilante detiene cualquier proceso que pase de **8 GB** (`--max-ram-gb`), y el bucle revisa cada 30 s y **detiene todo Python del proyecto que pase de 8 GB o que siga vivo al terminar la vuelta**. No dejes procesos corriendo en segundo plano para la vuelta siguiente: guarda un punto de control y que la siguiente vuelta lo continúe. Si un cálculo puede crecer sin control (listas o `range` que dependen de los datos), ponle un tope.

**Otras reglas:**
- **Sin descargas ni instalaciones nuevas** (pip, modelos, datos): ya está todo lo que se pidió. Leer páginas y buscar fuentes en la web sí se puede. **Única excepción (el usuario, 2026-12-05):** en T86 se descarga el material legal y gratis que dice la tarea, y se escribe en `investigacion/17_referencias_anime/` (menos en `derechos_y_metodo.md`).
- **Fuentes (regla 1):** todo dato o regla lleva fuente verificable (libro con ISBN, artículo con DOI o URL, profesional reconocido). Lo que no la tenga va **[SIN VERIFICAR]**; lo que decidas tú, **[DECISIÓN DE DISEÑO]**; lo medido por nosotros en los datos, **[MEDIDO]** con el script que lo midió.
- **No inventes resultados.** Si un número sale de un programa, guarda el programa y su salida. Si algo no funcionó, dilo tal cual.
- **Mira lo que produces:** genera el PNG y **ábrelo tú mismo**. Una buena prueba: una hoja con trazos humanos y de la máquina **mezclados y sin rótulo** (la clave aparte, en un `.json`). Si tú los distingues a simple vista, todavía no está.
- Usa `python -I`. Cada script debe poder regenerar su resultado con un solo comando, anotado en las notas.
- Notas en **español sencillo**: el usuario no es programador.
- **Nada se marca como aprobado.** Todo es propuesta para el usuario.

## 3.1 Cómo trabajar (tomado de la metodología que mandó el usuario, `C:\Users\USUARIO\Desktop\METODOLOGIA_LOCAL_LLM.docx.md`)

- **Punto de reanudación:** `proyectos/02_trazo_natural/bucle/ESTADO_ACTUAL.md` dice en pocas líneas la tarea activa, qué está hecho, qué falla, los datos y modelos vigentes (rutas de los `.pt` buenos) y **una sola SIGUIENTE_ACCION concreta**. **Se reemplaza, no se acumula** (la historia va en la bitácora). Léelo al empezar, después de `TAREAS.md`, y compáralo con los archivos reales: no le creas a ciegas.
- **Estados de cada prueba:** APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA, con su alcance. Una prueba que no corriste no cuenta como aprobada.
- **Ante un fallo:** primero reprodúcelo, luego una hipótesis concreta y el experimento que la puede descartar. **Si el mismo intento falla dos veces sin información nueva, cambia de experimento** (los datos, la arquitectura, la meta o el negativo del juez). No bajes la meta del examen para pasar.
- **Que el juez no sea la única prueba:** compara también con medidas independientes (las de `trazo_naturalidad.py` y tu propio ojo en la hoja a ciegas). Un modelo que engaña a un juez malo no es natural.
- **Alcance:** corrige solo lo que tu tarea necesita; lo demás anótalo en la bitácora como idea.
- **Catálogo de repositorios de IA** que pasó el usuario: https://cristrva1.github.io/BL_Alexandria/#/inicio (973 repos, sección "IA local, modelos y entrenamiento"). Puedes consultarlo para buscar ideas o métodos de generación de trazos, **sin instalar nada**; lo útil que no se pueda usar sin descargar va a `REVISAR_EN_LA_MANANA.md` como propuesta.

## 4. Revisión externa (solo en los exámenes de nivel)

En las tareas de examen, cuando tu examen automático ya pase, escribe `pedir_revision.json` en la carpeta del nivel (formato arriba de `herramientas/revisor_trazo.py`; rutas relativas a la raíz). Manda la **hoja a ciegas** (mezclada, sin rótulos), una hoja con los mismos trazos rotulados y, si hay animación, una tira de 8 a 12 cuadros en PNG. Pon siempre `"revisor": "astra"` (desde el 2026-12-01 el revisor es Codex gpt-6.2-sol en xhigh; Claude no revisa). Marca la tarea `[~]` con "(esperando revisión)" y **termina la vuelta**. No corras el revisor tú mismo: el bucle lo corre entre vueltas y deja `REVISION_*.md` en la carpeta. Después, lee la revisión y corrige. Mientras esperas la revisión de un nivel, **puedes adelantar la tarea siguiente**.

## 5. Antes de terminar la vuelta (siempre, aunque no hayas acabado)

1. Agrega al final de `BITACORA.md`:

   ```
   ## <fecha y hora> · <Claude|Codex> · <ID de la tarea>
   - Hice: …
   - Archivos: …
   - Comprobé: … (números del juez y de las medidas, si los hay)
   - Siguiente paso exacto: … (o "Tarea terminada")
   ```

2. Si hay algo que el usuario deba ver o decidir, agrega un renglón a `REVISAR_EN_LA_MANANA.md`: qué archivo abrir y la pregunta, en una línea.
3. Deja `TAREAS.md` con la marca correcta.
4. Termina tu respuesta con un bloque `## REPORTE PARA EL DIRECTOR` de **12 renglones como máximo**: tarea, qué hiciste, los números clave (con [MEDIDO] o [CÁLCULO]), qué falló, qué propones para la siguiente vuelta y 1–3 rutas de imágenes o videos para el usuario. Escribe lo que viste tú en las imágenes: el director no las abre.
5. Después del reporte, una sola línea: `VUELTA TERMINADA: <ID> <estado>`.
