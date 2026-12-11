---
id: linea.grosor_y_puntas
titulo: Grosor que sigue el volumen y puntas afinadas
tipo: regla
etapa: douga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - parte_de: linea.de_computadora
  - se_verifica_con: linea.contra_humanos
  - se_relaciona_con: linea.cantos_redondeados
  - se_relaciona_con: linea.sombra_douga
  - se_relaciona_con: cabeza.imperfecciones
etiquetas: [grosor, peso_de_linea, 線の強弱, 入り抜き, puntas, luz, sombra, contacto, contorno, detalle, linea_v2]
fuentes: [Proko How to Draw with Line Weight, Jose Fernandez Art Rocket 163108 paso 7, 黃碇鈞 TIPS 5179, CELSYS manual p. 10, DeCarlo et al. 2003, OpenSketch, pruebas T36 T41 T43 T70]
---

# Grosor que sigue el volumen y puntas afinadas

Una línea limpia "de persona" cambia de grosor: **más gruesa** en el contorno, en el lado de la sombra y donde dos cosas se tocan; **más fina** en los detalles y en el lado de la luz; y **se afina en las puntas**. Esta ficha junta las fuentes que dejó el bucle (T36 y T41) y los números de la línea v2 y de la propuesta T70. Es la etapa de **douga**, sin color.

## Jerarquía: el contorno pesa más que el detalle

- **Fuente confirmada.** Stan Prokopenko, *How to Draw with Line Weight*, sección «Emphasize Shape»: un contorno grueso hace resaltar la forma; dentro va una línea media y los detalles más pequeños llevan la más fina.
- **Fuente confirmada.** Jose Fernandez (dibujante de cómic y de storyboard para animación), «Hints on How to Improve your Line Art and Line Quality», Art Rocket, paso 7: engrosa las líneas del personaje principal para que resalte y se separe del resto.
- [DECISIÓN DE DISEÑO] En el lavabo (T36), el contorno lleva más peso que una junta y las líneas pequeñas van más finas. Ruta: `investigacion/14_trazo_natural/linea_limpia/fuentes.md`.
- [DECISIÓN DE DISEÑO] Pesos base de la línea v2 (unidades del entintador, antes de luz y puntas). Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/volumen/demostracion.py`, función `peso`:

| Pieza | Contorno | Detalle | Fuerza de la luz |
|---|---|---|---|
| Objetos en general | 1,77 | 1,04 | 0,30 |
| Refrigerador y fregadero | 2,25 | 1,12 | 0,32 |
| Taza (se escala con su tamaño en pantalla, × 0,42 a × 1,0 entre 35 y 310 px) | 3,10 | 1,60 | 0,42 |
| Paredes, piso y juntas del cuarto | 0,95 (todo cuenta como detalle) | 0,95 | 0,12 |

- [CÁLCULO] Con esos pesos, el contorno lleva entre **1,7 y 2,0 veces** el grosor del detalle.

## El grosor sigue la luz y el volumen

- **Fuente confirmada.** Prokopenko, sección «Light and Shadow»: normalmente la línea más gruesa va **del lado de la sombra**, el más lejano a la luz; del lado de la luz la línea puede ser **muy fina o desaparecer**, y eso da sensación de brillo.
- **Fuente confirmada.** Prokopenko, sección «Depth and Form»: las aristas y esquinas **más cercanas** al espectador van más gruesas y se aligeran al alejarse.
- [DECISIÓN DE DISEÑO] Línea v2 (T41): hay una **luz fija** en la escena. A lo largo de cada trazo, el ancho se multiplica por (1 − fuerza de la luz × lado), donde "lado" va de −1 a +1 según dónde cae ese punto de la pieza respecto a la luz. Con fuerza 0,30, un objeto cambia hasta un 30 % hacia cada lado. También cambia con el **tamaño del objeto en pantalla**: lo pequeño va más fino. Ruta: `herramientas/trazo_tinta_digital.py`, función `perfilar`.
- [MEDIDO] En la taza de T41, el grosor pasó de **1,03–2,21 px** (línea anterior) a **0,20–4,43 px** (línea v2). El mínimo es una punta afinada. Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/volumen/RESULTADO.md`.

## Más grosor donde las cosas se tocan o se tapan

