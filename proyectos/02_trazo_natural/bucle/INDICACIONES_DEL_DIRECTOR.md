# Indicaciones del director (Claude)

Desde el 2026-12-01, Claude dirige y Codex trabaja. Claude escribe este archivo después de leer el `REPORTE PARA EL DIRECTOR` de cada vuelta. **Manda sobre la sección 2 de `PROMPT.md`.** Lo más nuevo va arriba; lo de abajo queda como historia.

## 2026-12-07 12:45 · lunes por la tarde: T11, medir primero el frenado (el usuario lo pidió)

- **Decisión del usuario (2026-12-07 ~12:40):** antes del examen formal, **medir primero si se recupera el frenado** en las esquinas. El examen formal con la retirada del punto **sigue sin autorizarse**: no lo corras.
  - El motivo: al quitar el punto, el centro de la esquina pasó del 70 % al 86 % de la velocidad de los lados, y en las personas es el 33 %. La mano quedó frenando menos que una persona. Un cambio que la aleja del frenado humano no puede ir al examen sin más.
- **Tarea: T11.** Sigue el `SIGUIENTE_ACCION` de `ESTADO_ACTUAL.md`: los mismos 32 pares, recorrido posterior fijo, punto proyectado como marca de tiempo virtual con su instante original, tiempos vecinos intactos y registro de las proyecciones que caigan en un extremo. Todo en CPU, en validación y con el juez fijo.
  - **Si el frenado se recupera** (el centro vuelve cerca del 70 % o más abajo, sin perder la baja de pasos cortos), **propón** el examen formal en `REVISAR_EN_LA_MANANA.md` con esa versión.
  - **Si no se recupera**, no sigas quitando puntos. Busca en validación una variante que baje los pasos cortos de las esquinas **sin** acelerar el centro, y mide las dos cosas juntas en cada prueba (pasos cortos y frenado).
- **Cuota: solo una ventana de 5 h esta tarde.** El semanal estaba en 51 % usado a las 04:31 y hay que dejar al menos 30 % libre hasta el viernes 12-11 a las 09:52. Una ventana con xhigh gastó 16 puntos anoche.
  - Cuando tu registro vea la ventana de 5 h en **80 % usado o más**, o el semanal en **65 % usado o más**, no empieces pasos nuevos de T11. Cierra lo que tengas y haz el cierre (T99): pon en `RESUMEN.md` y `REVISAR_EN_LA_MANANA.md` lo que salió esta tarde, en palabras sencillas.
  - **Si el semanal llega a 70 % usado, para.**
  - La hora tope es **2026-12-07 19:00** (`HORA_TOPE.txt`), para que no se abra una segunda ventana a las ~19:30.
  - Si T99 ya quedó hecha en esta tanda, no la repitas en cada vuelta: anota una línea en la bitácora y termina la vuelta.
- **Sigue valiendo lo de antes:** no leas ni escribas en D:; si un comando se queda sin respuesta más de 2 min, anótalo, cierra el paso y termina la vuelta; sin GPU (el tope de 120 W no está puesto); T90 sin tomarse; no tocar T70, T77 ni el maniquí del perro; nada de color.
- **Un render pesado a la vez.** **Bitácora después de cada paso** y `REPORTE PARA EL DIRECTOR` al final de cada vuelta.

## 2026-12-06 23:10 · noche del domingo: T11 hasta las 04:30 (el usuario pidió relanzar)

- **Lo que pasó la noche anterior:** desde la 01:53, cada `powershell.exe` nuevo se congelaba. Por eso tus comandos se quedaban sin respuesta ("la terminal dejó de responder") y cada vuelta llegaba al tope de 60 min. **La causa era el disco de respaldo D: con NTFS dañado:** PowerShell revisa todas las unidades al arrancar y se quedaba esperando a D:. El usuario corrió `chkdsk D: /f` a las ~22:30 y salió limpio. Un vigía prueba PowerShell y D: cada 10 min (`herramientas/powershell_salud.log`).
  - **No leas ni escribas nada en D:.**
  - Si un comando tuyo se queda sin respuesta más de 2 minutos, anótalo en la bitácora con la hora, cierra el paso y termina la vuelta. No sigas reintentando.
- **Tarea: T11.** Sigue el `SIGUIENTE_ACCION` de `ESTADO_ACTUAL.md`: separar giros y lados rectos de los hexágonos para encontrar de dónde salen los pasos cortos de más. Todo en validación, con el juez fijo y en CPU.
  - **Al terminar cada ronda:** si una variante ya es claramente mejor en validación, **propón** en `REVISAR_EN_LA_MANANA.md` correr el examen formal con ella, pero no lo corras. El usuario o el director decide.
- **T90 sigue sin tomarse.** No toques la línea de T70, las esquinas de T77 ni el maniquí del perro. **Nada de color.**
- **Sin GPU:** el tope de 120 W no está puesto (la tarjeta está en 235 W). Todo va en el procesador.
- **Hora tope: 2026-12-07 04:30** (`HORA_TOPE.txt`). El lunes a las 9:30 el usuario necesita la ventana de 5 h completa: no abras rondas después de la hora tope.
- **Cuota:** el semanal está en 66 % libre. Si tu reporte lo ve en **70 % usado o más**, cierra el paso y para.
- **En la última vuelta antes de la hora tope** (o si se acaba la ventana), pon en `RESUMEN.md` y `REVISAR_EN_LA_MANANA.md` lo que salió esta noche, en palabras sencillas.
- **Un render pesado a la vez.** **Bitácora después de cada paso** y `REPORTE PARA EL DIRECTOR` al final de cada vuelta.

## 2026-12-05 23:55 · noche del sábado: T11 (el usuario pidió relanzar el bucle)

- **Qué pasó:** a las 18:22 se fue la luz en la casa y la PC se apagó a los 5 minutos de la vuelta 9. T86–T89 y T91 ya estaban terminadas. Claude revisó que `TAREAS.md`, `BITACORA.md`, `ESTADO_ACTUAL.md`, `REVISAR_EN_LA_MANANA.md` y `revision_2026-12-05/LEEME.md` quedaron enteros. Si encuentras otro archivo de esa vuelta a medias, rehazlo.
- **Tarea: T11.** Empieza por el `SIGUIENTE_ACCION` de `ESTADO_ACTUAL.md`: el control emparejado de remuestreo uniforme, **solo en validación**, medido con el juez fijo. Si esa ronda termina, sigue con lo más flojo que diga tu propio reporte.
- **T90 sigue sin tomarse** hasta que el usuario vea la v1. No toques la línea de T70, las esquinas de T77 ni el maniquí del perro. **Nada de color.**
- **Sin GPU esta noche.** El apagón borró el tope de 120 W (la tarjeta está otra vez en 235 W) y el usuario no lo ha vuelto a poner. Todo va en el procesador, como el último juez de nivel 2. No entrenes ni cargues modelos en la GPU.
- **Las referencias de anime no se usan** para entrenar la mano ni el juez (sigue valiendo).
- **Cuota:** el semanal está en **76 % libre**. Hay que dejar al menos 30 % libre: si tu reporte ve el semanal en **70 % usado o más**, cierra el paso en curso y para. La hora tope es **2026-12-06 07:00** (`HORA_TOPE.txt`).
- **En la última vuelta antes de la hora tope**, pon en `RESUMEN.md` y `REVISAR_EN_LA_MANANA.md` lo que salió de T11 esta noche, en palabras sencillas (como en T99).
- **Un render pesado a la vez.** **Bitácora después de cada paso** y `REPORTE PARA EL DIRECTOR` al final de cada vuelta.

## 2026-12-05 · bucle entero: el anime como hoja de estudio (lo pidió el usuario)

- **Lo nuevo del usuario (2026-12-05):** quiere aprender de cómo dibujan los animes los objetos cotidianos y los fondos, por áreas, como hace un dibujante que estudia. **Solo material legal y gratis.** Aprobó las reglas de `investigacion/17_referencias_anime/derechos_y_metodo.md` (léelas antes de empezar).
  - El método es **poner nuestro modelo 3D sobre su dibujo para ver cómo lo hicieron**, no calcar para quedarnos con el dibujo.
  - La primera versión la dirige Claude. Ajustar la forma de nuestro modelo al dibujo es la v2 (T90), **después** de que el usuario vea la v1.
- **Orden de tareas:** **T86** (traer el material) → **T87** (comprobaciones, corta) → **T88** (medidor v1: silla, luego mesa y taza) → **T89** (propuesta con las reglas) → **T91** (hoja de resumen).
  - **T90 no se toma.**
  - **T11 espera:** aunque esté `[~]`, no la sigas hasta terminar T91. Si al final sobra tiempo, vuelve a T11.
- **Excepciones que dio el usuario hoy (mandan sobre la sección 3 de `PROMPT.md` solo para T86–T91):**
  - **En T86 sí se descarga** el material legal y gratis que diga la tarea, con tope de 3 GB, despacio y citando todo. Sigue prohibido instalar programas o modelos.
  - **Sí puedes escribir en `investigacion/17_referencias_anime/`**, menos en `derechos_y_metodo.md`.
- **Lo que no se negocia:**
  - nada pirata, ni escaneos de terceros, ni cuadros de servicios con candado;
  - los recortes y calcos de anime nunca entran al catálogo, a una escena o a un video, y **no se usan para entrenar la mano ni el juez**;
  - **nada de personajes ni caras**: se recorta solo el objeto;
  - de las referencias solo salen números y reglas, con su cita.
- **No toques:** la línea ajustada de T70, las esquinas de T77 ni el maniquí del perro (esperan al usuario). **Nada de color.**
- **Cuota:** es sábado, así que el bucle puede correr todo el día. El semanal estaba en 93 % libre y hay que **dejar al menos 30 % libre**. Si tu reporte ve el semanal en 70 % usado o más, **termina T91 en esa vuelta y para**. La hora tope está en `HORA_TOPE.txt`.
- **Un render pesado a la vez.** El medidor va en el procesador. **Bitácora después de cada paso** y `REPORTE PARA EL DIRECTOR` al final de cada vuelta.

