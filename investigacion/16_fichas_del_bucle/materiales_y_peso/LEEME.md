# Fichas propuestas: materiales y peso (sacadas del bucle nocturno)

**Qué es esto.** Ocho fichas **propuestas** con el formato de la biblioteca (`conocimiento/00_esquema/formato_de_ficha.md`). Juntan lo que el bucle nocturno de Codex aprendió sobre materiales, peso e interacciones, que estaba repartido en muchos `RESULTADO.md`, `FUENTES.md` y `medidas.json`. Todas están en `estado: borrador`. **No se tocó nada de `conocimiento/` ni de `proyectos/`.** Si el usuario las aprueba, se copian a un módulo nuevo de `conocimiento/` y se corre `python -I herramientas/construir_grafo.py`.

Escrito el 2026-12-04.

## Qué ficha sale de qué carpetas

| Ficha | id | Etapa | Sale de |
|---|---|---|---|
| [01_materiales_duros.md](01_materiales_duros.md) | `objetos.material.duros` | diseno | `nivel_11_materiales/RESULTADO.md` y `medidas_muestrario.json` (T45), `nivel_11_materiales/lugares/` (T46), `nivel_11_materiales/muestrario_2/` (T48), `nivel_12_peso_en_movimiento/RESULTADO.md` (metal de T47), `investigacion/14_trazo_natural/materiales_y_peso/fuentes.md` |
| [02_materiales_con_fibra_y_textura.md](02_materiales_con_fibra_y_textura.md) | `objetos.material.fibras` | diseno | `nivel_11_materiales/muestrario_3/` (T69), `muestrario_2/` (T48), `nivel_11_materiales/RESULTADO.md` (tapizado, T45), `lugares/` (lectura a ciegas); ejemplos: `catalogo_objetos/caja_carton`, `canasta_mimbre`, `bolsa_cuero` |
| [03_telas_ligera_y_gruesa.md](03_telas_ligera_y_gruesa.md) | `objetos.material.telas` | genga | `nivel_11_materiales/RESULTADO.md` y `medidas_muestrario.json` (T45), `nivel_11_materiales/telas_2/` con `criterio.md` (T49) y `algodon_saten/` (T51) |
| [04_reflejos_en_linea.md](04_reflejos_en_linea.md) | `objetos.reflejos` | fondos | `nivel_11_materiales/reflejos/` (RESULTADO.md y FUENTES.md) |
| [05_peso_en_reposo.md](05_peso_en_reposo.md) | `objetos.peso.reposo` | genga | T45 (cojín, almohadas, colchón, cobija), T46 (toalla, mantel), T47 y T52 (hundimientos finales), `nivel_13_interacciones/sala/` (T61), `muestrario_3/` (caja, T69), `nivel_12_peso_en_movimiento/tendedero/` (cuerda, T75); ejemplo: `catalogo_objetos/mochila_lona` |
| [06_caidas_y_rebotes.md](06_caidas_y_rebotes.md) | `objetos.peso.caida` | genga | `nivel_12_peso_en_movimiento/RESULTADO.md` (almohada, libro, T47), `tres_vasos/` (T62), `pupitre/` (T78) |
| [07_papel_y_tela_en_el_aire.md](07_papel_y_tela_en_el_aire.md) | `objetos.peso.aire` | genga | `nivel_12_peso_en_movimiento/RESULTADO.md` (hoja y cortina, T47), `periodico/` (T63), `tendedero/` (T75), `pupitre/` (T78) |
| [08_contacto_y_apoyos.md](08_contacto_y_apoyos.md) | `objetos.contacto` | genga | `nivel_13_interacciones/` (cama, cajón, mantel, T52; FUENTES.md), `sala/` (T61), y las comprobaciones de contacto de T45, T46, T47, T49, T62, T75 y T78 |

Notas:
- Todas las rutas de arriba están dentro de `proyectos/02_trazo_natural/`, salvo el archivo de `investigacion/`.
- `nivel_13_interacciones/lluvia_materiales` **no existe** todavía; no se usó.
- Se usó `investigacion/14_trazo_natural/materiales_y_peso/fuentes.md` porque el `RESULTADO.md` de T45 y el de T48 lo enlazan como sus referencias. No se usó `investigacion/14_trazo_natural/interacciones/fuentes.md` (es del cepillo, T32, fuera de estas carpetas).
- El módulo propuesto se llama `objetos` porque en la escalera del estudio (figuras → objetos → animales → personas) estas fichas son del escalón de objetos.

