# Foco de globo y casquillo

Contacto inferior, casquillo con aros, cuello y globo que se cierra sobre el eje.

## Medidas

La ficha del foco LED Philips A60 E27, código 929001195291, muestra 60 mm de diámetro y 110 mm de largo. [Ficha de Signify, dibujo dimensional](https://www.assets.lighting.philips.com/is/content/PhilipsLighting/fp929001195291-pss-global#page=2).

[DECISIÓN DE DISEÑO] Diámetro máximo de 62,16 mm y largo de 102,06 mm. Los aros del casquillo son bandas circulares de dibujo. [SIN VERIFICAR] [DATO NO VERIFICADO] Los aros de este modelo carecen de medidas verificadas para un acople comercial.

## Orden de construcción

1. Ubicar la base y el contacto y ensanchar el casquillo hasta sus aros.
2. Subir por el cuello al mayor ancho del globo y cerrar la corona sobre el eje.
3. Mantener visibles solo los fragmentos de aros que quedan delante del globo o del casquillo. [Perfiles de T26](../../nivel_4_3d/revolucion/guiones.py).

## Regenerar o hacer una variante

Edita pares `[radio, altura]` del perfil. Los índices en `anillos` fijan las líneas del casquillo que se dibujan. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/foco/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
