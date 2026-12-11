# T24 · Pelota detrás de una caja

La primera escena está lista en [MP4](fija/vuelta.mp4) y [GIF](fija/vuelta.gif). En la [tira](tira_fija.png) se ve cómo la marca gira con la pelota, el arco visible se acorta a la izquierda de la caja y vuelve a abrirse a la derecha.

La primera prueba usó una cámara casi de frente. Elegí 10° de giro y 9° de altura para que se lean la tapa y el costado de la caja. La caja queda fija y la pelota corre a lo largo del piso. La marca está guardada sobre la esfera y gira con ella. La caja y la pelota se dibujaron con la mano v15 c3 en CPU. [DECISIÓN DE DISEÑO] [Guion](caja_y_pelota.json).

## Cámara fija

[MEDIDO] En los 97 cuadros, el intervalo de ocultamiento del dibujo coincide con el del cálculo. La pelota queda completamente oculta del cuadro 29 al 53, ambos incluidos, y reaparece en el 54. Su centro avanza como máximo 3,18 px por cuadro. La caja se mantiene idéntica durante el tramo oculto. Los dos cálculos de visibilidad coincidieron en las 86 274 muestras. La máscara quitó toda la tinta de la pelota en la zona cubierta por la caja. [Datos por cuadro](fija_mediciones.json).

| Prueba | Estado |
|---|---|
| Cámara fija, trayectoria, visibilidad y reaparición | APROBADA en los 97 cuadros |
| Cámara que gira alrededor de la escena | APROBADA en los 97 cuadros |
| Vuelta de la mesa, el libro y la taza | APROBADA en los 97 cuadros |

La cámara orbital y la mesa se completaron en la vuelta siguiente. Las dos pruebas, sus videos y los datos quedan en [RESULTADO.md](RESULTADO.md).

Para regenerar la primera escena desde la raíz del estudio:

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/escena_permanencia/fija.py
```