## Fuentes que confirmé yo (2026-12-04)

Abrí 27 fuentes. **22 dicen lo que el bucle les atribuye**, 4 solo en parte y 1 no (⚠).

| Fuente | Lo que comprobé | Fichas |
|---|---|---|
| Rod Cross, «The bounce of a ball», *Am. J. Phys.* 67(3), 1999, DOI 10.1119/1.19229 | Leí el PDF: p. 222 define e = v₂/v₁ = √(h₂/h₁); p. 223, la plastilina no rebota y queda deformada | 06 |
| Andersen, Pesavento y Wang, *JFM* 541, 65–90, DOI 10.1017/S002211200500594X | Título «Unsteady aerodynamics of fluttering and tumbling plates»; aleteo y volteo | 07 |
| Andersen, Pesavento y Wang, *JFM* 541, 91–104, DOI 10.1017/S0022112005005847 | Título «Analysis of transitions…»; más grueso = pasa de aletear a voltearse | 07 |
| Lasseter, SIGGRAPH 1987 | Leí el PDF: p. 36 §2.1 (lo flexible se aplasta más, volumen constante); p. 37 §2.2 (el timing define el peso) | 05, 06, 08 |
| OpenStax, *University Physics* vol. 1, §6.2 | Ecuaciones 6.1 (estática ≤ μₛN) y 6.2 (cinética = μₖN) | 08 |
| OpenStax, *University Physics* vol. 3, §2.1 | Distancia del objeto = distancia de la imagen en espejo plano | 04 |
| Thomas y Johnston, *The Illusion of Life*, p. 47 | El documento de UNC Charlotte cita la lista de principios en la p. 47 (Abbeville, 1981) | 05 |
| Whitaker, Halas y Sito, *Timing for Animation*, ISBN 978-0-367-68935-3 | ISBN (tapa dura) e índice: «Overlapping Action» p. 65, «A Waving Flag» p. 84 | 07 |
| Fibre Box Association, «What is corrugated» | Capa ondulada entre dos hojas lisas; «Regular Slotted Container» | 02 |
| Canadian Conservation Institute, «Wickerwork» | Tejido de elementos horizontales y verticales | 02 |
| Tandy Leather, «Saddle Stitching», pasos 1–2 | Línea de costura paralela al borde; puntadas parejas con la plancha de pricar | 02 |
| Cotton Incorporated, *Textile Weaving* | Leí el PDF: fig. 33 en p. 23 (sarga 3 × 1, mezclilla); p. 24 satén liso y lustroso; p. 19 tejido plano en sábanas | 03 |
| The Met, 38.37.237 | Existe: *Design for Two Tasseled Curtains, Shown with Chairs*, anónimo británico, s. XIX, pluma y aguada, dominio público (no miré la imagen) | 03, 05, 07, 08 |
| Miura Aki, CELSYS TIPS 1481, §1 | Contorno grueso, arrugas finas, veta de la raqueta como detalle | 01 |
| shani_artist, TIPS 3432 | Reforzar base, borde y cantos del vidrio | 01 |
| Nadia Dibaj, TIPS 4405 | Reflejo nítido para el metal (el artículo es de telas brillantes y metálicas) | 01 |
| Nasuko, serie de Palmie #11, TIPS 1676 | Pliegues por tirón donde hay esfuerzo; tela fina nítida, gruesa suave; cuero con costuras gruesas | 02, 03, 05 |
| クリスタ店, TIPS 3416, «Reflection» | Reflejo de ventana al 30 % y recortado al vidrio | 04 |
| 水井はるか, TIPS 11217, pasos 1, 2 y 4 | Charco de orilla irregular, reflejo invertido y apagado | 04 |
| Yukinoco, TIPS 5374, pasos 7–8 | Banda y costado por separado; hombro; cambiar el ángulo de la textura | 02 |
| Artlex, «How to Draw a Book», pasos 12 y 14 | Escalones en las hojas; trazos desde el canto | 02 |
| miyuli, Art Rocket 157926 | Más lisa, más brillo | 03 |

