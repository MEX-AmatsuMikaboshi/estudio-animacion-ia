---
id: movimiento.exposicion
titulo: Dibujos en dos, en tres y en cuatro - poses sostenidas y animación limitada
tipo: regla
etapa: genga
roles: [dibujante, revisor, director]
nivel: fundamento
estado: borrador
relaciones:
  - requiere: sb.notacion
  - se_relaciona_con: efectos.velocidad
  - se_relaciona_con: sb.accion_corta.ritmo
  - se_relaciona_con: objetos.peso.caida
etiquetas: [exposicion, コマ打ち, en unos, en dos, en tres, en cuatro, 24 fps, pose sostenida, reposo, animacion limitada, banco, 止め絵口パク, hoja de tiempos]
fuentes: [Museo Ghibli informe anual 2024-2025 p. 41, CLIP STUDIO TIPS 1292 entrevista a 吉邉尚希, Whitaker Halas Sito Timing for Animation p. 1, todas las pruebas de los niveles 10 14 15 y escalón 3]
---

# Dibujos en dos, en tres y en cuatro: poses sostenidas y animación limitada

El anime se proyecta a **24 cuadros por segundo**, pero no hace falta un dibujo por cuadro: un mismo dibujo se puede **sostener** dos, tres o más cuadros. Todos los ejercicios de efectos y escenas del estudio se hicieron **en dos**; algunos sostienen además poses de reposo durante segundos. Esta ficha junta lo medido y lo que dicen las fuentes.

## Qué significa «en dos» y «en tres»

- **Fuente confirmada.** Museo Ghibli, informe anual 2024–2025, apartado «補足　フルアニメーション», p. 41 impresa: a 24 cuadros por segundo se elige dibujar **en uno (24 dibujos/s), en dos (12) o en tres (8)** según el uso. Por ejemplo, **la caminata, que es lenta, en tres; la carrera, que es rápida, en dos**. Si se quiere suavidad se usa uno o dos; si se quieren menos dibujos, tres. Normalmente domina una, pero **se mezclan seguido** según la acción. **Quien decide** cuántos cuadros lleva cada dibujo es el **animador de genga**, junto con el diseño del movimiento.
- **Fuente confirmada.** CLIP STUDIO TIPS, entrevista a 吉邉尚希 (artículo 1292): コマ打ち es mostrar el mismo dibujo en cuadros seguidos; **en dos hacen falta 12 dibujos por segundo y en tres, 8**.
- **Fuente confirmada (índice); contenido solo del bucle.** Whitaker, Halas y Sito, *Timing for Animation*, ISBN 978-0-367-68935-3: «Timing for Broadcast Media» empieza en la p. 1 (con «Timing for Full Animation» en la p. 2). Según el bucle, describe cómo se sostienen dibujos en la animación limitada.

## Animación limitada: menos dibujos, más poses que se repiten

- **Fuente confirmada.** Museo Ghibli, mismo apartado, p. 41: por presupuesto o tiempo algunas producciones usan **en tres como base**, evitan actuaciones costosas, reutilizan material guardado en un **banco** (バンク) o usan **止め絵口パク**: el cuerpo es un dibujo quieto y solo la boca cambia entre abierta, cerrada y media. Todo eso se llama **animación limitada**; en Japón la frontera con la animación completa es borrosa. Las series de TV suelen limitar los dibujos y los largometrajes usan más.

## Lo que hizo el estudio

[MEDIDO] Todos los videos de esta tanda salieron a 24 cuadros/s con **pares de cuadros idénticos** (en dos). Rutas: `medidas.json` de cada ejercicio.

| Recurso | Dónde | Medida |
|---|---|---|
| Todo en dos | Efectos, escenas, cortos | P. ej. agua 84 cuadros = 42 pares; lluvia 98 = 49 pares |
| **Exposición mezclada** en un plano | Estación (T72) | Vagón **en cuatro** (una pose cada 1/6 s) y periódico **en dos** |
| Reposo final con el **mismo dibujo** | Calle con balón (T44) | Los **17 dibujos** del reposo final son idénticos |
| Reposo reutilizado | Parque con viento (T51) | Los **7 dibujos** finales reutilizan la pose de reposo |
| Plano entero con **un solo dibujo** | «Calma» (T64) y «Silencio» (T68) | 1 dibujo sostenido 96 y 84 cuadros (4 y 3,5 s) |
| Fondo sostenido al abrir | Salón (T79) | 1 imagen fija, 42 cuadros (1,75 s) |
| Pose repetida | Tres pelotas (T29) | Los dos últimos golpes de la ligera usan la misma pose |

