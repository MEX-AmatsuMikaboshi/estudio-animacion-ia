# T75 · El tendedero

[Dibujo del tendedero](tendedero.png) · [Video](tendedero.mp4) · [Tira de ocho cuadros](tira.png).

Se ven a la vez la sábana ligera, la toalla gruesa y la camisa sujeta por los hombros. La sábana se abomba y su dobladillo recorre la mayor distancia. La toalla se mueve menos y conserva el vaivén más tiempo. El bajo delantero de la camisa deja ver el revés durante la ráfaga y vuelve a cerrarse visualmente al final. Los pliegues de la sábana se abren de forma gradual, como la onda que pasa por el borde libre en los dibujos de bandera de Lutz. El cambio de forma en esta prueba es más suave. [Lutz, p. 157](https://upload.wikimedia.org/wikipedia/commons/0/0c/E._G._Lutz_-_Animated_cartoons_-_how_they_are_made_-_their_origin_and_development.pdf#page=189).

## Pruebas técnicas

- **Formato y visibilidad.** **APROBADA.** [MEDIDO] Video de 5,42 s a 1920 × 1080, con 130 cuadros a 24 fps y gris neutro. Cada dibujo se expone dos veces. Hubo 3 605 433 comprobaciones de visibilidad sin desacuerdos.
- **Cuerda.** [CÁLCULO] Entre postes separados 3320 mm, el centro de la cuerda desciende 7,0 mm con su propio peso. Con las prendas, el punto más bajo queda 112,8 mm por debajo de los apoyos. Los pesos de entrada y la tensión son [DECISIÓN DE DISEÑO].
- **Contacto y mallas.** **APROBADA.** [MEDIDO] En 707 instantes, los seis puntos sujetos a las pinzas se mantuvieron en su sitio con 0 mm de error. Entre prendas quedaron al menos 82,0 mm. La cota conservadora de separación de las telas y la cuerda fue de 2,0 mm. Las dos caras del bajo de la camisa conservaron su separación y las telas se mantuvieron por encima del piso.
- **Respuesta al viento.** **APROBADA.** [MEDIDO] Cada prenda recibe la misma serie de ráfagas. El cuadro resume cuánto avanzó su dobladillo hacia la cámara en profundidad y cuándo bajó al 10 % de su propio máximo.

| Prenda | Avance máximo | Pico | Vuelta al 10 % |
|---|---:|---:|---:|
| Sábana | 397 mm | 1,61 s | 3,85 s |
| Toalla | 97 mm | 2,18 s | 4,44 s |
| Camisa | 189 mm | 1,81 s | 4,05 s |

[MEDIDO] La franja libre entre los bordes delantero y trasero del bajo de la camisa pasa de unos 5 a 66 mm en altura. [DECISIÓN DE DISEÑO] Los desplazamientos, las demoras y la flexión se eligieron como referencias de animación. La cuerda usa un cálculo estático y las telas usan guías de movimiento. [Fuentes](FUENTES.md) · [Datos de la prueba](medidas.json).

Desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/tendedero/generar.py
```
