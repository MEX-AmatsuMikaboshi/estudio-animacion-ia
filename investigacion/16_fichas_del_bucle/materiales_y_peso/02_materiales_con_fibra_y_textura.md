---
id: objetos.material.fibras
titulo: Cartón, mimbre, cuero, tapizado, papel, hule, concreto y corteza en línea
tipo: referencia
etapa: diseno
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: objetos.material.duros
  - se_relaciona_con: objetos.material.telas
  - se_relaciona_con: objetos.peso.reposo
etiquetas: [material, carton, corrugado, mimbre, cuero, pespunte, tapizado, papel, hule, llanta, concreto, corteza, textura, linea]
fuentes: [Fibre Box Association, Canadian Conservation Institute, Tandy Leather, Palmie (Nasuko) TIPS 1676, Artlex, Yukinoco TIPS 5374, KaSa, Rahul Jain, pruebas T45 T48 T69]
---

# Cartón, mimbre, cuero, tapizado, papel, hule, concreto y corteza en línea

Estos materiales se reconocen por **cómo están hechos**: capas, tiras tejidas, costuras, hojas, ranuras o poros. En línea y sin color, basta con mostrar esa construcción en **un tramo pequeño** del objeto. Esta ficha resume T45, T48 y T69 del bucle nocturno.

## Regla general: textura en un tramo, no en todo

- [DECISIÓN DE DISEÑO] En T48 y T69, la marca del material se concentra **cerca de un borde, una junta o una costura** y el resto de la cara queda limpio. Así la forma del objeto sigue leyéndose.
- [MEDIDO] Trazos de material añadidos en T69 (misma cámara, antes y después): **cartón 7, cuero 34 y mimbre 147**. El mimbre es el más cargado; su ficha de catálogo pide que el tejido se lea "sin oscurecer toda la pared". Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/muestrario_3/medidas.json`.
- La jerarquía de grosor (contorno grueso, detalle fino) es la misma que en [[objetos.material.duros]].

## Cartón corrugado

- **Fuente confirmada.** Fibre Box Association: el cartón de una pared («single wall») es una capa ondulada pegada entre dos hojas lisas; la caja ranurada común se llama «Regular Slotted Container».
- [DECISIÓN DE DISEÑO] En T69 se dibujó:
  - el **ondulado solo en un tramo corto del canto**, no en toda la orilla;
  - **cinta** sobre las solapas;
  - **pliegues donde cede el frente** cuando la caja carga algo (dos quiebres graduados).
- [MEDIDO] Con un libro encima, la tapa baja de 235 a 213 mm (22 mm) y el libro sigue tocando la tapa en los 41 pasos. Los 22 mm son elección del dibujo. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/muestrario_3/RESULTADO.md`. Más sobre el peso en [[objetos.peso.reposo]].

## Mimbre

- **Fuente confirmada.** Canadian Conservation Institute, «Wickerwork»: el mimbre es un tejido resistente de elementos horizontales y verticales (varas de sauce, caña); en esta técnica **los dos tipos de elementos pueden moverse** dentro de la estructura.
- [DECISIÓN DE DISEÑO] En T69:
  - **dos cantos** (dos líneas) en las tiras principales, para que tengan grosor;
  - **montantes interrumpidos**: se ven solo entre tira y tira;
  - **seis filas** con un **desfase de media celda** entre hileras, para que se lea que se alternan;
  - unas **fibras visibles por dentro** que marcan la abertura.
- Número de filas y desfase son decisiones del dibujo, no de la fuente.

## Cuero

- **Fuente confirmada.** Tandy Leather, «Saddle Stitching», pasos 1 y 2: la línea de costura se marca **paralela al borde** (con un acanalador o un compás) y las puntadas se marcan con una plancha de pricar, alineando cada golpe con la marca anterior para que queden **parejas**.
- **Misma familia de fuentes, confirmada.** En el tutorial de pliegues de la serie de Palmie (ilustradora Nasuko, TIPS 1676), las bolsas de cuero llevan **brillos fuertes y costuras gruesas en la orilla**. Lo anoto yo al abrir la página; el bucle citó esa página por los pliegues.
- [DECISIÓN DE DISEÑO] En T69:
  - **pespunte** (puntadas cortas en fila) cerca de la costura;
  - **pliegues gruesos**: un trazo principal y un segundo trazo más corto junto al borde, para sugerir el ancho del pliegue;
  - arrugas **agrupadas** junto a los costados y la base.

## Tapizado

