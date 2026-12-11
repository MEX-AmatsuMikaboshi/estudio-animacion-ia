# Bitácora del 5 al 8 de diciembre de 2026

Lo anterior está en `proyectos/02_trazo_natural/bucle/BITACORA.md`.

### 2026-12-05: el anime como hoja de estudio (derechos y método)

- **Idea del usuario:** estudiar cómo dibujan los animes los fondos y los objetos de todos los días, por áreas, como un dibujante que aprende. Nada de personajes.
- Claude revisó la LFDA oficial (reforma DOF 14-05-2026; arts. 14, 148, 114 Bis/Ter y 232 Ter), la postura de Japón (art. 30-4, Bunkacho 2024), la carta de CODA a OpenAI (2025-10-28) y las imágenes oficiales gratuitas de Ghibli (1,178 + 14).
- Propuesta en `investigacion/17_referencias_anime/derechos_y_metodo.md`:
  - **mirar y medir, no copiar:** de la referencia solo salen reglas citadas, y el dibujo sale siempre de nuestro esqueleto 3D;
  - la mano y el juez no se entrenan con anime de otros;
  - solo fuentes legales;
  - el calcador funciona como **medidor**: calcar, encajar el esqueleto 3D del objeto, medir y escribir la regla.
- **El usuario la aprobó** ("vámonos por todo el material legal y gratis… hay que traérnoslo"). Agregó dos cosas:
  - después de la v1, **ajustar la forma** de nuestro modelo a cada dibujo (T90);
  - algún día, personajes, pero solo los que no tengan problema legal.
- Tareas del bucle **T86 a T91**: traer el material; comprobaciones; medidor v1 con silla, mesa y taza; propuesta con las reglas aprendidas; resumen. T90 espera al usuario. Las indicaciones están arriba de `INDICACIONES_DEL_DIRECTOR.md`.
- Hay una excepción en `PROMPT.md`: T86 sí descarga material, y el bucle sí escribe en `investigacion/17_referencias_anime/`.
- El usuario preguntó qué modelo usa Codex: el bucle usa **gpt-6.2-sol con esfuerzo xhigh**, y los encargos sueltos, gpt-6.2-sol con low. Falta que confirme para lanzar el bucle.

### 2026-12-05: respaldos en el disco D:

