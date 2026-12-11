# Mesa rectangular de cuatro patas

Tablero de cuatro cantos y cuatro patas cuadradas que tocan el piso.

## Medidas

La mesa PINNTORP mide 125 cm de largo, 75 cm de ancho y 75 cm de alto. [IKEA México, conjunto 895.701.86](https://www.ikea.com/mx/es/p/pinntorp-pinntorp-mesa-y-4-sillas-s89570186/).

[DECISIÓN DE DISEÑO] Tablero de 1 250 × 750 mm con 40 mm de espesor. Patas de 55 × 55 mm y 710 mm de alto. [SIN VERIFICAR] [DATO NO VERIFICADO] Espesor y sección de las patas del producto publicado.

## Orden de construcción

1. Situar el tablero horizontal a 710 mm del suelo.
2. Colocar una pata bajo cada esquina, alineada con el canto inferior del tablero.
3. Girar y mostrar la parte de cada pata que queda visible. La construcción de T24 sirve de antecedente. [Mesa de T24](../../nivel_4_3d/escena_permanencia/mesa.json).

## Regenerar o hacer una variante

Edita tamaños y posiciones. Si cambias la altura de las patas, sube o baja el tablero para que las cuatro sigan tocándolo. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/mesa/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
