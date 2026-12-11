---
id: efectos.fuego.vela
titulo: Llama de vela - reposo, corriente de aire y apagado
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: efectos.volutas
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: sb.accion_corta.planos
etiquetas: [fuego, llama, vela, mecha, apagar, soplo, corriente, cortina, humo, efectos]
fuentes: [Yoshida 吉田流 ejercicio 1-2 y pp. 11-14, Yoshida clase CGWORLD 2018, Gilland Elemental Magic I cap. 5 p. 161, prueba T56, cortos T57 T58]
---

# Llama de vela: reposo, corriente de aire y apagado

Una llama pequeña se dibuja **anclada a la mecha**: lo que cambia es su forma, no su punto de apoyo. Esta ficha resume T56 (una corriente mueve la cortina y apaga la vela) y su uso en el corto «Tarde de lluvia». El humo que queda después va en [[efectos.volutas]].

## Las fuentes

- **Fuente confirmada (índice).** Tōru Yoshida, *吉田流！ アニメエフェクト作画*, Born Digital, ISBN 978-4-86246-340-1: el capítulo de fuego incluye el ejercicio 1-2, «ロウソクの炎» (la llama de la vela).
- **Fuente del bucle (no confirmada).** Según el bucle, en las pp. 11–14 de ese libro Yoshida distingue la **oscilación pequeña de la llama en reposo** del **cambio de forma cuando llega el aire**, y en las pp. 13–14 el humo se curva al alargarse. La muestra del editor está protegida contra copia y no leí su texto.
- **Fuente confirmada.** Yoshida, clase en CGWORLD (2018), apartado «エフェクトはフォルムと動きでできている»: el fuego y el agua se dibujan distinto según la cámara esté **cerca o lejos**.
- **Fuente confirmada (índice).** Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5: «Fire, Smoke, and Explosions» empieza en la p. 161.

## Primero el aire mueve lo ligero, después la llama

- [MEDIDO] En T56 el soplo empieza a mover la **cortina** a **1,45 s**; la llama desaparece a **2,83 s** y el humo empieza a **2,96 s**. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/vela/RESULTADO.md`.
- [CÁLCULO] Desde que se mueve la cortina hasta que se apaga la llama pasan 1,38 s, unos **16–17 dibujos** en dos.
- [MEDIDO] La cortina se movió hasta 110,68 mm sin que sus anclajes se movieran y sin cruzarse con muebles ni consigo misma (23 poses revisadas).
- [DECISIÓN DE DISEÑO] El **bajo de la cortina** se levanta primero y se corre hacia la derecha: así el público **ve** que entra aire antes de que la llama reaccione. La lámpara se quitó del encuadre para que la vela fuera el centro.

## Cómo cambia la llama

- [DECISIÓN DE DISEÑO] La llama **responde desde la mecha**: conserva su base, se **afina** y se inclina **casi horizontal** con la corriente, **se encoge** y se apaga.
- [MEDIDO] Hay llama en 34 dibujos y humo en 36, de 78 dibujos del plano. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/vela/medidas.json`.
- [MEDIDO] El platito apoya en el buró con 0 mm de error. En la primera colocación sobresalía 5,975 mm del borde; se movió 31 mm hacia dentro. Ruta: `.../vela/RESULTADO.md`.

## La vela dentro de un corto

- [DECISIÓN DE DISEÑO] En «Tarde de lluvia», la recámara abre con la ventana y la cama; el corte a la mecha se hace **durante la inclinación de la llama** y con la vela **en el mismo lugar** de la pantalla. El detalle deja ver el apagado y una **pausa breve** antes de pasar a la cocina. Rutas: `proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/RESULTADO.md` y `.../planos.json`.
- [MEDIDO] En los 30 dibujos de la recámara se ven la cortina, la cera, la lluvia en la ventana y la llama. Ruta: `.../tarde_de_lluvia/medidas.json`.
- Ver [[sb.accion_corta.planos]] para la regla de cortar en medio de una acción.

## Para el agente

- SI dibujas una llama pequeña en reposo ENTONCES mantenla anclada a la mecha y muévela poco; no la hagas saltar de lugar.
- SI llega una corriente de aire ENTONCES muestra antes algo ligero que se mueve (cortina, papel, pelo) y después la llama, que se afina e inclina hacia donde va el aire.
- SI la llama se apaga ENTONCES se encoge hacia la mecha y desaparece; el humo empieza 1–2 dibujos después, pegado a la mecha (ver [[efectos.volutas]]).
- SI cortas de un plano abierto a la mecha ENTONCES corta mientras la llama está inclinada y deja la vela en el mismo lugar de la pantalla.
- SI la cámara está lejos ENTONCES simplifica la llama a una forma clara; SI está cerca ENTONCES dibuja el detalle de su borde (Yoshida, CGWORLD).

## Errores comunes

- La llama se separa de la mecha o flota encima de ella.
- La llama se apaga sin que nada en el cuadro muestre el aire.
- La llama se inclina hacia el lado contrario al que se mueve la cortina.
- Humo antes del apagado, o humo que nace lejos de la mecha.
- El platito o la vela sobresalen del mueble (revisar apoyos antes del render).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Tōru Yoshida, *吉田流！ アニメエフェクト作画*, Born Digital, 2016, ISBN 978-4-86246-340-1, ejercicio 1-2 «ロウソクの炎». https://www.borndigital.co.jp/book/6092/ | Existe un ejercicio de la llama de vela | Confirmada el 2026-12-04 (índice editorial) |
| Yoshida, mismo libro, pp. 11–14. https://creators-bookmarket.jp/cdn/shop/files/sample_watermarked_a982fdb6-7293-4d34-8c3f-1643d63283f1.pdf#page=13 | Llama en reposo contra llama con aire; humo que se curva | Solo del bucle (muestra protegida; no la leí) |
| Yoshida, clase en CGWORLD (2018). https://cgworld.jp/feature/201805-yoshida.html | Detalle del fuego según cámara cerca o lejos | Confirmada el 2026-12-04 |
| Joseph Gilland, *Elemental Magic*, vol. I, ISBN 978-0-240-81163-5, cap. 5, p. 161 | Capítulo de fuego y humo | Confirmada el 2026-12-04 (índice) |

## Pendiente de verificar

- Leer las pp. 11–14 de Yoshida en un ejemplar legal.
- La forma exacta de la llama, la curva de su inclinación y el ritmo del apagado son [DECISIÓN DE DISEÑO]; nadie ha juzgado aún si se leen naturales.
