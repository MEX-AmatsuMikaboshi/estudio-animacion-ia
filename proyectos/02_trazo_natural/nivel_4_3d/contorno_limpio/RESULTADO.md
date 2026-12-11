# T23 · Contornos de la taza, el balón y el libro

En 72 vistas con las mismas cámaras y semillas, la opción de contorno limpio redujo de 312 a 208 los repasos y de 34 771 a 23 696 los píxeles oscuros a más de 2 px de una guía. La proporción de cortes con doble borde aislado pasó de 5,67 % a 3,82 %. La medida de naturalidad subió de 81,1 a 83,5 sobre 100. [MEDIDO] [Hoja antes y después](antes_y_despues.png) · [Datos por vista](comparacion.json).

## La referencia humana

En 214 bocetos de 15 personas, 8 946 de 20 159 trazos de contorno (44,4 %) se clasificaron como repasos con una tolerancia del 0,5 % del tamaño del boceto. La distancia mediana fue el 0,141 % del tamaño del boceto. Entre los profesionales, en los bocetos de presentación, fueron 2 835 de 6 567 (43,2 %), con una separación mediana del 0,137 % y un intervalo del 0,090 al 0,205 % para la mitad central. El tramo repasado cubría típicamente el 72 % del trazo anterior. [MEDIDO] [Mediciones por grupo y por tolerancia](opensketch_repasos.json) · [OpenSketch, Gryaditskaya et al., SIGGRAPH Asia 2019](https://repo-sam.inria.fr/d3/OpenSketch/).

La detección usa proximidad y dirección a lo largo del arco de cada trazo. Puede clasificar como repaso dos aristas casi coincidentes. Es una estimación de solapamiento, con los umbrales fijados en el [criterio](criterio.md). Los datos se usaron para medir. Los autores publicaron el conjunto OpenSketch con licencia CC0. [Ficha de TU Delft](https://repository.tudelft.nl/record/uuid:5121447e-588c-4d59-855f-ce9095659e9e).

## Antes y después

Cada objeto se midió en ocho giros y tres alturas. La mano v15 c3 dibujó en CPU. Las cifras de tinta corresponden a los contornos y aristas visibles, excluyendo las costuras del balón y los adornos del libro. Los dobles aislados se cuentan en los cortes alejados de otras aristas previstas. [MEDIDO]

| Objeto | Píxeles oscuros a más de 2 px | Cortes con doble aislado | Repasos | Naturalidad / 100 |
|---|---:|---:|---:|---:|
| Taza | 12 007 → 8 965 | 2,91 % → 0,99 % | 70 → 58 | 80,5 → 81,8 |
| Balón | 8 640 → 5 688 | 1,70 % → 1,22 % | 72 → 48 | 73,5 → 74,7 |
| Libro | 14 124 → 9 043 | 13,34 % → 10,16 % | 170 → 102 | 82,3 → 83,7 |
| Total | 34 771 → 23 696 | 5,67 % → 3,82 % | 312 → 208 | 81,1 → 83,5 |

Los cortes sin tinta cerca de la guía pasaron del 0,17 % al 0,21 %. El mayor error medio de forma en la hoja fue 0,369 % en ambos casos. La naturalidad es la medida de los trazos de contorno frente al grupo de control de T15 y refleja sus movimientos y tiempos. Juez y revisión externa NO EJECUTADOS en T23. [MEDIDO]

En la hoja vi menos manchas en la unión del asa y el cuerpo de la taza. El balón conserva una ligera irregularidad y algunos empalmes en la silueta. En el libro se separan mejor las tapas del bloque de páginas, con dobles residuales cerca de sus uniones.

## Qué ajusta el planeador

El planeador conserva los tramos y reduce a 2 px el traslape de cada empalme. En los tramos largos y aislados, usa la distancia y la longitud de los repasos de OpenSketch. [DECISIÓN DE DISEÑO] Para tinta final, limité los repasos al 8 % de los trazos base por vista y usé un 55 % de la presión original. Cuando dos aristas previstas quedan casi paralelas y cerca, reduzco el desvío de la mano localmente para que se lean como líneas separadas. La opción está en `herramientas/trazo_director_contorno.py` y admite escenas 3D del director v2.

La alternativa sin tope hizo 1 572 repasos. Dejó 29 324 píxeles oscuros alejados de la guía, 3,92 % de dobles aislados y 83,4 de naturalidad. La opción con tope dejó menos tinta fuera de la guía y conservó la medida de naturalidad. [MEDIDO] [Comparación de la alternativa](comparacion_sin_tope.json).

## Vueltas

| Objeto | Video | Dibujos y controles |
|---|---|---|
| Taza | [MP4](taza/vuelta.mp4) · [GIF](taza/vuelta.gif) | [Tira](taza/tira.png) · [Datos por cuadro](taza/vuelta.json) |
| Balón | [MP4](balon/vuelta.mp4) · [GIF](balon/vuelta.gif) | [Tira](balon/tira.png) · [Datos por cuadro](balon/vuelta.json) |
| Libro | [MP4](libro/vuelta.mp4) · [GIF](libro/vuelta.gif) | [Tira](libro/tira.png) · [Datos por cuadro](libro/vuelta.json) |

Las tres vueltas reúnen 570 vistas y 4 362 297 comprobaciones de visibilidad sin desacuerdos. El peor error medio de forma fue 0,4965 % y la diferencia máxima al volver a la misma cámara fue 3,94 × 10⁻¹⁴ % del tamaño del objeto, redondeada hacia arriba. Cada MP4 tiene 232 cuadros a 12 por segundo y cada GIF dura 19,33 s. En las tiras se ve el asa ocultarse, las costuras cambiar de lado y la portada y el lomo alternarse según la cámara. [MEDIDO]

## Cómo repetirlo

Desde la raíz del estudio, cada comando regenera sus archivos.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/contorno_limpio/medir_repasos.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/contorno_limpio/comparar.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/contorno_limpio/comparar.py --videos
```

La opción `--sin-tope` regenera la comparación de la alternativa. La opción `--videos --objeto taza` permite regenerar solo una de las vueltas. Los nombres son `taza`, `balon` y `libro`.
