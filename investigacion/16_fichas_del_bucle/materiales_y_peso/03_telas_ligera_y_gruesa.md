---
id: objetos.material.telas
titulo: Telas en línea - ligera, gruesa, algodón, satén, mezclilla, felpa y punto
tipo: referencia
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: objetos.contacto
  - se_relaciona_con: objetos.peso.reposo
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: objetos.material.fibras
etiquetas: [tela, pliegues, caida, dobladillo, algodon, saten, mezclilla, felpa, punto, brillo, linea]
fuentes: [Cotton Incorporated Textile Weaving pp. 19 23 24, miyuli Art Rocket, Palmie (Nasuko) TIPS 1676, Ji Li Qiu 2006, Louflash123 TIPS 6807, Hogarth Dynamic Wrinkles and Drapery, Hampton video, The Met 38.37.237, pruebas T45 T49 T51]
---

# Telas en línea: ligera, gruesa, algodón, satén, mezclilla, felpa y punto

Dos telas pueden caer casi igual y aun así verse distintas en línea. Lo que cambia es **cuántos pliegues hay, qué tan largos y separados son, cómo es la orilla** y si hay marcas de brillo o de tejido. Esta ficha resume T45 (tela fina y gruesa sobre una mesa), T49 (cinco telas sobre la misma silla) y T51 (algodón contra satén).

## Tela ligera contra tela gruesa

- **Fuente confirmada.** En el tutorial de pliegues de la serie de Palmie (Nasuko, TIPS 1676), una camisa delgada lleva pliegues **nítidos y marcados**, y una playera gruesa lleva pliegues **suaves** que siguen el cuerpo.
- **Fuente confirmada en parte.** Ji, Li y Qiu (2006) simularon cinco telas, dos tejidas y tres de punto, y encontraron que **las de punto se deforman más** y se ven más lisas, por su menor rigidez a la flexión y al cortante.
- [DECISIÓN DE DISEÑO] En T45 la tela fina forma **pliegues más estrechos que siguen de cerca el borde**; la gruesa tiene **más resistencia a doblarse**, pliegues **más espaciados** y **dobladillo ancho**.
- [MEDIDO] Sobre la misma mesa, con la misma malla de 529 nodos:

| Medida | Tela fina | Tela gruesa |
|---|---:|---:|
| Caída bajo el tablero | 201,5 mm | 185,5 mm |
| Guías de pliegue entintadas | 27 | 19 |
| Amplitud de la onda del borde delantero | 29,8 mm | 34,7 mm |

Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/medidas_muestrario.json` y `.../nivel_11_materiales/RESULTADO.md`. [MEDIDO, observación del bucle] Las dos telas conservaron una caída parecida: **la diferencia se lee por los pliegues y la orilla, no por cuánto cuelgan**.

## Cinco telas sobre el mismo respaldo

[DECISIÓN DE DISEÑO] El mismo paño plano de 354 × 510 mm cae sobre el travesaño de una silla de barrotes, con la misma cámara y semilla. Los números de flexión no tienen unidades: dirigen el dibujo y no están calibrados con telas reales [SIN VERIFICAR].

| Tela | Flexión | Señales de línea | Caída [MEDIDO] | Onda [MEDIDO] |
|---|---:|---|---:|---:|
| Mezclilla gruesa | 0,86 | Dos pliegues amplios, orilla doble, pespuntes, diagonales cortas de sarga | 354,35 mm | 36,77 mm |
| Algodón de sábana | 0,30 | Pliegues de largo medio, orilla fina, una costura estrecha | 365,86 mm | 24,63 mm |
| Satén de seda | 0,08 | Pliegues largos y finos, orilla ondulada de una línea, líneas cortadas que sugieren brillo | 372,04 mm | 45,75 mm |
| Felpa de toalla | 0,40 | Orilla doble amplia, curvas blandas, grupos de bucles cerca de la banda | 361,22 mm | 40,44 mm |
| Tejido de punto | 0,22 | Costillas en el remate, pocos bucles; cede más | 397,93 mm | 40,86 mm |

Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/telas_2/RESULTADO.md` y `criterio.md`.

