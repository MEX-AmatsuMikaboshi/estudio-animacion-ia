---
id: linea.esquinas
titulo: Remates de esquina - puntas que se pasan o se quedan cortas (PROPUESTA sin aprobar)
tipo: regla
etapa: douga
roles: [dibujante, revisor, director]
nivel: avanzado
estado: borrador
relaciones:
  - parte_de: linea.de_computadora
  - se_verifica_con: linea.contra_humanos
  - se_relaciona_con: linea.cantos_redondeados
  - se_relaciona_con: linea.grosor_y_puntas
etiquetas: [esquina, union, remate, extremo, sobrepasar, hueco, solape, overshoot, linea_cerrada, propuesta, T77, OpenSketch]
fuentes: [OpenSketch Gryaditskaya et al. 2019, NAFCA 5・6級動画注意事項 p. 1, Toon Boom Cleaning Animation, pruebas T11 T70 T77]
---

# Remates de esquina: puntas que se pasan o se quedan cortas

> **Propuesta, no regla.** Las esquinas de T77 (y la línea ajustada de T70 de la que parten) **esperan la aprobación del usuario**. El director pidió no aplicarlas a lugares ni a cortos. Mientras tanto, la línea vigente es la línea v2.

Cuando dos líneas se encuentran en una esquina, una persona casi nunca las junta exactas en el mismo punto: una punta **se pasa un poco** del cruce o **se queda un poco corta**. Una máquina las junta perfecto, y eso se nota. Esta ficha resume cuánto lo hacen los diseñadores de OpenSketch, cuánto lo hacía nuestra línea y qué propuso el bucle.

## Qué es un remate de esquina

- Un **remate** es cómo termina la punta de una línea donde se encuentra con otra.
- **Se pasa** (sobrepasa, *overshoot*): la punta cruza un poco más allá del punto de encuentro.
- **Se queda corta** (hueco): la punta no llega al punto de encuentro.
- **Llega**: la punta toca justo el cruce.
- No es lo mismo que el **canto redondeado**, que es la forma 3D de la pieza ([[linea.cantos_redondeados]]). El remate es solo cómo se dibuja la esquina en el papel.

## Qué hacen los diseñadores (OpenSketch)

- [MEDIDO] En 72 bocetos de presentación de los seis profesionales de OpenSketch, el programa encontró 838 uniones con 1 676 puntas: **721 se pasaron, 721 se quedaron cortas y 234 llegaron** (a menos del 0,1 % del tamaño del dibujo). La separación mediana entre las dos puntas fue el **0,61 %** del tamaño del dibujo. Ruta: `proyectos/02_trazo_natural/nivel_4_3d/uniones/RESULTADO.md`.
- [MEDIDO] En esas uniones, la presión de la punta fue el **52 % al empezar y el 59 % al terminar** respecto al tramo interior del trazo. Misma ruta.
- [MEDIDO] En los 30 dibujos de presentación que usó T70 (seis profesionales, cinco objetos), de 172 esquinas: **62 %** con alguna punta pasada, **69 %** con alguna punta corta y **23 %** (39) con las dos puntas cortas. Distancia típica entre puntas: **0,649 %** del lado mayor del dibujo (intervalo central 0,326–0,963 %). Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/contra_humanos/esquinas/medidas.json`.
- Una misma esquina puede contar como pasada y como corta a la vez (una punta de cada tipo).

## Qué hacía nuestra línea

- [MEDIDO] Línea v2 vigente (taza, silla y sala): 17 esquinas; **35 %** con una punta pasada y **59 %** con una corta. Distancia típica entre puntas: **0,150 %**, unas cuatro veces menos que los humanos. Ruta: `nivel_8_linea_limpia/contra_humanos/RESULTADO.md`.
- [MEDIDO] Con la línea ajustada de T70 (propuesta): 18 esquinas, 33 % pasadas, 67 % cortas, distancia 0,185 %. Misma ruta.
- Lectura: nuestras esquinas **casi se tocan exactas** y casi nunca se pasan. Es una de las señales de línea "de computadora" ([[linea.de_computadora]]).

## La propuesta T77

- [DECISIÓN DE DISEÑO] Parte de la línea de T70 y cambia **13 extremos** de líneas que se encuentran en ángulo: un extremo puede **pasar un poco** del cruce y el otro **quedar cerca**. Ruta: `nivel_8_linea_limpia/contra_humanos/esquinas/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] **No se tocan** los extremos que coinciden con una **ocultación** (una pieza que tapa a otra) ni con un **apoyo** (una pata que toca el piso): conservan el tratamiento de T70, para que los objetos no parezcan flotar ni atravesarse.
- [DECISIÓN DE DISEÑO] La taza sirve de **control** de curvas: no tiene esquinas angulares y su dibujo quedó igual píxel por píxel.
- [MEDIDO] Resultados (mismo medidor que T70):

| Qué se midió | Diseñadores de OpenSketch | Antes (T70) | Después (T77) |
|---|---:|---:|---:|
| Esquinas con una punta pasada | 107 de 172 (62 %) | 6 de 18 (33 %) | 10 de 18 (56 %) |
| Esquinas con una punta corta | 119 de 172 (69 %) | 12 de 18 (67 %) | 12 de 18 (67 %) |
| Esquinas con las dos puntas cortas | 39 de 172 (23 %) | 3 de 18 | 3 de 18 |
| Distancia típica entre las dos puntas | 0,649 % | 0,185 % | 0,364 % |

