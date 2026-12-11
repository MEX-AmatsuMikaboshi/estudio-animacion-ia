---
id: sb.accion_corta.planos
titulo: Contar una acción corta en planos - momentos, encuadres y cortes
tipo: procedimiento
etapa: storyboard
roles: [storyboardista, director, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - parte_de: pipeline.storyboard
  - requiere: sb.camara.planos
  - requiere: sb.continuidad
  - se_relaciona_con: sb.accion_corta.ritmo
  - se_verifica_con: sb.checklist
etiquetas: [guion grafico, storyboard, planos, cortes, general, medio, detalle, eje, 180, direccion de pantalla, continuidad, cortar en movimiento, enlace]
fuentes: [Murch In the Blink of an Eye 2.ª ed. ISBN 978-1-879505-62-9 p. 18, Magliano y Zacks 2011 DOI 10.1111/j.1551-6709.2011.01202.x, Adobe 180-degree rule, Tomino 映像の原則 ISBN 978-4-87376-888-5, pruebas T34 T39, cortos T57 T64 T68 T79]
---

# Contar una acción corta en planos: momentos, encuadres y cortes

Una acción de pocos segundos (una puerta que se abre, una vela que se apaga, una reacción en cadena) se entiende mejor si se **parte en planos con un propósito cada uno** y se **corta sin perder la acción**. Esta ficha resume la prueba de cámara de T34, el refrigerador de T39 y los cuatro cortos sin personajes (T57, T64, T68 y T79). El tiempo de cada plano va en [[sb.accion_corta.ritmo]].

## Paso 1: marcar los momentos que cambian la historia

- [DECISIÓN DE DISEÑO] Antes de dibujar, se buscan en los datos los **cuadros** de los momentos que cambian lo que pasa. Para la taza que cae (T34): el deslizamiento, la pérdida de apoyo, el primer golpe y el reposo. Ruta: `investigacion/14_trazo_natural/cine/propuesta_camara.md`.
- [DECISIÓN DE DISEÑO] Cada plano guarda **un sujeto y una acción prioritaria**. Cada viñeta del guion gráfico lleva su **acción** y la **razón del corte** (ver `proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/planos.json`, con campos `accion` y `corte`).

## Paso 2: de general a detalle

| Plano | Para qué sirve | Ejemplo medido |
|---|---|---|
| General | Ubica el lugar, la escala y lo que puede pasar | Refrigerador (T39): 0–1,00 s; la taza **no se ve** (0 de 12 dibujos) |
| Medio | Muestra la acción principal y lo que guía la mirada | La puerta abre; la taza aparece en 8 de 15 dibujos |
| Detalle | Deja leer un contacto o un objeto pequeño | La taza se ve en 15 de 15 dibujos, con borde, asa y sombra |

[MEDIDO] Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/cocina_refri/RESULTADO.md`. En el detalle, el último asentamiento de la puerta pasa **fuera de cuadro** y el plano queda quieto: Codex anotó que la anticipación del general se ve tenue.

- [DECISIÓN DE DISEÑO] En «Regreso de la escuela» se retoma el paso de un **encuadre que ubica** la acción a otro que **deja espacio para verla completa**. Ruta: `proyectos/02_trazo_natural/nivel_15_corto/regreso_de_la_escuela/GUION.md`.

## Paso 3: cortar sin perder la acción

- **Fuente confirmada.** Magliano y Zacks, «The Impact of Continuity Editing in Narrative Film on Event Segmentation», *Cognitive Science*, 2011, DOI 10.1111/j.1551-6709.2011.01202.x: los cortes que **rompen la acción** son los que más hacen sentir que empieza otro suceso; los cambios de lugar o de tiempo pesan poco.
- [DECISIÓN DE DISEÑO] Por eso los cortos **cortan en medio de la acción** y el plano siguiente la continúa:
  - «Tarde de lluvia»: el corte a la mecha ocurre con **la llama inclinada** y la vela en el mismo lugar.
  - «Mañana de viento»: el primer corte cae **en medio del despegue** de la hoja; la hoja sale hacia la derecha **sin invertir su dirección** en el corte.
  - «Reacción en cadena»: se corta **antes** de que el balón llegue a la pata y **durante** el arrastre de la silla.
  Rutas: `GUION.md` y `planos.json` de cada corto en `proyectos/02_trazo_natural/nivel_15_corto/`.
- [MEDIDO] En T34 los cortes caen en los cuadros 18 y 44 (0,75 s y 1,83 s) **sin saltar ninguna pose**, y el segundo entra justo en la pose del primer golpe; el cuadro del corte pertenece a la cámara que entra. Codex anotó que el salto de escala del medio al detalle **se siente brusco**. En T39 el mismo canto de la puerta se movió solo 1,93 mm y 1,37 mm durante los dos cortes. Rutas: `proyectos/02_trazo_natural/nivel_7_cine/taza_tres_planos/RESULTADO.md` y `nivel_10_escenas/cocina_refri/RESULTADO.md`.

## Paso 4: el mismo lado del eje y la misma dirección en pantalla

- **Fuente confirmada en parte.** Adobe, «What is the 180-degree rule in filmmaking?»: se traza una línea entre los actores y la cámara **se queda de un lado** toda la escena para que el espacio no confunda; cruzarla debe ser una decisión. ⚠ El bucle (fuente C4 de `investigacion/14_trazo_natural/cine/fuentes.md`) dice además que la página explica **cómo cruzar** el eje de forma legible (mostrar el cruce o volver a establecer el espacio); la página **no lo explica**. Las formas de cruzar ya están en [[sb.continuidad]].
- [MEDIDO] En «Mañana de viento», un mismo desplazamiento en el sentido del viento se ve **hacia la derecha en las seis cámaras**. Ruta: `.../manana_de_viento/RESULTADO.md` y `medidas.json`.
- [DECISIÓN DE DISEÑO] En «Reacción en cadena» las cámaras quedan **delante del recorrido**, a ras del piso, y se adelantó el refrigerador para dejar un pasillo y **ver quién empuja a quién**. **Cada corte cede la atención al objeto que recibe el movimiento** (balón → silla → vaso → refrigerador).

## Paso 5: enlazar lugares con un motivo

- [DECISIÓN DE DISEÑO] Cuando el corto cambia de lugar, un **elemento parecido** lleva la mirada: en «Tarde de lluvia» el chorro del grifo **recuerda** al agua del alero y las volutas del té **evocan** el humo de la vela; en «Regreso de la escuela» el polvo, el papel y la tela movidos por el aire enlazan el salón, la estación, la tiendita y el tendedero.
- [DECISIÓN DE DISEÑO] Al cambiar de plano dentro de un lugar se conservan los objetos y su estado: el vaso sigue lleno y el vapor de la taza sigue en la misma fase.

## Para el agente

- SI recibes una acción corta ENTONCES lista primero sus momentos clave con su cuadro y da a cada plano un sujeto y una acción prioritaria; escribe en cada viñeta la acción y la razón del corte.
- SI el objeto importante es pequeño ENTONCES ubícalo en un general y muestra su contacto en un detalle; no esperes que se lea en el general.
- SI cortas durante un movimiento ENTONCES corta en medio de la acción, sin saltar poses, y deja el objeto en el mismo lugar o la misma dirección de pantalla.
- SI una acción pasa de un objeto a otro ENTONCES cada corte sigue al objeto que recibe el movimiento.
- SI hay viento, lluvia o un objeto que avanza ENTONCES todas las cámaras quedan del mismo lado del eje y el movimiento va al mismo lado de la pantalla.
- SI cambias de lugar ENTONCES busca un motivo que se repita (agua, humo, aire) para llevar la mirada.
- SI un asentamiento importante cae fuera de cuadro ENTONCES cambia el encuadre o acepta que el plano se vea quieto.

## Errores comunes

- Planos sin propósito: dos encuadres seguidos que muestran lo mismo.
- Cortar en una pose de reposo cuando la acción sigue, o saltar poses en el corte.
- El objeto cambia de lado de la pantalla, o el viento cambia de dirección, entre planos.
- El objeto importante aparece por primera vez en un general donde no se distingue.
- Saltar de un medio a un detalle muy cerrado sin paso intermedio: se siente brusco (T34).
- Cambios de lugar sin nada que conecte un plano con otro.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Walter Murch, *In the Blink of an Eye*, 2.ª ed., Silman-James Press, ISBN 978-1-879505-62-9. https://www.silmanjamespress.com/shop/filmmaking-directing/in-the-blink-of-an-eye2nd-edition/ | Criterios de un buen corte | Libro, edición e ISBN confirmados el 2026-12-04; la p. 18 («The Rule of Six») no la pude confirmar |
| Walter Murch, video «A practical approach to the six rules of film editing». https://www.youtube.com/watch?v=9-6-7bCBlLU | Murch explica sus seis reglas | Título confirmado el 2026-12-04; no vi el video |
| Joseph P. Magliano y Jeffrey M. Zacks, *Cognitive Science*, 2011, DOI 10.1111/j.1551-6709.2011.01202.x. Copia de los autores: https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/e/952/files/2017/09/maglianoandzacks2011-22vhbrv.pdf | Romper la acción pesa más que cambiar de lugar o tiempo | Confirmada el 2026-12-04 (resumen); las pp. 1489–1517 de la revista no las comprobé (la copia va de 1 a 29) |
| Adobe, «What is the 180-degree rule in filmmaking?». https://www.adobe.com/uk/creativecloud/video/discover/what-is-the-180-degree-rule.html | La cámara se queda de un lado del eje | Confirmada en parte el 2026-12-04; ⚠ no explica cómo cruzar el eje |
| Yoshiyuki Tomino, *映像の原則* 改訂二版, Kinema Junpōsha, 2024, ISBN 978-4-87376-888-5. https://kinejun.jp/posts/20241101-nw-fa4575 | Referencia de dirección visual | Edición e ISBN confirmados el 2026-12-04; el anuncio no habla de guion gráfico y no hay página citada |

## Pendiente de verificar

- Leer la p. 18 de Murch en un ejemplar legal.
- Nadie ha juzgado si los cortes «se sienten» bien: la lectura del ritmo y del corte está pendiente del usuario en los cuatro cortos.
- El método de cinco pasos es del estudio [DECISIÓN DE DISEÑO]; no hay fuente de un estudio de anime que lo respalde paso por paso.
