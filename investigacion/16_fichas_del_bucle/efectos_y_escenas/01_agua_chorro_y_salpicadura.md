---
id: efectos.agua
titulo: Agua dibujada en línea - chorro, salpicadura, ondas y nivel que sube
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: efectos.lluvia
  - se_relaciona_con: efectos.viento.plantas
  - se_relaciona_con: efectos.volutas
  - se_relaciona_con: objetos.contacto
  - se_relaciona_con: movimiento.exposicion
etiquetas: [agua, chorro, grifo, salpicadura, corona, ondas, vaso, regadera, trayectoria, gotas, hoja, petalo, drenaje, efectos]
fuentes: [Gilland Elemental Magic I cap. 4 p. 87, Gilland Elemental Magic II cap. 3 p. 57, Yoshida 吉田流 ejercicio 2-2, Yoshida clase CGWORLD 2018, Inoue cuadernos P.A.WORKS, NASA Glenn Ballistic Flight Equations, Bhosale et al. 2020, Gart et al. 2015, pruebas T53 T76]
---

# Agua dibujada en línea: chorro, salpicadura, ondas y nivel que sube

El agua no tiene contorno fijo: se dibuja por **lo que hace** (cae, golpea, se abre, sube de nivel). Esta ficha resume el grifo que llena un vaso (T53) y la regadera que riega una maceta (T76). La lluvia, los charcos y el agua que escurre de un borde van en [[efectos.lluvia]].

## La forma del agua cambia al golpear

- **Fuente confirmada.** Tōru Yoshida, clase publicada por CGWORLD (2018), apartado «エフェクトはフォルムと動きでできている»: el agua tiene formas **redondeadas**, pero cuando se vuelve salpicadura al chocar con una roca su forma se vuelve **dentada**. En la misma sección dice que el agua y el fuego se dibujan distinto según la cámara esté **cerca o lejos**.
- **Fuente confirmada (índice).** Joseph Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5: el cap. 4, «Liquids», empieza en la p. 87. Vol. II, ISBN 978-0-240-81479-7: el cap. 3, «The Splash», empieza en la p. 57. Según el bucle, la vista previa muestra una salpicadura que **nace en la superficie** y forma **arcos de tamaños distintos**; esa imagen no la miré.
- **Fuente confirmada (índice).** Yoshida, *吉田流！ アニメエフェクト作画*, Born Digital, ISBN 978-4-86246-340-1: el ejercicio 2-2 es «コップに水を注ぐ» (verter agua en un vaso).

## El chorro del grifo

- [DECISIÓN DE DISEÑO] El chorro se dibuja con **dos líneas** (sus dos bordes) que ondulan un poco. Al abrir, la punta del chorro baja desde el grifo hasta el agua; al cerrar, el chorro **se suelta primero de arriba** y se acorta hasta desaparecer.
- [MEDIDO] La salida del grifo está a 1 099 mm y la boca del vaso a 888,9 mm; el chorro llegó a medir **325,6 mm** como máximo. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/agua/medidas.json`.
- [MEDIDO] La palanca se inclina, cae el chorro y aparecen una pequeña salpicadura y unas ondas. El nivel subió **92 mm** en 821 instantes y quedó **24 mm** por debajo del labio del vaso. Hay agua dibujada en 36 de los 42 dibujos. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/RESULTADO.md`.

## La salpicadura y las ondas dentro del vaso

- [DECISIÓN DE DISEÑO] Al primer golpe salen **dos lenguas de corona** desde el punto de impacto, con alguna gota suelta. Se **encogen** cuando ya se formó la poza. Mientras cae el chorro, dentro del vaso se dibujan **arcos de onda** que crecen desde el chorro hacia la pared y una línea del **nivel** que sube casi parejo.
- [DECISIÓN DE DISEÑO] El agua se lee **a través del contorno del vaso**: el vidrio no tapa el chorro ni el nivel.
- **Fuente del bucle (no la pude abrir).** Toshiyuki Inoue, cuadernos de efectos publicados por P.A.WORKS: según el bucle incluyen agua vertida en un vaso, ondas y vapor. La página de P.A.WORKS me dio error 403. Una búsqueda solo mostró un anuncio de dos tomos, «水編» y «炎・爆発・煙編»; no confirmé qué ejercicios traen.

## El chorro de la regadera: arco, impacto y drenaje

- **Fuente confirmada.** NASA Glenn, *Ballistic Flight Equations*: sin rozamiento del aire, el avance horizontal es **parejo** y la caída vertical **acelera** por la gravedad. El bucle armó así cada trayectoria del agua de la regadera.
- [MEDIDO] De 63 paquetes de agua, 17 chocaron con un pétalo, 20 con una hoja y 26 llegaron directo a la tierra. El mayor error entre la trayectoria y la superficie deformada fue de 0,064 mm. Ruta: `proyectos/02_trazo_natural/escalon_3_organico/regadera/RESULTADO.md`.
- [MEDIDO] El agua que sobra sale por el agujero de la maceta **entre 2,48 y 3,73 s** y se junta en el plato. En el cálculo entraron 113,4 ml, quedaron 54,0 ml en la tierra y 59,4 ml llegaron al plato.
- [DECISIÓN DE DISEÑO] Sin color, la humedad de la tierra se muestra con una **trama de rayas cortas** que crece. El retraso del drenaje, la absorción y el agua retenida se ajustaron para contar el riego en una sola toma; los valores de una margarita y una tierra reales quedan [SIN VERIFICAR].