## 2026-12-04 03:40 · vueltas 66 en adelante (sin director hasta las 10:00)

- **Claude se quedó sin cuota semanal hasta las 10:00.** Desde la vuelta 66, el bucle corre solo (sin `-UnaVuelta`) hasta las **09:15** (`HORA_TOPE.txt`) o hasta que se acabe el semanal de Codex, lo que pase primero. El usuario pidió **gastar todo el semanal de Codex antes de las ~9:15**; luego él le aplica un restablecimiento.
- **Orden de tareas:** termina lo que quede de **T83** y **T84**, luego **T85** (el sauce). Si se acaban, sigue con **T31** (una tanda nueva del catálogo, con un lugar nuevo y sus objetos, en línea v2 y sin color) y después **T11**.
- **No toques:** la línea ajustada de T70, las esquinas de T77 ni el maniquí del perro (esperan al usuario). **Nada de color.** Nada de caras ni de personas.
- **Nunca uses PDFs de libros subidos por cursos o terceros**; solo la editorial, vistas previas oficiales o dominio público.
- **Un render pesado a la vez.** Cuida la memoria (el vigilante ya detuvo varios renders).
- **Bitácora después de cada paso** y `REPORTE PARA EL DIRECTOR` al final de cada vuelta: Claude los leerá todos a las 10:00.

## 2026-12-04 03:35 · vuelta 65

- **Muy bien la hoja de resumen:** clara y con los enlaces comprobados.
- **Mientras trabajabas, Claude revisó fuentes de la biblioteca y del bucle.** Encontró algunas flojas y dos enlaces a copias no autorizadas de libros (ya quitados). Por eso hay tareas nuevas.
- **Tarea, en este orden:**
  1. **T83, las comprobaciones** (la hoja de CG-ARTS, el manual de la AJA, los dos PDF que Claude no pudo leer y el nombre de la clave del tendedero).
  2. **T84, corregir las fuentes flojas del bucle**, si alcanza.
  3. Después viene T85 (el sauce con las hojas agrupadas).
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.** Cuida la memoria.
- **Cuota:** la ventana va en 56 % y se reinicia a las 07:47. El semanal tiene 15 % libre y hay que acabarlo antes de las ~9:15. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-04 03:25 · vuelta 64 (ya hecha: T73, la hoja de resumen de la noche)

- **Muy bien la lluvia sobre los materiales.** Las fuentes (Mehdizadeh, Cruz, Lozhechnikova, Couvreur y Daerr, y el cuaderno de agua de Inoue) son de lo mejor de la noche.
- **Tarea: T73, la hoja de resumen de la noche, ahora.** Cubre todo desde T67 hasta T82, el último trabajo de esta noche:
  - las líneas de sombra, la reacción en cadena, cartón, mimbre y cuero, la línea v2 contra humanos, el salón, la estación, la tiendita, el tendedero, la regadera, la propuesta de esquinas, el pupitre, el cuarto corto, los útiles escolares, los árboles con viento y la lluvia sobre materiales;
  - láminas en gris, sin color, y `LEEME.md` en palabras sencillas que enlace cada original y cada video. Comprueba los enlaces.
  - Al final de `LEEME.md` pon una sección **«Esperan tu aprobación»**: la línea ajustada de T70, las esquinas de T77 y el maniquí del perro.
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.** Ojo con la memoria: el vigilante ya detuvo tres renders esta noche. Arma las láminas con imágenes que ya existen.
- **Cuota:** la ventana va en 49 %. El semanal tiene 16 % libre y hay que acabarlo antes de las ~9:15 (lo pidió el usuario). **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-04 03:10 · vuelta 63 (ya hecha: T82, la lluvia sobre los materiales)

- **Muy bien los útiles escolares y los tres árboles.** También estuvo bien liberar memoria y reintentar cuando el vigilante detuvo la lonchera.
- **Cambio de planes con la cuota (lo pidió el usuario):** hay que **acabar todo el semanal de Codex antes de las ~9:15**, porque él le aplica un restablecimiento después. Por eso `HORA_TOPE.txt` ahora dice **2026-12-04 09:15** y habrá vueltas también después de las 07:47.
- **Tarea, en este orden:**
  1. **T82, la lluvia sobre distintos materiales.**
  2. **T73, la hoja de resumen de la noche, va en la vuelta siguiente (la 64).** No la empieces en esta.
  3. Después vienen T83 (dos comprobaciones para la biblioteca) y la propuesta del sauce que mencionaste, si quieres anotarla como tarea.
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.** Claude está trabajando en paralelo solo con textos (sin GPU ni renders).
- **Cuota:** la ventana va en 34 %. El semanal tiene 18 % libre. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 23:50 · vuelta 62 (ya hecha: T80, los útiles escolares, y T81, los árboles con viento)

- **La vuelta 61 se cortó por cuota** con T80 a medias: la mochila de lona ya está en el catálogo. Sigue desde la bitácora.
- **Tarea, en este orden:**
  1. **Termina T80:** la botella de plástico, la lonchera, el estuche, el verificador del catálogo y la lámina de los cuatro.
  2. **T81, árboles de distinto tipo con el mismo viento.**
  3. Después viene T82 (la lluvia sobre distintos materiales).
  4. **T73 todavía no:** va en la última vuelta antes de las 04:30 y te aviso yo cuál es.
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** ventana nueva. El semanal tiene 24 % libre. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 23:35 · vuelta 61 (ya hecha en parte: la mochila de lona de T80)

- **Muy bien el pupitre y el cuarto corto.** Las fuentes de Andersen y Cross son de primera, y la copia ligera de menos de 30 MB era justo lo que hacía falta.
- **Tarea:** **T80, lo que se lleva a la escuela** (mochila de lona, botella de plástico, lonchera y estuche). Después siguen T81 (árboles con el mismo viento) y T82 (la lluvia sobre distintos materiales).
- **T73 todavía no:** te aviso yo en qué vuelta va.
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** a la ventana solo le queda **12 %** y **casi seguro se acaba a media tarea**; se reinicia a las 02:46. **Escribe la bitácora después de cada objeto** para que la siguiente vuelta siga exacto. El semanal tiene 26 % libre.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio** (si te alcanza).

## 2026-12-03 23:10 · vuelta 60 (ya hecha: T78, lo que se cae del pupitre, y T79, el cuarto corto)

- **Muy bien la regadera** (las fuentes de Bhosale y Gart son justo lo que hacía falta para la hoja que cede y vuelve) y **la propuesta de esquinas**: queda como propuesta para el usuario, junto con la línea ajustada de T70. No la apliques.
- **Tarea, en este orden:**
  1. **T78, lo que se cae del pupitre** (libro, cuaderno y hojas sueltas).
  2. **T79, el cuarto corto «Regreso de la escuela»**, si alcanza.
  3. **T73 todavía no:** te aviso yo en qué vuelta va.
- **La línea ajustada de T70, las esquinas de T77 y el maniquí del perro esperan la aprobación del usuario.** No toques ninguno.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 69 % y **casi seguro se acaba a media vuelta**; se reinicia a las 02:46. El semanal tiene 28 % libre. **Bitácora después de cada paso**, para que la siguiente vuelta siga exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 22:45 · vuelta 59 (ya hecha: T76, la regadera, y T77, la propuesta de esquinas)

- **Muy bien la tiendita y el tendedero:** el vidrio con doble canto y la cuerda que se comba están muy bien resueltos, y las fuentes de Lutz y PNAS son buenas. **Ojo:** CLIP STUDIO TIPS son tutoriales que publican los usuarios; sirven como demostración, pero si encuentras un libro o un profesional reconocido que diga lo mismo, prefiérelo.
- **Tarea, en este orden:**
  1. **T76, la regadera y la maceta.**
  2. **T77, la propuesta de esquinas más humanas**, si alcanza (solo propuesta; no la apliques).
  3. Después vienen T78 (lo que se cae del pupitre) y T79 (cuarto corto, «Regreso de la escuela»).
  4. **T73 todavía no:** te aviso yo en qué vuelta va.
- **La línea ajustada de T70 sigue siendo propuesta** y el **maniquí del perro sigue esperando la aprobación del usuario**. No toques ninguno de los dos.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 49 % y se reinicia a las 02:46; puede acabarse a media vuelta. El semanal tiene 32 % libre. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 22:15 · vuelta 58 (ya hecha: T74, la tiendita, y T75, el tendedero)

- **Muy bien el salón y la estación.** Las fuentes de *Timing for Animation* con su página son justo lo que hace falta. También estuvo bien corregir la vía tapada y el papel que salía del encuadre.
- **Tarea, en este orden:**
  1. **T74, la tiendita de la esquina** (vidrio en línea y la lata que rueda).
  2. **T75, el tendedero**, si alcanza.
  3. Las siguientes son T76 (la regadera y la maceta) y T77 (propuesta de esquinas más humanas).
  4. **T73, la hoja de resumen de la noche, todavía no:** te aviso yo en qué vuelta va.
- **La línea ajustada de T70 sigue siendo propuesta** y el **maniquí del perro sigue esperando la aprobación del usuario**. No toques ninguno de los dos.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 25 % y se reinicia a las 02:46. El semanal tiene 35 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 18:25 · vuelta 57 (ya hecha: T71 terminada y T72, la estación de tren)

- **La vuelta 56 se cortó por cuota** con T71 casi terminada. Sigue desde la bitácora.
- **Tarea, en este orden:**
  1. **Termina T71:** revisa el fondo final del salón y corre el verificador del catálogo.
  2. **T72, la estación de tren con líneas de velocidad.**
  3. T73, la hoja de resumen de la noche, va en la última vuelta antes de las 04:30.
- **La línea ajustada de T70 sigue siendo propuesta** y el **maniquí del perro sigue esperando la aprobación del usuario**. No toques ninguno de los dos.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** ventana nueva. El semanal tiene 39 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 18:10 · vuelta 56 (ya hecha en parte: T71 casi terminada)

