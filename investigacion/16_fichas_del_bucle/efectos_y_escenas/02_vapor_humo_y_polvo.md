---
id: efectos.volutas
titulo: Vapor, humo y polvo - volutas que nacen, se tuercen y se deshacen
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: efectos.fuego.vela
  - se_relaciona_con: efectos.agua
  - se_relaciona_con: objetos.peso.caida
  - se_relaciona_con: movimiento.exposicion
etiquetas: [vapor, humo, polvo, gis, voluta, taza, te, vela, mecha, nube, disipar, efectos]
fuentes: [Gilland Elemental Magic I cap. 5 p. 161 y pp. 190-192, Yoshida 吉田流 ejercicio 5-2 y pp. 13-14, pruebas T53 T56 T71]
---

# Vapor, humo y polvo: volutas que nacen, se tuercen y se deshacen

El vapor de una taza, el humo de una vela apagada y la nube de gis de un borrador se dibujan con la misma idea: **trazos finos que nacen en un punto, se alargan, se tuercen, se parten en pedazos más cortos y desaparecen**. Esta ficha resume el vapor de T53, el humo de la vela de T56 y el polvo del borrador de T71.

## Las fuentes

- **Fuente confirmada (índice).** Joseph Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5: el cap. 5, «Fire, Smoke, and Explosions», empieza en la p. 161. Según el bucle, el índice analítico remite al **humo fino del cigarrillo** en las pp. 190–192, útil por el tamaño de la columna; esas páginas no las confirmé.
- **Fuente confirmada (índice).** Tōru Yoshida, *吉田流！ アニメエフェクト作画*, ISBN 978-4-86246-340-1: el ejercicio 5-2 es «カップからのぼる湯気» (vapor que sube de una taza), dentro del capítulo de humo.
- **Fuente del bucle (no confirmada).** Según el bucle, en las pp. 13–14 del mismo libro el **humo se curva al alargarse** y se vuelve más vertical con el tiempo. La muestra del editor está protegida contra copia y no leí su texto.

## El vapor de la taza

- [MEDIDO] Se emitieron **7 volutas**, una cada ~0,47 s (nacen a 0; 0,47; 0,91; 1,39; 1,91; 2,35 y 2,83 s), y cada una vive **1,19 s**. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/vapor/medidas.json`.
- [CÁLCULO] A 12 dibujos por segundo, cada voluta dura unos **14 dibujos** y nace una nueva cada 5–6 dibujos; por eso hay **2 o 3 volutas a la vez**.
- [MEDIDO] Las volutas nacen **por encima** del labio de la taza (la más baja, a 2,26 mm) y llegan hasta **213,7 mm** sobre él. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] Cada voluta es **corta al nacer**, se **tuerce** al subir, sale una **segunda línea** a su lado y al final la cola **se corta** en líneas más finas. Se alternan a izquierda y derecha. Una línea fina marca la superficie del té.
- [MEDIDO] El ángulo de la cámara se cambió para que las líneas altas del vapor no se encimaran con el asa del fondo (lo vio Codex en la tira).

## El humo de la vela apagada

- [MEDIDO] La llama desaparece a **2,83 s** y el hilo de humo empieza a **2,96 s**; hay humo en 36 dibujos. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/vela/RESULTADO.md` y `vela/medidas.json`.
- [CÁLCULO] Entre que se apaga y aparece el humo pasan 0,13 s, unos **1–2 dibujos** en dos.
- [DECISIÓN DE DISEÑO] El humo **nace como un trazo continuo pegado a la mecha**, luego **se despega** y se separa en **segmentos finos** que pierden continuidad hasta desaparecer.

## El polvo de gis del borrador

- [MEDIDO] El borrador cae de la repisa, toca el piso a **1,233 s** y la nube **se abre en trazos cortos desde el primer golpe**. El polvo dura **1,0 s** (12 dibujos con polvo) y su punto más bajo queda a 6,1 mm del suelo: no se mete en el piso. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/gis/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] Los penachos **se separan y se acortan** al disiparse, con la misma construcción de las volutas del vapor. La duración del polvo y el rebote del borrador (restitución 0,25) son de animación; el coeficiente de un borrador real está [SIN VERIFICAR].

## Para el agente

- SI dibujas vapor, humo o polvo ENTONCES cada voluta nace corta, se alarga y se tuerce al subir, se parte en líneas más finas y desaparece; nunca es un óvalo cerrado que sube entero.
- SI hay vapor continuo (taza, olla) ENTONCES emite volutas nuevas a intervalos un poco irregulares, alterna el lado y deja 2–3 vivas a la vez.
- SI el vapor sale de un recipiente ENTONCES nace por encima del borde, nunca dentro de la pared ni pegado a ella.
- SI se apaga una vela ENTONCES el humo empieza 1–2 dibujos después, pegado a la mecha; luego se despega y se corta en pedazos.
- SI algo golpea polvo (gis, harina, tierra) ENTONCES la nube sale del punto de golpe en trazos cortos, se abre, se acorta y se va en menos de un segundo; ningún trazo atraviesa el piso.
- SI la voluta pasa delante de otra línea importante (un asa, un borde) ENTONCES cambia la cámara o la dirección para que no se confundan.

## Errores comunes

- Volutas que suben como bloques rígidos, sin torcerse ni partirse.
- Todas las volutas nacen al mismo tiempo, del mismo lado y con la misma forma.
- Vapor que sale de la pared de la taza o se superpone con el asa y se lee como parte del objeto.
- Humo que aparece antes de que se apague la llama, o que nace lejos de la mecha.
- Polvo que dura todo el plano o que baja por debajo del piso.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Joseph Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5, cap. 5 «Fire, Smoke, and Explosions», p. 161. https://booksite.elsevier.com/samplechapters/9780240811635/01~Front_Matter.pdf | Capítulo de fuego y humo | Confirmada el 2026-12-04 (ISBN y página en el índice) |
| Gilland, vol. I, índice analítico, pp. 190–192 (humo del cigarrillo). https://www.oreilly.com/library/view/elemental-magic/9780240811635/000_9781136137259_index.html | Tamaño de una columna de humo fina | Solo del bucle (O'Reilly me dio error 403) |
| Tōru Yoshida, *吉田流！ アニメエフェクト作画*, Born Digital, ISBN 978-4-86246-340-1, ejercicio 5-2. https://www.borndigital.co.jp/book/6092/ | Vapor que sube de una taza | Confirmada el 2026-12-04 (índice editorial) |
| Yoshida, mismo libro, pp. 13–14. https://creators-bookmarket.jp/cdn/shop/files/sample_watermarked_a982fdb6-7293-4d34-8c3f-1643d63283f1.pdf | El humo se curva al alargarse | Solo del bucle (muestra protegida contra copia; no la leí) |

## Pendiente de verificar

- La lectura del vapor y del polvo por una persona está pendiente (T53, T71).
- Falta una fuente de animación que dé tiempos de vida de una voluta; los 1,19 s y el intervalo de 0,47 s son [DECISIÓN DE DISEÑO].