## Lo que recibe el agua se dobla y regresa

- **Fuente confirmada.** Bhosale, Esmaili, Bhar y Jung, «Bending, twisting and flapping leaf upon raindrop impact», *Bioinspiration & Biomimetics* 15(3), 2020, DOI 10.1088/1748-3190/ab68a8: modelan la hoja de katsura golpeada por gotas como **osciladores amortiguados** y sus estimaciones coinciden con lo medido.
- **Fuente del bucle (no la abrí).** Gart, Mates, Megaridis y Jung, 2015, DOI 10.1103/PhysRevApplied.3.044019: según el bucle, la respuesta de una lámina flexible a las gotas cambia según cómo se adhiere el agua.
- [MEDIDO] En la regadera, el pétalo bajó **24,95 mm** y la hoja **33,44 mm**; sus bases no se movieron y las puntas volvieron a menos de 0,001 mm de su lugar. Ruta: `proyectos/02_trazo_natural/escalon_3_organico/regadera/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] La flexión se **exageró** para que se lea a 12 dibujos por segundo. Ver [[movimiento.exposicion]].

## Para el agente

- SI dibujas un chorro ENTONCES usa dos líneas para sus bordes; al abrir, la punta baja desde la salida; al cerrar, el chorro se suelta de arriba y cae hasta desaparecer.
- SI el chorro golpea agua quieta ENTONCES al primer golpe saca una corona corta (dos o tres lenguas y alguna gota) que se encoge cuando ya hay poza; después solo ondas.
- SI el agua está dentro de un vaso de vidrio ENTONCES deja que el chorro, el nivel y las ondas se lean a través del contorno; el nivel sube y se queda al cerrar.
- SI el agua vuela (regadera, manguera, cubeta) ENTONCES traza un arco: avance horizontal parejo y caída que acelera. [CÁLCULO]
- SI el agua golpea una hoja o un pétalo ENTONCES la base queda fija, la punta baja, rebota un poco y vuelve a su lugar con vaivenes cada vez más chicos.
- SI la cámara está lejos ENTONCES simplifica el agua; SI está cerca ENTONCES dibuja la forma dentada de la salpicadura (Yoshida, CGWORLD).
- SI no hay color ENTONCES muestra lo mojado con una trama de rayas cortas que crece desde donde cae el agua.

## Errores comunes

- Chorro de una sola línea o de bordes perfectamente rectos y paralelos.
- El chorro desaparece de golpe al cerrar el grifo, en vez de soltarse y caer.
- Salpicadura que dura todo el plano o que tiene la misma forma en cada dibujo.
- El nivel del agua baja o salta entre dibujos; o el vaso tapa el agua que debería verse a través.
- Arcos de agua que no aceleran al bajar (parecen deslizarse en línea recta).
- La hoja golpeada se queda doblada, o se dobla desde la base en vez de desde la punta.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Tōru Yoshida, clase en CGWORLD (2018), apartado «エフェクトはフォルムと動きでできている». https://cgworld.jp/feature/201805-yoshida.html | Agua redonda que se vuelve dentada al chocar; detalle según cámara cerca o lejos | Confirmada el 2026-12-04 |
| Joseph Gilland, *Elemental Magic*, vol. I, Focal Press, ISBN 978-0-240-81163-5, cap. 4 «Liquids», p. 87. https://booksite.elsevier.com/samplechapters/9780240811635/01~Front_Matter.pdf | Capítulo de líquidos | Confirmada el 2026-12-04 (ISBN y página en el índice; no leí el capítulo) |
| Joseph Gilland, *Elemental Magic*, vol. II, ISBN 978-0-240-81479-7, cap. 3 «The Splash», p. 57. https://api.pageplace.de/preview/DT0400.9781136129582_A23812792/preview-9781136129582_A23812792.pdf | Capítulo de la salpicadura | Confirmada el 2026-12-04 (ISBN y página en el índice; no miré la imagen) |
| Tōru Yoshida, *吉田流！ アニメエフェクト作画*, Born Digital, 2016, ISBN 978-4-86246-340-1, ejercicio 2-2. https://www.borndigital.co.jp/book/6092/ | Ejercicio «verter agua en un vaso» | Confirmada el 2026-12-04 (ficha editorial e índice) |
| Toshiyuki Inoue, cuadernos de efectos, P.A.WORKS. https://www.pa-works.jp/information/3038/ | Agua en un vaso, ondas y vapor | Solo del bucle (error 403) |
| NASA Glenn, *Ballistic Flight Equations*. https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/ballistic-flight-equations/ | Avance horizontal parejo y caída con gravedad | Confirmada el 2026-12-04 |
| Bhosale, Esmaili, Bhar y Jung, *Bioinspir. Biomim.* 15(3), 2020, DOI 10.1088/1748-3190/ab68a8 | Hoja golpeada por gotas como oscilador amortiguado | Confirmada el 2026-12-04 (resumen) |
| Gart, Mates, Megaridis y Jung, *Phys. Rev. Applied* 3, 2015, DOI 10.1103/PhysRevApplied.3.044019 | Respuesta de una lámina a las gotas | Solo del bucle |

## Pendiente de verificar

- Nadie ha mirado si el agua «se lee» como agua sin rótulo: la lectura del usuario está pendiente (T53).
- El contenido de los ejercicios de Yoshida e Inoue no se leyó; solo se confirmó que existen.
- Volumen retenido, tiempo de drenaje y flexión de la regadera: valores de animación [SIN VERIFICAR] para una planta real.