Rutas: `proyectos/02_trazo_natural/nivel_10_escenas/estacion/RESULTADO.md`, `nivel_10_escenas/calle_balon/RESULTADO.md`, `nivel_10_escenas/parque_viento/RESULTADO.md`, `nivel_15_corto/manana_de_viento/medidas.json`, `nivel_15_corto/reaccion_en_cadena/medidas.json`, `nivel_15_corto/regreso_de_la_escuela/RESULTADO.md`, `nivel_5_movimiento/pesos/RESULTADO.md`.

- [DECISIÓN DE DISEÑO] En la regadera (T76) la flexión de pétalos y hojas se **exageró para que se lea a 12 dibujos por segundo**: con menos dibujos, el movimiento pequeño se pierde.
- [CÁLCULO] En dos, 1 s = 12 dibujos; un efecto de 1,0 s (polvo de gis) son 12 dibujos y una voluta de 1,19 s, unos 14.

## Para el agente

- SI no te indican otra cosa ENTONCES anima en dos (12 dibujos/s) y escribe la exposición en la hoja de tiempos.
- SI una acción es lenta y tranquila ENTONCES puedes ir en tres; SI es rápida o necesita suavidad ENTONCES en dos o en uno (Museo Ghibli, p. 41).
- SI en el mismo plano hay algo muy rápido y algo ligero ENTONCES puedes mezclar: el rápido con pocas poses sostenidas (en cuatro, con líneas de velocidad) y el ligero en dos. Ver [[efectos.velocidad]].
- SI el objeto ya se detuvo ENTONCES repite el mismo dibujo de reposo en vez de dibujar poses casi iguales.
- SI un plano solo muestra el resultado ENTONCES puede ser un único dibujo sostenido varios segundos (ver [[sb.accion_corta.ritmo]]).
- SI el movimiento es muy pequeño y vas en dos ENTONCES exagéralo un poco para que se note.
- SI produces con pocos dibujos ENTONCES reutiliza material (banco) y deja quieto lo que no actúa; anima solo lo que cuenta.

## Errores comunes

- Dibujos casi iguales en el reposo: la pose «tiembla» en vez de quedarse quieta.
- Todo en uno sin motivo: más trabajo sin que se note.
- Mezclar exposiciones dentro del mismo objeto sin razón (un tramo en dos y otro en tres) y que se vea como tropiezo.
- Movimientos pequeños que desaparecen porque, en dos, cada dibujo cambia menos de lo que se nota.
- Confundir cuadros con dibujos al calcular duraciones (ver [[sb.notacion]]).

## Nota sobre la biblioteca actual

La ficha [[sb.notacion]] dice que «en tres» es lo más común en anime de TV para actuación normal, sin fuente. El informe del Museo Ghibli (p. 41) dice que la TV suele limitar los dibujos y que algunas producciones usan «en tres» como base, y, al hablar de Disney, que sus cortos y series de TV se hacen básicamente «en dos» (la frase no deja claro si vale también para Japón). No se contradicen, pero conviene citar esta fuente allí.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Museo Ghibli, informe anual 2024–2025, «補足　フルアニメーション», p. 41 impresa (p. 43 del PDF). https://www.ghibli-museum.jp/docs/nennpou2024-2025.pdf#page=43 | En uno, dos y tres; mezclar; lo decide el genga; animación limitada | Confirmada el 2026-12-04 (leí el apartado) |
| CLIP STUDIO TIPS, «【吉邉尚希インタビュー】一か月でできるアニメ制作[基礎編]», artículo 1292. https://tips.clip-studio.com/ja-jp/articles/1292 | En dos = 12 dibujos/s; en tres = 8 | Confirmada el 2026-12-04 |
| Harold Whitaker, John Halas y Tom Sito, *Timing for Animation*, 40.ª ed. aniversario, ISBN 978-0-367-68935-3, «Timing for Broadcast Media», p. 1 | Sostener dibujos en animación limitada | Página confirmada el 2026-12-04 en el índice; contenido solo del bucle |

## Pendiente de verificar

- Nadie ha comparado una misma escena en dos y en tres para ver cuál se lee mejor en nuestro estilo.
- La exposición en cuatro del vagón es [DECISIÓN DE DISEÑO]; falta una fuente que la respalde para objetos muy rápidos.
