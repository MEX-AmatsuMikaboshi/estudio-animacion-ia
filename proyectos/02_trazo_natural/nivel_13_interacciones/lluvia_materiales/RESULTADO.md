# T82 · La lluvia sobre cuatro materiales

Las cuatro gotas llegan a los 0,75 s. La lata salpica, la mancha de la toalla se extiende, la gota de la tabla se mantiene redonda un momento y luego cae del canto, y en el vidrio queda una línea delgada detrás de la gota. El dibujo usa línea v2 y trama gris sobre fondo blanco.

- [Video de 5 s](lluvia_materiales.mp4)
- [Lámina con un momento de cada material](lluvia_materiales.png)
- [Tira de cinco instantes compartidos](tira.png)
- [Fuentes de física y animación](FUENTES.md)

## Comprobaciones

| Prueba | Estado y alcance |
| --- | --- |
| Archivo de video | **APROBADA.** [MEDIDO] 1920 × 1080, 120 cuadros a 24 fps, 60 pares idénticos y croma neutro en todos los cuadros. |
| Lata | **APROBADA.** [MEDIDO] Hasta 8 gotas desprendidas y un pico de 137 px por encima del impacto. En la lámina se distinguen las puntas de la salpicadura y las gotas que ya se separaron. |
| Toalla | **APROBADA.** [MEDIDO] A 1,08 s ya desapareció el contorno brillante de la gota. La trama termina en 235 bucles con un oscurecimiento equivalente a unos 2 838 px en la zona de contacto. En la tira, la mancha conserva la textura del rizo. |
| Tabla | **APROBADA.** [MEDIDO] El primer dibujo con desplazamiento visible es de 1,83 s. La gota se mueve 264 px sobre la tabla y el primer dibujo fuera del canto es de 2,92 s. La última columna de la tira muestra la caída. |
| Vidrio | **APROBADA.** [MEDIDO] El rastro final mide 189 px a lo largo de su curva. Se ve la línea fina de agua y el fondo sigue siendo legible alrededor. |
| Naturalidad del movimiento | **NO EJECUTADA.** Revisé la lámina y la tira, y comparé la forma de la salpicadura con el estudio dibujado de Gilland. La naturalidad temporal de las cuatro respuestas queda por evaluar. |

Los tiempos, las alturas y las distancias describen el dibujo. Se exageraron para que la diferencia se vea en cinco segundos. La tabla representa madera encerada e inclinada y el vidrio ya estaba mojado.

El vigilante detuvo dos corridas cuando Windows tenía 5,9 y 4,9 GB de memoria virtual libre. La versión entregada usa el perfil de peso y remates de línea v2 sobre guías dibujadas para este plano. Se generó en CPU sin cargar el modelo de la mano.

## Regenerar y verificar

Ejecuta este comando desde la raíz del estudio.

```powershell
python -I proyectos/02_trazo_natural/nivel_13_interacciones/lluvia_materiales/generar.py
```

El generador comprueba los cuadros del video y guarda los valores de cada dibujo en [medidas.json](medidas.json). Los píxeles de oscurecimiento de la toalla se cuentan comparando el dibujo con el fondo seco.