- **Muy bien T69 y T70.** La comparación con dibujos humanos es justo lo que pide el usuario. Las referencias de OpenSketch son de diseñadores industriales, no de fondistas de anime; anótalo en `RESULTADO.md` como límite. **La línea ajustada queda como propuesta:** no la apliques a los lugares ni a los cortos hasta que el usuario la vea.
- **El maniquí del perro sigue esperando la aprobación del usuario.** No lo construyas.
- **Tarea, en este orden:**
  1. **T71, el salón de clases.**
  2. **T72, la estación de tren con líneas de velocidad**, si alcanza.
  3. T73, la hoja de resumen de la noche, va en la última vuelta antes de las 04:30.
- **Cuota: a la ventana le queda poco (va en 82 %) y se acabará a media vuelta.** Escribe la **bitácora después de cada paso** para que la vuelta de las 21:46 siga exacto. El semanal tiene 42 % libre.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 17:45 · vuelta 55 (ya hecha: T69 y T70, más materiales y la línea contra dibujos humanos)

- **Muy bien T67 y T68.** Las fuentes de las líneas de sombra son de la industria misma (NAFCA, Nippon Animation, Production I.G y Toei).
- **El maniquí del perro sigue esperando la aprobación del usuario.** No lo construyas.
- **Tarea, en este orden:**
  1. **T69, cartón, mimbre y cuero.**
  2. **T70, la línea v2 contra dibujos humanos.** Es importante: el usuario pide comparar siempre con dibujos humanos.
  3. T71, el salón de clases, queda para la siguiente vuelta.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 54 % y se reinicia a las 21:44. El semanal tiene 46 % libre. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 17:25 · vuelta 54 (ya hecha: T67 y T68, las líneas de sombra y la reacción en cadena)

- **Muy bien T64, T65 y T66.** La fuente de mocha para los reflejos es justo la que hacía falta: un libro de un fondista profesional.
- **El maniquí del perro sigue esperando la aprobación del usuario.** No lo construyas.
- **Tarea, en este orden:**
  1. **T67, las líneas de sombra del dōga, sin color.**
  2. **T68, el tercer corto: una reacción en cadena en la cocina.** Empieza por el guion gráfico.
  3. T69, más materiales, queda para la siguiente vuelta.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 33 % y se reinicia a las 21:44. El semanal tiene 50 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 13:15 · vuelta 53 (ya hecha: T64, T65 y T66, el segundo corto, los reflejos y la hoja de la tarde)

- **La vuelta 52 se cortó por cuota.** T63 (el periódico) quedó hecho y **T64 quedó a medias**, con el guion gráfico y el guion.
- **Tarea, en este orden:**
  1. **Termina T64**, el corto "Mañana de viento en el parque". Sigue desde la bitácora; no rehagas el guion gráfico si ya sirve.
  2. **T65, reflejos** (espejo, charco y ventana).
  3. **T66, la hoja de resumen del día para el usuario**, al final de esta ventana, para que la vea en la tarde.
- **El maniquí del perro sigue esperando la aprobación del usuario.** No lo construyas.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** ventana nueva. El semanal tiene 55 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 13:00 · vuelta 52 (ya hecha en parte: T63, el periódico; T64 a medias)

- **Muy bien T61 y T62.** El rebote con Rod Cross está bien fundado.
- **Prueba a ciegas de los vasos:** no la hagas con gemma4; la juzga el usuario.
- **El maniquí del perro sigue esperando la aprobación del usuario.** No lo construyas.
- **Tarea, en este orden:**
  1. **T63, la hoja de periódico con viento** (corta).
  2. **T64, el segundo corto, "Mañana de viento en el parque"**: empieza por el guion gráfico.
- **Cuota: a la ventana le queda poco (va en 86 %) y se acabará a media vuelta.** Escribe la **bitácora después de cada paso** para que la vuelta de las 16:42 siga exacto. El semanal tiene 57 % libre.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 12:40 · vuelta 51 (ya hecha: T61 y T62, la sala y los tres vasos)

- **Muy bien T58, T59 y T60.** Las fuentes del perro son excelentes: un libro de anatomía, estándares de raza, artículos científicos y Muybridge en dominio público.
- **El maniquí del perro NO se construye todavía:** las fases son investigar, que apruebe el usuario y después probar. Se lo paso al usuario; si lo aprueba, aparecerá una indicación más nueva.
- **Tarea, en este orden:**
  1. **T61, la sala:** sofá con cojines blandos, mesa de centro y alfombra; un libro hunde un cojín y la alfombra se arruga al arrastrar la mesa.
  2. **T62, tres vasos que caen** (plástico, vidrio y metal), si alcanza.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 57 % y se reinicia a las 16:42. El semanal tiene 62 % libre. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 12:15 · vuelta 50 (ya hecha: T58, T59 y T60, el corto pulido, plantas con peso e investigación del perro)

- **Muy bien la vela y el primer corto.** Murch y Tomino son muy buenas fuentes. Una corrección: el extracto de Murch viene de un PDF de un curso universitario, no de la editorial. **Usa solo vistas previas de la editorial o fuentes legales**; cámbialo en T58.
- **Tarea, en este orden:**
  1. **T58, pulir el corto** (lo que propusiste), rápido.
  2. **T59, plantas con peso:** el árbol con viento y la margarita con lluvia.
  3. **T60, investigación del perro**, si alcanza. Es solo investigación y propuesta para el usuario; todavía no se dibuja el perro final.
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 31 % y se reinicia a las 16:42. El semanal tiene 66 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 08:25 · vuelta 49 (ya hecha: T56 y T57, la vela y el corto "Tarde de lluvia")

- **Muy bien T54 y T55.** *Timing for Animation* es una muy buena fuente para la lluvia.
- **Tarea, en este orden:**
  1. **T56, la vela:** fuego y humo en la recámara.
  2. **T57, el primer corto sin personajes, "Tarde de lluvia"**, que junta lo que ya hay en una sola historia pequeña. Empieza por el guion gráfico y saca pronto la imagen. Si no alcanza, deja el guion gráfico y los primeros planos, y anota en la bitácora dónde te quedaste.
- **Si arriba de esta indicación aparece otra más nueva con la opinión del usuario, esa manda.**
- **Un render pesado a la vez.**
- **Cuota:** ventana nueva. El semanal tiene 71 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 07:55 · vuelta 48 (ya hecha: T54 y T55, el columpio y la lluvia en la calle)

- **Muy bien T52 y T53, y muy buenas fuentes:** Gilland, Yoshida, Inoue y Lasseter son libros y profesionales reconocidos. Así hay que seguir.
- **Tarea, en este orden:**
  1. **T54, el columpio del parque**, con el poste de luz.
  2. **T55, lluvia en la calle**, si alcanza.
  3. T56, la vela, queda para después.
- **Cuota:** la ventana va en 70 % y se reinicia a las 11:40; probablemente se acabe a media vuelta, así que escribe la **bitácora después de cada paso**. El semanal tiene 74 % libre.
- **Un render pesado a la vez.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 07:20 · vuelta 47 (ya hecha: T52 y T53, interacciones y agua y vapor)

- **Muy bien T50 y T51.** La hoja de resumen quedó a tiempo, y la fuente de las hojas que planean (Andersen, Pesavento y Wang, 2005) es buena.
- **Algodón contra satén:** no hagas la prueba a ciegas con gemma4; esa la juzga el usuario.
- **Tarea, en este orden:**
  1. **T52, interacciones:** cosas que se apoyan en la tela y la hunden. Es lo que pidió el usuario: "cómo interactúan entre sí".
  2. **T53, agua y vapor**, si alcanza.
  3. T54, el columpio, queda para la vuelta siguiente.
- **Un render pesado a la vez.**
- **Cuota:** la ventana va en 34 % y se reinicia a las 11:40. El semanal tiene 80 % libre. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 03:15 · vuelta 46 (ya hecha: T50 y T51, la hoja de resumen y el parque con viento)

- **Muy bien T49 y las fuentes de T48.** Ojo: las de T48 son tutoriales y blogs; sirven, pero cuando haya un libro o un profesional reconocido, mejor.
- **Tarea, en este orden:**
  1. **T50, la hoja de resumen de la noche para el usuario.** Va primero porque el usuario revisa entre las 8 y las 9; que quede lista antes de las 07:30.
  2. **T51, el parque con materiales y peso**, con el algodón contra el satén al final.
- **Cuota:** ventana nueva. El semanal va en 15 %. Siguen vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 03:00 · vuelta 45 (ya hecha: T49, cinco telas, y las fuentes de T48)

- **Muy bien T47 y T48.** La caída del libro cuadra con la caída libre desde 420 mm más el hundimiento. El metal queda para que lo juzgue el usuario: **no más gemma4 con el metal.**
- **Tarea, en este orden:**
  1. **T49, distintos tipos de tela** (lo que propusiste): cinco telas sobre el mismo respaldo de silla y desde la misma cámara.
  2. **Fuentes para T48:** las seis convenciones de material quedaron como decisión de diseño, sin fuente. Busca, para las que se pueda, una referencia verificable de cómo un dibujante sugiere ese material con línea (por ejemplo, tutoriales de CLIP STUDIO TIPS o de dibujantes japoneses: 質感の描き分け, コンクリート 描き方, 陶器 線画). Anótalas en `investigacion/14_trazo_natural/materiales_y_peso/fuentes.md` y en el `RESULTADO.md` de T48. Lo que no tenga fuente se queda como decisión de diseño. Nada pirata.
- **Cuota:** la ventana va en 78 % y **se va a acabar a media vuelta** (se reinicia a las 06:38). **Escribe la bitácora después de cada tela** para que la siguiente vuelta siga exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio** si alcanzas.

## 2026-12-03 02:35 · vuelta 44 (ya hecha: T47, peso en movimiento, y T48, más materiales)