- [DECISIÓN DE DISEÑO] En T45: **costura hundida** cerca del borde y **esquinas blandas** (redondeadas).
- [MEDIDO] En la lectura a ciegas de T46 el tapizado dio resultados opuestos según el modelo: **0 de 3** con Gemma 4 (respondió «dudoso») y **3 de 3** con Gemma 3. No es una lectura confiable. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md`.

## Papel (canto de un libro)

- **Fuente confirmada.** Artlex, «How to Draw a Book», pasos 12 y 14: en un libro abierto, el borde de las hojas forma **pequeños escalones**; las hojas se sugieren con trazos rápidos que salen del canto.
- [DECISIÓN DE DISEÑO] En T48 se adaptó al libro **cerrado**: el canto se separa en **capas finas** con intervalos **un poco desiguales**. Se leen las hojas entre las dos tapas y el grosor del libro.
- En el pupitre de T78, el libro se reconoce al caer "por el canto grueso de las páginas" (`proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/pupitre/RESULTADO.md`).

## Hule (llanta)

- **Fuente confirmada.** Yukinoco (CLIP STUDIO TIPS 5374, pasos 7 y 8): la banda de rodamiento y el costado se texturizan **por separado**; la superficie inclinada del «hombro» de la llanta se marca desde el entintado y conviene **cambiar el ángulo de la textura** entre zonas.
- [DECISIÓN DE DISEÑO] En T48: **laminillas cortas** en el hombro y **arcos finos** en el costado; el costado queda despejado alrededor del rin.

## Concreto y corteza

- **Fuente del bucle (no la abrí).** KaSa, «Concrete with Formboard Structure» y «Crackled Concrete»: el puntillado de tinta sugiere poros.
- [DECISIÓN DE DISEÑO] En T48: marcas pequeñas e irregulares **agrupadas cerca de la junta y del canto** de la banqueta. [MEDIDO, observación del bucle] También podrían leerse como otra piedra porosa.
- **Fuente del bucle (no la abrí).** Rahul Jain, «Suggesting Bark Texture»: pocos trazos sinuosos **en el sentido del tronco** sugieren surcos.
- [DECISIÓN DE DISEÑO] En T48 los surcos son quebrados, siguen el giro del tronco y **se abren hacia las ramas**.

## Para el agente

- SI el material tiene construcción visible (capas, tejido, costura, hojas, ranuras) ENTONCES muéstrala solo en un tramo, junto a un borde o una junta, y deja limpio el resto.
- SI es cartón ENTONCES dibuja el ondulado en un tramo corto del canto y cinta sobre las solapas; si carga peso, dos quiebres en el frente.
- SI es mimbre ENTONCES tiras con dos cantos, montantes que asoman entre tira y tira y filas alternadas a media celda. Revisa que la pared no quede negra.
- SI es cuero ENTONCES pespunte parejo paralelo al borde y pliegues gruesos con un segundo trazo corto junto a la orilla.
- SI es tapizado ENTONCES costura hundida cerca del borde y esquinas redondeadas.
- SI es un libro ENTONCES capas finas y algo desiguales en el canto; si está abierto, escalones en el borde de las hojas.
- SI es una llanta ENTONCES separa banda y costado, marca el hombro y cambia la dirección de la textura entre zonas.
- SI es concreto o corteza ENTONCES pocas marcas: puntos irregulares cerca de juntas (concreto) o surcos largos en el sentido del tronco (corteza).

## Errores comunes

- Textura repartida por toda la cara: tapa la forma y ensucia el dibujo.
- Mimbre con todas las filas alineadas: parece una rejilla, no un tejido.
- Pespunte con huecos irregulares: el cuero cosido real lleva puntadas parejas (Tandy Leather).
- Canto de libro con líneas a la misma distancia exacta: se ve mecánico.
- Ondulado de cartón dibujado en toda la orilla: se lee como un patrón decorativo.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Fibre Box Association, «What is corrugated» (Combined Board, RSC). https://www.fibrebox.org/what-is-corrugated | Capa ondulada entre dos lisas; caja ranurada | Confirmada el 2026-12-04 |
| Canadian Conservation Institute, «Basketry and plant materials», sección «Wickerwork». https://www.canada.ca/en/conservation-institute/services/preventive-conservation/guidelines-collections/basketry-plant-materials.html | Elementos horizontales y verticales entrelazados | Confirmada el 2026-12-04 (matiz: en el mimbre los dos elementos pueden moverse) |
| Tandy Leather, «Saddle Stitching», pasos 1 y 2. https://tandyleather.com/blogs/tandy-blog/tandy-skills-saddle-stitching | Línea de costura paralela al borde, puntadas parejas | Confirmada el 2026-12-04 (la regularidad sale de alinear la plancha de pricar) |
| Nasuko, serie «Drawing Tutorials by Palmie» #11, TIPS 1676. https://tips.clip-studio.com/en-us/articles/1676 | Bolsas de cuero con brillos fuertes y costuras gruesas | Confirmada el 2026-12-04 (dato encontrado por mí en la página que el bucle citó) |
| Artlex, «How to Draw a Book», pasos 12 y 14. https://www.artlex.com/art-tutorials/how-to-draw-a-book/ | Escalones en el borde de las hojas; trazos desde el canto | Confirmada el 2026-12-04 |
| Yukinoco, TIPS 5374, pasos 7 y 8. https://tips.clip-studio.com/en-us/articles/5374 | Banda y costado separados; hombro; cambio de ángulo de la textura | Confirmada el 2026-12-04 |
| KaSa Global Interiors, render de concreto. https://kasaglobalinteriors.com/2017/04/29/rendering-concrete-with-copic-markers/ | Puntillado para poros | Solo del bucle |
| Rahul Jain, «How to Draw Tree Trunks», «Suggesting Bark Texture». https://pendrawings.me/how-to-draw-tree-trunks/ | Surcos sinuosos en el sentido del tronco | Solo del bucle |

Resultados medidos: `proyectos/02_trazo_natural/nivel_11_materiales/muestrario_3/RESULTADO.md` y `medidas.json` (T69), `.../muestrario_2/RESULTADO.md` (T48), `.../nivel_11_materiales/RESULTADO.md` (T45). Ejemplos de uso: `proyectos/02_trazo_natural/catalogo_objetos/caja_carton/`, `canasta_mimbre/`, `bolsa_cuero/`.

## Pendiente de verificar

- Reconocimiento a ciegas de T48 y T69: **NO EJECUTADO**. Las láminas llevan rótulos.
- Cuántas marcas bastan para cada material es decisión de dibujo; ninguna fuente da cifras.
