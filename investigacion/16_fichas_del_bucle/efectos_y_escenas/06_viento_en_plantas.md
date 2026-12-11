---
id: efectos.viento.plantas
titulo: Viento en árboles, flores y columpios - base firme, puntas tarde
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: efectos.lluvia
  - se_relaciona_con: efectos.agua
  - se_relaciona_con: sb.accion_corta.planos
etiquetas: [viento, rafaga, arbol, pino, sauce, follaje, ramas, tronco, margarita, tallo, columpio, pendulo, hojas, retraso, accion_superpuesta]
fuentes: [Zioma GPU Gems 3 cap. 6 §§6.3.2-6.3.3, Tadrist et al. 2018 J R Soc Interface 15 20180010, Whitaker Halas Sito Timing for Animation pp. 82-84, Bamboo 2013 ISBN 978-4-8163-5376-5 pp. 44 y 48, World Flora Online, OpenStax University Physics 1 §§15.4-15.5, Andersen Pesavento Wang 2005, pruebas T51 T54 T59 T64 T81]
---

# Viento en árboles, flores y columpios: base firme, puntas tarde

Con el mismo viento, **lo grueso y sujeto se mueve poco y primero; lo delgado y lejano de la base se mueve más y llega tarde**, y sigue moviéndose cuando lo demás ya regresa. Esta ficha resume el árbol y la margarita de T59, los tres árboles de T81, el parque con viento (T51), el columpio (T54) y la margarita del corto «Mañana de viento» (T64).

## Tronco, ramas y hojas responden distinto

- **Fuente confirmada en parte.** Renaldas Zioma, «GPU-Generated Procedural Wind Animations for Trees», *GPU Gems 3*, cap. 6 (NVIDIA, 2007): en el §6.3.3 separa **tronco y ramas** como dos categorías de simulación; en el §6.3.2 el árbol es una jerarquía de segmentos donde cada rama gira en su unión con la rama madre. Las ramas reciben un **desfase al azar** para que no se muevan sincronizadas. «Cuanto más afuera, más tarde» **no lo dice Zioma**: es [DECISIÓN DE DISEÑO] del bucle.
- **Fuente confirmada.** Tadrist et al., «Foliage motion under wind, from leaf flutter to branch buffeting», *J. R. Soc. Interface* 15: 20180010, 2018, DOI 10.1098/rsif.2018.0010: con un cerezo entero en un túnel de viento, el movimiento del follaje lo dominan el **aleteo de cada hoja** con viento débil y el **sacudido de las ramas** con viento fuerte. Con viento fuerte las hojas además se doblan y se enciman.
- **Fuente confirmada (índice).** Whitaker, Halas y Sito, *Timing for Animation*, ISBN 978-0-367-52775-4 (rústica): «The Effects of Friction, Air Resistance, and Wind» en la p. 82 y «A Waving Flag» en la p. 84. No leí esas páginas.

## El árbol de hoja ancha: cada parte llega a su tiempo

[MEDIDO] T59, una ráfaga hacia la derecha. Ruta: `proyectos/02_trazo_natural/escalon_3_organico/peso/RESULTADO.md`.

| Parte | Cuánto se mueve | Cuándo llega al extremo |
|---|---:|---:|
| Base | 0 mm | — |
| Punta del tronco | 41 mm | 1,13 s |
| Cuatro ramas principales | 96–119 mm | 1,73–1,79 s |
| Dos horquetas | 139–144 mm | 1,85–1,88 s |
| Masas de follaje (centro) | 78–198 mm | — |

- [CÁLCULO] Las ramas llegan unos 0,6 s después del tronco (unos 7 dibujos en dos) y las horquetas 0,1 s después de las ramas.
- [MEDIDO] Las uniones visibles quedaron **sin huecos** en los 49 dibujos: el mismo campo de movimiento dobla tronco, ramas y follaje.
- [DECISIÓN DE DISEÑO] El follaje se mueve **por masas**, no hoja por hoja.

## Tres árboles con el mismo viento

[MEDIDO] T81. Ruta: `proyectos/02_trazo_natural/escalon_3_organico/arboles_viento/RESULTADO.md`.

| Árbol | Cómo responde | Mayor desplazamiento de la copa | Instante |
|---|---|---:|---:|
| Pino | El tronco apenas se mueve; **tiemblan las puntas de las agujas** (8,9 px extra) | 5,7 px | 1,17 s |
| Hoja ancha | Se inclina **por grupos de follaje** | 26,4 px | 1,83 s |
| Sauce | Brazos curvos con ramillas de distinto largo; **las puntas llegan tarde** y siguen moviéndose cuando la copa ya regresa (punta más móvil: 67,8 px) | 13,7 px | 1,42 s |

- **Fuente del bucle (no la abrí).** World Flora Online: *Pinus virginiana* con copa irregular, ramas que suben y bajan y agujas de dos en dos; *Salix babylonica* con ramillas delgadas colgantes y hojas largas y estrechas.
- **Fuente confirmada (solo la ficha bibliográfica).** Bamboo, *アニメで見た空と雲のある風景の描き方*, Natsume-sha, 2013, ISBN 978-4-8163-5376-5 (CiNii). Según el bucle, el ejercicio de árbol empieza en la p. 44 y el de paisaje en la p. 48, y propone **revisar el detalle al tamaño del cuadro**; las páginas no las confirmé.
- [MEDIDO] Comparado con dibujos humanos fijos (pino de David Johnson, estudio de Jules Coignet), el pino del estudio **todavía se ve más regular**. La naturalidad del movimiento quedó **bloqueada**: no hay referencias humanas animadas comparables.

