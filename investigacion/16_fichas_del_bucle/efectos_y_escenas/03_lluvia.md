---
id: efectos.lluvia
titulo: Lluvia en línea - capas de gotas, charcos, salpicaduras y agua que escurre
tipo: regla
etapa: genga
roles: [dibujante, revisor, director]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: efectos.agua
  - se_relaciona_con: efectos.viento.plantas
  - se_relaciona_con: objetos.reflejos
  - se_relaciona_con: sb.accion_corta.planos
etiquetas: [lluvia, gotas, capas, profundidad, charco, anillos, salpicadura, alero, escurrir, margarita, petalo, efectos]
fuentes: [Whitaker Halas Sito Timing for Animation p. 94, Gilland Elemental Magic II cap. 3 p. 57, Inoue cuadernos P.A.WORKS, Lauderbaugh y Holder 2022 JXB 73(4), pruebas T55 T57 T58 T59]
---

# Lluvia en línea: capas de gotas, charcos, salpicaduras y agua que escurre

La lluvia se cuenta en **capas según la distancia** y por **lo que le pasa a cada superficie**: el charco hace anillos, el metal salpica, el concreto se marca y el borde del techo escurre. Esta ficha resume la lluvia en la calle (T55), su uso en el corto «Tarde de lluvia» (T57 y T58) y la gota que golpea una margarita (T59).

## Rayas en capas: la lejana más lenta

- **Fuente confirmada (índice); contenido solo del bucle.** Whitaker, Halas y Sito, *Timing for Animation*, 40.ª ed. aniversario (3.ª ed.), ISBN 978-0-367-68935-3: el apartado «Rain» está en la p. 94 (con «Water Drops» en la misma página). Según el bucle, ahí recomiendan que la lluvia del **fondo** se mueva **más despacio en pantalla** que la del frente y que las rayas **varíen un poco de inclinación**. No leí la página.
- [MEDIDO] T55 usa **tres capas**: lejana (24 gotas, guía a 2 400 mm/s), media (23 gotas, 3 280 mm/s) y cercana (18 gotas, 4 000 mm/s). La lluvia empieza a 0,5 s. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/lluvia_calle/medidas.json`.
- [CÁLCULO] La capa lejana va al 60 % y la media al 82 % de la velocidad de la cercana; además, la perspectiva la hace verse todavía más lenta en pantalla.
- [DECISIÓN DE DISEÑO] Al empezar hay **pocas rayas**; después se distingue la lluvia cercana, con **trazos más largos**.

## Qué hace cada superficie

| Superficie | Cómo se dibuja | Medida en T55 |
|---|---|---|
| Charco | **Anillos cortados que crecen** | [MEDIDO] Los anillos quedan al menos 12,13 mm dentro de la orilla en 193 instantes |
| Tapa de metal | **Arcos pequeños y rápidos**; conserva un reflejo estrecho | [MEDIDO] Las salpicaduras nacen a 0,35 mm sobre la tapa |
| Concreto | **Marcas mates y discontinuas** | — |
| Alero | **Dos hilos**: uno de brillo corto y otro más largo que escurre | [MEDIDO] El escurrimiento queda a partir de 9 mm delante del alero |
| Balón | **Brillo dividido** | Visible a 1080p, sutil en la tira |

Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/lluvia_calle/RESULTADO.md`. Las formas, la cantidad de gotas y la respuesta de cada material son [DECISIÓN DE DISEÑO].

- **Fuente confirmada (índice).** Gilland, *Elemental Magic*, vol. II, ISBN 978-0-240-81479-7, cap. 3 «The Splash», p. 57. Según el bucle, de ahí se tomó separar la salpicadura en **unos pocos arcos de tamaños distintos** que salen del impacto.
- **Fuente del bucle (no la pude abrir).** Inoue, cuaderno de efectos de agua, P.A.WORKS: según el bucle, el índice muestra un contacto pequeño con el agua y una ola que se expande.

## La lluvia en un corto: dirección y peso de línea

- [DECISIÓN DE DISEÑO] En «Tarde de lluvia» se **reflejaron** los dos planos de calle para que la deriva de las gotas vaya **hacia la derecha**, igual que las gotas detrás del vidrio y el movimiento de la cortina en la recámara. Ruta: `proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/RESULTADO.md`.
- [MEDIDO] En los 48 dibujos del alero la pendiente mediana de las gotas es hacia la derecha (`viento_hacia_derecha: true`). Ruta: `.../tarde_de_lluvia/medidas.json`.
- [DECISIÓN DE DISEÑO] En el pulido (T58) los **dos hilos del alero llevan más peso de línea**: a tamaño reducido se distinguen mejor de la lluvia que cruza el cuadro.
- [DECISIÓN DE DISEÑO] El cielo cubierto se sugiere solo con la lluvia y reflejos cortos, sin color.

