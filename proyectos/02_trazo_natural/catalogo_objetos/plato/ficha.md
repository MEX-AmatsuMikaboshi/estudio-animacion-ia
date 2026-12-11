# Plato llano

Base circular, ala elevada y zona central rebajada para la comida.

## Medidas

IKEA publica un plato IKEA 365+ de 27 cm de diámetro. [IKEA México, artículo 702.589.49](https://www.ikea.com/mx/es/p/ikea-365-plato-blanco-70258949/).

[DECISIÓN DE DISEÑO] Diámetro de 270 mm, altura de 22 mm y fondo interior a 9 mm de la base. [SIN VERIFICAR] [DATO NO VERIFICADO] Profundidad y espesores de la pieza comercial.

## Orden de construcción

1. Dibujar la base y abrir el perfil hacia el ala.
2. Volver del borde al fondo interior mediante una pendiente suave.
3. Hacer girar el perfil y conservar solo los aros y tramos visibles.

## Regenerar o hacer una variante

Edita pares `[radio, altura]` y nombra los aros que marcan el apoyo, el labio y el fondo. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/plato/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
