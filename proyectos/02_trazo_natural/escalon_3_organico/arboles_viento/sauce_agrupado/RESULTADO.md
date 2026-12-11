# T85 · El sauce con las hojas agrupadas

Agrupar las hojas aumentó la participación de la mano del **35,9 % al 98,7 % de los trazos del sauce** [MEDIDO]. En la lámina se distinguen las caídas de las ramillas como grupos, con bordes abiertos, puntas finas y huecos de distinto ancho. La versión original muestra más hojas individuales. Al ampliar la nueva, algunos grupos todavía se ven largos y paralelos. [Lámina con detalle a tamaño doble](lamina.png) · [Video comparativo](sauce_misma_rafaga.mp4) · [Tira de ocho instantes](tira.png).

## Qué se probó

[DECISIÓN DE DISEÑO] Conservé la tinta del tronco, de las ramas y de las 24 ramillas de T81. Cambié las guías de las hojas por bordes abiertos de distinta longitud y recuperé algunas puntas sueltas como detalle. La mano v15 c3 y la tinta v2 se usaron en CPU. Ambas versiones llevan el viento de T81, con la misma cámara y el mismo tiempo. La lámina muestra el dibujo de los 1,58 s. [Resultado de T81](../RESULTADO.md) · [Generador](generar.py).

## Comprobaciones

**Participación de la mano APROBADA.** [MEDIDO] La cantidad de trazos hechos por la mano también aumentó en números absolutos. Además del recuento total, se contaron las guías que reciben al menos un gesto de la mano en la tinta. En esa segunda medida, los repasos se excluyen porque el entintador usa el gesto de base.

| Medida | Hojas sueltas | Hojas agrupadas |
| --- | ---: | ---: |
| Trazos hechos por la mano en el árbol | 214 de 596 (35,9 %) | 546 de 553 (98,7 %) |
| Trazos hechos por la mano en el follaje | 46 de 422 (10,9 %) | 378 de 379 (99,7 %) |
| Guías del follaje con gesto de la mano en la tinta | 41 de 408 | 286 de 287 |

**Movimiento APROBADO.** [MEDIDO] En 193 instantes, las raíces se quedaron en su sitio y el follaje mantuvo al menos 54,8 píxeles de distancia del suelo en la versión original y 55,8 en la agrupada. La punta de ramilla de mayor recorrido se apartó 67,8 píxeles en horizontal en ambas versiones. Los paneles del inicio y del final son idénticos. En la tira, entre 1,58 s y 1,92 s, se distingue el arrastre de las puntas bajas hacia la derecha en ambas versiones.

**Exportación APROBADA.** [MEDIDO] El video en gris dura 4,08 s y contiene 98 cuadros a 24 cuadros por segundo en 1280 × 792. Se verificaron los 49 pares de cuadros y el croma neutro. [Datos completos de la prueba](medidas.json).

**Naturalidad frente a dibujos humanos NO EJECUTADA como prueba a ciegas.** La litografía de Burgess muestra mechones de densidad muy distinta, con claros que dejan ver trozos de rama. En esta propuesta ya aparecen esas interrupciones. La parte alta del dibujo sigue más despejada y ordenada que en Burgess. El aumento de participación de la mano mide cuánta tinta usa su gesto. La preferencia visual queda para revisión del usuario. [Henry William Burgess, *Weeping willow*, 1827, Biblioteca Pública de Nueva York](https://old-digitalcollections.nypl.org/items/510d47dc-9c7d-a3d9-e040-e00a18064a99).

## Fuentes

- World Flora Online describe ramillas finas que cuelgan y hojas estrechas terminadas en punta para *Salix babylonica*. [Descripción de la especie](https://www.worldfloraonline.org/taxon/wfo-0000930856).
- George Barnard, *Handbook of Foliage and Foreground Drawing*, p. 32. Recomienda variar el rumbo de las ramas del sauce y reducir el follaje a medida que baja. Se aplicó como criterio de dibujo en los bordes de los grupos. [Página digitalizada del libro en dominio público](https://upload.wikimedia.org/wikipedia/commons/e/e7/Handbook_of_foliage_and_foreground_drawing_%28IA_gri_33125010454409%29.pdf#page=92).
- La ráfaga y los retardos son los del ejercicio T81. [Fuentes del movimiento de T81](../FUENTES.md).

## Regeneración

Desde la raíz del estudio, en CPU

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/escalon_3_organico/arboles_viento/sauce_agrupado/generar.py
```