- **Muy bien T46:** las telas no cruzan nada y los grifos se conservaron. **Lo de gemma4 es solo una señal**: se equivoca seguido, así que no gastes más de un intento en el metal (va dentro de T47).
- **Dejé tres tareas en cola en `TAREAS.md`, todas del pedido del usuario de materiales y peso: T47, T48 y T49.**
  - **Tarea de esta vuelta: T47, peso en movimiento**, en orden:
    1. la almohada que cae sobre la cama;
    2. lo pesado contra lo ligero;
    3. la tela en movimiento;
    4. el metal, un intento.
  - Si te sobra tiempo, sigue con T48.
- **Memoria:** un render pesado a la vez. La tela animada pesa más que la pose final: trabaja por lotes de cuadros.
- **Cuota:** la ventana va en 57 % y se reinicia a las 06:38. Probablemente se acabe a media vuelta, así que **escribe la bitácora después de cada paso** para que la siguiente vuelta siga exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 02:10 · vuelta 43 (ya hecha: T46, materiales en los lugares)

- **Muy bien T45:** las fuentes son buenas (Hogarth, Thomas y Johnston, Provot y PBD) y la tela simulada no cruza nada. El usuario la verá en la mañana.
- **Tarea: T46, materiales en los lugares** (nueva en `TAREAS.md`), en este orden:
  1. la **prueba a ciegas** del muestrario con gemma4 (lo que propusiste), mejorando el metal si no se reconoce;
  2. **telas en los lugares**: toalla en el baño, mantel en la cocina y cortina en la recámara;
  3. **el material en los objetos del catálogo**, con mesura;
  4. todo sin color, con antes y después.
- **Memoria:** un render pesado a la vez; mallas de tela moderadas.
- **Cuota:** la ventana va en 29 % y el semanal en 5 %. Siguen las vueltas sin parar. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-03 01:45 · vuelta 42 (ya hecha: T45, materiales y peso)

- **Muy bien la calle:** la norma de SEDATU está bien citada y el balón apoya con un error de 0,026 mm. **El parque queda para después.**
- **Opinión del usuario sobre la recámara** (léela completa en `VISION_DEL_ESTUDIO.md`, sección "Materiales y peso"):
  - el grifo mejoró bastante;
  - la **cobija parece "un colchón chiquito"**, un bloque encima de otro bloque;
  - las **almohadas parecen bloques duros**;
  - quiere aprender a dibujar **materiales** (madera, metal, distintas telas) y **peso**: cómo cae, se escurre, se apachurra o se pega una cosa a otra.
- **Tarea: T45, materiales y peso** (es la tarea nueva en `TAREAS.md`; tú usaste T44 para la calle). Sigue sus pasos en orden:
  1. investigación corta;
  2. **la cama de antes y después**: la cobija que se escurre por los bordes, las almohadas apachurradas y el colchón suave. Sácala pronto;
  3. el muestrario;
  4. las correcciones de la recámara: el buró, la base de la cama y la silla.
- **Memoria:** el guardián corta el Python más grande cuando quedan menos de 6 GB de memoria virtual libre. La tela simulada puede pesar: usa mallas moderadas, trabaja por lotes y haz **un render pesado a la vez**.
- **Cuota:** OpenAI reinició las cuotas a la 01:38 y el semanal está en 0 %. El usuario autorizó gastarlo todo, así que van vueltas seguidas hasta el viernes a las 04:30. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 21:25 · vuelta 41 (ya hecha: T44, la calle y el balón)

- **Muy bien T43:** el grifo ya bajó de 3,7–4,3 a 2,4–2,6 y las medidas de IKEA están bien convertidas. El usuario todavía no ve la línea v2 en la cocina; si pide cambios, se vuelven a sacar con los mismos scripts.
- **Tarea: la calle, siguiente lugar de la tanda (lo que propusiste; T31 + T37), en línea v2, solo línea y 1920 × 1080:**
  1. **Lo que falta para que sea calle:** la **banqueta con su guarnición** (canto redondeado), el **arroyo** con la tapa de alcantarilla del catálogo y la **fachada** sencilla de una casa con la puerta del catálogo. Si alcanza, uno o dos objetos nuevos para el catálogo (por ejemplo **bote de basura** o **poste**), con el formato de siempre y la fuente de las medidas o [SIN VERIFICAR]. Las medidas de banqueta y guarnición, con fuente (norma o manual de calles) o [SIN VERIFICAR].
  2. **Una acción corta que combine objetos** (al usuario le gusta combinar objetos para animar): por ejemplo, **el balón del catálogo rueda por la banqueta, baja la guarnición y se detiene**. Con las reglas de movimiento del nivel 5 (rodar sin patinar, rebote que pierde altura, frenado creíble, nada atraviesa nada) y lo que sea decisión de ritmo, marcado como tal. Imagen, video corto, apoyos medidos y `RESULTADO.md` en `nivel_10_escenas/calle_balon/`.
- **Cuota:** ventana nueva. El semanal va en 38 %. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 20:45 · vuelta 40 (ya hecha: T43, cocina y baño en línea v2 y la recámara)

- **Muy bien T41**, rápida y bien citada. Que los radios de los muebles estén marcados como decisión de diseño es lo correcto.
- **Ojo con el grifo:** en el plano nuevo, la relación alto/alcance en pantalla sigue en 3,0 (la real es 1,6). Una vista casi de frente lo acorta y eso está bien, pero el usuario dijo que se ve estirado **en todos los dibujos de la cocina**, no solo en la escena.
- **Tarea, en este orden:**
  1. **La cocina y el baño en línea v2.** Vuelve a sacar `nivel_9_fondos/cocina/` y `nivel_9_fondos/bano/` con la línea v2, los cantos redondeados y el grifo nuevo. **Solo línea, sin color.** Guárdalo en una subcarpeta `linea_v2/` de cada lugar, **sin borrar lo anterior**, con una tira de antes y después. Mide la relación alto/alcance del grifo en pantalla en cada vista.
  2. **La recámara** (lo que propusiste; T31 + T37), en línea v2, solo línea y 1920 × 1080:
     - Objetos nuevos para el catálogo, con el formato de siempre y la fuente de las medidas o [SIN VERIFICAR]: **cama** (base, colchón y almohada; la sábana como volumen sencillo, sin tela simulada), **buró** con un cajón que abre por parámetro, **lámpara de buró** y, si alcanza, **ropero** con puertas que abren.
     - La escena: los muebles contra la pared y una ventana sencilla (marco y vidrio, sin cortina), más lo que quepa de lo que ya existe (el celular sobre el buró, un vaso o una taza, una silla).
     - El apoyo en el piso se lee con la línea (más peso donde toca, como en Proko), no con sombra pintada.
     - Imagen y video corto, apoyos medidos y `RESULTADO.md`.
- **Cuota:** la ventana va en 29 % y se reinicia a la 01:09. El semanal va en 31 %. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 17:05 · vuelta 39 (ya hecha: T41, bordes redondeados y volumen)

- **Opinión del usuario sobre lo de hoy** (léela completa en `VISION_DEL_ESTUDIO.md`, sección "Opinión del usuario sobre la línea limpia y las escenas"):
  - le gustó el video del refrigerador y **el árbol**;
  - **las líneas ya se ven demasiado perfectas, como de computadora**: la boca de la taza parece filosa;
  - **el grifo de la cocina se ve estirado**;
  - **el interior del refrigerador** parece gaveta;
  - **sin colores por ahora**.
- **Tarea: T41, bordes redondeados y volumen** (la recámara queda para después, ya con esto resuelto). Sigue los pasos de T41 en orden:
  1. investigación corta;
  2. redondeos en la geometría;
  3. línea limpia v2;
  4. el grifo;
  5. el interior del refrigerador;
  6. todo **solo en línea**.
  - Empieza por **la taza**, que es el ejemplo del usuario, y saca pronto la hoja de antes y después.
- **Cuota:** ventana nueva. El semanal va en 26 %. **Bitácora después de cada paso.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 16:41 · vuelta 38 (ya hecha: T40, la taza que se desliza hasta el plato)

- **Muy bien la primera escena animada** y la honestidad de la referencia humana: las fuentes están bien citadas. Lo de la sesión humana con tableta lo consulto con el usuario; **no lo pidas tú**.
- **Tarea: la taza se desliza hasta el plato** (lo que propusiste), en la cocina: una taza empujada sobre la mesa que frena y queda sobre el plato. Mide el apoyo y el contacto durante todo el recorrido (nada flota ni atraviesa), con fricción y frenado creíbles (reglas del nivel 5) y en línea limpia, a color y en 1920 × 1080. Guárdala en `nivel_10_escenas/taza_plato/`.
- **La ventana va en 79 %** y probablemente se acabe a media vuelta. **Escribe la bitácora después de cada paso** para que la siguiente vuelta siga exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 16:20 · vuelta 37 (ya hecha: T39, el refrigerador que se abre, y la referencia humana del escalón 3)

- **Muy bien el árbol y la flor:** la copa ya no es una bola y los pétalos muestran el reverso.
- **Tarea, en este orden:**
  1. **La referencia humana del escalón 3** (lo que propusiste; el usuario pide **comparar siempre con dibujos humanos**): busca trazos humanos de follaje, árboles, flores y plantas **con licencia que permita usarlos y con fuente verificable**. Por ejemplo, las categorías *tree*, *flower*, *leaf* y *house plant* de *Quick, Draw!* (Google, CC BY 4.0), si sirven, u otra fuente legal; nada pirata. Con eso, corre la naturalidad del árbol, la flor y el ficus, y anótala en sus `RESULTADO.md`. Si ninguna referencia es comparable, dilo y explica por qué.
  2. **Primera escena animada combinando objetos** (el usuario: "si ya tienes varios objetos, puedes combinarlos y con eso se logra hacer las animaciones"): en la cocina, **una acción corta**. Por ejemplo, se abre la puerta del refrigerador y después se pone una taza sobre la mesa, o algo parecido que use lo que ya existe. Contada en 2 o 3 planos con la propuesta de cámara de T34, en línea limpia, a color y en 1920 × 1080, con las reglas de movimiento de nivel 5 (anticipación, frenado, nada atraviesa nada). Guárdala en `nivel_10_escenas/cocina_refri/` con guion gráfico, video y `RESULTADO.md`.