## Flores y columpios: ceder y volver con vaivenes que se apagan

- [DECISIÓN DE DISEÑO] En «Mañana de viento», el tallo de la margarita **cede hacia la derecha y recupera la vertical con un vaivén corto**; su base apoya a 0 mm. Ruta: `proyectos/02_trazo_natural/nivel_15_corto/manana_de_viento/GUION.md` y `RESULTADO.md`.
- **Fuente confirmada.** OpenStax, *University Physics*, vol. 1, §15.5 «Damped Oscillations»: con poco amortiguamiento el sistema **oscila mientras la amplitud baja de forma exponencial**. El §15.4 (péndulos) lo cita el bucle y no lo abrí.
- [MEDIDO] En el columpio vacío (T54), los extremos bajan de **14,28° a 5,47°, 2,10° y 0,81°**; el último cuadro queda a 0,17° de la vertical. Las dos cadenas mantienen su largo de 1 797,30 mm. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/parque_columpio/RESULTADO.md`.
- [CÁLCULO] Cada extremo es ~0,38 veces el anterior: una caída en proporción constante, como pide la oscilación amortiguada. Con cadenas de 1,8 m, una ida y vuelta dura unos **2,7 s** (T = 2π√(L/g)).
- [DECISIÓN DE DISEÑO] La intensidad de la ráfaga y lo que tarda en frenar el columpio se eligieron para leerse en una toma corta.

## Las hojas que suelta el viento

- [MEDIDO] En el parque (T51), dos hojas se desprenden a 0,42 y 0,71 s y tocan el suelo a 2,70 y 3,05 s, sin acercarse a menos de 412,63 mm de la banca, el bote o el balón. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/parque_viento/RESULTADO.md` y `medidas.json`.

## Para el agente

- SI dibujas un árbol con viento ENTONCES la base no se mueve, el tronco se mueve poco y primero, las ramas más y después, las puntas al final; el follaje se mueve por masas.
- SI el árbol tiene puntas delgadas y colgantes (sauce) ENTONCES las puntas llegan tarde al extremo y siguen moviéndose cuando la copa ya regresa.
- SI el árbol tiene agujas o ramas rígidas (pino) ENTONCES casi no se inclina: tiemblan las puntas.
- SI el viento es débil ENTONCES tiemblan las hojas; SI es fuerte ENTONCES se mueven las ramas enteras y las hojas se enciman (Tadrist et al.).
- SI algo cuelga o se dobla y el viento cesa (flor, columpio) ENTONCES regresa con vaivenes cada vez más chicos, cada uno una fracción parecida del anterior, hasta quedar quieto.
- SI hay varias plantas en el cuadro ENTONCES todas reciben la misma ráfaga en el mismo sentido de pantalla, pero cada una responde con su propio tiempo.
- SI revisas el detalle ENTONCES míralo al tamaño del cuadro final; quita lo que se confunde.

## Errores comunes

- El árbol entero se inclina como una pieza rígida, base incluida.
- Todas las ramas y hojas llegan al extremo en el mismo dibujo.
- Huecos en las uniones de ramas al doblarse.
- El columpio o la flor se detienen de golpe, o sus vaivenes no bajan.
- Plantas de la misma escena moviéndose hacia lados contrarios con el mismo viento.
- Copas demasiado regulares y simétricas (comparar con dibujos humanos).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Renaldas Zioma, «GPU-Generated Procedural Wind Animations for Trees», *GPU Gems 3*, cap. 6, §§6.3.2–6.3.3. https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-6-gpu-generated-procedural-wind-animations-trees | Tronco y ramas por separado; desfase entre ramas | Confirmada en parte el 2026-12-04 (no dice que lo lejano llegue más tarde) |
| Tadrist, Saudreau, Hémon, Amandolese, Marquier, Leclercq y de Langre, *J. R. Soc. Interface* 15: 20180010, 2018, DOI 10.1098/rsif.2018.0010. https://yakari.polytechnique.fr/Django-pub/documents/tadrist2018rp-1pp.pdf | Aleteo de hojas contra sacudido de ramas | Confirmada el 2026-12-04 (leí el resumen) |
| Whitaker, Halas y Sito, *Timing for Animation*, ISBN 978-0-367-52775-4, pp. 82–84 | Viento y bandera | Páginas confirmadas el 2026-12-04 en el índice; contenido no leído |
| Bamboo, *アニメで見た空と雲のある風景の描き方*, Natsume-sha, 2013, ISBN 978-4-8163-5376-5, pp. 44 y 48. https://ci.nii.ac.jp/ncid/BB12367477 | Detalle según el tamaño del cuadro | Libro e ISBN confirmados el 2026-12-04; páginas solo del bucle |
| World Flora Online, *Pinus virginiana* y *Salix babylonica* | Forma del pino y del sauce | Solo del bucle |
| David Johnson (Cleveland Museum of Art 1996.369.a) y Jules Coignet (2009.459) | Comparación con dibujos humanos | Solo del bucle |
| OpenStax, *University Physics*, vol. 1, §15.5. https://openstax.org/books/university-physics-volume-1/pages/15-5-damped-oscillations | Amplitud que baja de forma exponencial | Confirmada el 2026-12-04 |
| OpenStax, *University Physics*, vol. 1, §15.4 (péndulos) | Péndulo del columpio | Solo del bucle |

## Pendiente de verificar

- Frecuencia y flexión reales de estas especies con un viento medido [SIN VERIFICAR] (lo dice el propio bucle).
- Los retrasos y amplitudes de T59 y T81 son [DECISIÓN DE DISEÑO]; falta compararlos con animación humana de árboles con viento.
