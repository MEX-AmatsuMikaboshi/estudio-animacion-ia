# Fichas propuestas: efectos y escenas (sacadas del bucle nocturno)

**Qué es esto.** Diez fichas **propuestas** con el formato de la biblioteca (`conocimiento/00_esquema/formato_de_ficha.md`). Juntan lo que el bucle de Codex aprendió sobre **efectos** (agua, vapor, lluvia, vela, polvo, velocidad, viento) y sobre **cómo contar una escena corta** (planos, cortes, ritmo, dibujos sostenidos). Estaba repartido en `RESULTADO.md`, `FUENTES.md`, `GUION.md` y `medidas.json`. Todas están en `estado: borrador`. **No se tocó nada de `conocimiento/` ni de `proyectos/`**, no se corrieron renders ni se usó la GPU, y no se miraron imágenes ni videos: todo sale de los textos. Si el usuario las aprueba, se copian a `conocimiento/` y se corre `python -I herramientas/construir_grafo.py`.

Escrito el 2026-12-04.

## Qué ficha sale de qué carpetas

| Ficha | id | Etapa | Sale de |
|---|---|---|---|
| [01_agua_chorro_y_salpicadura.md](01_agua_chorro_y_salpicadura.md) | `efectos.agua` | genga | `nivel_14_efectos/RESULTADO.md`, `FUENTES.md` y `agua/medidas.json` (T53); `escalon_3_organico/regadera/` (T76) |
| [02_vapor_humo_y_polvo.md](02_vapor_humo_y_polvo.md) | `efectos.volutas` | genga | `nivel_14_efectos/RESULTADO.md` y `vapor/medidas.json` (T53); `vela/` (humo, T56); `gis/` (polvo, T71) |
| [03_lluvia.md](03_lluvia.md) | `efectos.lluvia` | genga | `nivel_14_efectos/lluvia_calle/` (T55); `nivel_15_corto/tarde_de_lluvia/` (T57, T58); `escalon_3_organico/peso/` (margarita, T59) |
| [04_llama_de_vela.md](04_llama_de_vela.md) | `efectos.fuego.vela` | genga | `nivel_14_efectos/vela/` (T56); `nivel_15_corto/tarde_de_lluvia/` (planos 03 y 04) |
| [05_lineas_de_velocidad.md](05_lineas_de_velocidad.md) | `efectos.velocidad` | genga | `nivel_10_escenas/estacion/` (T72); `nivel_15_corto/regreso_de_la_escuela/` (T79) |
| [06_viento_en_plantas.md](06_viento_en_plantas.md) | `efectos.viento.plantas` | genga | `escalon_3_organico/peso/` (árbol, T59), `arboles_viento/` (T81); `nivel_10_escenas/parque_viento/` (T51), `parque_columpio/` (T54); `nivel_15_corto/manana_de_viento/` (T64) |
| [07_accion_corta_en_planos.md](07_accion_corta_en_planos.md) | `sb.accion_corta.planos` | storyboard | Los cuatro cortos de `nivel_15_corto/` (T57, T64, T68, T79); `nivel_10_escenas/cocina_refri/` (T39); `nivel_7_cine/taza_tres_planos/` (T34) |
| [08_ritmo_de_una_accion_corta.md](08_ritmo_de_una_accion_corta.md) | `sb.accion_corta.ritmo` | storyboard | `GUION.md`, `RESULTADO.md` y `medidas.json` de los cuatro cortos; `tarde_de_lluvia/pulido/` (T58) |
| [09_exposicion_y_poses_sostenidas.md](09_exposicion_y_poses_sostenidas.md) | `movimiento.exposicion` | genga | `medidas.json` de todos los ejercicios; `estacion/` (vagón en cuatro); `calle_balon/`, `parque_viento/`, cortos T64 y T68 (reposos); `nivel_5_movimiento/pesos/` (T29); `regadera/` |
| [10_rodar_deslizar_abrir_empujar.md](10_rodar_deslizar_abrir_empujar.md) | `movimiento.objetos_en_escena` | genga | `nivel_10_escenas/calle_balon/` (T44), `taza_plato/` (T40), `cocina_refri/` (T39), `tiendita/` (T74), `parque_viento/` (T51); `nivel_14_efectos/gis/` (T71); `nivel_15_corto/reaccion_en_cadena/` (T68) |

Notas:
- Todas las rutas de arriba están dentro de `proyectos/02_trazo_natural/`.
- También usé dos archivos de investigación que los propios resultados enlazan: `investigacion/14_trazo_natural/cine/propuesta_camara.md` y `cine/fuentes.md` (la cámara de T34 y la fuente C4 de Adobe), y `investigacion/14_trazo_natural/movimiento/fuentes.md` (Museo Ghibli y CLIP STUDIO para la exposición).
- Los números de tarea salen de `bucle/TAREAS.md`: T51 parque con viento, T54 columpio, T71 salón y borrador, T72 estación. T82 («la lluvia cae sobre distintos materiales») seguía **en curso** y no se usó.

## Fuentes que confirmé yo (2026-12-04)

