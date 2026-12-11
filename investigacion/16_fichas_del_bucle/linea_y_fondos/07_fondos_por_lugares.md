---
id: fondos.lugares
titulo: Fondos por lugares - poner los objetos en un cuarto con la cámara del anime
tipo: procedimiento
etapa: fondos
roles: [director, dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: sb.perspectiva
  - consume: catalogo.objetos
  - se_relaciona_con: sb.camara.planos
  - se_relaciona_con: sb.composicion
  - se_relaciona_con: linea.grosor_y_puntas
  - se_relaciona_con: linea.sombra_douga
  - se_relaciona_con: objetos.reflejos
etiquetas: [fondos, layout, 美術設定, lugar, cuarto, bano, cocina, recamara, sala, salon, camara, perspectiva, horizonte, apoyo, sombra_de_contacto, encuadre, 1920x1080]
fuentes: [Suzuki Ishizaki Suzuki 2022 p. 60, Yoyogi 美術設定, J.C.STAFF entrevista Maxon, Toei entrevista D.C., Toei PERO'S REPORT 2023 pp. 25-26, Toon Boom What is Layout Posing, Kersten Mamassian Knill 1997, Proko Light and Shadow, Banks Cooper Piazza 2014, Delta 9178TLV-DST p. 1, Van Gogh Museum, pruebas T37 T41 T43 T61 T71]
---

# Fondos por lugares: poner los objetos en un cuarto con la cámara del anime

El usuario vio que los objetos estaban "volando en la nada" y pidió ponerlos, como mínimo, **en un cuarto o sobre una mesa**: algo al lado con qué compararlos. Esta ficha junta cómo trabajan el layout y los fondos en la industria y cómo el bucle armó cinco lugares (baño, cocina, recámara, sala y salón de clases) **solo en línea**, con la misma cámara para el cuarto y los objetos.

## Por qué hacen falta los fondos

- El usuario (2026-12-02, ~00:40): los objetos están "volando en la nada"; hay que ponerlos en un cuarto o sobre una mesa, aunque el fondo no tenga mucho detalle. Ejemplo suyo: el lavabo sobre una mesa o en una cocina. Ahí mismo se prueba la línea fina. Fuente: `VISION_DEL_ESTUDIO.md`.
- Un objeto solo no dice su tamaño. Junto a un piso, una pared y otros muebles, el ojo lo compara.
- **Sin color por ahora** (2026-12-02, ~17:00): los primeros baño y cocina se hicieron "a color"; las versiones en línea v2 ya van en línea y gris.

## Cómo se trabaja en la industria

- **Fuente confirmada.** Suzuki, Ishizaki y Suzuki (2022), boletín de Kanazawa College of Art n.º 66, p. 60: el director Yonebayashi Hiromasa explica que el **layout es el plano de obra** con las instrucciones para arte (fondos), dibujo, acabado y fotografía; que sin él no se puede repartir el trabajo; que no se colorea; y que lleva la información que comparten arte y dibujo, como la **dirección de la luz**. En la misma página dice que, según sabe, las series de TV trabajan a **1920 × 1080** y que los planos con paneo se dibujan más largos a lo ancho o a lo alto.
- **Fuente confirmada.** Yoyogi Animation Academy, evento de arte de fondos: los **美術設定** (dibujos de ambientación en línea) son el plano que usan el director para el storyboard y los animadores para el layout.
- **Fuente confirmada.** Kuroda Tomonori (J.C.STAFF), entrevista con Maxon, sección «美術設定から3D背景動画まで»: para la ambientación se hace un **modelo 3D en bruto**, solo con formas generales y espacio, y se sacan sus contornos como base; para los fondos, la imagen del layout se carga en la escena 3D y se **iguala la perspectiva y la composición** antes de renderizar; el detalle se termina después.
- **Fuente confirmada.** Toei Animation, entrevista a D.C. (artista de fondos que hoy es director de arte, 美術監督): prepara láminas con los **lugares principales, las estaciones y las horas del día** de la obra, y revisa la unidad de color y ambiente cada vez que se terminan los fondos de un episodio.
- **Fuente del bucle (no la pude abrir).** Toei Animation, *PERO'S REPORT 2023*, pp. 25–26: el departamento de arte recibe el dibujo de fondo del plano, verifica perspectiva y escala, y usa una maqueta 3D como base de perspectiva y composición.
- **Fuente del bucle (no la pude abrir).** Toon Boom, *What is Layout Posing?*: el layout reúne fondo, capas por delante y por detrás, cámara y poses.

En resumen: **primero el espacio y la cámara (a veces con 3D sencillo), después el detalle**. Eso es lo mismo que hace nuestro esqueleto 3D invisible.

## Nuestro método, paso a paso

1. [DECISIÓN DE DISEÑO] Fijar primero la **altura de la cubierta o la mesa, la pared, el piso y la cámara**. Juntas de azulejo, muebles y la mano usan **esa misma cámara**. Ruta: `investigacion/14_trazo_natural/fondos/fuentes.md`.
2. [CÁLCULO] El **horizonte** sale de proyectar las direcciones horizontales del cuarto; el tamaño aparente de cada objeto depende de su profundidad. Misma ruta.
3. [DECISIÓN DE DISEÑO] Colocar los objetos del **catálogo** con sus medidas reales o de diseño ([[catalogo.objetos]]).
4. [DECISIÓN DE DISEÑO] Comprobar **apoyos** (tolerancia 0,01 mm: cada objeto toca su soporte) y **separaciones** (los objetos independientes no se atraviesan). Ruta: `proyectos/02_trazo_natural/nivel_9_fondos/cocina/criterio.md`.
5. [DECISIÓN DE DISEÑO] Comprobar la **visibilidad** con dos métodos (rayo en 3D y profundidad proyectada) en cada dibujo.
6. [DECISIÓN DE DISEÑO] Entregar a **1920 × 1080 y 24 cuadros por segundo**, con cada dibujo expuesto **dos cuadros** ("en dos"). Ruta: `investigacion/14_trazo_natural/cine/propuesta_camara.md`.

## Los cinco lugares que hizo el bucle

| Lugar | Cámara y composición | Qué fija la perspectiva | Ruta |
|---|---|---|---|
| **Baño** | Campo horizontal de 51°; desplazamiento suave frente al mueble; en línea v2, cámara más alta para leer la curva interior del lavabo | Cubierta a 850 mm, juntas del piso y de la pared, espejo entero | `nivel_9_fondos/bano/RESULTADO.md`, `bano/linea_v2/RESULTADO.md` |
| **Cocina** | Plano general en **picado suave**; mesa en primer término; tarja, estufa y refrigerador al fondo dan la escala; acercamiento corto, siempre del mismo lado | Líneas del piso y del tablero; la ventana da la dirección de la luz | `nivel_9_fondos/cocina/RESULTADO.md`, `cocina/criterio.md`, `cocina/linea_v2/RESULTADO.md` |
| **Recámara** | Desplazamiento lento frente a la cama; la silla al frente tapa parte del ropero | Piso, pared y ventana | `nivel_9_fondos/recamara/RESULTADO.md` |
| **Sala** | Vista de la sala con sofá, mesa sobre alfombra, buró y lámpara | Ventana, zoclo y juntas del piso | `nivel_9_fondos/sala/RESULTADO.md` |
| **Salón de clases** | Desde atrás, al lado del pasillo central; ventanas y cortinas **enmarcan el pizarrón**; los pupitres convergen y **dejan libre el centro** | Piso, marcos y filas de pupitres con la misma perspectiva | `nivel_9_fondos/salon/RESULTADO.md` |

- [MEDIDO] En todos los lugares: **0 mm** de error de apoyo y **cero desacuerdos** de visibilidad (por ejemplo, 17 594 623 comparaciones en la cocina y 8 408 353 en la recámara).
- [MEDIDO] Cocina: margen mínimo de los objetos al borde de la imagen de 37,7 px; holgura mínima de 2 mm entre la tarja y su hueco. Salón: 16 pupitres con silla, con 51,9 mm de holgura mínima entre vecinos.
- [DECISIÓN DE DISEÑO] Medidas de cuartos y muebles: son parte del diseño de cada prueba. La sala es "un lugar de ficción".

## Sombras de contacto: el objeto toca el piso

- **Fuente confirmada.** Kersten, Mamassian y Knill (1997), «Moving Cast Shadows Induce Apparent Motion in Depth», *Perception* 26(2), pp. 171–192: el movimiento de la sombra proyectada de un objeto **determina la trayectoria 3D que percibe** el espectador; el sistema visual supone que la luz está quieta.
- [DECISIÓN DE DISEÑO] Las sombras más oscuras van **junto al punto de contacto** (el mueble con el piso; el vaso, el tubo y el cepillo con la cubierta). Su intensidad y caída son elecciones del dibujo. Ruta: `investigacion/14_trazo_natural/fondos/fuentes.md`.
- [MEDIDO] En las versiones a color, cada sombra oscureció su soporte: en el baño 25 a 34 niveles RGB; en la cocina al menos 16 (el criterio pedía 3). Rutas: `bano/panoramico/RESULTADO.md` y `cocina/RESULTADO.md`.
- **Fuente confirmada.** Prokopenko, *How to Draw with Line Weight*, «Light and Shadow»: donde dos cosas se tocan, la luz casi no llega; una línea más gruesa ahí las separa y las junta a la vez.
- [DECISIÓN DE DISEÑO] **Sin color**, el contacto se dice con la línea: en la recámara se engrosan los trazos de la huella de apoyo (máximo de 2,41–2,78 px en 253 trazos [MEDIDO]). Las sombras proyectadas en línea se tratan en [[linea.sombra_douga]].

## Peso de línea del fondo

- [DECISIÓN DE DISEÑO] Las líneas del cuarto (paredes, piso, juntas) van **todas como detalle fino**, con poca respuesta a la luz; los muebles y objetos llevan contorno más grueso. Ruta: `nivel_8_linea_limpia/volumen/demostracion.py` (función `peso`).
- [MEDIDO] Baño en línea v2: las juntas del piso y la pared quedaron más finas que el mueble; la línea del canto llegó a 0,79 px. Ruta: `bano/linea_v2/RESULTADO.md`.
- Propuesta T70, **sin aprobar**: omitir algunas líneas de detalle cortas y lejanas del cuarto (en la sala quitó 9 guías, el 2,0 % del detalle lejano). Ver [[linea.grosor_y_puntas]].

## Cuando un objeto se ve estirado, revisa la cámara

- El usuario (2026-12-02): el **grifo de la cocina se veía demasiado estirado** en todos los dibujos de la cocina.
- **Fuente confirmada.** Delta, plano de la llave 9178TLV-DST, p. 1: 378 mm de alto, 234 mm de alcance y 184 mm de despeje. El modelo los conservaba: **la forma estaba bien; el problema era la cámara**.
- **Fuente del bucle (datos confirmados, contenido no).** Banks, Cooper y Piazza (2014), «Camera Focal Length and the Perception of Pictures», *Ecological Psychology* 26(1–2), pp. 30–46. El bucle cita las pp. 30–34 y las figs. 1–2 para decir que la cámara puede exagerar la profundidad aunque la proyección sea geométricamente correcta. Confirmé título, autores, revista y páginas; no pude leer el texto.
- [MEDIDO] En T41, el bucle movió la cámara y cerró el campo horizontal de 56° a 45°: el alto del grifo en pantalla casi no cambió (123,5 → 122,0 px) y el alcance horizontal creció (31,3 → 40,3 px). Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.
- [CÁLCULO] En la cocina en línea v2, la relación alto/alcance en pantalla bajó de 3,66–4,27 a **2,38–2,60** en los 32 dibujos; en el espacio real es 1,62. El alcance siempre se acorta un poco en una vista oblicua. Ruta: `cocina/linea_v2/RESULTADO.md`.
- El usuario dijo después (2026-12-03) que **el grifo mejoró bastante**, en la cocina y en el baño (`VISION_DEL_ESTUDIO.md`).

## Referencia humana de composición

- **Fuente confirmada en parte.** Van Gogh Museum, «Sketch of The Bedroom», incluido en una carta de Vincent van Gogh a Theo: el bucle lo usa como referencia de **composición** de una recámara (cama, sillas y ventana). Confirmé el título del registro; no miré la imagen. No tiene datos de trazo.
- [SIN VERIFICAR] Falta una referencia digital de un **plano completo** con datos de trazo.

## Para el agente

- SI dibujas un objeto para mostrarlo ENTONCES ponlo en un lugar (cuarto, mesa o calle), aunque el fondo lleve poco detalle.
- SI armas un fondo ENTONCES fija primero piso, pared, altura de la mesa o cubierta y cámara; luego coloca los objetos del catálogo con esa misma cámara.
- SI hay dirección de luz ENTONCES anótala en el layout (una flecha basta) y úsala igual para todos los objetos y sombras del plano.
- SI un objeto toca una superficie ENTONCES comprueba el apoyo en 3D (0 mm) y marca el contacto: más grosor de línea o sombra junto a la base.
- SI las líneas del cuarto compiten con los objetos ENTONCES bájales el grosor: el cuarto va como detalle fino.
- SI un objeto se ve estirado o aplastado ENTONCES primero revisa su medida contra la ficha real y después la cámara (campo de visión, posición, distancia al centro del cuadro).
- SI el plano tiene paneo ENTONCES dibuja el fondo más largo en esa dirección.
- SI quieres usar la omisión de detalle lejano de T70 ENTONCES pide aprobación.

## Errores comunes

- Objetos flotando: sin piso, sin pared o con la base separada de su soporte.
- Cuarto y objetos con cámaras distintas: el horizonte no coincide.
- Juntas del piso tan gruesas como los muebles.
- Gran angular demasiado abierto que estira lo que queda cerca del borde del cuadro.
- Sombras que no salen del punto de contacto, o con luz distinta en cada objeto.
- Objetos que se cortan en el borde de la imagen sin intención.
- Agregar color a los fondos cuando el usuario pidió solo línea.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Suzuki, Ishizaki y Suzuki, boletín de Kanazawa College of Art n.º 66, 2022, p. 60. https://kanazawa-bidai.repo.nii.ac.jp/record/687/files/2022-08%20%E9%88%B4%E6%9C%A8%E3%83%BB%E7%9F%B3%E5%B4%8E%E3%83%BB%E9%88%B4%E6%9C%A8.pdf#page=4 | El layout como plano de obra; luz con flecha; 1920 × 1080 en TV; paneos más largos | Confirmada el 2026-12-04 (leí el texto) |
| Yoyogi Animation Academy, evento de arte de fondos. https://apps.yoani.co.jp/EventDetail?selectedID=a1uRB000003eYqrYAE | 美術設定 como plano para storyboard y layout | Confirmada el 2026-12-04 (la página usa 美術設定, no "fondo en línea") |
| Maxon, entrevista a J.C.STAFF (Kuroda Tomonori). https://www.maxon.net/ja/article/j.c.staff-improving-the-efficiency-of-animation-backgrounds-and-working-on-new-expressions | Modelo 3D en bruto; igualar el layout; detalle al final | Confirmada el 2026-12-04 |
| Toei Animation, entrevista a D.C. https://recruit.toei-anim.co.jp/recruit_grad/interview/employee/dc.html | Láminas de lugares, estaciones y horas; unidad de color por episodio | Confirmada el 2026-12-04 |
| Toei Animation, *PERO'S REPORT 2023*, pp. 25–26. https://corp.toei-anim.co.jp/ja/ir/library/PEROS_REPORT/main/010/teaserItems1/0/linkList/00/link/PEROS%20REPORT%202023_r.pdf#page=14 | Arte verifica perspectiva y escala; maqueta 3D | Solo del bucle (PDF de más de 10 MB) |
| Toon Boom, *What is Layout Posing?* https://learn.toonboom.com/modules/layout-cleanup/topic/what-is-layout-posing | Qué reúne un layout | Solo del bucle (403) |
| Kersten, Mamassian y Knill, *Perception* 26(2), 1997, pp. 171–192. DOI 10.1068/p260171 | La sombra proyectada decide la profundidad percibida | Confirmada el 2026-12-04 (Crossref, título y resumen) |
| Stan Prokopenko, *How to Draw with Line Weight*, «Light and Shadow». https://www.proko.com/course-lesson/how-to-draw-with-line-weight | Más grosor donde las cosas se tocan | Confirmada el 2026-12-04 |
| Banks, Cooper y Piazza, *Ecological Psychology* 26(1–2), 2014, pp. 30–46. DOI 10.1080/10407413.2014.877284. https://pmc.ncbi.nlm.nih.gov/articles/PMC4114730/ | La cámara puede exagerar la profundidad | Datos bibliográficos confirmados el 2026-12-04 (Europe PMC); el texto no lo pude leer (PMC pidió verificación del navegador y no la salté) |
| Delta, *DSP-K-9178TLV-DST Rev D*, p. 1. https://media.deltafaucet.com/SpecSheet/DSP-K-9178TLV-DST%20Rev%20D.pdf#page=1 | 378, 234 y 184 mm | Confirmada el 2026-12-04 (cifras en el texto de la p. 1) |
| Van Gogh Museum, *Sketch of The Bedroom*. https://www.vangoghmuseum.nl/en/letters/collection/d0311V1970 | Composición de una recámara | Confirmado solo el título del registro |

## Pendiente de verificar

- **Naturalidad del movimiento** de las escenas: NO EJECUTADA en baño, cocina y recámara.
- Lectura de los fondos por una persona: pendiente (solo el usuario).
- Una fuente de anime sobre **cuánto detalle** lleva un fondo de interior en un plano general, solo en línea: [SIN VERIFICAR].
- Los textos de Toei 2023, Toon Boom y Banks et al.
