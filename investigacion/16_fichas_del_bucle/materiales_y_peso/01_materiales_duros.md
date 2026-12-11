---
id: objetos.material.duros
titulo: Madera, metal, vidrio, cerámica y plástico dibujados solo con línea
tipo: referencia
etapa: diseno
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: objetos.material.fibras
  - se_relaciona_con: objetos.reflejos
  - se_relaciona_con: cabeza.imperfecciones
etiquetas: [material, madera, veta, metal, brillo, vidrio, transparencia, ceramica, plastico, linea, sin_color]
fuentes: [Miura Aki CELSYS TIPS 1481 §1, shani_artist TIPS 3432, Nadia Dibaj TIPS 4405, kaiteki ART paso 5, N&H Technology nervios, pruebas T45 T46 T47 T48]
---

# Madera, metal, vidrio, cerámica y plástico dibujados solo con línea

En el estudio todavía no hay color. El material de un objeto duro se tiene que leer **solo con la línea**: dónde se pone el trazo, qué tan grueso es y cuántas marcas lleva. Esta ficha junta lo que probó el bucle nocturno (T45, T46, T47 y T48) y las fuentes que dejó. La etapa marcada es `diseno` porque la convención se decide al diseñar el objeto; genga y douga la aplican igual en cada dibujo.

## La idea: el material se dice con pocas marcas finas

- **Fuente confirmada.** En la demostración de manga de Miura Aki (CELSYS, sección 1), el contorno va grueso y los detalles interiores van finos. La veta de la madera de una raqueta se dibuja como detalle localizado, no en toda la superficie.
- [DECISIÓN DE DISEÑO] Por eso el bucle usa: **contorno más grueso, marcas de material más finas y solo en algunas zonas**. Es la misma jerarquía de grosor que ya usa la biblioteca para la cabeza ([[cabeza.imperfecciones]], sección 5).
- [MEDIDO] En el muestrario de T45, con la misma caja y la misma cámara, cada material necesitó esta cantidad de trazos: **madera 21, metal 18, vidrio 26 y tapizado 6**. El vidrio es el que más trazos pide porque deja ver los cantos de atrás. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/medidas_muestrario.json` (sección `tinta_cajas`).
- [MEDIDO] En las escenas de T46 se añadieron pocos trazos de madera, metal y vidrio por escena: 5 en el baño, 21 en la cocina y 29 en la recámara. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md`.

## Madera

| Qué se dibuja | De dónde sale |
|---|---|
| Vetas largas que siguen la dirección del tablero | [DECISIÓN DE DISEÑO] T45 y T46 |
| Un nudo localizado, no muchos | [DECISIÓN DE DISEÑO] T45 |
| Pocas vetas por cara; en patas y tableros, la veta va con el largo de la pieza | [DECISIÓN DE DISEÑO] T46 (cocina y recámara) |
| Veta como detalle fino y localizado, con el contorno más grueso | Miura Aki, §1 (confirmada) |

- [MEDIDO] La madera fue la que mejor se reconoció en la lectura a ciegas de T46: **3 de 3** con Gemma 4 y **3 de 3** con Gemma 3. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md`.
- Ojo: la lectura la hizo un modelo de visión local. Según las reglas del estudio, gemma4 se equivoca seguido; la lectura humana sigue pendiente.

## Metal

- **Fuente confirmada.** Nadia Dibaj (CLIP STUDIO TIPS 4405, sección de brillos) explica que las superficies lisas devuelven la luz concentrada y que un reflejo nítido y definido ayuda a leer un material metálico. Su artículo trata de telas brillantes y metálicas; el bucle lo traslada a objetos.
- [DECISIÓN DE DISEÑO] En línea, el bucle dibuja el metal con **bandas de reflejo rectas y cortadas**. En grifos y jaladeras, cada brillo es un trazo corto que **sigue la dirección de la superficie** (en una jaladera, a lo largo).
- [MEDIDO] **El metal es el material que peor se lee.** En T45 su brillo fue "la señal más tenue". En la lectura a ciegas de T46 quedó en **0 de 3** con los dos modelos (lo confundieron con vidrio o dijeron «dudoso»).
- [MEDIDO] Reforzarlo no bastó. Se le puso pestaña doblada, remaches, borde más firme y bandas rectas: Gemma 4 quedó en 0 de 3 y Gemma 3 en 1 de 3. En T47, una chapa de 2,7 mm con un doblez y cuatro tornillos de cruz se leyó como «vidrio». Rutas: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md` y `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md`.
- [SIN VERIFICAR] Qué señal de línea hace que el metal se reconozca sin rótulo. Una hipótesis, todavía sin probar: el vidrio **deja ver** lo que hay detrás y el metal **no**; quizá el metal se distinga mejor por su forma (tornillos, dobleces, latas) y por el contexto que por el brillo.

## Vidrio

- **Fuente confirmada.** shani_artist (CLIP STUDIO TIPS 3432, «Cómo dibujar vidrio») recomienda **reforzar las partes gruesas del vidrio**: la base, el borde, los cantos y las asas, porque son las que más se ven.
- [DECISIÓN DE DISEÑO] En T45 y T46 el vidrio lleva:
  - **cantos dobles** (dos líneas juntas en el borde, porque el vidrio tiene grosor);
  - las **aristas de atrás con línea tenue**, porque se ven a través;
  - **reflejos con trazos delgados**; en un vaso, un canto inferior fino y **dos reflejos cortos**.