- El usuario conectó un **disco USB WD de 1 TB (D:)**, que ya tiene archivos suyos, y pidió usarlo **para respaldos**.
- `herramientas/respaldar.ps1` guarda todo en `D:\Respaldos_Estudio_Animacion_IA\`:
  - `copia\`: copia completa del proyecto, que **nunca borra** nada en el respaldo;
  - `versiones\AAAA-MM-DD_HHmm\`: las notas, el código y los datos chicos que cambiaron desde el respaldo anterior;
  - `memoria_claude\`: la memoria de Claude;
  - `respaldos.log`.
  - Solo escribe si encuentra `ES_EL_DISCO_DE_RESPALDO.txt`; ese archivo también explica cómo recuperar algo.
- Comando: `powershell -NoProfile -ExecutionPolicy Bypass -File herramientas\respaldar.ps1` (la primera vez se corrió con `-Primera`).
- **Automático (el usuario, 2026-12-05):** tarea del Programador de tareas de Windows **"Respaldo Estudio Animacion IA"**, que corre cada 3 horas desde las 15:00 (solo con la sesión de Windows abierta; si se perdió una, corre al prender). Probada a las 14:23: tardó 0.1 min y copió solo lo que cambió.

### 2026-12-05 (noche): el bucle terminó lo suyo y la PC se apagó de golpe

- **Codex terminó T86, T87, T88, T89 y T91** entre las 13:57 y las 18:22.
  - Trajo 1,300 imágenes (1,278 de Ghibli de 26 obras y 22 de fuentes libres).
  - Probó el medidor v1 con 3 sillas, 1 mesa y 3 tazas, e hizo la propuesta con las reglas aprendidas.
  - El resumen para el usuario está en `proyectos/02_trazo_natural/revision_2026-12-05/LEEME.md`.
  - Gastó una ventana completa (16 puntos): el semanal quedó en **76 % libre**.
- **~18:22: la PC se apagó de golpe**, el cuarto apagón (Kernel-Power 41), **sin carga de GPU**. Se quedó apagada hasta las 22:36 y el bucle no se volvió a lanzar.
  - El tope de 120 W se borró con el reinicio (ahora `power.limit` = 235 W).
  - **Fue un corte de luz en la casa** (lo confirmó el usuario), no la fuente de poder ni la gráfica.
- **Respaldos:** los automáticos de las 15:00 y las 18:00 arrancaron (Windows dice resultado 0) pero no dejaron línea en el registro ni carpeta de versiones. A mano siempre funcionan.
  - Se agregó un registro local (`herramientas/respaldo_local.log`) y una transcripción en `%LOCALAPPDATA%\respaldo_estudio_ultima_corrida.txt` para ver qué pasa en la corrida automática de las 00:00.
- **Causa encontrada (23:55): Windows PowerShell se traba al arrancar.** Todo `powershell.exe` nuevo carga sus proveedores (evento 600) pero nunca llega a "listo" (evento 400) y se queda con 0 % de CPU, incluso con `-NoProfile`. `cmd` y `cscript` sí funcionan.
  - Según el registro "Windows PowerShell", pasó de **14:43 hasta el corte de luz** (por eso fallaron los respaldos de 15:00 y 18:00; a las 14:50 a Codex se le venció una llamada de 300 s y las vueltas 3 y 4 llegaron al tope de 60 min) y otra vez **desde ~22:57**, 20 minutos después de prender.
  - Cerca de esa hora: Windows Update empezó a bajar actualizaciones (22:53), a las 23:07 el servicio PushToInstall no respondió y a las 23:09 hubo errores de DCOM. Defender reporta su plataforma en estado "BAD" con 16 apagados sucios. Causa de fondo: sin confirmar.
  - Con PowerShell así no se puede lanzar el bucle ni correr el respaldo. Arreglo inmediato: reiniciar. Falta encontrar la causa de fondo.
- **2026-12-06 01:21: el usuario reinició** y PowerShell volvió a responder.
  - 01:23: bucle relanzado (Codex gpt-6.2-sol xhigh, solo T11, sin GPU, hasta las 07:00; indicaciones en `INDICACIONES_DEL_DIRECTOR.md`).
  - 01:24: respaldo a mano OK (el de las 00:00 no corrió).
  - **Vigía nuevo:** `herramientas/vigilar_powershell.py` prueba PowerShell cada 10 min hasta las 07:15 y anota en `herramientas/powershell_salud.log`. Si se traba, guarda los eventos de Windows en `herramientas/powershell_salud_eventos/` para buscar la causa.
- **Cómo salió la noche del 6 de diciembre:**
  - **La traba volvió como a la 01:50**, unos 30 minutos después de prender. Las vueltas 1–3 fueron normales (01:23–01:49). Desde la vuelta 4, Codex trabajó solo de 5 a 10 minutos al inicio de cada vuelta; luego se atoró y el bucle lo cortó a los 60 minutos. Hubo 6 rondas cortas hasta las 07:14.
  - **El vigía también se calló** después de las 01:44. Probablemente se trabó junto con la prueba. Hay que hacerlo más robusto.
  - **No corrió ningún respaldo automático** después del de la 01:24 a mano.
  - A las 15:15, hasta comandos simples de la terminal se quedaban colgados.
  - **T11 (validación, juez fijo en CPU):**
    - juez 54,85 % (meta ≤ 60 %; último examen formal 69,47 %);
    - pasos de 1 a 1,1 px: 430 → 60;
    - en los hexágonos sigue habiendo 9,99 % de pasos cortos (las personas, 4,24 %);
    - examen formal sin correr.
  - T99 actualizó `bucle/RESUMEN.md` y `REVISAR_EN_LA_MANANA.md`.
  - Semanal de Codex: 66 % libre.
- **2026-12-06 22:20 · causa encontrada: el disco de respaldo D: tiene NTFS dañado.**
  - Desde que se conectó (12-05 13:58), Windows dice en cada arranque que D: necesita un Chkdsk completo, y hubo una "escritura rasgada".
  - Los PowerShell trabados se paran justo antes de cargar el proveedor FileSystem, que revisa todas las unidades. Uno normal carga 8 proveedores; uno trabado, solo Registry, Alias y Environment.
  - Las trabas fueron a las 14:43 y 22:57 del 12-05 y a la 01:53 del 12-06. A las 14:33 del 12-05 hubo un LiveKernelEvent 0x1CC (recurso del caché de archivos que no se soltaba).
  - El reinicio de hoy también quedó como apagado de golpe (20:42; volvió a prender 21:18). El 12-05 hubo otro a las 13:09.
  - **Arreglo:** que el usuario corra `chkdsk D: /f` como administrador. Si vuelve a pasar, revisar cable/puerto o conectar D: solo para respaldar.
  - **~22:30: el usuario corrió `chkdsk D: /f`.** Resultado: "sin encontrar problemas"; 4 KB en sectores defectuosos (un clúster marcado; el registro no muestra errores de lectura de D:); 158 GB usados de 976 GB.
  - **Vigía v2:** ya no puede trabarse con lo que vigila (cada prueba tiene tope y se abandona si no termina). Prueba PowerShell y la lectura de D: cada 10 min hasta el 2026-12-07 09:00. Arrancó a las 22:34 con todo ok.
  - Dato aparte: el 2026-11-28 a las 04:53–04:57 hubo 3 errores de paginación en el disco del sistema (Kingston SSD, Harddisk0). Desde entonces no se repitieron.
- **2026-12-06 23:04: bucle relanzado** (lo pidió el usuario). Codex gpt-6.2-sol xhigh, T11 en CPU, hora tope **2026-12-07 04:30** por la regla del lunes 9:30. Indicaciones nuevas arriba en `INDICACIONES_DEL_DIRECTOR.md`: no tocar D:, cerrar la vuelta si un comando se cuelga más de 2 min, y proponer el examen formal sin correrlo.
- **Cómo salió la noche del 7 de diciembre (revisado a las 12:25):**
  - **La traba de PowerShell no volvió.** El vigía v2 hizo 63 pruebas, de las 22:34 a las 09:04: todas ok (PowerShell 0,2 s, D: 0,0 s). Los respaldos de las 00:00, 03:00, 06:00, 09:00 y 12:00 salieron OK. Antes la traba llegaba a los 10–30 min de prender, así que el chkdsk sí lo arregló.
  - **Codex trabajó de 23:04 a 00:53** (13 vueltas). Con xhigh gastó la ventana de 5 h completa en 108 min (16 puntos del semanal). Esperó sin cuota hasta las 04:23 y luego cerró con T99. Hizo 4 vueltas seguidas de T99 en 8 min (04:23–04:31); se desperdició poco, el 11 % de la ventana.
  - Ventana nueva desde las 04:23, que se reinició a las 09:23: a las 9:30 estaba libre. Semanal: **51 % usado, 49 % libre**; se reinicia el viernes 12-11 a las 09:52.
  - Ningún comando se colgó. Los `REPORTE PARA EL DIRECTOR` están en `bucle/salidas/NNN_codex_HHMM.respuesta.md`, no en la bitácora.
  - **T11 (validación, CPU, juez fijo):**
    - En los hexágonos, las esquinas concentran el 67–77 % del exceso de pasos cortos.
    - Quitar un punto en 33 giros bajó los pasos cortos en esquinas del 38,90 % al 35,09 % (personas: 13,06 %).
    - **Efecto malo:** la punta frena menos en la esquina. El centro va al 86 % de la velocidad de los lados (antes 70 %; personas 33 %).
    - Juez fijo 54,72 % con y sin el cambio. Examen formal no corrido.
    - Codex pregunta si autorizar el examen con la variante o medir primero si se recupera el frenado (`bucle/REVISAR_EN_LA_MANANA.md`).
    - Recomendación del director: medir primero el frenado.
- **2026-12-07 12:27: bucle programado para las 14:30** (lo pidió el usuario; decidió medir primero el frenado y no autorizar todavía el examen formal).
  - Lanzador nuevo `proyectos/02_trazo_natural/bucle/lanzar_a_las.ps1 -Hora "AAAA-MM-DD HH:MM"` (PID 16292, oculto). Espera a la hora, no lanza si ya hay un bucle y anota "[programado]" en `bucle.log`. Si la PC se apaga antes, se pierde.
  - Codex gpt-6.2-sol xhigh, solo T11 en CPU. `HORA_TOPE.txt` = **2026-12-07 19:00**, para gastar una sola ventana; la siguiente abriría ~19:30.
  - Indicaciones nuevas (12:45) en `INDICACIONES_DEL_DIRECTOR.md`:
    - cierre T99 al llegar al 80 % de la ventana o al 65 % del semanal; para al 70 % del semanal;
    - si el frenado no se recupera, no seguir quitando puntos y medir siempre juntos los pasos cortos y el frenado;
    - no repetir T99.

### 2026-12-07 (tarde): reconstrucción 3D de la silla de Kiki (`proyectos/02_trazo_natural/estudio_referencias/reconstruccion_v1/G0256/`)

- **Pedido del usuario:** no basta con encimar NUESTRA silla y mover la cámara (eso hacía el medidor v1). Hay que **sacar el modelo 3D completo del objeto que dibujó Ghibli** y después compararlo con el nuestro. Solo objetos cotidianos, nunca personajes. Lo pidió hecho por Claude (no Codex), con esfuerzo alto.
- **Hecho por Claude (13:40–14:45):**
  - `herramientas/reconstruir_silla.py`: silla por piezas con 39 medidas más la cámara. Se ajusta primero a 22 esquinas y 28 aristas marcadas a mano (`investigacion/17_referencias_anime/estudios/reconstruccion/G0256/anotaciones.json`) y luego a las líneas de tinta, con las aristas ocultas quitadas por profundidad y la tela fuera. Calcula el error típico de cada medida y marca las "poco determinadas".
  - `herramientas/salidas_reconstruccion.py`: lámina privada, 8 vistas, vuelta MP4 y comparación con `catalogo_objetos/silla` y `silla_barrotes`.
- **Resultado:** error de 2,5 px en las marcas, mediana de 1,9 px a la tinta y 96 % de la tinta explicada. La silla de Kiki mide 967 mm de alto, 416 × 349 mm de asiento y 35 mm de pata (asiento a 450 mm, supuesto). Lo menos seguro es el fondo (±25 mm), por ser una sola vista.
- **Siguiente (propuesto):** que el usuario vea el resultado; luego las otras dos sillas (G0254 pintada y G0319 de Arrietty), la mesa y las tazas. Así se generaliza el reconstructor y se pasa la silla de Kiki al catálogo, dibujada con nuestra mano.
- El bucle de Codex arrancó en paralelo a las 14:30 (T11, frenado de la mano); no se tocó nada suyo.

### 2026-12-07 (tarde y noche): reconstrucción de 3 sillas, la mesa y 3 tazas (`proyectos/02_trazo_natural/estudio_referencias/reconstruccion_v1/README.md`)

- **El usuario vio la silla de Kiki:** "quedó muy bien… si sigue". Siguió Claude, sin Codex, con todo hecho en el procesador por los apagones de la GPU.
- **Hecho (15:00–17:40):** siete objetos reconstruidos, cada uno con su `RESULTADO.md`, comparación, 8 vistas y vuelta. El índice está en `reconstruccion_v1/README.md`.
  - Sillas: G0256 Kiki con cruz (2.53 px de error), G0254 blanca de Kiki (1.59 px) y G0319 de Arrietty (2.82 px).
  - Mesa: G1129 de Porco (2.09 px).
  - Tazas: G0267 de Kiki (0.76 px) y G0339A/B, las dos de Arrietty (0.74 y 0.69 px).
  - Las marcas a mano y las láminas con píxeles de Ghibli son privadas: se quedan en `investigacion/17_referencias_anime/estudios/reconstruccion/<id>/`.
- **Cambios a las herramientas:**
  - `reconstruir_silla.py`: el afinado contra la tinta se queda con la mejor ronda, no con la última (en G0254 la última era peor). Admite suposiciones suaves por objeto (`previas` en las marcas), siempre con su fuente.
  - `reconstruir_taza.py` (nuevo):
    - El cuerpo es de revolución y el asa una curva libre (Bézier con tubo). El arco de elipse no podía copiar la "D" de Kiki.
    - Las orillas del asa llevan lado (afuera/hueco) y las uniones con el cuerpo son marcas aparte.
    - La cámara de taza tiene rangos de objeto chico y va siempre al frente.
    - Las uniones del asa deben quedar en la superficie del cuerpo.
    - `--perfil` mide el ángulo del asa y cuánto sale, reajustando todo en cada ángulo. Acepta Δχ² ≤ 4 con las orillas interpoladas, porque cada reajuste deja ruido: con Δχ² ≤ 1 la taza de Kiki daba un rango de ancho cero. `--rango` lo recalcula con el barrido guardado.
    - Las puntas de la elipse de adentro de la boca son marcas `borde_dentro_punta_izq/_der` y se comparan con el extremo de verdad, en x y en altura. Con distancia a la curva se pegaban al arco de enfrente: el labio daba 1 mm y la taza de atrás quedaba vista desde 6° en vez de 18°.
  - La malla de la taza siempre lleva la línea de la base (faltaba en los dibujos).
- **Lo que se aprende de cómo dibuja Ghibli** [CÁLCULO, detalle en cada RESULTADO]:
  - Patas de atrás de la mesa dibujadas 56 px más abajo y más juntas de lo que da la perspectiva.
  - Labio de la taza de Arrietty dibujado como banda pareja: la elipse de adentro, más aplastada que la geométrica (11.75 px contra 16.1–20.2 px).
  - Asa en "D" cargada arriba en Kiki.
  - Ojo a la altura de la boca en la taza de Kiki.
  - Postes fundidos con la cresta en G0254.
  - Lentes largos (3.7 a 9 m) en los muebles.
- **Lo que una imagen no da** y se completó con [SUPUESTO]: el fondo de G0254 y el ancho de G0319 (proporción 0.90 de G0256), el fondo de la mesa, la forma del asa vista de canto y la escala (asiento 450 mm, tablero 720 mm, taza 95 mm).
- **Prueba de que el método mide:** las dos tazas de Arrietty, ajustadas por separado, coinciden: diámetro 88/87 mm, labio 10.6/11.1 mm, cuánto sale el asa 25.8/26.0 mm.
- **Siguiente (propuesto):**
  1. Que el usuario vea las comparaciones.
  2. Pasar al catálogo, con nuestra mano, la silla alta inclinada, la mesita con faldón, la taza en "D" y la de labio grueso.
  3. Buscar segundas vistas legales de los mismos objetos para quitar suposiciones.
- El bucle de Codex (T11) siguió aparte; no se tocó nada suyo.

### 2026-12-07 (noche): los 4 objetos nuevos pasan al catálogo (`proyectos/02_trazo_natural/catalogo_objetos/INDICE.md`, decimoséptima tanda)

- **Pedido del usuario:** "sí, pásalos al catálogo con nuestra mano". Lo hizo Claude, todo en el procesador (20:25–20:50).
- **Hecho:**
  - `catalogo_objetos/referencias_estudiadas.py`, un constructor nuevo con la línea v2:
    - barras de cantos redondeados que siguen una línea quebrada: patas que se abren, y un poste que se dobla bajo el asiento y se inclina;
    - tazas de revolución con labio redondo y asa de tubo sobre la curva de Bézier de la reconstrucción.
  - 4 entradas, cada una con su ficha separando lo medido, lo supuesto y lo decidido:
    - `silla_respaldo_alto` (de G0319);
    - `mesa_terraza` (de G1129);
    - `taza_asa_d` (de G0267);
    - `taza_labio_grueso` (de G0339A/B).
  - **Todas las pruebas, APROBADAS:**
    - forma: 0,265 % como máximo;
    - visibilidad: 0 desacuerdos en 1 834 278 comparaciones;
    - naturalidad: 82,9 a 85,7 (humanos: 86,3);
    - juez: 84,7 a 87,0 %.
  - El verificador del catálogo aprobó las 4 variantes. El catálogo tiene 68 entradas.
  - `lamina_referencias.png` pone lo nuevo junto a lo que ya teníamos.
  - `generar.py` y `verificar_catalogo.py` solo ganaron el registro del constructor nuevo.
- **Primera regla de Ghibli aplicada a nuestro dibujo: la banda del labio.**
  - Con la perspectiva exacta, la banda entre las dos elipses de la boca quedaba casi pegada al frente y parecía una línea doble.
  - Ahora, desde arriba, la elipse de adentro se aplasta hacia su centro: la banda de enfrente mide 0,65 de la de los lados.
  - En la taza de Arrietty eso da 0,63–0,70, como el 0,58–0,73 que se midió en el dibujo. Desde unos 40° ya no aplasta nada. [CÁLCULO]
- **Decisiones:**
  - La mesa no copia la trampa de las patas de atrás: en un modelo que gira tiene que ser simétrica.
  - Su fila baja va a 8°, para que el ojo quede a la altura del tablero, como en Porco.
- **Lo que falta:**
  - cuando el asa mira a la cámara, sus puntas quedan abiertas contra el cuerpo;
  - los postes de la silla terminan en corte plano;
  - el cuerpo facetado y el adorno de la taza de Arrietty no se modelaron.
- **Siguiente (propuesto):**
  1. Que el usuario vea la lámina y las hojas.
  2. Buscar segundas vistas legales de los mismos objetos.
  3. Usar estos objetos en una escena.

### 2026-12-08: las puntas del asa cierran contra la taza (`taza_asa_d`, `taza_labio_grueso`)

- **Pedido del usuario:** le gustaron las 4 entradas ("se ven bien") y eligió seguir con "las puntas del asa". Lo hizo Claude, en el procesador.
- **Problema:** cuando el asa miraba a la cámara (giros 75° y 120°), los dos contornos del tubo se cortaban en el aire contra el cuerpo. El dibujo no tenía la línea donde el asa se pega a la taza.
- **Hecho:** `referencias_estudiadas.py` calcula esa orilla en el modelo (`union_asa`). Alrededor del tubo busca dónde cruza la pared de afuera, entre los aros de la malla, y la despega 0,3 mm hacia el aire. Va como detalle del asa, con el peso de las líneas del labio. Solo se dibuja el tramo que la cámara ve. [DECISIÓN DE DISEÑO] [CÁLCULO]
- **Resultado:** las dos tazas, regeneradas; todas las pruebas, APROBADAS.
  - Taza en "D": forma 0,262 %; 0 desacuerdos en 230 409 comparaciones; naturalidad 84,2 → 84,5; juez 87,0 → 86,0 %.
  - Taza de labio grueso: forma 0,244 %; 0 desacuerdos en 238 072; naturalidad 85,3 → 85,1; juez 86,4 → 86,5 %.
  - El verificador volvió a aprobar las dos variantes.
  - Cambiaron solo las vistas de 30°, 75°, 120° y 165°. De perfil asoma un tramo corto de la orilla sobre la pared.
  - Lámina de antes y ahora: `proyectos/02_trazo_natural/catalogo_objetos/lamina_puntas_asa.png`.
- **Sigue faltando:** los postes de la silla terminan en corte plano; el cuerpo facetado y el adorno de la taza de Arrietty no se modelaron.

### 2026-12-08: el usuario pide enfocarnos (`ENFOQUE.md`)

- **Lo que dijo:** "creo que ya estamos abriéndonos de más". Quiere seguir una sola línea y cambiar de chat con todo preparado para retomar.
- **El orden que pidió:**
  1. Sacar de dibujos de profesionales, legales y gratis, cómo se dibujan unas cinco formas distintas. Con eso se estandariza cómo aprender a dibujar bien cualquier objeto.
  2. Hacer el catálogo por lugares de la vida. Primero la casa, dividida en cuartos (el del hijo, el de la mamá, baño, cocina, lavandería, bodega…) y viendo qué objetos van en cada uno.
  3. Después, otros lugares: trabajos de distintos tipos, áreas verdes, áreas abiertas… "de todo el mundo".
  4. Más adelante, un corto animado sencillo y gratuito como inspiración para uno propio. Guadalupe queda para cuando toque animar. Por ahora no se anima nada.
- **Lo que propuso Claude** (en `ENFOQUE.md`, por aprobar):
  - las cinco formas: barras y armazones, cuerpos que giran sobre su eje, cajas con cantos, telas y cosas blandas, y formas orgánicas;
  - los cuartos, sumando sala, comedor, y entrada y patio;
  - el reparto de los 68 objetos del catálogo: 52 ya sirven para la casa;
  - dejar T11 en pausa y poner el bucle de Codex a trabajar en este enfoque.
- **Antes, ese mismo día:** aprobó las 4 entradas aprendidas de Ghibli ("se ven bien") y se cerraron las puntas del asa (sección anterior).
- **Después:** el usuario trajo un encargo hecho con ChatGPT: probar la regla de la banda del labio y la unión del asa, encendidas y apagadas, en una taza original. Claude lo vio viable y lo integró como primera tarea del paso 1 en `ENFOQUE.md`, con ajustes: cámaras de 0°, 20° y 45°, labio de unos 8 mm, interruptor `union_asa` y medidas en la lámina. **No se ha hecho:** el usuario va a auditar el proyecto completo antes de arrancar.
