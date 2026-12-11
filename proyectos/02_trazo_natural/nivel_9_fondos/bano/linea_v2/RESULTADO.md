# Baño en línea v2

[Imagen a 1080p](bano.png) · [Video](bano.mp4) · [Antes y después](antes_y_despues.png) · [Medidas](medidas.json).

La cámara más alta permite leer la curva de la pared interior del lavabo. En la imagen se distinguen el canto de cerámica, el borde interior y los marcos del espejo. La boca del desagüe queda tapada en este plano general. El cepillo, el tubo y el vaso conservan sus puestos sobre el lavabo. Las juntas del piso y la pared son más finas que el mueble. La tira usa el plano anterior en gris en la fila superior.

[DECISIÓN DE DISEÑO] La cubierta tiene esquinas de radio 6 mm y un rebaje de hasta 5 mm en su canto. Los frentes, tiradores y marco se redondean 3 mm y el pie del mueble, 5 mm. [SIN VERIFICAR] [DATO NO VERIFICADO] Los radios equivalentes de las piezas comerciales.

| Prueba | Resultado |
|---|---|
| Visibilidad | APROBADA. [MEDIDO] Cero desacuerdos en 3 011 704 comparaciones. |
| Apoyo | APROBADA. [MEDIDO] 0 mm de error de apoyo en los tres objetos sobre el lavabo y en el pie sobre el piso, a la precisión de la medida. |
| Detalle | [MEDIDO] En el dibujo central, la línea del canto alcanza 0,79 px y la curva interior 0,98 px. |
| Video | APROBADA. [MEDIDO] 64 cuadros a 1920 × 1080 y 24 fps, con 32 pares idénticos y croma neutro. |
| Naturalidad del movimiento | NO EJECUTADA. |

## Regeneración en CPU

```powershell
python -I -B proyectos/02_trazo_natural/nivel_9_fondos/actualizar_fondos.py bano
```