- Ejemplo de uso en el catálogo: la botella de vidrio abre la línea del contorno donde cae el brillo y marca el fondo grueso con dos curvas (`proyectos/02_trazo_natural/catalogo_objetos/botella_vidrio/ficha.md`).
- [MEDIDO] Lectura a ciegas de T46: **3 de 3** con los dos modelos.

## Cerámica

- **Fuente del bucle (no la abrí).** kaiteki ART, «Let's Sketch! #9», paso 5: en un dibujo a lápiz de una taza de cerámica, se recuperan luces localizadas para que se lea el brillo del esmalte.
- [DECISIÓN DE DISEÑO] En T48, la traducción a línea fue **dos brillos finos en un costado**, siguiendo la pendiente de la taza, bajo el labio redondeado.
- [MEDIDO, observación del bucle] La forma de la taza aporta gran parte de la lectura del material; los brillos solos no bastan. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/muestrario_2/RESULTADO.md`.

## Plástico moldeado

- **Fuente del bucle (no la abrí).** N&H Technology muestra nervios reales en piezas de plástico moldeadas por inyección. La fuente documenta la pieza, no el dibujo.
- [DECISIÓN DE DISEÑO] En T48, los nervios del bote se dibujaron como **pares de líneas afinadas** que siguen el cuerpo cónico y **terminan antes del borde**.
- El plástico también se distingue por cómo cae: rebota alto y rueda (ver [[objetos.peso.caida]]).

## Para el agente

- SI dibujas un objeto duro sin color ENTONCES el contorno va más grueso y las marcas del material van más finas, cortas y agrupadas en pocas zonas. Nunca cubras toda la cara con textura.
- SI es madera ENTONCES dibuja pocas vetas largas en la dirección del largo de la pieza y, como mucho, un nudo por cara.
- SI es metal ENTONCES usa bandas de reflejo rectas, cortas e interrumpidas que sigan la dirección de la superficie, y apóyate en la forma (dobleces, tornillos, remaches). No dibujes aristas de atrás: el metal no deja ver a través.
- SI es vidrio ENTONCES pon canto doble en el borde, refuerza la base y el labio, dibuja las aristas de atrás con línea tenue y deja huecos en el contorno donde cae el brillo.
- SI es cerámica esmaltada ENTONCES basta con dos brillos finos en un costado, siguiendo la curva; la forma del objeto hace el resto.
- SI es plástico moldeado ENTONCES marca los nervios con pares de líneas finas que no lleguen al borde.
- SI el material todavía se confunde ENTONCES no agregues más brillos: revisa primero la forma y el contexto del objeto, y pide revisión humana.

## Errores comunes

- Textura en toda la superficie: la madera con vetas de orilla a orilla o el mimbre que oscurece toda la pared. El objeto se ve sucio y pierde forma.
- Todas las líneas del mismo grosor: el contorno y la veta compiten.
- Metal y vidrio con la misma señal (solo rayas de brillo): los modelos los confunden. [MEDIDO] en T46 y T47.
- Vidrio sin aristas traseras: se lee como un bloque opaco.
- Brillos que no siguen la dirección de la superficie (una raya horizontal en una jaladera vertical).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Miura Aki, «プロのイラストメイキング #7», CELSYS, §1. https://tips.clip-studio.com/ja-jp/articles/1481 | Contorno grueso, detalles finos, veta localizada en la madera de una raqueta | Confirmada el 2026-12-04 |
| shani_artist, «CLIP STUDIO PAINTでガラスを描く方法». https://tips.clip-studio.com/ja-jp/articles/3432 | Reforzar las zonas gruesas del vidrio: base, borde, cantos | Confirmada el 2026-12-04 |
| Nadia Dibaj (NadDib), «On Reflective and Metallic Fabrics», sección de brillos. https://tips.clip-studio.com/ja-jp/articles/4405 | Reflejo nítido y definido para el metal pulido | Confirmada el 2026-12-04 (el artículo trata de telas brillantes; la idea del metal sí está) |
| kaiteki ART, «Let's Sketch! #9», paso 5. https://note.com/kaiteki_art/n/n300ee461d445?hl=en | Luces localizadas en una taza de cerámica | Solo del bucle |
| N&H Technology, «Design examples for ribbing». https://www.nh-technology.de/en/formteile/kunststoffteile/rippen/ | Nervios reales en plástico moldeado | Solo del bucle |

Resultados medidos citados: `proyectos/02_trazo_natural/nivel_11_materiales/RESULTADO.md` (T45), `.../nivel_11_materiales/lugares/RESULTADO.md` (T46), `.../nivel_11_materiales/muestrario_2/RESULTADO.md` (T48), `.../nivel_12_peso_en_movimiento/RESULTADO.md` (T47, metal).

## Pendiente de verificar

- La lectura de materiales con personas (no con modelos de visión) está **NO EJECUTADA** en todas las pruebas.
- Falta encontrar una fuente de dibujo en línea (no en pintura) que diga cómo distinguir metal de vidrio sin color.
- Las cantidades de trazos son de nuestros modelos y escalas; no son una regla de ninguna fuente.