Abrí **21 fuentes**. **15 dicen lo que el bucle les atribuye**, **4 solo pude confirmarlas por índice o título**, **1 en parte** y **1 no (⚠)**. Otras 3 no las pude abrir.

| Fuente | Lo que comprobé | Fichas |
|---|---|---|
| Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5 (vista previa de Elsevier) | ISBN; cap. 4 «Liquids» p. 87; cap. 5 «Fire, Smoke, and Explosions» p. 161 | 01, 02, 04 |
| Gilland, *Elemental Magic*, vol. II, ISBN 978-0-240-81479-7 (vista previa) | ISBN; cap. 3 «The Splash» p. 57 | 01, 03 |
| Yoshida, *吉田流！ アニメエフェクト作画*, ISBN 978-4-86246-340-1 (ficha de Born Digital) | ISBN, diciembre 2016; ejercicios 1-2 «ロウソクの炎», 2-2 «コップに水を注ぐ», 5-2 «カップからのぼる湯気» | 01, 02, 04 |
| Yoshida, clase en CGWORLD (2018) | El agua redonda se vuelve dentada al chocar; el agua y el fuego se dibujan distinto con cámara cerca o lejos | 01, 04 |
| NASA Glenn, *Ballistic Flight Equations* | Avance horizontal parejo, caída con gravedad, sin rozamiento | 01 |
| Bhosale et al., *Bioinspir. Biomim.* 15(3), 2020, DOI 10.1088/1748-3190/ab68a8 | Hoja de katsura golpeada por gotas, modelada como oscilador amortiguado | 01 |
| Lauderbaugh y Holder, *J. Exp. Bot.* 73(4), 1139–1154, 2022, DOI 10.1093/jxb/erab492 | Título, revista, páginas; la gota hace oscilar la hoja; modelo masa-resorte-amortiguador; la oscilación se apaga | 03 |
| Tadrist et al., *J. R. Soc. Interface* 15: 20180010, 2018 | Cerezo entero en túnel de viento; aleteo de hojas con viento débil, sacudido de ramas con viento fuerte | 06 |
| Celsys, «7. 背景のペン入れ» | Trazos paralelos con regla especial y final afinado con presión para 流線 | 05 |
| Museo Ghibli, informe 2024–2025, p. 41 impresa | En uno/dos/tres; caminata en tres y carrera en dos; se mezclan; lo decide el genga; animación limitada, banco y 止め絵口パク | 09 |
| CLIP STUDIO TIPS 1292, entrevista a 吉邉尚希 | En dos = 12 dibujos/s; en tres = 8 | 09 |
| Magliano y Zacks, *Cognitive Science*, 2011, DOI 10.1111/j.1551-6709.2011.01202.x | Romper la acción pesa más que cambiar de lugar o de tiempo (leí el resumen en la copia de los autores) | 07 |
| OpenStax, *University Physics* 1, §15.5 | Con poco amortiguamiento, la amplitud baja de forma exponencial | 06 |
| OpenStax, *University Physics* 1, §11.1 | d = R·θ, v = R·ω; si resbala, ya no valen | 10 |
| Tomino, *映像の原則* 改訂二版, ISBN 978-4-87376-888-5 (Kinema Junpōsha) | Edición e ISBN (lo único que afirma el bucle); el anuncio no habla de guion gráfico | 07 |

**Confirmadas solo por índice o título (no leí el contenido):**
- Whitaker, Halas y Sito, *Timing for Animation*, 40.ª ed. aniversario. Leí el índice de la vista previa: ISBN 978-0-367-68935-3 (tapa dura), 978-0-367-52775-4 (rústica) y 978-1-003-13970-6 (electrónico); «Timing for Broadcast Media» p. 1, «Timing a Fast Action» p. 52, «The Effects of Friction, Air Resistance, and Wind» p. 82, «A Waving Flag» p. 84, «Rain» p. 94, «Drybrush (Speed Lines) and Motion Blur» p. 116. Los títulos coinciden con lo que dice el bucle, pero **lo que hay dentro** (lluvia del fondo más lenta, preparar lo rápido) no lo leí: O'Reilly me dio error 403. Fichas 03, 05, 06, 09.
- Murch, *In the Blink of an Eye*, 2.ª ed., ISBN 978-1-879505-62-9: libro e ISBN sí (editorial). La **p. 18 «The Rule of Six» no la pude confirmar**: solo la menciona una publicación informal. Fichas 07 y 08.
- Video de Murch (YouTube 9-6-7bCBlLU): el título es «Walter Murch - A practical approach to the six rules of film editing». No vi el video. Fichas 07 y 08.
- Bamboo, *アニメで見た空と雲のある風景の描き方*, Natsume-sha, 2013, ISBN 978-4-8163-5376-5 (CiNii, 143 pp.). Las pp. 44 y 48 no están confirmadas. Ficha 06.

**Confirmada solo en parte:**
- Zioma, *GPU Gems 3*, cap. 6. Sí separa tronco y ramas (§6.3.3) y da a las ramas un desfase al azar. **No dice** que la rama más alejada llegue más tarde: eso es una decisión del bucle (ya venía marcada así). Ficha 06.

