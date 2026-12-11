# Carrito de juguete

Carrocería rectangular, cuatro ruedas con ejes transversales y aros que distinguen las ruedas.

## Medidas

Mattel publica carritos Hot Wheels diseñados a escala 1:64. [Catálogo de Mattel, surtido L2593](https://shop.mattel.com/products/hot-wheels-164-scale-basic-toy-car-or-truck-l2593).

[DECISIÓN DE DISEÑO] Carrocería de 73,5 mm de largo, 40,8 mm de ancho y 14,4 mm de alto. Cada rueda tiene 19,8 mm de diámetro y 10,2 mm de espesor. [SIN VERIFICAR] [DATO NO VERIFICADO] Largo, ancho y diámetro de ruedas de un carrito comercial equivalente.

## Orden de construcción

1. Trazar la caja de la carrocería y situar sus ejes delantero y trasero.
2. Poner dos ruedas por eje y orientar sus círculos hacia los costados.
3. Recortar cada rueda al quedar detrás de la carrocería y dibujar sus aros visibles. [Guion de T25](../../nivel_4_3d/objetos_reales/carrito/guion.json).

## Regenerar o hacer una variante

Edita tamaño de carrocería, diámetros, espesores y posiciones. Conserva la orientación de los ejes en la lista `ruedas`. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/carrito/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
