# Reflejos en línea

[Lámina antes y después](antes_y_despues.png) · [Video del charco](charco.mp4) · [Tira del charco](charco_tira.png) · [Fuentes](FUENTES.md) · [Medidas](medidas.json).

| Superficie | Qué se ve |
|---|---|
| Espejo del baño | El cuenco y la curva del grifo aparecen en la parte baja del espejo. El marco corta el resto de la imagen tal como lo pide ese ángulo de cámara. |
| Charco de la calle | Se refleja la tapa invertida del bote y un tramo de su cuerpo. La orilla recorta la imagen. Las ondas que se abren con cada salpicadura desvían y separan partes de los contornos. |
| Ventana de la recámara | Se reconoce un tramo tenue del borde de la cama en la parte baja. El corte diagonal atenúa ese contorno antes de que llene el vidrio. |

- **Geometría del reflejo · APROBADA.** [MEDIDO] Se calcularon 5 916 vértices virtuales en las tres escenas. En 5 721 vértices con dirección definida, la diferencia entre ángulos de entrada y salida fue inferior a una millonésima de grado. Al proyectar el punto virtual y el punto donde el rayo cruza la superficie, la diferencia fue inferior a una millonésima de píxel. Los dos métodos de visibilidad coincidieron en 92 396 comparaciones.
- **Máscara y video · APROBADA.** [MEDIDO] Cero píxeles del reflejo fuera de sus superficies en los dos interiores y en los 48 dibujos del charco. El video dura 4 s y contiene 96 cuadros a 24 fps, a 1920 × 1080 y en gris neutro. Se abrió la comparación y la tira del MP4.
- **Lectura de los materiales · NO EJECUTADA como prueba con observadores.** [DECISIÓN DE DISEÑO] La tinta conserva más contraste en el espejo y menos en la ventana. El charco parte de la proyección plana y se deforma en bandas cortas al pasar cada onda. La cantidad de ondas, su intensidad y el corte diagonal se eligieron para la escena. La comparación con trazos humanos de estos tres encuadres queda pendiente.

## Regeneración

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/reflejos/generar.py
```