- [MEDIDO] La distancia entró en la mitad central humana (0,326–0,963 %), aunque por debajo de su mediana. Cero desacuerdos en 284 273 comprobaciones de visibilidad.
- [MEDIDO, observación del bucle] En la ampliación se ve un remate pequeño en la pata trasera de la silla y en el borde de la alfombra. Una primera versión dejó demasiadas puntas cortas (14 de 17); acercar algunas al cruce la regresó a 12 de 18.
- [CÁLCULO] En una imagen de 1920 px de ancho, 0,364 % son unos **7 px** y 0,649 % unos **12 px**.

## El choque con el color (ojo antes de aplicarla)

- **Fuente confirmada.** NAFCA, p. 1: en el dōga hay que cuidar que **no falten líneas** (線抜け), para que acabado pueda pintar.
- **Fuente del bucle (no la pude abrir).** Toon Boom, *Cleaning Animation*: la capa de tinta digital se hace para obtener **zonas cerradas** que se puedan pintar.
- [CÁLCULO] Una esquina con **las dos puntas cortas** deja un hueco por donde se "sale" la pintura de relleno. Hoy no importa porque no hay color, pero **cuando llegue el color** esas esquinas necesitan cerrarse (por ejemplo, con una línea de cierre que no se imprime). [SIN VERIFICAR] cómo lo resuelven los estudios de anime en digital.
- Por eso la propuesta T77 **no aumentó** las esquinas con las dos puntas cortas (se quedaron en 3 de 18).

## Para el agente

- SI el usuario no ha aprobado T77 ENTONCES dibuja las esquinas con la línea v2 vigente y no apliques los remates.
- SI el usuario la aprueba ENTONCES aplica remates solo en esquinas angulares de contorno; deja intactos los extremos de ocultación y de apoyo.
- SI haces que una punta se pase ENTONCES que sea poco (del orden del 0,3–0,6 % del lado mayor del dibujo) y que la otra punta quede cerca del cruce.
- SI una esquina queda con las dos puntas cortas ENTONCES márcala: cuando haya color, ahí se escapa el relleno.
- SI el dibujo es una curva (labio de una taza, asa) ENTONCES no le pongas remates: es una línea continua.
- SI vas a reportar que las esquinas "parecen humanas" ENTONCES usa el medidor de T70 y recuerda que la muestra humana es de diseñadores industriales ([[linea.contra_humanos]]).

## Errores comunes

- Aplicar los remates a escenas o cortos sin aprobación del usuario.
- Dejar que una pata "se pase" del piso o que una pieza tapada asome por un remate: parece que atraviesa.
- Remates en todas las esquinas por igual, con la misma longitud: vuelve a verse mecánico.
- Huecos grandes en contornos que deben quedar cerrados para el color.
- Copiar el porcentaje humano exacto como meta: la muestra es pequeña y de otro oficio.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Gryaditskaya, Sypesteyn, Hoftijzer, Pont, Durand y Bousseau, *OpenSketch: A Richly-Annotated Dataset of Product Design Sketches*, SIGGRAPH Asia 2019, DOI 10.1145/3355089.3356533. https://repo-sam.inria.fr/d3/OpenSketch/ | Bocetos de presentación de 6 profesionales, medidos con nuestros programas | Licencia CC0 confirmada el 2026-12-04 en el resumen del registro de TU Delft. No pude abrir el PDF del artículo (pasa de 10 MB) |
| NAFCA, *5・6級動画注意事項*, p. 1. https://nafca.jp/wp-content/uploads/2024/08/%E4%BD%9C%E7%94%BB%E6%B3%A8%E6%84%8F%E4%BA%8B%E9%A0%850916.pdf | No dejar líneas abiertas para que acabado pueda pintar | Confirmada el 2026-12-04 (el bucle la citaba para las líneas de sombra; la uso aquí para el cierre de zonas) |
| Toon Boom, *Cleaning Animation*, lección T-HFND-006-010. https://learn.toonboom.com/modules/introduction-to-animation1/topic/cleaning-animation1 | Tinta digital con zonas cerradas para pintar | Solo del bucle (403) |

Resultados medidos: `proyectos/02_trazo_natural/nivel_4_3d/uniones/RESULTADO.md` (T11), `nivel_8_linea_limpia/contra_humanos/RESULTADO.md` (T70), `nivel_8_linea_limpia/contra_humanos/esquinas/RESULTADO.md` y `medidas.json` (T77).

## Pendiente de verificar

- **Aprobación del usuario** de T70 y T77.
- Ninguna fuente de **anime** dice cuánto se pasan o se quedan cortas las esquinas en un dōga limpio. La referencia son bocetos de presentación de diseño industrial, que no son línea final de anime: [SIN VERIFICAR] que el dōga haga lo mismo. De hecho, NAFCA pide líneas cerradas.
- Nuestra muestra es de solo **18 esquinas** en tres vistas fijas.