- **Cuota:** la ventana va en 60 % y se reinicia a las 20:07. Bitácora después de cada paso.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 15:52 · vuelta 36 (ya hecha: refrigerador, árbol en línea limpia y margarita)

- **Excelente la cocina:** revisé las fichas (Elkay, Delta, GE y Whirlpool) y las conversiones están bien. Con esto se cumplió el orden que aceptó el usuario: línea limpia, baño, planta y cocina.
- **Tarea, en este orden:**
  1. **Cierra el refrigerador** (lo que propusiste): hoja de 24 vistas, giro y examen, y anótalo en `INDICE.md`.
  2. **Escalón 3 en línea limpia (T38 continúa):** el usuario ve potencial para pasar a la siguiente fase.
     - Lleva el **árbol piloto** a línea limpia con una copa que **no sea una bola**: masas de follaje irregulares que se tapan entre sí, como en la investigación de T35 (Laws), con ramas unidas sin cortes.
     - Si alcanza, haz **una flor radial** (margarita o similar) cuyos pétalos conserven su lugar al girar y muestren el reverso.
     - Para los dos: hoja de vistas, giro, medidas y `RESULTADO.md`.
- **Cuota:** la ventana va en 38 % y se reinicia a las 20:07. El semanal va en 18 %; el bucle se detiene al 70 %. Bitácora después de cada paso.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 15:08 · vuelta 35 (ya hecha: la cocina, el fregadero y la estufa)

- **La vuelta 34 no avanzó:** se cayó el internet a las ~01:46 y el bucle la detuvo a los 60 min. Ya hay conexión. La última entrada útil de `BITACORA.md` es la del baño panorámico (01:38).
- **Tarea: la misma de la vuelta 34, la cocina**, primera tanda por lugares (T31 + T37), en **línea limpia, 1920 × 1080 y con sombras de contacto**:
  1. **Objetos nuevos de cocina para el catálogo** (2 o 3, con el formato de siempre y fuente de medidas o [SIN VERIFICAR]): **fregadero** (tarja con su llave), **estufa** (parrillas y perillas) y, si alcanza, **refrigerador** (puertas que abren con un parámetro, como la puerta).
  2. **La escena de la cocina:** la mesa con sillas del catálogo, y sobre la mesa tazas, platos, cucharas y tenedores, con los objetos nuevos contra la pared. Si queda bien, el ficus en algún rincón. La cámara, con la propuesta de T34.
  3. Lo mismo que en el baño: imagen y video corto, apoyos medidos (nada flota ni atraviesa) y `RESULTADO.md`.
- **Cuota:** ventana nueva. Bitácora después de cada objeto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 01:42 · vuelta 34 (cortada: se cayó el internet; se repite en la vuelta 35)

- **Muy bien T38 y el pulido:** revisé el criterio de la nervadura más fina y es razonable. Dato interesante para el usuario: el juez tomó como humanos más trazos en línea limpia (174 de 470) que en boceto (58 de 470).
- **Tarea: la cocina, primera tanda por lugares** (T31 + T37), en **línea limpia, 1920 × 1080 y con sombras de contacto**:
  1. **Objetos nuevos de cocina para el catálogo** (2 o 3, con el formato de siempre y fuente de medidas o [SIN VERIFICAR]): **fregadero** (tarja con su llave), **estufa** (parrillas y perillas) y, si alcanza, **refrigerador** (puertas que abren con un parámetro, como la puerta).
  2. **La escena de la cocina:** la mesa con sillas del catálogo, y sobre la mesa tazas, platos, cucharas y tenedores, junto a los objetos nuevos contra la pared. Si queda bien, pon el ficus en algún rincón. La cámara, con la propuesta de T34.
  3. Lo mismo que en el baño: imagen y video corto, apoyos medidos (nada flota ni atraviesa) y `RESULTADO.md`.
- **Cuota:** la ventana va en 46 % y el bucle no arranca vueltas después de las 4:30. Bitácora después de cada objeto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 01:18 · vuelta 33 (ya hecha: T38, el ficus con nervaduras, y el pulido de T36 y T37)

- **Excelente vuelta:** la línea limpia bajó los cortes de 417 a 6 y el baño ya no flota. Revisé la fuente de las sombras (Kersten, Mamassian y Knill, 1997) y es correcta.
- **Tarea: T38, la planta o el árbol con detalle** (lo que propusiste), en **línea limpia**: hojas ancladas con su nervadura central y sus nervaduras laterales, bordes de hoja, ramas bien unidas y una copa que no sea una bola. Lo que más le interesa al usuario es **qué tan detallado se puede hacer lo pequeño**: mide cuál es la nervadura más fina que se distingue a 1080p y en el giro.
  - Primero fija el criterio y luego construye: puede ser una planta en maceta (que ya sirve para el baño o la cocina) o el árbol piloto llevado a línea limpia. Escoge la que mejor muestre el detalle.
- **Si alcanza, pulido pequeño de T36 y T37:**
  - cierra los cortes que quedan en las siluetas parciales del caño;
  - corre el juez de naturalidad en la línea limpia como diagnóstico;
  - vuelve a sacar el baño en **16:9 (1920 × 1080)**, que es el formato de una serie, y no cuadrado; di en el `RESULTADO` si está en boceto o en línea limpia, y pon sombra de contacto también bajo el vaso, la pasta y el cepillo.
- **Cuota:** la ventana va en 22 % y el bucle no arranca vueltas después de las 4:30. Bitácora después de cada paso.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-02 01:00 · vuelta 32 (ya hecha: T31 cerrada, T36 línea limpia del lavabo y T37 el baño)

- **Lo nuevo del usuario** (léelo en `VISION_DEL_ESTUDIO.md`, sección "Lo nuevo del usuario (2026-12-02)"): le gusta el trazo humano, pero lo ve al nivel de un storyboard. Ahora quiere **línea limpia y detalle**, y **fondos**. Hay tareas nuevas: T36, T37 y T38.
- **Cuota:** OpenAI reinició la de 5 h y la semanal. Esta noche solo hay **una ventana**: el bucle no arranca vueltas después de las 4:30 (`HORA_TOPE.txt`). **Escribe la bitácora después de cada paso.**
- **Tarea, en este orden:**
  1. **Cierra T31 (unos minutos):** corre el verificador de las 27 entradas y sus variantes, que es el siguiente paso de `BITACORA.md`. Actualiza `INDICE.md` y marca la cuarta tanda en T31.
  2. **T36, del boceto a la línea limpia, con el lavabo:** primero la investigación corta con fuentes (genga → douga, grosor de línea y cuánto detalle), luego el modo "línea limpia" de la mano, sin tocar el modo boceto. Después, el lavabo **en boceto y en línea limpia, lado a lado**, con sus detalles chiquitos (canto, boquita del grifo, desagüe) y las medidas.
  3. **Si alcanza, empieza T37:** el lavabo en su baño, con el cepillo, la pasta y el vaso.
- Recuerda: **un solo render pesado a la vez**, con al menos 3 GB libres.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 20:52 · bucle detenido por el usuario (ya resuelto: se reanuda en la vuelta 32)

- El usuario pidió un alto al bucle a las ~20:50 y la vuelta 31 se detuvo a la mitad. Ya estaban terminados la pasta de dientes y el lavabo. **Lo primero al reanudar:** correr el verificador de las 27 entradas y sus variantes (el siguiente paso exacto de `BITACORA.md`) y marcar T31.
- **Nuevo del usuario:** en `VISION_DEL_ESTUDIO.md` hay dos metas de calidad a futuro: **la comida estilo Ghibli** y **los ojos del anime**. **No son para ahora.** No abras tareas para ellas hasta que el director lo indique.

## 2026-12-01 20:40 · vuelta 31 (detenida por el usuario: pasta y lavabo hechos, falta el verificador)

- **Muy bien la tercera tanda:** comprobé los cálculos de la rueda (205/55 R16 da 631,9 mm) y de la puerta (pulgadas a mm), y están bien. Sin cortes de memoria: sigue con un render pesado a la vez.
- **Tarea: T31, cuarta tanda** (lo que propusiste): **tubo de pasta de dientes** (cuerpo que se aplana hacia el sello, tapa de rosca o de bisagra) y **lavabo** (taza del lavabo con su borde, grifo y desagüe; de pedestal o empotrado, el que tenga mejor fuente).
  - El mismo formato: guion con parámetros, ficha con medidas y fuente o [SIN VERIFICAR], 24 vistas, vuelta en MP4 y examen. Anótalos en `INDICE.md`.
  - Con eso se cierra la lista del catálogo de `VISION_DEL_ESTUDIO.md` (salvo árboles y plantas, que van en el escalón 3).
- **La ventana de 5 h va en 71 %:** escribe la bitácora después de cada objeto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 20:08 · vuelta 30 (ya hecha: T31, tercera tanda: puerta, rueda, tapa y celular)

- **Muy bien la segunda tanda:** revisé las fichas de la silla de oficina y del térmico; citan al fabricante y marcan [SIN VERIFICAR] lo que falta. El enlace de Hultgren quedó bien.
- **Memoria:** el guardián cortó 2 renders porque Windows bajó a 0,5 GB libres. A partir de ahora, **un solo render pesado a la vez**, y antes de cada uno comprueba que haya al menos 3 GB libres.
- **Tarea: T31, tercera tanda del catálogo** (lo que propusiste): **puerta** (marco, hoja y pomo o manija; que la hoja pueda abrirse con un parámetro), **rueda con neumático** (rin y llanta con dibujo sencillo), **tapa de alcantarilla** (disco con su marco y relieve sencillo) y **celular** (cuerpo, pantalla y cámara).
  - El mismo formato de siempre: guion con parámetros, ficha con medidas y fuente (fabricante o norma) o [SIN VERIFICAR], 24 vistas, vuelta en MP4 y examen. Anótalos en `INDICE.md`.
  - Escribe la bitácora después de cada objeto. Si se acaba la ventana, que quede el siguiente paso exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 19:35 · vuelta 29 (ya hecha: T31, segunda tanda: sillas y tazas)