- **Fuente confirmada.** Prokopenko, secciones «Unite or Separate Elements» y «Light and Shadow»: donde dos objetos se tocan, la luz casi no llega (oclusión ambiental); una línea más gruesa ahí los separa y a la vez los hace sentir juntos.
- **Fuente confirmada.** 黃碇鈞, «Creating Refined Line Art with a Mouse», CLIP STUDIO TIPS 5179, sección «Adjusting the Line Art»: afina las líneas en las puntas y las engrosa donde se cruzan los mechones, para que se entienda qué va delante.
- [DECISIÓN DE DISEÑO] En la recámara, los trazos que coinciden con la **huella de apoyo** de cada mueble se engrosan; las juntas de piso y pared van más finas. Ruta: `proyectos/02_trazo_natural/nivel_9_fondos/recamara/RESULTADO.md`.
- [MEDIDO] Recámara: 253 trazos de contacto visibles en 32 dibujos; el grosor máximo de cada uno quedó entre **2,41 y 2,78 px**. Misma ruta.

## Puntas afinadas (入り抜き, entrada y salida)

- **Fuente confirmada.** 黃碇鈞, TIPS 5179 (ver arriba): las líneas se afinan en las puntas.
- **Fuente del bucle (no la abrí).** CELSYS, manual de Clip Studio Paint, p. 10 del PDF, apartados de suavizado y entrada/salida (入り抜き): cómo afinar el comienzo y el final del trazo.
- Ya existe una regla de la biblioteca para la cabeza: entrada y salida al 40–60 % del grosor en el último 8–15 % del trazo ([[cabeza.imperfecciones]], sección 5).
- [DECISIÓN DE DISEÑO] Línea v2: en las **líneas de detalle abiertas**, la punta empieza al **28 %** del grosor y llega al grosor completo en 18 px o en el 28 % del largo del trazo (lo que sea menor). Los contornos de la línea v2 no llevan este afinado (solo el cambio de grosor que trae la presión de la mano). Ruta: `herramientas/trazo_tinta_digital.py`.
- [MEDIDO] En los cuatro arcos de detalle de la taza, las puntas quedaron al **29 % (entrada) y 28 % (salida)** del ancho central. En 3 246 trazos abiertos de tres diseñadores de OpenSketch, la **presión** de la pluma en las puntas fue el 10 % y el 14 % de la presión central. Presión y grosor no son lo mismo: la comparación solo dice que la dirección del afinado es la correcta. Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.

## La línea fina que sugiere el volumen

- **Fuente confirmada.** DeCarlo, Finkelstein, Rusinkiewicz y Santella, «Suggestive Contours for Conveying Shape», *ACM Transactions on Graphics* 22(3), 2003, pp. 848–855: además de la silueta, unas líneas sobre partes visibles de una superficie lisa ayudan a entender la forma; la silueta depende del punto de vista.
- [DECISIÓN DE DISEÑO] En la taza de T41, una **línea frontal fina y corta** sugiere dónde el labio cae hacia la pared. Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md`.

## Propuesta T70 (todavía no aprobada por el usuario)

Esta variante **no es regla**. Está en `herramientas/trazo_tinta_digital_v2.py` y el director pidió no aplicarla hasta que el usuario la vea.

- [DECISIÓN DE DISEÑO] Además de la luz, el ancho **ondula suavemente** a lo largo del trazo: ±26 % en contornos y ±16 % en detalles.
- [DECISIÓN DE DISEÑO] Los **contornos abiertos** también se afinan: empiezan al 69 % y terminan al 59 % del grosor, en el primer 13 % y el último 14 % del trazo. No se afinan las juntas de apoyo ni los trazos cortados por algo que tapa.
- [DECISIÓN DE DISEÑO] En los cuartos, se **omiten** algunas líneas de detalle cortas y lejanas (3 de cada 4 que cumplen la condición).
- [MEDIDO] Resultado contra 30 dibujos de diseñadores (OpenSketch). Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/contra_humanos/RESULTADO.md`.

| Medida | Humanos (mediana e intervalo central) | Línea v2 vigente | Propuesta T70 |
|---|---:|---:|---:|
| Variación del grosor en el centro del trazo | 0,276 (0,130–0,443) | 0,165 | 0,294 |
| Punta de entrada respecto al centro | 0,890 (0,743–1,025) | 0,944 | 0,918 |
| Punta de salida respecto al centro | 0,882 (0,380–1,010) | 0,936 | 0,877 |

