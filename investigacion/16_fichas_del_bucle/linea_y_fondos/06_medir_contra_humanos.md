---
id: linea.contra_humanos
titulo: Cómo medir nuestra línea contra dibujos humanos (y sus límites)
tipo: procedimiento
etapa: transversal
roles: [revisor, director]
nivel: avanzado
estado: borrador
relaciones:
  - se_relaciona_con: linea.de_computadora
  - se_relaciona_con: linea.grosor_y_puntas
  - se_relaciona_con: linea.esquinas
  - se_relaciona_con: esquema.calidad
etiquetas: [medicion, comparacion, humano, OpenSketch, grosor, puntas, esquinas, densidad, detalle_lejano, juez, naturalidad, limites, CC0]
fuentes: [OpenSketch Gryaditskaya et al. 2019 ACM TOG 38(6), registro TU Delft CC0, pruebas T11 T23 T41 T70 T77, catálogo de objetos]
---

# Cómo medir nuestra línea contra dibujos humanos (y sus límites)

El usuario pide **comparar siempre con dibujos humanos** antes de decir que algo mejoró. Esta ficha explica cómo lo hizo el bucle en T70 (y antes en T11, T23 y T41), qué números salieron y, sobre todo, **qué no dicen esos números**. La referencia humana es OpenSketch, un conjunto de bocetos de **diseñadores industriales**, no de fondistas ni de dibujantes de anime.

## Por qué medir

- El director lo pidió así: "el usuario pide comparar siempre con dibujos humanos" (`proyectos/02_trazo_natural/bucle/INDICACIONES_DEL_DIRECTOR.md`, vuelta 55).
- Sin medir, "se ve más humano" es solo una opinión. Medir no reemplaza al usuario: le da datos para decidir.

## La referencia: OpenSketch

- **Fuente confirmada.** Gryaditskaya, Sypesteyn, Hoftijzer, Pont, Durand y Bousseau, «OpenSketch: a richly-annotated dataset of product design sketches», *ACM Transactions on Graphics* 38(6), 2019, DOI 10.1145/3355089.3356533. El registro de TU Delft dice en el resumen que el conjunto se distribuye con licencia **Creative Commons CC0**.
- Según la nota local de descarga: bocetos de producto en tableta de **6 diseñadores profesionales y 9 estudiantes**, 12 objetos; cada trazo guarda sus puntos con **x, y, presión y tiempo**, y cada boceto tiene una versión de **concepto** y otra de **presentación**. Ruta: `proyectos/02_trazo_natural/datos/opensketch/LEEME.md`.
- Ojo: esa nota local y el `RESULTADO.md` de T23 todavía dicen que la licencia está [SIN VERIFICAR]. T70 ya la verificó y yo la confirmé el 2026-12-04.
- [DECISIÓN DE DISEÑO] T70 usó **30 dibujos de presentación**: los seis profesionales, cada uno con casa, ratón, botella de champú, tubos y waflera. Ruta: `nivel_8_linea_limpia/contra_humanos/referencias.json`.

## Qué se mide y cómo (método de T70)

