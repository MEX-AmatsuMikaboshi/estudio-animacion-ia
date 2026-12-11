---
id: objetos.peso.aire
titulo: Lo ligero en el aire - hojas de papel, periódico, cortina y ropa con viento
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: objetos.contacto
  - se_relaciona_con: objetos.peso.caida
  - se_relaciona_con: objetos.material.telas
etiquetas: [papel, hoja, periodico, planear, aleteo, volteo, viento, rafaga, cortina, bandera, tendedero, accion_superpuesta, retraso]
fuentes: [Andersen Pesavento Wang 2005 JFM 541 pp. 65-90, Andersen Pesavento Wang 2005 JFM 541 pp. 91-104, Whitaker Halas Sito pp. 65 y 84, Lutz 1920 pp. 156-157, Argentina y Mahadevan PNAS 2005, The Met 38.37.237, pruebas T47 T63 T75 T78]
---

# Lo ligero en el aire: papel, periódico, cortina y ropa con viento

Lo ligero no cae: **planea, oscila, gira o se infla**. Su peso se lee en lo **lento** que baja y en lo **tarde** que reacciona cada parte. Esta ficha resume la hoja suelta de T47, el periódico de T63, el tendedero de T75, las hojas del pupitre de T78 y la cortina de T47.

## Una hoja que cae: oscila o da vueltas

- **Fuente confirmada.** Andersen, Pesavento y Wang, «Unsteady aerodynamics of fluttering and tumbling plates», *Journal of Fluid Mechanics* 541, 2005, pp. 65–90: placas que caen libres pueden **aletear** (oscilar de lado a lado), **voltearse** (dar vueltas) o moverse de forma caótica.
- **Fuente confirmada.** Los mismos autores, «Analysis of transitions between fluttering, tumbling and steady descent of falling cards», *JFM* 541, 2005, pp. 91–104: al hacerse **más gruesa** la tarjeta, pasa de **aletear** a **voltearse**; en medio hay un régimen en que cae casi recta.
- [DECISIÓN DE DISEÑO] El bucle usa el **aleteo** para la hoja suelta y las hojas del pupitre (vaivén lateral con cambio de inclinación y deriva), y el **volteo** para el periódico doblado. Todo se anima con poses interpoladas, no con simulación de aire.
- [MEDIDO] La hoja suelta de T47 oscila de lado a lado y **se aplana al posarse**; tarda **1,98 s** desde 420 mm, frente a 0,31 s del libro. Las dos hojas del pupitre (T78) llegan al piso a 3,69 y 4,34 s, mucho después que el libro (1,22 s); **cada una con una curvatura distinta**. Rutas: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md` y `.../pupitre/RESULTADO.md`.

## El periódico doblado: más firme que una hoja suelta

- [DECISIÓN DE DISEÑO] Al mantener unidas las dos alas y **concentrar la flexión en el doblez**, el periódico tiene una silueta más firme que la hoja suelta. Las columnas de texto y el grabado ayudan a seguir hacia dónde mira la hoja.
- [MEDIDO] Una ráfaga levanta el periódico de la banqueta: gira **670°** entre el despegue y el contacto, su borde sube hasta 214 mm, las alas mantienen una **«V»** con abertura mínima de **52°** y ondulación de hasta **4,1 mm** (la hoja suelta llegaba a 27 mm). Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/periodico/RESULTADO.md`.
- [MEDIDO] Al chocar con el bote, las alas **se abren**, el doblez apoya en el cuerpo del bote, **resbala** 139,4 mm hacia abajo (de 1,83 s a 2,55 s) y termina en la banqueta. El contacto **corta el avance** y deja solo el deslizamiento vertical.

## La tela con viento: lo sujeto primero, el borde libre después

- **Fuente confirmada (índice).** Whitaker, Halas y Sito, *Timing for Animation*, 40.ª ed. aniversario (3.ª ed.), ISBN 978-0-367-68935-3: «Overlapping Action» en la p. 65 y «A Waving Flag» en la p. 84. Según el bucle, en la p. 65 explican que un **retraso entre partes** evita que todo se mueva a la vez; esa página no la leí.
- **Fuente del bucle (no la pude abrir).** E. G. Lutz, *Animated Cartoons*, Scribner's, 1920, pp. 156–157: cinco dibujos de una bandera con el **mástil fijo** y el pliegue principal que **viaja hacia el borde libre**.
- **Fuente confirmada en lo general.** Argentina y Mahadevan, «Fluid-flow-induced flutter of a flag», *PNAS* 102(6), 2005, pp. 1829–1834: su ecuación de la bandera junta **masa**, **rigidez a doblarse** y la **presión del aire**. ⚠ El bucle añade que el espesor entra distinto en la masa y en la rigidez; en el texto que pude leer (versión de arXiv) eso solo aparece explícito para un filamento (masa según el diámetro al cuadrado, rigidez a la cuarta), no para la lámina.
- [DECISIÓN DE DISEÑO] La onda sale del borde sujeto y **llega después** al dobladillo; los pliegues de la sábana se abren de forma gradual.

## Ligera contra gruesa con el mismo viento

[MEDIDO] Tendedero de T75: las tres prendas reciben la misma serie de ráfagas.

