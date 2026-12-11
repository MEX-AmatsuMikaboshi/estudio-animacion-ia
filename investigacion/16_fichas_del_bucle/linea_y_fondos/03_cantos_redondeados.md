---
id: linea.cantos_redondeados
titulo: Cantos redondeados - el radio va en el modelo 3D, no en la tinta
tipo: regla
etapa: diseno
roles: [dibujante, revisor, director]
nivel: intermedio
estado: borrador
relaciones:
  - parte_de: linea.de_computadora
  - se_relaciona_con: linea.grosor_y_puntas
  - se_relaciona_con: linea.esquinas
  - se_relaciona_con: catalogo.objetos
  - se_relaciona_con: sb.perspectiva
etiquetas: [canto, radio, redondeo, labio, borde, navaja, filoso, volumen, silueta, taza, mueble, grifo]
fuentes: [Visión del estudio 2026-12-02, DeCarlo et al. 2003, Proko How to Draw with Line Weight, Delta 9178TLV-DST p. 1, Whirlpool WRT318FZDW, pruebas T36 T41 T43]
---

# Cantos redondeados: el radio va en el modelo 3D, no en la tinta

Un borde "de navaja" es la señal más clara de dibujo de computadora: dos superficies que se juntan de golpe en una arista perfecta. El usuario lo vio en la boca de una taza y pidió **redondear los bordes que lo requieren** para que se vea volumen. Esta ficha explica cómo lo resolvió el bucle (T41 y T43): **se redondea la pieza en 3D** y después se entinta. La etapa es `diseno` porque el radio se decide al construir el objeto; douga solo lo dibuja.

## El problema: la boca filosa

- El usuario (2026-12-02, ~17:00): la boca de la taza dentro del refrigerador se veía **filosa, no redondita**. Pidió suavizar y redondear esquinas y bordes "que lo requieren", con **volumen** y no plano o afilado. Fuente: `VISION_DEL_ESTUDIO.md`.
- [DECISIÓN DE DISEÑO] Diagnóstico del bucle: el canto del modelo anterior juntaba dos superficies de golpe y la tinta lo dibujaba como una arista dura. La impresión de "dibujo de computadora" es una observación del usuario; su mejora se valora a ojo. Ruta: `investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md`.
- Lo mismo pasaba con el grifo: [MEDIDO] en el dibujo anterior el extremo del surtidor **terminaba en punta**; la versión nueva tiene un cabezal separado con una **cara terminal** de 30 mm de diámetro [DECISIÓN DE DISEÑO]. Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/volumen/RESULTADO.md`.

## La solución: cambiar primero la forma física

- [DECISIÓN DE DISEÑO] Primero se cambia la **sección física** de la pieza: en la taza, el labio se construye con **dos radios tangentes** (por fuera y por dentro) y el pie también se redondea. Después se reserva **una sola línea fina** para sugerir dónde el labio cae hacia el interior. Se compara la misma taza, a la misma escala y con la misma cámara, antes y después. Ruta: `investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md`.
- **Fuente confirmada.** DeCarlo, Finkelstein, Rusinkiewicz y Santella (2003), «Suggestive Contours for Conveying Shape», *ACM Transactions on Graphics* 22(3), pp. 848–855: en una superficie lisa, la silueta **depende del punto de vista**, y unas líneas sobre partes visibles de la superficie ayudan a entender la forma.
- [CÁLCULO] Por eso un canto redondeado **no tiene una arista fija**: su silueta se mueve un poco con la cámara. El esqueleto 3D la recalcula en cada vista. [MEDIDO] En la hoja de T41 hubo cero desacuerdos en 399 841 comprobaciones de visibilidad. Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.

## Radios que usó el estudio

Todos son **[DECISIÓN DE DISEÑO]**: los eligió el bucle para que el redondeo se lea en el dibujo. Los radios de las piezas comerciales de referencia quedan **[SIN VERIFICAR]**.

| Pieza | Radio | Ruta del resultado |
|---|---|---|
| Taza: labio por fuera / por dentro / pie | 2,40 / 2,00 / 2,20 mm ([MEDIDO] en la geometría) | `nivel_8_linea_limpia/volumen/RESULTADO.md` |
| Tablero de la mesa | 7 mm | ídem |
| Frentes del mueble y costados del refrigerador | 4 mm | ídem |
| Puertas del refrigerador | 9 mm | ídem |
| Repisas / cuerpo de los cajones / frente de los anaqueles | 2 / 6 / 4 mm | ídem |
| Baño: esquinas de la cubierta | 6 mm, con un rebaje de hasta 5 mm en el canto | `nivel_9_fondos/bano/linea_v2/RESULTADO.md` |
| Baño: frentes, tiradores y marco | 3 mm | ídem |
| Baño: pie del mueble | 5 mm | ídem |

- [MEDIDO] En la taza, cuerpo y asa siguieron siendo **mallas cerradas** con cero aristas sin pareja después de redondear. Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.

## Cuándo el radio se ve y cuándo no

- [MEDIDO] En el baño en línea v2, la línea del canto alcanzó **0,79 px** y la curva interior **0,98 px** en el dibujo central. Son líneas de menos de un píxel. Ruta: `nivel_9_fondos/bano/linea_v2/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] Para que dos líneas se distingan, el estudio pide al menos **2 px entre sus centros**, que las dos oscurezcan el fondo y que el hueco entre ellas sea más claro. Ruta: `nivel_8_linea_limpia/lavabo/criterio.md`.
- [MEDIDO] En el lavabo (T36), el detalle más pequeño que se distinguió fue una barra de **2,4 mm**, proyectada a 2,0–2,3 px; en el giro se distinguió en 51 de 110 cuadros. Depende del encuadre. Ruta: `nivel_8_linea_limpia/lavabo/RESULTADO.md`.
- [CÁLCULO] Consecuencia: en un plano general, un radio de pocos milímetros queda por debajo de esos 2 px y **no se ve como un canto doble**, solo hace la silueta un poco más suave. En un plano de detalle sí se lee el canto. Conviene calcular el tamaño proyectado del radio antes de decidir cuántas líneas lleva.