- **Fuente confirmada.** Cotton Incorporated, *Textile Weaving*: la sarga 3 × 1 (fig. 33, p. 23) se usa en telas pesadas como la **mezclilla**; el **satén** tiene superficie **lisa y lustrosa** y muy buena caída (p. 24); el tejido plano se usa, entre otras cosas, en **sábanas** (p. 19). Por eso la mezclilla lleva diagonales cortas de sarga y el satén lleva marcas de brillo.

## Algodón contra satén (los que más se confunden)

- [MEDIDO, observación del bucle] En T49, algodón y satén fueron **los más parecidos a primera vista**. T51 los separó más:
- [DECISIÓN DE DISEÑO] **Algodón**: arrugas **cortas**, suavemente curvas y **separadas** entre sí, más la costura cerca de la orilla. **Satén**: **tres pliegues largos y lisos** y, a su lado, **trazos interrumpidos** que dejan franjas claras (el papel blanco hace de brillo).
- [MEDIDO] Arrugas del algodón: **7 guías de 65,9 a 91,0 mm**. Pliegues del satén: **3 de 307,6 a 327,3 mm**. Seis trazos de brillo visibles. Es decir, los pliegues del satén son unas **4 veces más largos** [CÁLCULO]. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/telas_2/algodon_saten/RESULTADO.md`.
- **Fuente confirmada.** miyuli (Art Rocket, «Essential Tips for Drawing Folds and Drapery»): cuanto **más lisa** es la tela, más refleja la luz y **más brillante** es su brillo.
- ⚠ Louflash123 (TIPS 6807, sección II «Satin»): el bucle dice que muestra el contraste de luz y sombra en los pliegues del satén. Al abrirla, la sección dice sobre todo que el satén es ligero y forma **muchos pliegues que se pegan al cuerpo**; pinta el brillo con capas de sombra, detalles más claros y un efecto de destellos opcional. No habla del contraste en los pliegues.

## La orilla dice mucho

- [DECISIÓN DE DISEÑO] Orilla de **una línea** = tela fina (satén, algodón). Orilla **doble** = tela gruesa (mezclilla, felpa). **Costillas** en el remate = punto. En el baño de T49, la toalla se reconoce en plano general por su **banda y su dobladillo**.
- [MEDIDO] Felpa en el baño: cae 370,11 mm desde el toallero, onda 40,88 mm. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/telas_2/RESULTADO.md`.

## De dónde salen los pliegues

- **Fuente confirmada.** Palmie (Nasuko, TIPS 1676): los pliegues por tirón aparecen **donde se aplica esfuerzo** (codos, hombros); las costuras son buenos puntos de partida para las líneas de pliegue.
- **Fuente parcialmente confirmada.** Steven Michael Hampton, *The First Steps to Drawing Clothes RIGHT* (YouTube, minutos 09:45 y 14:58 según el bucle): los pliegues parten de puntos o líneas que tiran de la tela; distingue la tela estirada de la que se recoge al tocar una superficie y propone pocas líneas de largos distintos. Confirmé que el video existe con ese título; no pude confirmar el autor ni los minutos.
- **Fuente del bucle (no la abrí).** Burne Hogarth, *Dynamic Wrinkles and Drapery* (ISBN 9780823015870): estudia pliegues por empuje, flexión y cruce. El propio bucle marcó su paginación interior como [SIN VERIFICAR].
- **Dibujo humano confirmado como obra.** The Met, 38.37.237, *Design for Two Tasseled Curtains, Shown with Chairs* (anónimo británico, principios del siglo XIX, pluma y aguada, dominio público). El bucle observa que los pliegues se alargan bajo la barra, se juntan donde tira el recogido y se enciman cerca del suelo. No miré la imagen (regla de esta tarea); la descripción es del bucle.

## Para el agente

