# T69 · Cartón, mimbre y cuero

[Abrir la lámina de antes y después](antes_y_despues.png) · [Medidas](medidas.json).

La columna izquierda muestra la forma básica. A la derecha se ve la caja con un libro y dos quiebres en el frente, el tejido de la canasta y los pliegues gruesos y pespuntes de la bolsa. La cámara es la misma en cada pareja. Todos los dibujos están en línea v2 y gris neutro.

| Objeto | Qué dibuja la línea | Comparaciones de visibilidad |
| --- | --- | ---: |
| [Caja de cartón](../../catalogo_objetos/caja_carton/ficha.md) | Cinta sobre las solapas, un tramo corto de ondulado y pliegues donde cede el frente. | 37 739 |
| [Canasta de mimbre](../../catalogo_objetos/canasta_mimbre/ficha.md) | Dos cantos en las tiras principales y montantes interrumpidos. Las seis filas alternan su posición. Unas fibras visibles dentro señalan la abertura. | 23 378 |
| [Bolsa de cuero](../../catalogo_objetos/bolsa_cuero/ficha.md) | Puntadas cerca de la costura. Los pliegues tienen un trazo principal y un segundo más corto junto al borde. | 38 139 |

[MEDIDO] Cero desacuerdos en 99 256 comprobaciones de visibilidad. En los 41 pasos de la caja, el libro siguió tocando la tapa con un error inferior a 0,000001 mm. La caja siguió tocando el piso y el libro conservó al menos 40,08 mm de margen en planta. Se comprobaron las posiciones de este guion.

[DECISIÓN DE DISEÑO] La tapa baja de 235 a 213 mm. La forma de ceder, los 22 mm y el uso de un libro para mostrar la carga son decisiones del dibujo. La prueba usa una deformación prescrita de la caja.

### Fuentes

- El cartón de una pared combina una capa ondulada y dos lisas. Se dibujó el ondulado solo en un tramo del borde. [Fibre Box Association, «Combined Board»](https://www.fibrebox.org/what-is-corrugated).
- La estructura del mimbre entrelaza tiras con montantes. El desplazamiento y el número de líneas son decisiones de dibujo. [Canadian Conservation Institute, «Wickerwork»](https://www.canada.ca/en/conservation-institute/services/preventive-conservation/guidelines-collections/basketry-plant-materials.html).
- El pespunte del cuero sigue el borde en intervalos regulares. La agrupación y el ancho de las arrugas son decisiones de dibujo. [Tandy Leather, «Saddle Stitching», pasos 1 y 2](https://tandyleather.com/blogs/tandy-blog/tandy-skills-saddle-stitching).

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/muestrario_3/generar.py
```
