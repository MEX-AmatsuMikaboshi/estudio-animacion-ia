# T26 · Florero, vaso y foco

El director acepta una pieza de revolución definida por una lista de radios y alturas. El florero y el vaso tienen pared y fondo. El foco tiene una cúpula cerrada y un casquillo con aros. Cada video empieza con la mano dibujando trazo por trazo. Luego la cámara completa una vuelta a la altura de los ojos, sube, da otra vuelta desde arriba y acaba casi encima. El contorno se mantiene durante las órbitas a altura fija por la simetría de los tres objetos.

| Objeto | Animación | Dibujos | Datos |
|---|---|---|---|
| Florero | [MP4](florero/vuelta.mp4) · [GIF](florero/vuelta.gif) | [24 vistas](florero/hoja_vistas.png) · [Tira](florero/tira.png) | [Guion](florero/guion.json) · [Vistas](florero/vistas.json) · [Cuadros](florero/vuelta.json) |
| Vaso | [MP4](vaso/vuelta.mp4) · [GIF](vaso/vuelta.gif) | [24 vistas](vaso/hoja_vistas.png) · [Tira](vaso/tira.png) | [Guion](vaso/guion.json) · [Vistas](vaso/vistas.json) · [Cuadros](vaso/vuelta.json) |
| Foco | [MP4](foco/vuelta.mp4) · [GIF](foco/vuelta.gif) | [24 vistas](foco/hoja_vistas.png) · [Tira](foco/tira.png) | [Guion](foco/guion.json) · [Vistas](foco/vistas.json) · [Cuadros](foco/vuelta.json) |

Los tres objetos a −20°, 0° y 55° se pueden comparar en la [hoja conjunta](hoja_vistas.png).

## Construcción y dibujo

[DECISIÓN DE DISEÑO] Cada perfil empieza en el eje a la altura de la base, recorre la cara exterior y acaba de nuevo en el eje. En los recipientes vuelve por dentro de la pared hasta el fondo. El alto y el diámetro se deducen del perfil. El director reconoce la base y la boca. El guion también permite señalar aros concretos con el índice de su punto en el perfil. Los perfiles de muestra y sus semillas quedan en [guiones.py](guiones.py).

[CÁLCULO] Girar cada tramo del perfil genera una superficie recta o cónica. El director encuentra los lados que quedan de canto a la cámara y los une con arcos donde cambia la cara que mira a la cámara. Para decidir qué queda firme, comprueba si el rayo de la cámara pasa por material antes de llegar al punto. El control independiente busca ese material con mínimos, máximos y bisección. Ambos usan un margen de profundidad de 0,1 % de la distancia a la muestra. El control de continuidad proyecta por separado discos sucesivos del perfil exterior y compara su perímetro con la tinta firme. [Geometría](../../../../herramientas/trazo_revolucion.py) · [Examen](examen.py) · [Criterio previo](criterio.md).

[DECISIÓN DE DISEÑO] La mano v15 c3 dibuja en CPU. Los trazos tapados quedan como construcción azul grisácea. Los firmes usan el tope de repasos de T23 y el afinado de uniones de T11, con presión relativa de entrada de 0,52. Cerca de las puntas, se reduce parte del desvío de la mano para conservar las uniones del contorno. [T23](../contorno_limpio/RESULTADO.md) · [T11](../uniones/RESULTADO.md).

## Comprobaciones

[MEDIDO] Las pruebas internas de forma, visibilidad, continuidad y vuelta quedaron **APROBADAS** para los tres objetos. Se compararon 72 vistas de hoja y 570 dibujos de cámara. Las medidas de forma son las peores entre los 214 dibujos de cada objeto. El porcentaje se calcula sobre el tamaño proyectado de la figura.

| Objeto | Peor error medio | Peor percentil 95 | Mayor desvío de un trazo base | Mayor distancia del perímetro a la tinta | Comparaciones de visibilidad |
|---|---:|---:|---:|---:|---:|
| Florero | 0,220 % | 0,818 % | 1,226 % | 4,00 px | 886 692 |
| Vaso | 0,202 % | 0,657 % | 1,280 % | 3,61 px | 923 473 |
| Foco | 0,259 % | 0,910 % | 1,277 % | 3,00 px | 639 396 |

[MEDIDO] Hubo **2 449 561 comprobaciones de visibilidad sin desacuerdos** sobre las guías. Antes de recortar la parte tapada, los 1 436 recorridos de silueta cerraron en 3D. Los seis retornos de cámara cerraron a 0 px con la misma imagen. Los tres MP4 se decodificaron completos, con 233 cuadros a 12 por segundo. Los GIF conservaron los 480 × 480 px y los 19,42 s. Se regeneraron nueve vistas representativas y coincidieron sus datos y sus píxeles.

[MEDIDO] El centro del fondo del vaso se ve por primera vez en el cuadro de cámara 177, a 66,97°. El del florero se ve en el 184, a 83,69°. En las tiras, el doble borde de la boca se abre al subir. En el vaso se distingue una parte del fondo antes de que salga su centro. Hacia la vista cenital, el casquillo del foco queda como aros tenues bajo la cúpula. En el florero, varias líneas de construcción se juntan cerca del fondo al mirar en escorzo.

Se reprodujo y corrigió un fallo que dejaba visible la cara trasera cuando un rayo horizontal coincidía con el límite entre dos franjas del perfil. Los controles dirigidos cubrieron ese caso, la vista axial y el fondo de un vaso. La mano aprendida hizo 28 138 de 33 211 trazos. El motor completó los demás con su respaldo sobre la guía, por ejemplo en fragmentos muy cortos. La visibilidad medida corresponde a puntos de guía. Juez de naturalidad y revisión externa **NO EJECUTADOS**. [Verificación](verificacion.txt).

## Cómo regenerarlo

Desde la raíz del estudio. Agregar `florero`, `vaso` o `foco` al comando regenera un solo objeto.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/revolucion/examen.py
```

Para dibujar un guion individual con el director v3, desde la misma carpeta raíz.

```powershell
python -B -I herramientas/trazo_director_v3.py dibujar proyectos/02_trazo_natural/nivel_4_3d/revolucion/florero/guion.json --salida proyectos/02_trazo_natural/nivel_4_3d/revolucion/florero/dibujo.png
```

[Registro de ejecución](corrida.txt).
