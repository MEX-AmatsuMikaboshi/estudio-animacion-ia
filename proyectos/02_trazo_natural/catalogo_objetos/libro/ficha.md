# Libro de tapa dura

Dos tapas, bloque de páginas, lomo y trazos de detalle pegados a las caras.

## Medidas

La editorial declara un formato de corte de 5½ × 8¼ pulgadas para *Clean Getaway* en tapa dura. [CÁLCULO] Es aproximadamente 140 × 210 mm. [Catálogo de Penguin Random House, ISBN 9781524714314](https://images.penguinrandomhouse.com/promo_image/9781524714314_7401.pdf#page=7).

[DECISIÓN DE DISEÑO] Cada tapa mide 152,5 × 208,75 mm con 6,25 mm de espesor. El bloque de páginas tiene 27,5 mm de espesor. El lomo mide 12,5 mm de ancho. [SIN VERIFICAR] [DATO NO VERIFICADO] Espesores de tapa, lomo y páginas del ejemplar publicado.

## Orden de construcción

1. Apilar las dos tapas y el bloque de páginas, dejando que sobresalgan los cantos de la tapa.
2. Ajustar el lomo hasta que cubra el canto correspondiente.
3. Pegar las líneas de página y el rótulo a sus caras y mostrar cada marca cuando su cara queda a la vista. [Guion de T22](../../nivel_4_3d/objetos_reales/libro/guion.json).

## Regenerar o hacer una variante

Edita `tam` y `en` en las piezas. Las marcas conservan sus posiciones relativas dentro de cada cara. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/libro/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
