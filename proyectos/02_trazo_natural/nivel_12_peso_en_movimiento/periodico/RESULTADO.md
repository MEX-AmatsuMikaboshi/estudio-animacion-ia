# T63 · Una hoja de periódico con viento

Una ráfaga levanta el periódico de la banqueta. Las dos alas giran juntas alrededor del doblez y se abren cuando el papel encuentra el bote. El doblez apoya en el cuerpo del bote, resbala y termina en la banqueta. Las columnas de tinta y el grabado ayudan a seguir la orientación de la hoja.

[Video](periodico.mp4) · [Tira de ocho dibujos](tira.png) · [Medidas y registro por cuadro](medidas.json)

## Qué se midió

- **Contacto, APROBADA.** [MEDIDO] En 970 instantes, a 240 Hz más las poses clave, hubo cero cruces con la banqueta y el bote. El contacto con el cuerpo empieza a 1,83 s y baja 139,4 mm antes de que el papel llegue a la banqueta a los 2,55 s. La comprobación compara cada triángulo contra el frente real del cuerpo del bote por franjas de altura. La tapa y las asas quedan por encima de la trayectoria.
- **Giro y apertura.** [MEDIDO] La hoja gira 670° entre la pose de despegue y el contacto. El borde inferior sube hasta 214 mm sobre la banqueta. Las alas mantienen un doblez central, con 52° de abertura mínima y una ondulación de hasta 4,1 mm. En T47, la hoja suelta llegaba a 27 mm en el parámetro de flexión de su propio dibujo. Son valores de dos guiones de movimiento; el reconocimiento del peso queda para revisión visual. [Prueba T47](../RESULTADO.md) · [Poses de T47](../libro_y_papel.py).
- **Video, APROBADA.** [MEDIDO] 98 cuadros a 1920 × 1080, con gris neutro y dos cuadros iguales por dibujo. Los dos métodos de visibilidad coincidieron en 9 941 159 comparaciones. Quedaron 214,6 px de margen mínimo alrededor del periódico. En la tira se ve la «V» del papel durante el giro, las dos caras de la portada al tocar el bote y el doblez bajo al quedar sobre la banqueta.

## Cómo se dibujó

[DECISIÓN DE DISEÑO] El papel se animó con poses de giro y apertura, interpoladas en el tiempo. Mantener unidos los dos paños y concentrar la flexión en el doblez hace que el periódico tenga una silueta más firme que la hoja suelta. El contacto corta el avance y deja un deslizamiento vertical. El bote, su perfil y la banqueta vienen del modelo de T44. El cambio entre aleteo y giro toma como referencia un estudio de tarjetas delgadas; aquí el viento y el contacto se dirigen por poses. [Andersen, Pesavento y Wang, 2005](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/analysis-of-transitions-between-fluttering-tumbling-and-steady-descent-of-falling-cards/7EA576F55B2B0AEC088DCD62795C1372) · [Calle de T44](../../nivel_10_escenas/calle_balon/RESULTADO.md).

## Regeneración

Desde la raíz del estudio. Usa la mano y la tinta v2 en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/periodico/generar.py
```