## Una gota golpea una flor

- **Fuente confirmada.** Lauderbaugh y Holder, «The biomechanics of leaf oscillations during rainfall events», *Journal of Experimental Botany* 73(4), 1139–1154, 2022, DOI 10.1093/jxb/erab492: la gota **transfiere su impulso** a la hoja y la hace **oscilar**; la modelan como masa, resorte y amortiguador, y la oscilación se apaga. Las figuras 4, 6 y 7 y la ecuación 8 que cita el bucle no las revisé una por una.
- [MEDIDO] En T59 la gota toca el pétalo a 1,25 s y **se divide en trazos cortos**. El pétalo se dobla **19,19°** y rebota **6,61°** más allá del reposo; la parte alta del tallo se mueve 113 mm y su base no se mueve. Ruta: `proyectos/02_trazo_natural/escalon_3_organico/peso/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] El golpe se exageró para leerse en pocos dibujos.

## Para el agente

- SI dibujas lluvia ENTONCES usa al menos tres capas: la lejana con rayas más cortas, más lentas y más finas; la cercana con rayas más largas y rápidas; varía un poco la inclinación.
- SI la lluvia empieza en el plano ENTONCES arranca con pocas rayas y aumenta.
- SI la lluvia cae en un charco ENTONCES dibuja anillos cortados que crecen y nunca salen de la orilla.
- SI cae en metal ENTONCES arcos pequeños que nacen en la superficie y duran muy poco; SI cae en concreto ENTONCES marcas mates y discontinuas.
- SI hay un borde de techo ENTONCES dibuja hilos que escurren con más peso de línea que la lluvia, para que no se confundan.
- SI hay viento ENTONCES todas las gotas derivan hacia el mismo lado de la pantalla en todos los planos de la escena (refleja el encuadre si hace falta).
- SI una gota golpea una hoja o un pétalo ENTONCES la gota se parte en trazos cortos, la punta baja, rebota un poco más allá del reposo y vuelve; la base no se mueve.

## Errores comunes

- Una sola capa de rayas iguales: la lluvia se ve plana, como una textura pegada.
- Todas las gotas con la misma inclinación exacta y el mismo largo.
- Anillos que se salen del charco o salpicaduras que nacen en el aire, lejos de la superficie.
- La dirección de la lluvia cambia de un plano a otro sin motivo.
- Los hilos del alero se pierden entre la lluvia porque tienen el mismo grosor.
- Flor que no reacciona a la gota, o que se dobla desde la raíz.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Harold Whitaker, John Halas y Tom Sito, *Timing for Animation*, 40.ª ed. aniversario, Routledge/CRC, ISBN 978-0-367-68935-3 (tapa dura), «Rain», p. 94. Índice: https://api.pageplace.de/preview/DT0400.9781000338164_A40893917/preview-9781000338164_A40893917.pdf | Capas de lluvia a distinta velocidad; inclinación variable | Página confirmada el 2026-12-04 en el índice; el contenido es solo del bucle (O'Reilly me dio error 403) |
| Joseph Gilland, *Elemental Magic*, vol. II, ISBN 978-0-240-81479-7, cap. 3 «The Splash», p. 57 | Salpicadura en pocos arcos | Confirmada el 2026-12-04 (índice) |
| Toshiyuki Inoue, cuaderno de efectos de agua, P.A.WORKS. https://www.pa-works.jp/information/3038/ | Contacto pequeño y ola que se expande | Solo del bucle (error 403) |
| Leal K. Lauderbaugh y Curtis D. Holder, *J. Exp. Bot.* 73(4), 1139–1154, 2022, DOI 10.1093/jxb/erab492. https://academic.oup.com/jxb/article/73/4/1139/6430091 | La gota hace oscilar la hoja y la oscilación se apaga | Confirmada el 2026-12-04 (datos de la revista, resumen y modelo) |

## Pendiente de verificar

- Leer la p. 94 de Whitaker, Halas y Sito para confirmar las dos recomendaciones que el bucle les atribuye.
- La lectura de los materiales bajo la lluvia (charco, metal, concreto) por una persona está pendiente.
- T82 «La lluvia cae sobre distintos materiales» seguía en curso: su carpeta no existe todavía y no se usó.