**⚠ No dice lo que el bucle afirma:**
- Adobe, «What is the 180-degree rule in filmmaking?» (fuente C4 de `investigacion/14_trazo_natural/cine/fuentes.md`). El bucle dice que explica cómo cruzar el eje de forma legible (mostrar el cruce o volver a establecer el espacio). La página **solo** define la regla para diálogos y dice que cruzarla debe ser una decisión (ejemplo de *The Shining*); no da esas formas de cruzar. Lo de cruzar ya está en `sb.continuidad` (sin fuente). Ficha 07.

**No las pude abrir (quedan como "solo del bucle"):**
- Páginas de O'Reilly (contenido de Whitaker y el índice analítico de Gilland con las pp. 190–192 del humo de cigarrillo): error 403.
- P.A.WORKS, anuncio de los cuadernos de efectos de Inoue: error 403. Una búsqueda muestra un anuncio con dos tomos, «水編» y «炎・爆発・煙編», pero no confirmé qué ejercicios traen.
- Muestra del libro de Yoshida (pp. 11–14, vela y humo): el PDF del editor está **protegido contra copia**; no leí su texto (borré sin abrirla una extracción automática que había hecho).


## Cosas raras que encontré en los archivos del bucle

- **Tres ISBN para el mismo libro.** *Timing for Animation* aparece con 978-0-367-68935-3 (lluvia), 978-0-367-52775-4 (árboles) y 9781003139706 (estación). No es un error: son la tapa dura, la rústica y el libro electrónico de la **misma edición**; la paginación es la misma.
- **Dos enlaces de `nivel_5_movimiento/pesos/RESULTADO.md` parecen copias no autorizadas**: el PDF de Williams en `d1b10bmlvqabco.cloudfront.net` (adjunto de un curso) y `DisneyAll.pdf` en `mf.media.mit.edu` (el libro de Thomas y Johnston completo). **No los abrí** y no los usé. Conviene cambiarlos por la ficha editorial.
- La vela de `vela/FUENTES.md` no dice el número del ejercicio: es el **1-2** del libro de Yoshida.
- En `regreso_de_la_escuela/GUION.md` hay **seis** filas, pero el montaje tiene **cinco** fragmentos: la tiendita y la lata son un solo video con un corte interno.
- En la lluvia (T55), las tres capas no solo se ven más lentas por la distancia: el bucle también les dio **velocidades distintas** en el mundo (2 400, 3 280 y 4 000 mm/s).
- En la estación, el periódico empieza a moverse (dibujo 27) cuando las líneas de velocidad todavía se ven (hasta el dibujo 35): la reacción llega **después de que aparecen**, no después de que desaparecen.
- La prueba del columpio da extremos que bajan siempre en la misma proporción (~0,38): cuadra con la oscilación amortiguada de OpenStax §15.5. Es un cálculo mío sobre los números del bucle.

## Lo más importante que queda [SIN VERIFICAR]

1. **Ninguna persona ha juzgado si los efectos y los cortos se leen bien.** En todos los resultados la lectura del usuario está pendiente y la «naturalidad del movimiento» quedó NO EJECUTADA o BLOQUEADA (no hay referencias humanas animadas para comparar).
2. **Todos los tiempos** (vida de una voluta, retraso de las ramas, duración de cada plano, exposición en cuatro del tren) son **decisiones de diseño** del bucle, medidas después. Sirven como punto de partida, no como regla de la industria.
3. **No leí el contenido** de las páginas de Whitaker, Halas y Sito (pp. 52, 94, 116), de Murch (p. 18) ni de Yoshida (pp. 11–14). Las fichas 03, 05, 07 y 08 dependen de ellas.
4. Las seis prioridades de Murch (emoción, historia, ritmo, mirada, plano de la pantalla, espacio) están en la ficha 08 tal como las aplica el bucle, marcadas [SIN VERIFICAR] contra el libro.
5. Faltan fuentes de estudios de anime para: líneas de velocidad en animación (Celsys es de manga), duración de planos sin diálogo y anticipación de puertas y tapas.

## Ideas para después (no se citaron porque el bucle no las usó)

El índice de *Timing for Animation* también tiene «Single Frames or Double Frames? Ones or Twos?» (p. 56), «How Long to Hold?» (p. 58), «Anticipation» (p. 60), «Effects Animation: Flames and Smoke» (p. 88) y «Water» (p. 90). La introducción (p. xvii) dice que hay que dar tiempo a preparar al público, a la acción y a la reacción. Son buenas candidatas para reforzar las fichas 02, 04, 08, 09 y 10 si alguien lee esas páginas en un ejemplar legal.

## Para aprobar

- Revisar el corte (10 fichas) y los `id` propuestos (`efectos.*`, `sb.accion_corta.*`, `movimiento.*`).
- Decidir si los efectos van en etapa `genga` (como aquí) o en una etapa propia de efectos.
- Decidir qué hacer con la fuente ⚠ de Adobe (dejarla solo para la regla básica del eje, o buscar otra fuente para cómo cruzarlo).
- Decidir si se agrega el informe del Museo Ghibli (p. 41) a la ficha existente `sb.notacion`, que habla de «en tres» sin fuente.