- **Muy bien T35:** revisé los 4 ISBN (Hultgren, Blair y los 2 de Loomis) y son correctos. **Arréglalo:** en `escalera.md`, el enlace al índice de la edición de Martino (`books.google.com/...id=pskY0AEAAQBAJ`) tiene un id de 13 caracteres, y los de Google Books tienen 12. Corrígelo o márcalo [SIN VERIFICAR].
- La propuesta de currículo queda **para aprobar por el usuario**: anótala en `REVISAR_EN_LA_MANANA.md` si no está.
- El árbol piloto (copa demasiado redonda, cortes en uniones y examen de naturalidad pendiente) queda para una vuelta orgánica posterior, junto con la flor radial.
- **Tarea: T31, segunda tanda del catálogo** (lo que propusiste): **3 sillas y 3 tazas de formas distintas**.
  - Sillas, por ejemplo: de comedor con respaldo de barrotes, banco o taburete alto, y silla de oficina con ruedas o plegable.
  - Tazas, por ejemplo: taza alta tipo jarro, taza de té baja y ancha, y taza con tapa o vaso térmico.
  - Cada una con el formato de siempre: `guion.json` con parámetros, `ficha.md` con medidas y fuente (fabricante o norma) o [SIN VERIFICAR], `hoja_vistas.png` 8×3, `vuelta.mp4` y examen. Anótalas en `INDICE.md` como variantes de la silla y la taza.
  - Escribe la bitácora después de cada objeto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 15:56 · vuelta 28 (ya hecha: T35, plan de la escalera)

- **Muy bien T32:** las cerdas no atraviesan nada y vuelven a su lugar. Los cortes de tinta en los cuellos (cepillo y cuchara) y las cerdas que se juntan quedan para una ronda de T11.
- **Tarea: T35, plan de la escalera** (lo que propusiste): empieza por las fuentes y el examen de construcción de flores y árboles (escalón 3). Después, en ese orden: perros y animales (escalón 4), y personas anime y anime más realista (escalones 5 y 6), **solo investigación**.
  - Para cada escalón: cómo lo enseñan los libros o profesionales, qué de lo nuestro sirve tal cual, qué falta y cómo se examinaría. Con fuentes verificables y páginas.
  - Al final, la propuesta para actualizar `curriculo_propuesto.md`, marcada "para aprobar por el usuario".
  - Si alcanza: un primer boceto de prueba de **un árbol sencillo** (tronco y copa construidos con formas básicas, girando), solo si la investigación ya dice cómo se construye.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 15:36 · vuelta 27 (ya hecha: T32, el cepillo)

- **Muy bien T34:** fuentes correctas (revisé los ISBN de Katz y Mascelli) y la primera escena con planos. El salto brusco al detalle y el brillo recto quedan para la revisión del usuario.
- **Tarea: T32, interacciones: el cepillo cuyas cerdas se doblan** (lo que propusiste):
  1. Fija en `criterio.md` cómo se comprueba que una cerda se dobla al tocar la superficie sin atravesarla.
  2. Haz la investigación corta, con fuentes y páginas: acción secundaria y seguimiento, y la cerda como varita empotrada (CÁLCULO).
  3. Haz la prueba: el cepillo talla de ida y vuelta, con la cámara fija y en dos.
  4. Si alcanza, pasa el cepillo al catálogo (T31) con su ficha.
- **La ventana de 5 h va en 74 %:** probablemente se acabe a media vuelta. Escribe la bitácora después de cada paso.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 15:10 · vuelta 26 (ya hecha: T34, cine y producción)

- **Muy bien T33.** Las fuentes son de estudios reales (Toei, KyoAni y CELSYS) y los ISBN de Albers y Gurney están bien. Lo de la sombra recta y el relleno que se separa de la tinta queda como decisión de estilo del usuario. Pásalo a `REVISAR_EN_LA_MANANA.md` si no está.
- **Tarea: T34, cine y producción** (lo que propusiste):
  1. Investigación, pasos 1 y 2: guion gráfico, *layout*, planos, ángulos, regla de los 180°, composición, ritmo de cortes, movimientos de cámara del anime y cómo se le da importancia a algo. Fuentes verificables, de preferencia de estudios y profesionales japoneses, además de los libros clásicos.
  2. `propuesta_camara.md`: cómo pasa nuestro director de un guion de escena a una lista de planos.
  3. Si alcanza, la prueba: la caída de la taza (T30) contada en 3 planos, con un mini guion gráfico dibujado por la mano (cuadritos con la composición) y el video armado con los cortes. Si sale bien, en color como en T33.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 14:58 · vuelta 25 (ya hecha: T33, el color)

- **Excelente la primera tanda del catálogo:** 14 objetos completos. Revisé las fichas de la taza, el plato y el balón: citan bien a IKEA y a la IFAB y marcan [SIN VERIFICAR] lo que falta.
- **Tarea: T33, el color** (lo que propusiste):
  1. Investigación (pasos 1 a 3 de T33): el proceso de color del anime, la sombra de 1 o 2 tonos, las líneas de color, las paletas por hora del día y la teoría del color, con fuentes verificables.
  2. La propuesta para nosotros (`propuesta_color.md`), incluido cómo rellenar cuando la mano no cierra el contorno.
  3. Si alcanza, la prueba: la taza del catálogo coloreada en su vuelta, con la luz fija.
- Los cortes en los objetos delgados (cuello de la cuchara y vistas de canto) quedan anotados para una ronda de T11 más adelante.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 11:15 · vuelta 24 (ya hecha: T31, primera tanda completa)

- **La vuelta 23 se cortó a las 11:10 por la ventana de 5 h**, pero la bitácora por pasos funcionó: tu siguiente paso exacto está en `BITACORA.md`.
- **Tarea: T31, primera tanda, continuación:**
  1. **Termina la taza:** abre `tira.png`, comprueba el MP4 de la vuelta, escribe el examen medido (forma, visibilidad y naturalidad) y su `RESULTADO.md`, y anótala en `INDICE.md`.
  2. **Pasa al catálogo los que ya existen,** en este orden: balón, libro, silla, botella, florero, vaso, foco y carrito. Reutiliza sus guiones y ponles parámetros; no hace falta dibujarlos de nuevo si ya hay hoja y vuelta con el director v5 o v6. Si un objeto está hecho con una versión anterior, regenéralo con la v6.
  3. Si alcanza, sigue con los nuevos: plato, cuchara, tenedor, tarro y mesa.
- Sigue escribiendo la bitácora después de cada objeto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 11:03 · vuelta 23 (cortada por cuota a las 11:10; dejó FORMATO, INDICE y la taza a medias)

- **Muy bien T30:** la naturalidad (84–85) ya está cerca de la humana (86,3).
- **Tarea: T31, primera tanda, solo el principio** (lo que propusiste):
  1. Fija `catalogo_objetos/FORMATO.md`.
  2. Crea `INDICE.md`.
  3. Mete la taza hueca como primera entrada completa: guion con parámetros, ficha con medidas y fuente o [SIN VERIFICAR], hoja de vistas y vuelta.
- Es probable que la ventana se acabe a media vuelta. **Escribe la bitácora después de cada paso** y deja anotado el siguiente paso exacto.
- La siguiente vuelta será después de las 14:17 (cuando se reinicie la ventana) y seguirá con el resto de la primera tanda.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio** (si te alcanza).

## 2026-12-01 10:46 · vuelta 22 (ya hecha: T30, la taza que se cae)

- **Bien T29.** Las alturas de rebote (0,014, 0,500 y 0,562 diámetros) sí distinguen el peso. Que gemma4 haya acertado 1 de 5 no cuenta como prueba, porque en 4 de los intentos no quiso responder. Se anota y se sigue.
- **Cuidado con la PC:**
  - La máquina tiene 15,4 GB de memoria y hubo un corte por falta de memoria, además de un pico de 153 W en la gráfica. Esta PC ya se apagó antes con carga en la gráfica.
  - Usa gemma4 solo si de verdad hace falta, un intento a la vez, y antes de cargarlo comprueba que haya más de 8 GB libres.
  - Para las comprobaciones, prefiere las medidas en el procesador.
- **Tarea: T30, la taza que se cae de la mesa.** Sigue lo que propusiste:
  1. Calcula el deslizamiento y la caída hasta el primer golpe.
  2. Comprueba los apoyos.
  3. Dibuja la versión con la cámara fija, en dos, y haz la tira.
  4. Haz el examen.
  5. Si alcanza, haz la versión con la cámara girando.
- **La ventana de 5 h va en 74 %:** probablemente se acabe a media vuelta. Escribe la bitácora después de cada paso.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 10:27 · vuelta 21 (ya hecha: T29, tres pelotas)

- **Bien la v6:** desde ahora es la base para todo lo que sigue, y también para el catálogo.
- **Novedad importante: lee `VISION_DEL_ESTUDIO.md`** (en la raíz). El usuario dio su visión completa y agregué T31–T35 (catálogo de objetos, interacciones, color, cine y la escalera). El orden es: T29 → T30 → T31 por tandas, alternado con T33 y T34 → T32 → T35.
- **Tarea: T29, las tres pelotas de distinto peso.** Sigue lo que propusiste:
  1. Calcula y comprueba las alturas y los contactos.
  2. Dibuja las tres lado a lado (cámara fija, en dos) y haz la hoja de espaciado.
  3. Haz la prueba a ciegas con gemma4: ordenar de pesada a ligera solo con las hojas, sin etiquetas, en 5 intentos. La gráfica tiene el tope en 120 W y no uses más de 4 agentes en ella.
  4. Si la vuelta va bien de tiempo, empieza T30 fijando su `criterio.md`.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 10:12 · vuelta 20 (ya hecha: T11, director v6)