| Prenda | Cuánto avanza el dobladillo | Cuándo llega al máximo | Cuándo vuelve al 10 % |
|---|---:|---:|---:|
| Sábana (ligera) | 397 mm | 1,61 s | 3,85 s |
| Camisa (sujeta por los hombros) | 189 mm | 1,81 s | 4,05 s |
| Toalla (gruesa) | 97 mm | 2,18 s | 4,44 s |

Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/tendedero/RESULTADO.md`. Los desplazamientos, retrasos y flexión son [DECISIÓN DE DISEÑO].

- Patrón: **la tela ligera se mueve más y antes; la gruesa se mueve menos, más tarde y sigue meciéndose más tiempo.**
- [MEDIDO] El bajo de la camisa **se abre** durante la ráfaga y deja ver el revés: la franja entre las dos caras pasa de unos 5 a 66 mm; al final se vuelve a cerrar.

## La cortina: borde de arriba fijo, dos pulsos

- [MEDIDO] En T47 el borde superior queda fijo y la ráfaga empuja el resto en **dos pulsos**; el dobladillo se aleja y vuelve con los pliegues. Avanza **295,1 mm**, sube hasta **87,2 mm** y nunca se acerca a menos de **51 mm** del marco. La mayor variación de largo de los tramos horizontales fue 0,000075 %: **la tela no se estira**. Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md`.
- **Dibujo humano confirmado como obra.** The Met, 38.37.237: según el bucle, los pliegues tienen distintos largos y se juntan donde la tela se recoge.

## Para el agente

- SI una hoja suelta cae ENTONCES oscila de lado a lado cambiando de inclinación, baja lento (varias veces más que un objeto pesado) y se aplana al posarse.
- SI caen dos hojas ENTONCES dales tiempos y curvaturas distintos; nunca llegan juntas.
- SI el papel es más grueso o va doblado ENTONCES tiende a girar (voltearse) en lugar de aletear, y la flexión se concentra en el doblez.
- SI el papel choca con algo ENTONCES pierde el avance y resbala pegado a la superficie hasta el suelo.
- SI una tela está sujeta de un borde y sopla el viento ENTONCES el borde sujeto no se mueve, la onda empieza cerca de él y llega después al borde libre.
- SI hay telas de distinto grosor con el mismo viento ENTONCES la ligera se mueve más y antes; la gruesa, menos, más tarde y por más tiempo.
- SI la tela se mueve ENTONCES conserva el largo de sus tramos: se dobla, no se estira.

## Errores comunes

- La hoja de papel cae recta y rápida como un libro.
- Todas las partes de la tela se mueven al mismo tiempo, sin retraso hacia el borde libre.
- El borde sujeto (barra, pinza, mástil) se mueve con el viento.
- La tela se alarga en la ráfaga.
- Sábana y toalla reaccionan igual al mismo viento.
- La tela o el papel atraviesan el marco, el bote o el piso (ver [[objetos.contacto]]).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| A. Andersen, U. Pesavento y Z. J. Wang, «Unsteady aerodynamics of fluttering and tumbling plates», *J. Fluid Mech.* 541, 65–90, 2005, DOI 10.1017/S002211200500594X | Aleteo y volteo de placas (citado en T78) | Confirmada el 2026-12-04 |
| A. Andersen, U. Pesavento y Z. J. Wang, «Analysis of transitions between fluttering, tumbling and steady descent of falling cards», *J. Fluid Mech.* 541, 91–104, 2005, DOI 10.1017/S0022112005005847 | Paso de aleteo a volteo con el grosor (citado en T47 y T63) | Confirmada el 2026-12-04. Ojo: T47 y T78 citan "Andersen, Pesavento y Wang, 2005" con DOI distintos porque son **dos artículos diferentes**; los dos son correctos |
| Harold Whitaker, John Halas y Tom Sito, *Timing for Animation*, 40th Anniversary Edition, CRC Press, 2021, ISBN 978-0-367-68935-3, pp. 65 y 84 | Acción superpuesta; bandera | Confirmados el 2026-12-04 el ISBN y las páginas del índice; el texto de la p. 65 no lo leí |
| E. G. Lutz, *Animated Cartoons*, Charles Scribner's Sons, 1920, pp. 156–157. https://upload.wikimedia.org/wikipedia/commons/0/0c/E._G._Lutz_-_Animated_cartoons_-_how_they_are_made_-_their_origin_and_development.pdf#page=189 | Bandera: mástil fijo, pliegue que viaja | Solo del bucle (no pude abrir el PDF ni la copia de Project Gutenberg) |
| Médéric Argentina y L. Mahadevan, «Fluid-flow-induced flutter of a flag», *PNAS* 102(6), 1829–1834, 2005, DOI 10.1073/pnas.0408383102 | Masa, rigidez y flujo | Confirmada el 2026-12-04 en lo general (referencia y modelo); ⚠ el detalle del espesor en la lámina no aparece así en el texto que leí |
| The Met, 38.37.237. https://www.metmuseum.org/art/collection/search/386998 | Cortinas dibujadas a mano | Confirmada el 2026-12-04 como obra de dominio público |

## Pendiente de verificar

- El reconocimiento del peso en el periódico y el tendedero queda para revisión visual del usuario.
- Leer la p. 65 y la p. 84 de *Timing for Animation* en un ejemplar legal.
