# Lavadora de carga frontal

LG México publica **600 × 850 × 565 mm** de ancho, alto y fondo para la WM12WVC4S6. Con la puerta cerrada, el fondo aumenta a **620 mm**. La ficha también identifica el vidrio templado, el tambor de acero, el dial y las patas niveladoras. Usé esas medidas generales y piezas como referencia. [LG México, especificaciones de la WM12WVC4S6](https://www.lg.com/mx/small-medium-business/lavadoras-y-secadoras/lavadoras-de-carga-frontal/wm12wvc4s6/).

[CÁLCULO] La puerta cerrada sobresale 55 mm respecto al cuerpo. Se obtiene de la diferencia entre las dos profundidades publicadas.

[DECISIÓN DE DISEÑO] La construcción empieza en la carcasa de cantos redondeados. El frente deja espacio para el tambor, y el vidrio cerrado se indica con reflejos dentro del aro. Añadí el cajetín, el dial, la pantalla, la tapa de servicio y cuatro apoyos. El diámetro del aro (488 mm), la distribución del panel y las marcas de la parte trasera pertenecen al diseño del dibujo.

La hoja muestra ocho lados a tres alturas. En el video la cámara gira con la puerta cerrada y distingue el aro adelantado de la carcasa. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Giro](vuelta.mp4) · [Tira](tira.png) · [Resultado](RESULTADO.md).

Regeneración desde la raíz del estudio

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/lavadora_frontal/guion.json
```