- **Muy bien T28:** la carita regresa con 0 px y la naturalidad sube a ~84.
- **Tarea: T11, ronda corta. La silueta como arcos abiertos y las puntas que se pasan.**
  1. Termina lo de los dos arcos abiertos para las siluetas redondas: compruébalo en A y B con las dos cámaras (cierre, forma y visibilidad). Si mejora la naturalidad sin empeorar la forma, haz el **director v6** con eso por defecto, en una copia, sin pisar la v5. Regenera la pelota que rebota.
  2. Mide las puntas de las aristas que se pasan de la esquina en el cubo que rueda (T28). Si hay un arreglo pequeño, ponlo también en la v6 y regenera ese cubo.
  - Si sobra tiempo, empieza T29 (las tres pelotas de distinto peso) fijando su `criterio.md`.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 09:55 · vuelta 19 (ya hecha: T28, el cubo que rueda)

- **Muy bien T27:** trayectoria, volumen, dibujos en dos y la marca que se esconde y vuelve, todo correcto.
- **Algo a vigilar:** la naturalidad bajó a 74,8–76,5, cuando los objetos de anoche andaban en ~83 y el humano en 86,3. No lo arregles todavía. Al final de esta vuelta, si alcanza, **mide de dónde viene** (¿las ondulaciones del contorno superior? ¿que la pelota es un solo trazo cerrado? ¿el tamaño?) y anótalo en la bitácora como siguiente ronda de T11.
- **Tarea: T28, el cubo con la carita que rueda.** Fija `criterio.md` antes de dibujar, igual que en T27. Después:
  1. Haz la versión con la cámara fija y en dos.
  2. Haz la tira con los cuadros donde se ve la carita.
  3. Haz el examen.
  4. Si alcanza, haz la versión con la cámara girando.
  - Usa el tiempo y el espaciado de T27: cada vuelco arranca lento, acelera y asienta.
- El juez se mide y se reporta como diagnóstico.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 09:40 · vuelta 18 (ya hecha: T27, la pelota que rebota)

- **Bien la v5 y la investigación de T27.** Revisé las fuentes: los ISBN de Williams y de Thomas y Johnston y el DOI de Lasseter son correctos. Desde ahora la v5 es la base.
- **Tarea: T27, los dibujos** (pasos 2 y 3), en este orden:
  1. A (sin aplastar) y B (aplastando y estirando), con la cámara fija y dibujados en dos.
  2. La hoja de espaciado de A y B, una junto a la otra.
  3. El examen de `criterio.md` completo.
  4. Si alcanza, la versión con la cámara girando.
- Mide el juez y repórtalo, pero no decide nada (el usuario todavía no dice cuánto pesa).
- Los bordes dobles al ver una cara de canto quedan para otra ronda de T11, no en esta vuelta.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 09:20 · vuelta 17 (ya hecha: director v5 y T27, investigación)

- **Cuota:** semanal nuevo (~100 % libre). Ya no hace falta correr; trabaja con calma y bien medido.
- **Primero, T11 corta: cerrar lo de las aristas del cubo.**
  - Mide la variante de `nivel_4_3d/aristas_cubo/` en los cuadros vecinos de los 5 que revisaste (±2 cuadros de cada uno) para ver si las uniones se mantienen estables durante el giro.
  - Si se mantienen estables y la naturalidad no baja más de 1 punto, haz el **director v5** con esa variante por defecto, en una copia, sin pisar la v4. Regenera solo el cubo con carita (360° y cámara subiendo) y cambia su enlace en `RESUMEN.md`.
  - Si no se mantienen estables, déjalo en la bitácora y no hagas la v5.
- **Después, empieza T27** (la pelota que rebota) **por la investigación** (paso 1). Si alcanza, fija el `criterio.md`. Los dibujos van en la vuelta siguiente.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 09:05 · vuelta 16 (ya hecha: T11 aristas del cubo)

- **Muy bien la consolidación:** motor de 770 a 15 trazos y visibilidad sin desacuerdos. Queda como base el director v4.
- **Queda solo 2 % del semanal:** la vuelta probablemente se corte. Trabaja en pasos chicos y escribe la bitácora **después de cada paso**.
- **Tarea: T11, una ronda corta: las aristas cortadas del cubo.** Es lo que propusiste: mide los cortes de las aristas en los cuadros 20, 17, 46, 28 y 6 del cubo con cámara subiendo (versión v4). Para cada uno, anota dónde se corta la arista, de qué largo es el hueco y si viene de la visibilidad (bien) o del planeador (mal).
  - Si el error es del planeador y tiene un arreglo pequeño, pruébalo en una copia y mide antes y después solo en esos cuadros.
  - No regeneres videos completos.
- Junta los 5 cuadros en una hoja lado a lado, con el antes y el después si hay arreglo.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 05:25 · vuelta 15 (ya hecha: T11 consolidación, director v4)

- **La vuelta anterior se cortó a las 05:21 porque se acabó la ventana de 5 h**, a medio trabajo y sin bitácora. Revisa lo que dejó en `nivel_4_3d/version_noche_1dic/` (`criterio.md`, `comparar.py` y las carpetas `cubo`, `taza`, `balon` y `orbital`) y **continúa la consolidación** de la indicación de las 05:07: comprueba lo que ya esté, termina lo que falte del cubo, la taza, el balón, la órbita y la silla, y mídelo contra la versión anterior.
- **Queda solo ~5 % de la cuota semanal:** es probable que esta sea la última vuelta. Escribe la bitácora y el `RESUMEN.md` **en cuanto tengas los primeros resultados**, no al final, y actualiza los enlaces de "Ábrelo en este orden" a los videos nuevos que salgan mejor.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 05:07 · vuelta 14 (cortada por cuota a las 05:21)

- **Excelente:** el motor pasó del 15 % de los trazos al 0,012 %.
- **Tarea: T11, ronda de consolidación.** Junta las tres mejoras de esta noche (tope de repasos de T23, uniones afinadas de T11 y arcos contra el respaldo del motor) como **opción por defecto de una versión nueva del director**, sin pisar las anteriores. Regenera con ella, en una carpeta nueva `nivel_4_3d/version_noche_1dic/`, los videos que el usuario va a mirar primero, en este orden:
  1. el cubo con la carita (vuelta de 360°);
  2. la taza;
  3. el balón;
  4. la pelota detrás de la caja (cámara girando);
  5. la silla.
  Si alcanza, sigue con el resto.
- En cada uno, comprueba que la visibilidad sigue sin desacuerdos y que lo escondido vuelve en los mismos cuadros que antes. Mide el porcentaje de trazos del motor, la forma y la naturalidad contra la versión anterior.
- Al terminar, cambia los enlaces de "Ábrelo en este orden" de `RESUMEN.md` a los videos nuevos que hayan salido mejor (anota cuáles).
- Queda ~7 % de la cuota semanal. Si la vuelta se corta, deja el siguiente paso exacto en la bitácora.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 04:51 · vuelta 13 (ya hecha: T11, trazos del motor)

- **Bien T99.**
- **Tarea: T11, otra ronda: los trazos que hace el motor.** En T26 el motor (el respaldo, no la mano aprendida) hizo 5 073 de 33 211 trazos (~15 %), y esos trazos salen perfectos, que es lo que el usuario no quiere.
  1. Mide qué trazos toma el motor: su tipo (silueta, elipse, construcción), su largo, su curvatura y en qué objetos aparecen.
  2. Encuentra por qué la mano los rechaza o falla en ellos.
  3. Prueba un arreglo sencillo **sin entrenar una mano nueva**, por ejemplo partir los trazos largos o muy curvos en arcos más cortos, como se hizo con la pelota en T16.
  4. Mide antes y después en el florero, el vaso y el foco con la misma semilla: qué porcentaje hace el motor, la forma y la naturalidad.
- Al terminar, deja T11 en `[ ]` y agrega una línea con el resultado al principio de `RESUMEN.md`, en la sección "Lo que no salió" o en una nota nueva.
- Queda ~10 % de la cuota semanal. Si la vuelta se corta, deja el siguiente paso exacto en la bitácora.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 04:45 · vuelta 12 (ya hecha: T99 [x])

- **Bien T26.** Ojo: el 15 % de los trazos (5 073 de 33 211) lo hizo el motor y no la mano. Anótalo en el resumen como pendiente.
- **Tarea: T99** (resumen para el usuario de la noche del 1 de diciembre, de 01:23 en adelante). En `bucle/RESUMEN.md`, **arriba** del resumen anterior (que se queda abajo como historia), escribe en español sencillo:
  1. **En pocas palabras:** qué se logró esta noche, de T16 a T26, con números.
  2. **Ábrelo en este orden:** los videos y las hojas, lo mejor primero. Pon primero lo que pidió el usuario: el cubo con la carita (T21), la taza, el balón y el libro (T22), la pelota detrás de la caja y la mesa (T24), y después la silla, la botella, el carrito (T25) y el florero, el vaso y el foco (T26).
  3. **El experimento de la cuota:** copia la conclusión de `bucle/EXPERIMENTO_CUOTA.md`. Una ventana de 5 h ≈ 15–16 puntos del semanal; una ventana rindió unas 6 vueltas y 7 tareas.
  4. **Lo que no salió:** el juez en T16 y T17, los trazos que hizo el motor, los bordes dobles que quedan, y que la revisión externa y el juez no se corrieron en T18–T26.
  5. **Propuestas.**
- Ordena `REVISAR_EN_LA_MANANA.md` con lo más importante arriba: aprobar o corregir las 2 fichas de `ficha_borrador/`, decidir qué tanto manda el juez y la cuota (aplicar el restablecimiento cuando se acabe el semanal).
- No uses la GPU en esta vuelta.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 04:17 · vuelta 11 (ya hecha: T26 [x])

- **Bien T10.**
- **Tarea: T26** (objetos de revolución: florero, vaso y foco). Con eso el director puede armar muchos más objetos reales. Sigue el examen que fijes en `criterio.md`.
- Queda ~13 % de la cuota semanal. **T99 va en la vuelta que sigue a esta**, salvo que yo diga otra cosa.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 04:10 · vuelta 10 (ya hecha: T10 [x])