- [MEDIDO] En la sala, la propuesta quitó 9 guías secundarias del fondo (2,0 % del detalle lejano); las arrugas del sofá siguieron visibles. Misma ruta.

## Para el agente

- SI dibujas un objeto ENTONCES el contorno va entre 1,7 y 2,0 veces más grueso que sus detalles. [DECISIÓN DE DISEÑO]
- SI la escena tiene una luz fija ENTONCES la línea se adelgaza del lado de la luz y se engrosa del lado de la sombra, con la misma luz para todos los objetos.
- SI un objeto se apoya en otro o en el piso ENTONCES engrosa el trazo de la huella de apoyo y deja las juntas del piso más finas.
- SI una línea pasa por delante de otra ENTONCES engrósala un poco en el cruce para que se lea cuál va delante.
- SI la línea de detalle es abierta ENTONCES afina sus puntas (en la línea v2, hasta el 28 %).
- SI un objeto es pequeño en pantalla ENTONCES baja su grosor; no uses el mismo grosor para una taza lejana que para una cercana.
- SI quieres usar la ondulación, el afinado de contornos o la omisión de detalle de T70 ENTONCES pide aprobación: es propuesta.

## Errores comunes

- Contorno y detalle con el mismo grosor.
- Luz incoherente: un objeto engrosado a la izquierda y el de al lado a la derecha.
- Puntas cortadas de golpe en líneas de detalle.
- Afinar tanto una punta que la línea desaparece y deja un hueco en un contorno que debía ser cerrado.
- Engrosar todo el contorno de un mueble en vez de solo la zona de contacto.
- Comparar la presión de los diseñadores con nuestro grosor como si fueran la misma cosa.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Stan Prokopenko, *How to Draw with Line Weight*, «Emphasize Shape», «Unite or Separate Elements», «Depth and Form», «Light and Shadow». https://www.proko.com/course-lesson/how-to-draw-with-line-weight | Jerarquía, lado de sombra más grueso, lado de luz fino, contacto más grueso, lo cercano más grueso | Confirmada el 2026-12-04. Nota: el bucle atribuía lo del solape a «Depth and Form»; en la lección está en «Unite or Separate Elements» y «Light and Shadow». No vi la demostración en video (22:27) |
| Jose Fernandez, «Hints on How to Improve your Line Art and Line Quality», Art Rocket, paso 7. https://www.clipstudio.net/how-to-draw/archives/163108 | El peso de la línea separa y hace resaltar lo principal | Confirmada el 2026-12-04 |
| 黃碇鈞, «Graphic Tool Application: Creating Refined Line Art with a Mouse», «Adjusting the Line Art». https://tips.clip-studio.com/en-us/articles/5179 | Puntas afinadas; más grosor en los cruces | Confirmada el 2026-12-04 |
| CELSYS, manual de Clip Studio Paint, p. 10 del PDF. https://vd.clipstudio.net/clipcontent/paint/manual/CSP_toolguide.pdf#page=10 | Entrada y salida del trazo (入り抜き) | Solo del bucle |
| DeCarlo, Finkelstein, Rusinkiewicz y Santella, *ACM TOG* 22(3), 2003, pp. 848–855. DOI 10.1145/882262.882354 | Líneas interiores que aclaran la forma; la silueta depende de la vista | Confirmada el 2026-12-04 (datos y resumen por Crossref y la página del proyecto en Princeton; el bucle cita pp. 848–850, dentro del artículo) |
| Gryaditskaya et al., *OpenSketch*, 2019. https://repo-sam.inria.fr/d3/OpenSketch/ | Referencia humana de puntas y grosor | Licencia CC0 confirmada el 2026-12-04 (TU Delft); ver [[linea.contra_humanos]] |

## Pendiente de verificar

- Cuánto varía el grosor en un dōga de anime real: [SIN VERIFICAR]. Los pesos de la tabla son decisiones nuestras.
- Si los contornos (no solo los detalles) deben afinarse en la línea final: es parte de la propuesta T70, sin aprobar.
- Examen de naturalidad de la línea final con trazos humanos del mismo tipo: **NO EJECUTADO**.
