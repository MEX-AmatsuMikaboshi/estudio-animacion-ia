# Mesita de terraza con faldón alto

Sale de la mesa que reconstruimos en 3D a partir de un fondo de *Porco Rosso* (imagen G1129 de la galería oficial de libre uso de Ghibli, ghibli.jp/gallery). Se toman solo las medidas del objeto; el modelo y el dibujo son nuestros y no llevan píxeles de la imagen. [Reconstrucción G1129](../../estudio_referencias/reconstruccion_v1/G1129/RESULTADO.md) · [Índice de la reconstrucción](../../estudio_referencias/reconstruccion_v1/README.md)

## Medidas

- **[MEDIDO en la reconstrucción]**
  - Tablero de **644 mm** de ancho y **44 mm** de grueso, que sobresale **65 mm** a cada lado de las patas.
  - Faldón de **116 mm** de alto, 0.16 del alto de la mesa.
  - Patas de **57 mm** las de cerca y **514 mm** de ancho por fuera entre patas.
- **[SUPUESTO]**
  - Tablero a **720 mm** del piso, porque la escala no sale de una sola imagen.
  - **Mesa cuadrada** (644 × 644 mm). El dibujo no deja medir el fondo: las patas de atrás están dibujadas con trampa.
- **[DECISIÓN DE DISEÑO]**
  - Las cuatro patas son iguales y rectas, de 57 mm arriba y 0.77 de eso en el piso (44 mm).
  - **No se copia la trampa del dibujo.** En la imagen, las patas de atrás están 56 px más abajo, más juntas y más delgadas de lo que da la perspectiva. Eso es un truco para que la mesa se vea asentada en esa sola toma; en un modelo que gira tiene que ser simétrico.
  - Faldón metido 12 mm respecto a la cara de las patas, de 22 mm de grueso.

## Cómo se construye

1. Cuatro patas que adelgazan hacia el piso.
2. Faldón alto en los cuatro lados, metido en las patas. El de enfrente lleva dos vetas.
3. Tablero grueso de madera con vetas, con cantos redondeados (línea digital v2).

## Contra las mesas que ya teníamos

- La [mesa de comedor](../mesa/ficha.md) mide 1250 × 750 mm, no tiene faldón y es mucho más larga que alta.
- La [mesa de centro](../mesa_centro/ficha.md) es baja (450 mm).
- Esta es una mesita casi tan ancha como alta (644 contra 720 mm), con faldón alto y tablero grueso: la mesa auxiliar de playa o de terraza que el catálogo no tenía.

## Cámara y comprobación

- La hoja tiene 24 vistas: alturas de 8°, 20° y 40°, en pasos de 45°. A 8° el ojo queda a 711 mm, entre la cara de arriba y la de abajo del tablero: no se ve ninguna de las dos, como en el dibujo de referencia.
- La vuelta gira una vez completa a 40°, en pasos de 22.5°.
- [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta](vuelta.mp4) · [Resultado](RESULTADO.md) · [Constructor](../referencias_estudiadas.py)

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/mesa_terraza/guion.json
```