- SI la tela es ligera ENTONCES dibuja más pliegues, más estrechos, que sigan de cerca el borde, y orilla de una línea.
- SI la tela es gruesa ENTONCES menos pliegues, más espaciados y más blandos, y orilla doble o dobladillo ancho.
- SI es satén ENTONCES pocos pliegues muy largos y trazos cortados a su lado que dejen franjas blancas de brillo.
- SI es algodón ENTONCES arrugas cortas, curvas suaves, separadas, y una costura estrecha cerca de la orilla.
- SI es mezclilla ENTONCES dos pliegues amplios, orilla doble, pespunte y algunas diagonales cortas de sarga.
- SI es felpa ENTONCES orilla doble ancha, curvas blandas y unos pocos bucles junto a la banda.
- SI es tejido de punto ENTONCES deja que cuelgue un poco más y marca costillas en el remate, pero vigila que no se estire como chicle.
- SI dibujas un pliegue ENTONCES hazlo nacer de un punto de esfuerzo o de apoyo (borde, barra, atadura, costura), no del centro de la tela.
- SI la tela toca un sólido ENTONCES aplica [[objetos.contacto]]: ninguna cara la atraviesa y la tela no se cruza consigo misma.

## Errores comunes

- Algodón y satén con los mismos pliegues de largo medio: se confunden. [MEDIDO] en T49.
- La tela que atraviesa la silla o se atraviesa a sí misma. [MEDIDO] en las primeras pruebas de T45, corregido después.
- Tela que se estira: en T49 el tejido de punto llegó a picos locales de 77,99 % de estiramiento en la red. Una tela real casi no cambia su largo.
- Todos los pliegues del mismo largo y a la misma distancia.
- Orilla de una sola línea en una toalla o mezclilla: la tela se ve delgada.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Cotton Incorporated, *Textile Weaving*, 2012: p. 19 (tejido plano, sábanas), fig. 33 p. 23 (sarga 3 × 1, mezclilla), p. 24 (satén liso y lustroso). https://cottonworks.com/wp-content/uploads/2018/01/Weaving_booklet-for_web.pdf#page=23 | Estructura y uso de cada tejido | Confirmada el 2026-12-04 (leí el texto del PDF) |
| CottonWorks, «Basic woven fabric designs». https://cottonworks.com/learning-hub/weaving/basic-woven-fabric-designs/ | Mismo tema | Solo del bucle (la página me bloqueó) |
| miyuli, «Essential Tips for Drawing Folds and Drapery». https://www.clipstudio.net/how-to-draw/archives/157926 | Más lisa, más brillo | Confirmada el 2026-12-04 |
| Nasuko, serie de Palmie #11. https://tips.clip-studio.com/en-us/articles/1676 | Pliegues por esfuerzo; fino nítido, grueso suave | Confirmada el 2026-12-04 |
| Feng Ji, Ruqin Li y Yiping Qiu, «Simulate the Dynamic Draping Behavior of Woven and Knitted Fabrics», 2006, DOI 10.1177/1528083706055753, pp. 201–215 según el bucle | Cinco telas; las de punto se deforman más | Confirmada en parte el 2026-12-04 (título, autores, DOI y conclusión por un resumen público; la editorial me bloqueó y no confirmé las páginas) |
| louflash123, «How to Paint Clothes and Their Texture», sección II. https://tips.clip-studio.com/en-us/articles/6807 | Satén | ⚠ No dice lo del contraste en los pliegues |
| Steven Michael Hampton, *The First Steps to Drawing Clothes RIGHT*, 09:45 y 14:58. https://www.youtube.com/watch?v=VbeYtJ4bUu4&t=585s | Pliegues desde puntos de tirón | Parcial: título confirmado; autor y minutos no |
| Burne Hogarth, *Dynamic Wrinkles and Drapery*, Watson-Guptill, ISBN 9780823015870 | Tipos de pliegue | Solo del bucle; páginas [SIN VERIFICAR] |
| The Met, 38.37.237. https://www.metmuseum.org/art/collection/search/386998 | Dibujo humano de cortinas | Confirmada el 2026-12-04 como obra de dominio público; la descripción de los pliegues es del bucle |

## Pendiente de verificar

- Identificación a ciegas de las cinco telas: **NO EJECUTADA**.
- Calibración de los parámetros de flexión con telas reales: [SIN VERIFICAR].
- Falta una fuente de anime o manga que diga cómo se dibujan las telas solo con línea (sin tono).
