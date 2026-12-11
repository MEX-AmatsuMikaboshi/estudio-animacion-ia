# Botella con tapa y etiqueta

Cuerpo cilíndrico, hombros en cono truncado, cuello, tapa y una marca que se curva alrededor del cuerpo.

## Medidas

La botella IKEA 365+ de 0,5 l mide 24 cm de alto. El fabricante da 7 cm de diámetro en el apartado de embalaje. [IKEA, artículo 204.800.13](https://www.ikea.com/es/es/p/ikea-365-botella-agua-gris-oscuro-20480013/).

[DECISIÓN DE DISEÑO] Altura de 216 mm, diámetro del cuerpo de 99,2 mm y diámetro de la tapa de 43,2 mm. [SIN VERIFICAR] [DATO NO VERIFICADO] Capacidad de este modelo y dimensiones del cuello y la tapa comerciales.

## Orden de construcción

1. Fijar el eje vertical y apilar cuerpo, hombros, cuello y tapa.
2. Hacer coincidir el extremo estrecho de los hombros con el cuello.
3. Colocar la etiqueta sobre el cuerpo y comprobar que se estreche en el giro. [Guion de T25](../../nivel_4_3d/objetos_reales/botella/guion.json).

## Regenerar o hacer una variante

Edita cada par diámetro y alto en `tam`, el diámetro de salida de los hombros y las alturas de la etiqueta. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/botella/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