Todo se mide **igual** en los dibujos humanos y en los nuestros, sobre la imagen PNG. Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/contra_humanos/RESULTADO.md`.

| Medida | Cómo se saca |
|---|---|
| **Grosor y su variación** | Se suma la oscuridad de lado a lado del trazo en una ventana de 8 px. Se excluyen cruces y líneas muy juntas. La referencia es el grosor del centro del trazo |
| **Puntas** | El mismo grosor, medido cerca del inicio y del final, dividido entre el del centro |
| **Esquinas** | Dos extremos de contorno que se encuentran con suficiente ángulo. Se cuenta si una punta se pasa del cruce o se queda corta, y la distancia entre las dos puntas (medidor de T11) |
| **Densidad** | Largo total de línea descriptiva dividido entre el lado mayor del dibujo, también por zonas en una cuadrícula de 3 × 3. Se excluyen construcción, ejes, líneas ocultas y rayado |
| **Detalle lejano** | Cuánta línea de detalle del boceto sobrevive en el dibujo de presentación, de cerca y de lejos |

## Lo que salió (T70 y T77)

[MEDIDO] Medianas; entre paréntesis, la mitad central de la muestra humana. Rutas: `contra_humanos/RESULTADO.md` y `contra_humanos/esquinas/RESULTADO.md`.

| Medida | OpenSketch | Línea v2 vigente | T70 (propuesta) | T77 (propuesta) |
|---|---:|---:|---:|---:|
| Variación del grosor en el centro | 0,276 (0,130–0,443) | 0,165 | 0,294 | — |
| Punta de entrada / centro | 0,890 (0,743–1,025) | 0,944 | 0,918 | — |
| Punta de salida / centro | 0,882 (0,380–1,010) | 0,936 | 0,877 | — |
| Esquinas con punta pasada | 62 % | 35 % | 33 % | 56 % |
| Esquinas con punta corta | 69 % | 59 % | 67 % | 67 % |
| Distancia entre puntas (del lado mayor) | 0,649 % | 0,150 % | 0,185 % | 0,364 % |
| Largo de línea / lado mayor | 15,02 (9,64–20,49) | 8,24 | 8,22 | — |

- [MEDIDO] Lo que más se alejaba de lo humano era la **variación del grosor** y la **distancia entre puntas en las esquinas**. La densidad baja no es grave: los dibujos humanos van de 5,14 a 61,60, y la taza (5,45), la silla (8,22) y la sala (15,69) caen dentro.
- [MEDIDO] Los diseñadores **omiten mucho detalle** al pasar del boceto a la presentación: entre el 81,1 % y el 100 % del detalle cercano en siete dibujos, y entre el 15,8 % y el 100 % del lejano en ocho.

## Tres maneras de medir "la punta" (no mezclarlas)

| Qué se midió | Valor humano | Dónde |
|---|---|---|
| **Presión** de la pluma al empezar y terminar un trazo abierto, respecto al centro | 10 % y 14 % (3 246 trazos de tres profesionales) | `nivel_8_linea_limpia/volumen/RESULTADO.md` (T41) |
| **Presión** en las puntas que llegan a una esquina | 52 % y 59 % (1 676 puntas) | `nivel_4_3d/uniones/RESULTADO.md` (T11) |
| **Grosor** visible en el PNG, cerca de la punta | 0,890 y 0,882 | `nivel_8_linea_limpia/contra_humanos/RESULTADO.md` (T70) |

- Son tres cosas distintas. La presión es lo que hace la mano; el grosor es cómo se ve la tinta. [SIN VERIFICAR] Cómo convierte OpenSketch la presión en grosor en sus PNG: no lo comprobé. Por eso la diferencia entre 10 % y 89 % **no es una contradicción**: miden cosas diferentes en lugares diferentes.

## Los límites de esta comparación

1. **Otro oficio.** OpenSketch reúne **diseñadores industriales** dibujando productos en perspectiva. No son fondistas ni dibujantes de dōga de anime. El bucle lo anotó como límite a pedido del director (`contra_humanos/RESULTADO.md`).
2. **Boceto de presentación, no línea final.** Los dibujos humanos son bocetos pulidos, no una línea limpia de anime lista para pintar. Por ejemplo, el dōga pide líneas cerradas para el color (ver [[linea.esquinas]]).
3. **Mucha diferencia entre personas.** [MEDIDO] Los profesionales 1–3 y 4–6 dan números muy distintos: largo de línea 10,2 contra 20,5; punta de salida 0,71 contra 0,93; distancia entre puntas 0,82 % contra 0,55 %. La "mediana humana" mezcla estilos. Ruta: `contra_humanos/esquinas/medidas.json` (`muestra_primera_mitad`, `muestra_segunda_mitad`).
4. **Muestra nuestra pequeña.** Solo **tres vistas fijas** (taza, silla, sala) y **18 esquinas**, contra 172 humanas.
5. **El medidor se puede equivocar.** Puede juntar dos trazos distintos cuando están muy cerca; las esquinas son solo las que el programa logró detectar.
6. **No hay lectura humana.** Nadie (ninguna persona) ha hecho una prueba a ciegas de "¿cuál dibujó una persona?". El examen de naturalidad de la línea final quedó **NO EJECUTADO** en T36 y T41, y T70 no lo incluye.

## Otras medidas que ya existen (y qué miden de verdad)

- **Índice de naturalidad** (catálogo): mide el **movimiento y los tiempos** de la mano al dibujar, no cómo se ve la tinta. [MEDIDO] Los objetos del catálogo sacaron de 79,9 a 86,5 sobre 100; el control humano de OpenSketch, 86,3. Ruta: `proyectos/02_trazo_natural/catalogo_objetos/INDICE.md`.
- **Juez de diagnóstico**: un clasificador que intenta separar trazos nuestros de humanos. [MEDIDO] En el lavabo etiquetó como humano el boceto en el 12,3 % de 470 pares y la tinta en el 37,0 %. Es diagnóstico, no examen. Ruta: `nivel_8_linea_limpia/lavabo/pulido/RESULTADO.md`.
- **Lectura a ciegas con Quick, Draw!** (taza): la hizo Codex, no una persona; acertó 10 de 24 en curvas sueltas de grosor uniforme. Ruta: `catalogo_objetos/taza/RESULTADO.md`.

## Para el agente

- SI vas a decir que la línea "se parece más a la humana" ENTONCES corre el medidor de T70 (`contra_humanos/medir.py`) sobre los mismos 30 dibujos y reporta la tabla completa, no un solo número.
- SI un valor nuestro cae dentro de la mitad central humana ENTONCES dilo así ("dentro del rango"), no "igual a lo humano".
- SI comparas puntas ENTONCES no mezcles presión con grosor.
- SI la referencia es OpenSketch ENTONCES escribe siempre el límite: diseñadores industriales, bocetos de presentación.
- SI el resultado es bueno en números ENTONCES igual enséñale la lámina al usuario: él decide.
- SI encuentras una referencia de anime con licencia libre y datos de trazo ENTONCES propónla al director antes de usarla.
- SI una nota local dice que la licencia de OpenSketch está [SIN VERIFICAR] ENTONCES ya está confirmada como CC0 (TU Delft); avisa para que se actualice.

## Errores comunes

- Tomar la mediana humana como meta exacta y "afinar hasta igualarla".
- Comparar presión de tableta con grosor de tinta.
- Medir solo los dibujos que salieron bien.
- Llamar "lectura humana" a una lectura hecha por gemma4, Codex o el juez.
- Olvidar que la muestra humana mezcla seis estilos muy distintos.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Gryaditskaya et al., «OpenSketch: a richly-annotated dataset of product design sketches», *ACM TOG* 38(6), 2019. DOI 10.1145/3355089.3356533 | Referencia humana de trazos con presión y tiempo | Datos bibliográficos confirmados el 2026-12-04 (Crossref). No pude abrir el PDF del artículo (más de 10 MB): no confirmé la sección 5 que cita el bucle |
| TU Delft Repository, registro de OpenSketch. https://repository.tudelft.nl/record/uuid%3A5121447e-588c-4d59-855f-ce9095659e9e | Licencia CC0 | Confirmada el 2026-12-04 |
| Página de OpenSketch. https://repo-sam.inria.fr/d3/OpenSketch/ | Autores, descargas | Abierta el 2026-12-04 (la página no dice la licencia; el resumen de TU Delft sí) |
| Google Creative Lab, *Quick, Draw!* https://github.com/googlecreativelab/quickdraw-dataset | Curvas para la lectura a ciegas de la taza | Solo del bucle |

## Pendiente de verificar

- Una **referencia humana de anime** (dōga o fondos) con licencia libre y, si se puede, con datos de trazo: [SIN VERIFICAR] que exista.
- Prueba a ciegas con personas: **NO EJECUTADA**.
- Cómo pasa OpenSketch de presión a grosor en sus PNG.
