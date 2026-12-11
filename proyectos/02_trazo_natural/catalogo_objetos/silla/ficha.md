# Silla de cuatro patas

Asiento, panel de respaldo, dos postes y cuatro patas.

## Medidas

La silla STEFAN mide 42 cm de ancho, 49 cm de fondo y 90 cm de alto. La superficie del asiento queda a 45 cm del piso. [IKEA, artículo 002.110.88](https://www.ikea.com/gb/en/p/stefan-chair-brown-black-00211088/).

[DECISIÓN DE DISEÑO] Esta silla mide aproximadamente 648 mm de ancho, 619 mm de fondo y 868 mm de alto. El asiento tiene 68,4 mm de espesor y queda a 439,2 mm del piso. [SIN VERIFICAR] [DATO NO VERIFICADO] Secciones de postes y patas de la silla de referencia.

## Orden de construcción

1. Colocar el asiento horizontal y apoyar las cuatro patas debajo.
2. Añadir los dos postes traseros y montar sobre ellos el panel del respaldo.
3. Calcular cuáles patas tapa el asiento o el respaldo al girar. [Guion de T25](../../nivel_4_3d/objetos_reales/silla/guion.json).

## Regenerar o hacer una variante

Edita las cajas y posiciones en `parametros.piezas`. Si cambias alturas, vuelve a unir asiento, postes y respaldo. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/silla/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
