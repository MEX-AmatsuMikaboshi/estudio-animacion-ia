# Cuchara sopera

Mango, cuello y cazo cóncavo. La misma pieza tiene una cara superior y otra inferior, unidas por el borde.

## Medidas

La cuchara DRAGON se publica con 19 cm de longitud. [IKEA, artículo 705.155.24](https://www.ikea.com/es/es/p/dragon-cuchara-acero-inoxidable-70515524/).

[DECISIÓN DE DISEÑO] Largo de 190 mm, cazo de hasta 42 mm de ancho, depresión de hasta 9 mm y espesor vertical de 2 mm. [SIN VERIFICAR] [DATO NO VERIFICADO] Ancho, depresión y espesor de la cuchara de referencia.

## Orden de construcción

1. Situar el eje del mango y su estrechamiento hacia el cuello.
2. Ensanchar las secciones del cazo y bajar su centro gradualmente respecto del borde.
3. Dar espesor a toda la pieza y comprobar las vistas altas, bajas y de canto. [Construcción del cubierto](../cubiertos.py).

## Regenerar o hacer una variante

Edita las secciones `[posición, semiancho, altura]`, el espesor y los tres valores de `cazo` que fijan inicio, profundidad y fin. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/cuchara/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
