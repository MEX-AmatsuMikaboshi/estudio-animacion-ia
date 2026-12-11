# Tenedor de cuatro púas

Mango, cuello, cabeza y cuatro púas con espacios abiertos entre ellas.

## Medidas

El tenedor DRAGON de acero inoxidable se publica con 19 cm de longitud. [IKEA México, artículo 805.780.97](https://www.ikea.com/mx/es/p/dragon-tenedor-ac-inox-80578097/).

[DECISIÓN DE DISEÑO] Largo de 190 mm, cabeza de hasta 26 mm de ancho y 2 mm de espesor vertical. Las púas nacen a 151 mm del extremo del mango. [SIN VERIFICAR] [DATO NO VERIFICADO] Ancho, espesor y largo de las púas del producto de referencia.

## Orden de construcción

1. Definir el mango y la curva del cuello, con la cabeza más ancha.
2. Abrir tres espacios antes de la punta y estrechar los cuatro dientes hacia el extremo.
3. Añadir las caras y el espesor para que los huecos se vean de frente o se estrechen en el giro. [Construcción del cubierto](../cubiertos.py).

## Regenerar o hacer una variante

Edita las secciones `[posición, semiancho, altura]`, el espesor y la posición donde arrancan las púas. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/tenedor/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