## Qué no se redondea

- El usuario pidió redondear lo que **lo requiere**, no todo. [SIN VERIFICAR] No hay todavía una regla con fuente sobre qué piezas conservan arista viva. [DECISIÓN DE DISEÑO] Por ahora: lo que en la vida real es moldeado, torneado o tapizado (tazas, cerámica, muebles con canto, cojines) se redondea; una lámina de metal doblada o el filo de un cuchillo pueden quedar con arista.
- No hay que confundir el **canto redondeado** (forma 3D) con el **remate de esquina** (cómo se encuentran las puntas de dos líneas en el papel). Lo segundo está en [[linea.esquinas]] y es una propuesta sin aprobar.

## Medidas reales y medidas de dibujo

- **Fuente confirmada.** Delta, plano de instalación de la llave 9178TLV-DST, p. 1: en el plano aparecen 378 mm, 234 mm y 184 mm, que el bucle usa como alto, alcance y despeje bajo el surtidor. El modelo los conserva ([MEDIDO] en ambos modelos). Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.
- **Fuente del bucle (no la abrí).** Whirlpool WRT318FZDW: repisas de vidrio, cajones de humedad, anaqueles de puerta y luz interior. El bucle la usó para equipar el interior del refrigerador, que al usuario le parecía "una gaveta o un almacén" (`VISION_DEL_ESTUDIO.md`, 2026-12-02). Falta su opinión sobre el resultado.
- Las fichas comerciales casi nunca publican radios; por eso todos los radios de la tabla son decisiones del estudio.

## Para el agente

- SI un borde se ve filoso y el objeto real es redondeado ENTONCES cambia el modelo 3D (agrega un radio o dos radios tangentes); no lo arregles en la tinta.
- SI una pieza termina en punta y la real tiene una cara plana (como el surtidor de un grifo) ENTONCES dale una cara terminal.
- SI el radio proyectado mide menos de 2 px ENTONCES no dibujes canto doble: deja una sola silueta suave.
- SI el radio se ve grande (plano de detalle) ENTONCES agrega una línea fina interior que sugiera dónde cae la superficie, con puntas afinadas.
- SI la pieza es lámina doblada, filo o metal cortado ENTONCES puede conservar arista viva. [DECISIÓN DE DISEÑO]
- SI usas un radio que no viene de una ficha comercial ENTONCES márcalo [DECISIÓN DE DISEÑO] en la ficha del objeto.

## Errores comunes

- Labios de tazas y vasos dibujados como una sola línea de navaja.
- Redondear "en la tinta" (borronear o engrosar la esquina) sin cambiar la forma 3D: el giro delata que la forma sigue siendo de caja.
- Radios tan grandes que el mueble parece de plástico inflado.
- Canto doble en un plano general, donde las dos líneas se funden en una mancha.
- Piezas que terminan en punta (surtidores, asas) cuando la pieza real tiene grosor.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| `VISION_DEL_ESTUDIO.md`, 2026-12-02 ~17:00 | Pedido del usuario: redondear bordes, volumen | Documento del estudio |
| DeCarlo, Finkelstein, Rusinkiewicz y Santella, *ACM TOG* 22(3), 2003, pp. 848–855. DOI 10.1145/882262.882354 | La silueta de una superficie lisa depende de la vista; líneas interiores que aclaran la forma | Confirmada el 2026-12-04 (Crossref y página del proyecto en Princeton) |
| Stan Prokopenko, *How to Draw with Line Weight*. https://www.proko.com/course-lesson/how-to-draw-with-line-weight | Jerarquía y grosor según la luz (ver [[linea.grosor_y_puntas]]) | Confirmada el 2026-12-04 |
| Delta, *DSP-K-9178TLV-DST Rev D*, p. 1. https://media.deltafaucet.com/SpecSheet/DSP-K-9178TLV-DST%20Rev%20D.pdf#page=1 | 378, 234 y 184 mm | Confirmada el 2026-12-04 (las tres cifras están en el texto de la p. 1; no comprobé en el dibujo qué cota es cada una porque no miro imágenes) |
| Whirlpool WRT318FZDW, «Features» y «Specifications». https://www.whirlpool.com/kitchen/refrigeration/refrigerators/top-freezer/p.18.2-cu.-ft.-top-freezer-refrigerator-with-flexi-slide-bin.wrt318fzdw.html | Elementos del interior del refrigerador | Solo del bucle |

## Pendiente de verificar

- Radios reales de tazas, muebles y refrigeradores comerciales: [SIN VERIFICAR] [DATO NO VERIFICADO].
- Una fuente de anime o de diseño de utilería sobre qué cantos se redondean y cuáles no.
- No encontré en `VISION_DEL_ESTUDIO.md` la opinión del usuario sobre la taza redondeada de T41 (sí dijo, el 2026-12-03, que el grifo mejoró bastante).