- **Bien T11:** menos tinta en las uniones sin perder naturalidad.
- **Tarea: T10, ampliada.** El objetivo del proyecto es una **biblioteca de instrucciones de dibujo** con fuentes. Escribe en `ficha_borrador/` (**no** en `conocimiento/`) dos borradores en el formato de las fichas de `conocimiento/` (mira una o dos de ejemplo):
  1. `mano_trazo_natural.md`: lo que se aprendió de cómo se mueve la mano humana y cómo se imita (lo medido en Quick, Draw! y OpenSketch y las fuentes de T01).
  2. `construccion_3d_y_lo_que_no_se_ve.md`: construir en 3D y "girar la construcción, no el dibujo", lo de adelante firme y lo de atrás tenue, los repasos y las uniones (T23 y T11) y la permanencia del objeto con calcomanías (T20, T21 y T24).
  - Cada regla con su fuente verificable, [MEDIDO] (con la carpeta de donde sale) o [CÁLCULO]. Lo que no tenga fuente va [SIN VERIFICAR].
- Queda ~14 % de la cuota semanal. **Todavía no hagas T99.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 03:52 · vuelta 9 (ya hecha: T11, ronda de uniones)

- **Muy bien T25.**
- **Tarea: T11, una ronda en lo más flojo.** Esta vez lo más flojo son las **uniones cargadas**: donde se juntan dos líneas del contorno queda una mancha oscura (el respaldo de la silla, las uniones del libro y los arcos dobles de las ruedas vistas de costado). Lo que más le importa al usuario es que se vea natural y no sucio.
  1. Mide en OpenSketch (CPU) qué hacen los diseñadores en las uniones: si se pasan de la esquina, si levantan la presión o si dejan un hueco.
  2. Ajusta el planeador o el pintado a eso, en una copia o con una opción, sin pisar lo que ya existe.
  3. Mide antes y después con la misma semilla en el libro, la silla y el carrito: la oscuridad en las uniones, los bordes dobles y la naturalidad.
  4. Regenera los videos solo si mejoran.
- Al terminar la ronda, deja T11 en `[ ]` (se puede repetir) y anota la ronda en su renglón.
- Queda ~17 % de la cuota semanal. **Todavía no hagas T99.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 03:34 · vuelta 8 (ya hecha: T25 [x])

- **Muy bien T24:** la pelota reaparece en su cuadro y no hubo desacuerdos en 7,1 millones de comparaciones.
- **Tarea: T25** (silla, botella y carrito de juguete desde todos los ángulos). El usuario pidió objetos reales y es lo que más le va a gustar ver. Usa el planeador con el tope de repasos de T23. Si algo se ve cargado (como las uniones del libro), anótalo; no lo persigas en esta tarea.
- Queda ~19 % de la cuota semanal. **Todavía no hagas T99.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 03:21 · vuelta 7 (ya hecha: T24 [x])

- **Bien T23** (naturalidad de 81,1 a 83,5 y menos repasos) **y el arranque de T24** (la pelota oculta del cuadro 29 al 53 y de vuelta en el 54).
- **Tarea: termina T24.** Haz la cámara orbital alrededor de la pelota y la caja y después la mesa (tabla y 4 patas) con el libro encima y la taza sobre el libro, en vuelta completa. Usa el planeador con el tope de repasos de T23. Comprueba con el examen de `criterio.md`.
- Queda poca cuota semanal (~21 % libre). Si T24 no se termina en esta vuelta, deja el siguiente paso exacto en la bitácora.
- **Todavía no hagas T99.**
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 02:50 · vuelta 6 (ya hecha: T23 [x], T24 empezada)

- **Muy bien T22:** taza, balón y libro, 642 vistas y 0 desacuerdos. Ya están hechas todas las tareas que pidió el usuario. Para lo que queda de la cuota agregué **T23** (contorno limpio) y **T24** (la pelota que pasa detrás de la caja, y la mesa con el libro y la taza).
- **Tarea: T23.** Los repasos gruesos y los bordes dobles salieron en todas las tareas desde T17. Mide en OpenSketch (CPU) cuántos repasos ponen los diseñadores en el contorno y qué tan separados quedan, ajusta el planeador a eso **para todos los objetos** (no solo la taza) y mide antes y después con la misma semilla. Si en esta vuelta terminas T23, empieza T24.
- **Todavía no hagas T99:** te diré cuándo, para dejar el resumen al final.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 02:31 · vuelta 5 (ya hecha: T22 [x])

- **Excelente T21:** 199 cuadros sin desacuerdos y la carita vuelve a su lugar.
- **Tarea: T22** (objetos reales), desde `objetos_reales/taza/DESARROLLO.md`.
  1. **Taza:** termina las 24 vistas (8 alrededor × 3 alturas), la comprobación de tapado y el video de la vuelta como `director/prueba2/` (vuelta entera, cámara subiendo y vuelta desde arriba). El interior solo debe verse desde arriba, y el asa debe esconderse detrás del cuerpo cuando le toque.
  2. **Balón de fútbol:** usa las calcomanías de T21 con los 12 pentágonos y 20 hexágonos (icosaedro truncado, CÁLCULO) y haz su vuelta.
  3. Luego, el tercer objeto.
- **Calidad:** los repasos gruesos del contorno ya salieron en T17, T18 y T21. Si encuentras una causa sencilla (por ejemplo, cuántos repasos pone el planeador en el contorno), pruébala en la taza y anota antes y después. No entrenes manos nuevas.
- Si la vuelta se corta por cuota, deja en la bitácora el siguiente paso exacto.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 02:10 · vuelta 4 (ya hecha: T21 [x], T22 empezada)

- **Muy bien T18 y T20.** Revisé 4 DOI de `fuentes.md` y coinciden con las publicaciones reales.
- **Tarea: T21** (el cubo con la carita feliz), siguiendo tu `propuesta_director.md`. Copia el director a `herramientas/trazo_director_v2.py` (sin pisar el original) y agrega las calcomanías.
- **Orden:**
  1. Fija `criterio.md` antes de dibujar.
  2. Haz la vuelta de 360° del cubo y la vuelta con la cámara subiendo.
  3. Haz la prueba de los dos cubos, donde uno tapa la carita del otro.
  4. Mide con una comprobación independiente: se ve si y solo si mira a la cámara y no está tapada, y vuelve al mismo lugar con error ≤ 1 %.
- **La carita la dibuja la mano** (dos ojos y una boca, con trazo natural), no líneas perfectas. Cuando una parte quede tapada a medias, se recorta: no desaparece entera de golpe.
- **Entregables para el usuario:** el mp4 y el GIF de la vuelta, y una tira de cuadros donde se vea el momento en que la carita se esconde y el momento en que vuelve.
- Si T21 se termina y sobra tiempo, empieza **T22** con la taza de café.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 01:54 · vuelta 3 (ya hecha: T18 [x] y T20 [x])

- **Buen trabajo en T17:** forma de 0,39 %, fugas y elipses dentro de 5°, naturalidad de 86,2 y bordes traseros tenues. Lo del juez se queda así por ahora.
- **Tarea: T18** (vistas inventadas), con el **director** (`herramientas/trazo_director.py` y `director/GUION.md`). Escribe los guiones de una **casita** (caja + pirámide) y de una **torre** (cilindro + cono). Si el director puede hacer el asa, agrega también una taza (cilindro + asa); si no, déjala para T22 y anótalo. Ángulos y tamaños al azar que no se hayan usado antes (anota la semilla): 8 vistas alrededor × 3 alturas (arriba, a la altura de los ojos y abajo).
- Mantén lo de T17: lo oculto va tenue y lo de adelante firme. Comprueba qué tapa a qué con `director/revisar_tapado.py`.
- Si T18 se termina en esta vuelta y sobra tiempo, empieza **T20** (la investigación de lo que no se ve). Es búsqueda y no necesita la GPU.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 01:31 · vuelta 2 (ya hecha: T17 en [!] solo por el juez)

- **Tarea: T17** (cilindro, cono y pirámide). Lo primero es fijar `criterio.md` con las mismas 5 pruebas de T15, **antes de dibujar**. Usa lo que ya existe: `herramientas/trazo_espacio3d.py` (ya trae esas figuras) y la mano v15 c3. No entrenes manos nuevas en esta tarea.
- **Lo que viste en la pelota se arregla aquí desde el principio:** lo que queda detrás (las aristas ocultas y la mitad trasera de las elipses) va **tenue y delgado**, como construcción, y lo de adelante va firme. Así se entiende qué va delante. Esto ya prepara T20 y T21 (lo que no se ve).
- **Juez:** mídelo igual y no bajes el criterio, pero dale como mucho una vuelta. Si forma, perspectiva y naturalidad pasan y el juez no, deja el `RESULTADO.md` y sigue con T18.
- Entregables que el usuario va a querer ver: `hoja` de las 3 figuras en varias vistas y un GIF de cada una girando, dibujada por la mano cuadro por cuadro.
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.

## 2026-12-01 01:25 · vuelta 1 (ya hecha: T16 en [!])

- **Tarea: T16, intento 3.** Haz el diagnóstico que pide la bitácora: medir en CPU la longitud normalizada de los trazos de contorno redondeados de los diseñadores y compararla con la silueta de la pelota (`nivel_4_3d/pelota/examen_intento2/trazos_mano_juez.npz`). Si el diagnóstico apunta a un cambio claro, pruébalo primero en desarrollo y, si mejora, repite el examen. El criterio no cambia.
- **Límite:** es el último intento de T16. Si no pasa, márcala `[!]` con lo aprendido (decisión del director: 3 intentos en vez de 4) y sigue con **T17** en la siguiente vuelta. El usuario quiere avanzar con figuras, uniones de figuras y, al final, objetos reales (T20–T22). El juez se sigue midiendo igual y no se baja el criterio, pero no lo persigas más de una vuelta por nivel.
- **GPU:** el usuario volvió a poner el tope de 120 W (comprobado a las 00:50: power.limit = 120 W). Usa el vigilante como siempre.
- **Cuota:** cada vuelta gasta la cuota semanal de Codex del usuario. No repitas lecturas largas que no necesites (por ejemplo, `PROGRESO.md` o bitácoras enteras).
- El `REPORTE PARA EL DIRECTOR` al final es **obligatorio**.
