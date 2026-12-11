# T25 · Silla, botella y carrito de juguete

La mano v15 c3 dibuja cada vista en CPU. Cada hoja reúne ocho giros a −20°, 0° y 55°. Las tres animaciones empiezan con el dibujo trazo por trazo. La cámara da una vuelta, sube mientras gira, da una segunda vuelta a 55° y acaba casi encima. Se usa el tope de 8 % de repasos de T23. [Criterio de T25](../criterio_t25.md) · [Ajuste de T23](../../contorno_limpio/RESULTADO.md).

| Objeto | Animación | Dibujos | Construcción |
|---|---|---|---|
| Silla | [MP4](../silla/vuelta.mp4) · [GIF](../silla/vuelta.gif) | [24 vistas](../silla/hoja_vistas.png) · [Tira](../silla/tira.png) | [Guion](../silla/guion.json) |
| Botella | [MP4](../botella/vuelta.mp4) · [GIF](../botella/vuelta.gif) | [24 vistas](../botella/hoja_vistas.png) · [Tira](../botella/tira.png) | [Guion](../botella/guion.json) |
| Carrito | [MP4](../carrito/vuelta.mp4) · [GIF](../carrito/vuelta.gif) | [24 vistas](../carrito/hoja_vistas.png) · [Tira](../carrito/tira.png) | [Guion](../carrito/guion.json) |

## Construcción

[DECISIÓN DE DISEÑO] La silla tiene el asiento y cuatro patas, con dos postes que sostienen el respaldo. Su primera vuelta baja a −5° para que se vea cómo una pata puede cubrir a otra. La botella usa un cuerpo cilíndrico, hombros de cono truncado, cuello y tapa. Una etiqueta tenue se fija a su cuerpo para que se pueda leer el giro. El carrito tiene una carrocería de caja y cuatro ruedas cilíndricas horizontales, con un aro pequeño en la cara exterior de cada rueda.

[CÁLCULO] Los bordes redondos parten de círculos y las siluetas laterales, de las rectas tangentes a la visual. Las dos pruebas de visibilidad usan las mismas superficies de referencia. Una compara dónde cruza cada rayo y la otra compara profundidades sobre el papel. Para el recorte, las superficies redondas se aproximan con 128 lados. La tinta que podría cruzar una pieza vecina se comprueba píxel por píxel, con el margen de profundidad de T24. [Método de T24](../../escena_permanencia/criterio.md).

## Comprobaciones

[MEDIDO] Las pruebas internas de forma, visibilidad, regreso y formato quedaron APROBADAS. En 72 vistas de hoja y 570 dibujos de cámara hubo **8 192 886 comparaciones sin desacuerdos**, repartidas entre 4 216 837 muestras de guías y 3 976 049 muestras de tinta. A esas se suman 129 259 comparaciones de tinta en las entradas, también sin desacuerdos. La comparación cuenta por separado cada pieza que puede tapar una muestra.

| Objeto | Peor error medio de forma | Comparaciones en hoja y vuelta | Error de regreso | Datos |
|---|---:|---:|---:|---|
| Silla | 0,247 % | 2 710 072 | 0 px | [Vistas](../silla/vistas.json) · [Cuadros](../silla/vuelta.json) |
| Botella | 0,308 % | 2 605 913 | 0 px | [Vistas](../botella/vistas.json) · [Cuadros](../botella/vuelta.json) |
| Carrito | 0,246 % | 2 876 901 | 0 px | [Vistas](../carrito/vistas.json) · [Cuadros](../carrito/vuelta.json) |

[MEDIDO] Las cuatro patas y las cuatro ruedas se ocultan del todo y vuelven a mostrar tinta durante la primera vuelta. En la silla hubo tres desapariciones completas por pata y en el carrito, dos por rueda. Las dos vueltas de cada objeto cierran con la misma proyección y la misma imagen. La mano hizo 36 074 de los 36 932 trazos contados. Ninguna vista pasó del 8 % de repasos. Los tres MP4 se decodificaron completos, con 232 cuadros a 12 por segundo. Se abrieron los PNG y se decodificaron los tres GIF, de 480 × 480 píxeles y 19,33 segundos.

Las tiras muestran cómo la pata delantera izquierda y la rueda delantera izquierda se esconden al pasar de 80° a 85° y vuelven a asomar a 90°. La etiqueta de la botella se afina en el borde, desaparece en la vista trasera y vuelve por el otro lado. Vi líneas más oscuras en algunas uniones del respaldo con los postes y arcos dobles cortos donde se cruzan las ruedas vistas de costado. Juez de naturalidad y revisión externa NO EJECUTADOS.

El último segmento de la entrada de la botella quedaba cortado al redondearse los tiempos. Corregí la comparación con el final de cada trazo y volví a correr los tres objetos. En los tres, el último cuadro de la entrada coincidió píxel por píxel con el dibujo completo.

## Cómo regenerarlo

Desde la raíz del estudio. Agregar `silla`, `botella` o `carrito` al comando vuelve a generar un objeto.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/t25.py
```

El programa guarda las medidas junto a cada hoja y video. [Registro de ejecución](../t25_corrida.txt).
