# Segundo muestrario de materiales · T48

[Abrir la lámina de antes y después](muestrario_2.png). Cada fila usa la misma construcción y el mismo encuadre de ambos lados. La banqueta y la guarnición vienen de la escena de calle. El árbol es el piloto del escalón 3. El bote, la taza, el libro y la rueda usan las formas del catálogo.

| Material | Convención probada [DECISIÓN DE DISEÑO] | Qué se ve |
|---|---|---|
| Concreto | Agrupar marcas pequeñas e irregulares cerca de la junta y el canto. | Se distingue una superficie porosa en la banqueta y en la cara de la guarnición. Las marcas son discretas y también podrían sugerir otra piedra porosa. |
| Plástico | Dibujar pares de líneas afinadas para sugerir nervios moldeados. | Las líneas siguen el cuerpo cónico del bote y terminan antes del borde. |
| Cerámica | Concentrar dos brillos finos en un costado, siguiendo la pendiente de la taza. | Se lee un destello en el esmalte bajo el labio redondeado. La forma de la taza aporta gran parte de la lectura del material. |
| Papel | Separar el canto en capas finas con intervalos ligeramente desiguales. | Se distinguen las hojas de las dos tapas y se lee el espesor del libro. |
| Hule | Agregar laminillas cortas en el hombro y arcos finos en el costado de la llanta. | El dibujo se concentra en la banda que toca el suelo y el costado queda despejado alrededor del rin. |
| Corteza | Dejar surcos quebrados que siguen el giro del tronco y se abren hacia las ramas. | El tronco gana textura y las líneas de la copa conservan su forma. |

## Referencias para las señales de línea

- **Concreto.** El puntillado de tinta sugiere poros. La zona donde se concentra es una decisión de la lámina. [KaSa, Concrete with Formboard Structure y Crackled Concrete](https://kasaglobalinteriors.com/2017/04/29/rendering-concrete-with-copic-markers/).
- **Plástico.** Los nervios tienen referencia de fabricación. Representarlos con líneas gemelas es una decisión del dibujo. [N&H Technology, nervios de moldeo](https://www.nh-technology.de/en/formteile/kunststoffteile/rippen/).
- **Cerámica.** Una demostración a lápiz muestra luces localizadas para sugerir el brillo. El par de trazos finos es la traducción de T48 a línea. [kaiteki ART, taza de cerámica, paso 5](https://note.com/kaiteki_art/n/n300ee461d445?hl=en).
- **Papel.** El tutorial muestra trazos finos para sugerir capas de papel en un canto abierto. Aquí se adaptaron al libro cerrado. [Artlex, pasos 12 y 14](https://www.artlex.com/art-tutorials/how-to-draw-a-book/).
- **Hule.** La separación visual entre banda, hombro y costado tiene una referencia de dibujo de manga. [Yukinoco, pasos 7 y 8](https://tips.clip-studio.com/en-us/articles/5374).
- **Corteza.** Los trazos sinuosos y longitudinales tienen una demostración en tinta. [Rahul Jain, Suggesting Bark Texture](https://pendrawings.me/how-to-draw-tree-trunks/).

El alcance y las decisiones de cada caso están en las [notas de investigación](../../../../investigacion/14_trazo_natural/materiales_y_peso/fuentes.md#fuentes-de-dibujo-para-el-segundo-muestrario--t48).

## Comprobaciones

- **Render y comparación, APROBADA.** [MEDIDO] Doce imágenes en gris neutro. Cambió la tinta de los seis pares. Los métodos de visibilidad coincidieron en las 244 363 muestras que registra el programa. La cuenta incluye los rayos de control del árbol y las muestras de las guías de los otros objetos. Revisé la lámina completa y corregí cortes de encuadre en el bote y el árbol. [Medidas](medidas.json).
- **Reconocimiento a ciegas, NO EJECUTADA.** La lámina trae rótulos y permite juzgar el antes y el después. Queda pendiente saber cuáles se reconocen por sí solos.

## Regeneración

Desde la raíz del estudio, en CPU. El árbol se dibuja en un proceso separado para usar el modelo orgánico del estudio.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/muestrario_2/generar.py
```
