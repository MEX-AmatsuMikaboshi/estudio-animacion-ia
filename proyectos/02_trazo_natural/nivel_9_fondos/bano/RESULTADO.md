# T37 · Un baño para el lavabo

El baño tiene una versión en **línea limpia a color, 16:9**, con sombras de contacto del vaso, el tubo de pasta y el cepillo. La prueba inicial de esta página también usa línea limpia a color. [Versión panorámica y sus medidas](panoramico/RESULTADO.md)

El lavabo ya se ve apoyado sobre un mueble color madera. El vaso se distingue a la derecha, y el tubo de pasta y el cepillo quedan a la izquierda. La sombra debajo del zócalo, las juntas del piso y las de la pared sitúan el conjunto cuando la cámara se desplaza. También se ve el espejo entero en la foto y en la tira.

[Imagen del baño](bano.png) · [Video](bano.mp4) · [Ocho dibujos del movimiento](tira.png).

## Comprobaciones

| Prueba | Resultado |
|---|---|
| Apoyos | **[MEDIDO]** Diferencia de apoyo de 0 mm a la precisión del informe en vaso, pasta y cepillo, cubierta sobre el mueble y mueble sobre el piso. |
| Separación | **[MEDIDO]** Las tres huellas caben en la cubierta fuera de la abertura. La menor distancia de una huella al borde exterior fue 34,6 mm. La holgura más corta entre la taza y la estructura del mueble fue 32,2 mm. |
| Visibilidad de guías y tinta | **[MEDIDO]** 3 873 524 comparaciones, con 0 desacuerdos entre el rayo 3D y el control sobre el papel. Grifo, vaso, tubo con tapa y cepillo conservan guías visibles en los 32 dibujos. |
| Archivo de video | **[MEDIDO]** 64 cuadros decodificados de 1080 × 1080 a 24 cuadros/s. **[CÁLCULO]** Cada dibujo se expone dos cuadros y el plano dura 2,67 s. |

**[DECISIÓN DE DISEÑO]** Usé el guion de cámara de T34 y las máscaras de color de T33. La cámara tiene un campo horizontal de 51°. El relleno mate del espejo sugiere luz con una banda suave. La cubierta está a 850 mm sobre el piso y conserva las medidas del catálogo. El piso, la pared y los azulejos se proyectan desde el mismo espacio que los objetos.

El encuadre deja la rejilla detrás del borde de la taza. La prueba del detalle de la rejilla y la boquilla está en el giro del lavabo. El baño cierra esta etapa de T37. La cocina queda para la siguiente tanda por lugares de T31, después de la planta o el árbol de T38.

Las pruebas técnicas de apoyo, separación, visibilidad y decodificación están **APROBADAS** para este plano. La revisión visual fue local.

## Reproducir

Desde la raíz del estudio, en CPU:

```powershell
python -B -I proyectos/02_trazo_natural/nivel_9_fondos/bano/generar.py
```

[Medidas por dibujo](medidas.json) · [Plano de cámara y colocación](plano.json) · [Criterio](criterio.md) · [Fuentes](../../../../investigacion/14_trazo_natural/fondos/fuentes.md).
