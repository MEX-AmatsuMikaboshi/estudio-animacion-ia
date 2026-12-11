# Vaso de boca ancha

Base gruesa, lado que se ensancha hacia arriba, labio y cavidad para el líquido.

## Medidas

El vaso POKAL de 35 cl mide 14 cm de alto. El fabricante da 9 cm de diámetro en el apartado de embalaje. [IKEA, artículo 606.231.09](https://www.ikea.com/mx/es/p/pokal-vaso-gris-60623109/).

[DECISIÓN DE DISEÑO] Altura de 132,8 mm, boca de 104 mm por fuera y 92 mm por dentro. El fondo tiene 16,8 mm de espesor. [SIN VERIFICAR] [DATO NO VERIFICADO] Espesores del vaso comercial citado.

## Orden de construcción

1. Fijar el ancho de la base y ensanchar la pared hacia el labio.
2. Trazar el interior hacia un fondo más alto que el apoyo exterior.
3. Girar el perfil y mostrar el fondo interior cuando la cámara mira suficientemente desde arriba. [Perfiles de T26](../../nivel_4_3d/revolucion/guiones.py).

## Regenerar o hacer una variante

Edita pares `[radio, altura]` del perfil. Conserva los dos puntos del labio y la separación entre paredes. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/vaso/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