**Confirmadas solo en parte:**
- Argentina y Mahadevan, *PNAS* 102(6), 1829–1834: la referencia y el modelo (masa, rigidez, flujo) sí. ⚠ El detalle "el espesor entra distinto en la masa y en la rigidez de la lámina" no aparece así en el texto que pude leer (arXiv): solo está explícito para un filamento.
- Ji, Li y Qiu, DOI 10.1177/1528083706055753: título, autores, año y conclusión (5 telas; las de punto se deforman más) por un resumen público. La editorial me bloqueó: no confirmé las pp. 201–215.
- mocha, *背景作画 改訂版*, ISBN 978-4-04-605361-9: el libro existe (KADOKAWA, 30-07-2021, 160 pp.). No hay índice público: las pp. 30–31 «光の反射を描く» no están confirmadas.
- Hampton, *The First Steps to Drawing Clothes RIGHT*: el video existe con ese título. No confirmé el autor ni los minutos 09:45 y 14:58.

**⚠ No dice lo que el bucle afirma:**
- louflash123, TIPS 6807, sección II «Satin». El bucle dice que muestra el contraste de luz y sombra en los pliegues del satén. La sección dice que el satén es ligero y forma muchos pliegues pegados al cuerpo; pinta el brillo con capas y destellos opcionales. No habla del contraste en los pliegues.

**No las pude abrir (quedan como "solo del bucle"):** guía de Disney NOMA p. 12 (servidor caído), Wiser/Harvard (error 403), Lutz 1920 (PDF muy grande; Project Gutenberg rechazó la conexión), IIT Bombay fig. 1.10 (PDF muy grande), CottonWorks web (403). No intenté: Hogarth, Provot, Müller et al., IKEA, KaSa, N&H Technology, kaiteki ART, Rahul Jain, notas de Proko.

## Cosas raras que encontré en los archivos del bucle

- **Andersen, Pesavento y Wang** aparece con dos DOI distintos (T47 y T63 contra T78). No es un error: son **dos artículos distintos** del mismo número de la revista. Las fichas citan los dos con su título.
- **Guía de Disney, "p. 12"**: T47 la enlaza con `#page=5` y el archivo de fuentes de T45 con `#page=12`. Uno de los dos enlaces lleva a la página equivocada; no lo pude comprobar.
- **Tendedero**: en `tendedero/medidas.json`, la clave `separacion_postes_mm: 167.0` **no** es la distancia entre postes. Es la menor distancia entre las prendas y los postes. La distancia entre postes es 3 320 mm (`EXTREMO = 1660` en `generar.py`), como dice el `RESULTADO.md`.
- **Thomas y Johnston**: la p. 47 es de la edición de 1981 (Abbeville), pero el bucle da el ISBN de la de 1995 (Disney Editions). El bucle ya lo aclaraba.
- **Lugares (T46)** marca la lectura a ciegas como «APROBADA en ejecución» aunque el metal sacó 0 de 3. Quiere decir que la prueba **corrió bien**, no que el metal se reconozca.

## Lo más importante que queda [SIN VERIFICAR]

1. **Nadie (ninguna persona) ha probado si los materiales se reconocen sin rótulo.** Solo hubo lecturas con gemma4 y gemma3, que el estudio considera poco confiables. En todas las pruebas, la lectura humana está **NO EJECUTADA**.
2. **El metal no se reconoce** en ninguna versión probada (T46, T46 reforzado y T47). Falta una fuente de dibujo solo en línea para separar metal de vidrio.
3. **Todos los números** (hundimientos, rebotes, caídas de tela, retrasos del viento, flexión de las telas) son **decisiones de diseño** del bucle, medidas después en nuestros modelos. Ninguno está calibrado con objetos reales. Sirven como punto de partida.
4. Faltan las páginas de Hogarth y de mocha, y leer los textos de Lutz, Wiser y la guía de Disney.
5. Las fichas de materiales (01–04) se apoyan sobre todo en tutoriales de CLIP STUDIO y artículos técnicos; falta una fuente de un estudio de anime sobre cómo se dibujan materiales de utilería solo con línea.

## Para aprobar

- Revisar el corte (8 fichas) y los `id` propuestos (`objetos.*`).
- Decidir la etapa de las fichas de materiales (`diseno`) y de telas (`genga`); se pueden cambiar.
- Decidir qué hacer con la fuente ⚠ de louflash123 (quitarla o dejarla solo como "satén = muchos pliegues que se pegan").
