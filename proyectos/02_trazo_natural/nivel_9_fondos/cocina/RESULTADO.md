# T31/T37 · Cocina en línea limpia

[Imagen a 1920 × 1080](cocina.png) · [Plano en movimiento](cocina.mp4) · [Ocho dibujos del plano](tira.png)

[DECISIÓN DE DISEÑO] Un plano general en picado suave sitúa la mesa en primer término y deja al fondo la tarja, la estufa y el refrigerador. La cámara se acerca un poco hacia la izquierda. La ventana da una dirección de luz y las sombras se adhieren al piso, a la cubierta o al tablero según el apoyo. La mesa, las sillas y los dos servicios usan los guiones del catálogo. El ficus de T38 ocupa el rincón izquierdo con el contorno de la hoja y la nervadura central. [Criterio](criterio.md) · [Plano y posiciones](plano.json).

En el cuadro central se leen las cuatro parrillas y sus mandos. Se ven las patas completas y una sombra corta bajo cada plato. La taza verde oculta parte del tenedor derecho. El canto delantero de la tarja esconde el desagüe desde el plano general. En la hoja alta del fregadero se ve el orificio. [Fregadero del catálogo](../../catalogo_objetos/fregadero/hoja_vistas.png).

| Prueba | Resultado |
|---|---|
| Formato y encuadre | **APROBADA.** [MEDIDO] 64 cuadros decodificados a 24 por segundo, de 1920 × 1080, a partir de 32 dibujos. El margen mínimo de los objetos al borde de la imagen fue de 37,684 px. |
| Apoyos y holguras | **APROBADA.** [MEDIDO] Los 16 grupos tocan su soporte con 0 mm de error a la precisión del informe. La menor holgura fue de 2 mm entre la tarja y el hueco. Los objetos independientes conservan una separación positiva. |
| Visibilidad | **APROBADA.** [MEDIDO] El rayo en 3D y la profundidad proyectada coincidieron en las 17 594 623 comparaciones. Los 16 grupos conservaron color visible y guías entintadas dentro del cuadro durante los 32 dibujos. |
| Sombras de contacto | **APROBADA.** [MEDIDO] Todas las sombras dejaron zonas visibles de soporte con al menos 16 niveles RGB de oscurecimiento durante el recorrido. Los platos marcaron el mínimo. La comparación se hizo en la capa de color, antes de la tinta y de la compresión. |

Al mirar la tira, las líneas del piso y del tablero cambian de ángulo a medida que se mueve la cámara. Las patas y las sombras conservan su posición en el piso. [Medidas por dibujo](medidas.json).

Desde la raíz del estudio, en CPU:

```powershell
python -I -B proyectos/02_trazo_natural/nivel_9_fondos/cocina/generar.py
```
