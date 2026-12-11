# Cocina en línea v2

[Imagen a 1080p](cocina.png) · [Video](cocina.mp4) · [Antes y después](antes_y_despues.png) · [Medidas de los 32 dibujos](medidas.json).

La cámara recorre un arco más lateral, con el grifo cerca del centro. Se distingue mejor la curva del cuello y el cabezal. En la tira se leen los dos servicios, las parrillas y los bordes redondeados de las puertas del refrigerador. La maceta queda parcialmente tapada por la silla. El fondo, las piezas y el piso se dibujan con línea. La fila superior de la tira es el plano anterior convertido a gris para la comparación.

| Comprobación | Resultado |
|---|---|
| Grifo físico | [MEDIDO] 378 mm de alto, 234 mm de alcance y 184 mm de despeje en el modelo. [Plano de Delta, p. 1](https://media.deltafaucet.com/SpecSheet/DSP-K-9178TLV-DST%20Rev%20D.pdf#page=1). |
| Alto sobre alcance horizontal en pantalla | [CÁLCULO] De 3,66–4,27 a 2,38–2,60 en los 32 dibujos. El cociente en el espacio es 1,62. El alcance se acorta en la proyección oblicua. |
| Apoyos | [MEDIDO] Los 15 grupos de piso o mesa alcanzan su plano con error de 0 mm. |
| Video | [MEDIDO] 64 cuadros a 1920 × 1080 y 24 fps. Los 32 pares son idénticos y los 64 cuadros tienen crominancia neutra. |
| Visibilidad | APROBADA en el render de los 32 dibujos. La primera codificación perdió el conteo completo. [MEDIDO] La repetición de los dibujos 1, 17 y 32 dio cero desacuerdos en 1 571 387 comparaciones. El dibujo 17 coincidió píxel por píxel con el PNG entregado. |
| Naturalidad del movimiento | NO EJECUTADA. |

La primera codificación cambió ligeramente la segunda exposición de cada dibujo. El MP4 entregado conserva una exposición por dibujo de esa codificación y la duplica con un codificador sin pérdida. El regenerador actualizado escribe los pares idénticos desde el inicio y guarda las medidas junto al video.

## Regeneración en CPU

```powershell
python -I -B proyectos/02_trazo_natural/nivel_9_fondos/actualizar_fondos.py cocina
```
