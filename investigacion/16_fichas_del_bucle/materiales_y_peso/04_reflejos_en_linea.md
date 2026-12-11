---
id: objetos.reflejos
titulo: Reflejos en línea - espejo, vidrio de ventana y charco
tipo: regla
etapa: fondos
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - se_relaciona_con: objetos.material.duros
  - se_relaciona_con: sb.perspectiva
etiquetas: [reflejo, espejo, ventana, vidrio, charco, agua, imagen_virtual, fondos, linea]
fuentes: [OpenStax University Physics vol. 3 §2.1, mocha 背景作画 pp. 30-31, Mizui Haruka TIPS 11217, クリスタ店 TIPS 3416, pruebas reflejos nivel 11]
---

# Reflejos en línea: espejo, vidrio de ventana y charco

Un reflejo tiene dos partes: **dónde va** (eso lo decide la geometría) y **qué tan fuerte se ve** (eso lo decide el material y el estilo del fondo). Esta ficha resume la prueba de reflejos del bucle nocturno en tres escenas: espejo del baño, charco de la calle y ventana de la recámara.

## Dónde va el reflejo: la imagen virtual

- **Fuente confirmada.** OpenStax, *University Physics*, vol. 3, §2.1: en un espejo plano, la imagen queda **detrás** del espejo a la **misma distancia** a la que el objeto está delante. Según el bucle, la ley de la reflexión (ángulo de entrada igual al de salida) está en la p. 10 del mismo libro; esa página no la abrí.
- [CÁLCULO] Para dibujarlo: refleja cada punto del objeto al otro lado del plano del espejo (misma distancia, en línea recta perpendicular al plano) y luego proyéctalo con la cámara de la escena. Lo que se ve en el espejo depende del ángulo de la cámara, no del objeto.
- [MEDIDO] El bucle calculó 5 916 puntos virtuales en las tres escenas. En 5 721 puntos con dirección definida, los ángulos de entrada y salida difirieron menos de una millonésima de grado. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/reflejos/RESULTADO.md`.

## Qué tan fuerte se ve: depende de la superficie

- **Fuente del bucle (libro confirmado; páginas no).** mocha, *背景作画 改訂版*, KADOKAWA, 2021, pp. 30–31 «光の反射を描く»: el fondista ajusta la intensidad del reflejo y cuánto se ve a través del vidrio según el ángulo; los ejemplos incluyen agua, espejo y vidrio.
- **Fuente confirmada.** クリスタ店, «How to Draw Translucent Objects, Glow, and Light», sección «Reflection»: el reflejo en una ventana se hace **más transparente** (la capa baja a 30 % de opacidad) y se **recorta dentro del vidrio**.
- **Fuente confirmada.** 水井はるか (Mizui Haruka), «How to Draw Water Surfaces for Backgrounds», pasos 1, 2 y 4: el charco urbano tiene **silueta irregular y asimétrica**; dentro va el paisaje cercano **volteado** y con **menos saturación y brillo**; la orilla se oscurece un poco, con fuerza variable.
- [DECISIÓN DE DISEÑO] Traducción a línea gris del bucle:

| Superficie | Cómo se dibuja | Por qué |
|---|---|---|
| Espejo | Más contraste; se conservan los contornos que identifican al objeto (el lavabo y el grifo) | El espejo devuelve casi toda la imagen |
| Charco | Proyección plana que se rompe en bandas cortas cuando pasa una onda; la orilla recorta la imagen | Mizui: orilla irregular, reflejo dentro |
| Ventana | Pocos trazos finos y tenues; un corte diagonal los apaga antes de llenar el vidrio | クリスタ店: reflejo transparente y recortado |

## El reflejo nunca sale de su superficie

- [MEDIDO] **Cero píxeles** del reflejo quedaron fuera de su superficie, en los dos interiores y en los 48 dibujos del charco. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/reflejos/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] El marco del espejo, la orilla del charco o el borde del vidrio funcionan como **máscara**: todo trazo reflejado se corta ahí.

## Reflejos en movimiento (charco)

- [DECISIÓN DE DISEÑO] Con cada salpicadura se abre una onda; al pasar, desvía y separa partes del contorno reflejado. El número de ondas, su intensidad y su velocidad son elección del estudio.
- [MEDIDO] Video de 4 s, 96 cuadros a 24 fps, 1920 × 1080, gris neutro. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/reflejos/RESULTADO.md`.

## Reflejos pequeños en objetos (no escenas)

Los brillos cortos en grifos, jaladeras, vasos y tazas no se calculan como imagen virtual: son **marcas de material**. Ver [[objetos.material.duros]].

## Para el agente

- SI hay un espejo, ventana o charco en el plano ENTONCES calcula primero el reflejo como imagen virtual (misma distancia detrás del plano) y proyéctalo con la cámara del plano.
- SI el reflejo cae fuera del marco, la orilla o el vidrio ENTONCES córtalo ahí.
- SI es un espejo ENTONCES mantén los contornos que identifican al objeto con buen contraste.
- SI es una ventana ENTONCES pocos trazos finos y tenues, y apágalos con un corte diagonal antes de llenar el vidrio.
- SI es un charco ENTONCES orilla irregular y asimétrica; reflejo invertido y más débil que el objeto real; si hay ondas, rompe el reflejo en bandas cortas.
- SI dudas de la intensidad ENTONCES el reflejo siempre va más débil que el objeto real, salvo en un espejo limpio. [DECISIÓN DE DISEÑO]

## Errores comunes

- Reflejo que se sale del marco del espejo o de la orilla del charco.
- Reflejo con la misma fuerza de línea que el objeto real en una ventana: el vidrio parece un hueco.
- Reflejo copiado del objeto tal como se ve, sin recalcularlo desde el ángulo de la cámara.
- Charco con orilla perfectamente redonda o simétrica.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Samuel J. Ling, Jeff Sanny y William Moebs, *University Physics*, vol. 3, OpenStax, §2.1 «Images Formed by Plane Mirrors». https://openstax.org/books/university-physics-volume-3/pages/2-1-images-formed-by-plane-mirrors | La imagen queda a la misma distancia detrás del espejo | Confirmada el 2026-12-04 (no revisé las pp. 10 y 52–53 del PDF) |
| mocha, *背景作画 改訂版 ゼロから学ぶプロの技*, KADOKAWA, 2021, ISBN 978-4-04-605361-9, pp. 30–31 | Intensidad del reflejo según material y ángulo | Libro confirmado el 2026-12-04 (editorial, 30-07-2021, 160 pp.); las páginas y el contenido son solo del bucle |
| 水井はるか, «How to Draw Water Surfaces for Backgrounds», pasos 1, 2 y 4. https://tips.clip-studio.com/en-us/articles/11217 | Charco de orilla irregular con reflejo invertido y apagado | Confirmada el 2026-12-04 (el texto no dice "recortado por la orilla"; se entiende porque el reflejo va dentro del charco) |
| クリスタ店, «How to Draw Translucent Objects, Glow, and Light», «Reflection». https://tips.clip-studio.com/en-us/articles/3416 | Reflejo de ventana transparente y recortado | Confirmada el 2026-12-04 |

## Pendiente de verificar

- Comparar con trazos humanos de los mismos tres encuadres: **NO EJECUTADO**.
- Las fuentes trabajan con color y capas; la versión solo en línea es decisión del estudio.
