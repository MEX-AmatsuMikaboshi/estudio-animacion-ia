# T29 · Tres pelotas de distinto peso

[Ver el video de cinco segundos](tres_pelotas.mp4) · [Hoja de espaciado](hoja_espaciado.png) · [Tira de contactos](tira_contactos.png) · [Criterio previo](criterio.md)

## Qué se ve

De izquierda a derecha están la pesada, la media y la ligera. Salen de la misma altura. En la tira vi que la pesada se asienta enseguida, la media se ensancha al golpear y la ligera sigue en el aire cuando las otras dos ya están en el suelo. El contorno tiene ondulaciones finas y los tres dibujos se quedan quietos al final. La toma usa una cámara frontal con una elevación fija de 9° para que se vea el apoyo. Las tres pelotas comparten tinta, escala, semilla y el mismo contorno cuando están redondas. Se reutilizan seis contornos dibujados por la mano v15 c3 con el director v6. [DECISIÓN DE DISEÑO] [MEDIDO]

## Pruebas del ejercicio

| Pelota | Cuadros de contacto desde cero | Altura del primer rebote, desde el borde inferior |
|---|---|---:|
| Pesada | 14 y 18 | 0,01389 diámetros |
| Media | 14, 38, 56 y 70 | 0,50000 diámetros |
| Ligera | 20, 56, 88 y 116 | 0,56236 diámetros |

- **Trayectoria, apoyos y volumen · APROBADA.** En 180 poses, el mayor error del centro fue `2,31 × 10⁻¹²` diámetros. La menor distancia de la superficie al piso fue `0`. El error de volumen relativo fue como máximo `2,22 × 10⁻¹⁶`. El freno de la ligera dio `0,07310 s⁻¹`. En cada impacto su velocidad de salida fue inferior a la de llegada. Su primer rebote tiene una cima continua de 0,56241 diámetros. En la tabla se usa la altura en los dibujos expuestos. [MEDIDO] [CÁLCULO] [Poses y cálculo independiente](trayectorias.json)
- **Visibilidad · APROBADA.** Cero desacuerdos entre el cálculo de superficie y los rayos independientes. Se probaron 194 940 muestras del contorno y sus dos lados y 223 200 muestras del piso, incluidas 22 784 tapadas. El mayor error medio del contorno fue 0,230 % del diámetro y el mayor percentil 95 por pose fue 0,493 %. La mano produjo los 3 760 trazos de contorno que aparecen en las 180 poses, contando cada aparición. [MEDIDO] [Mediciones cuadro por cuadro](examen.json)
- **Exposición · APROBADA.** El archivo decodificado tiene 120 cuadros consecutivos a 24 por segundo y las 60 parejas coinciden dentro de cada par. Hay 59 imágenes distintas. La escena repite la misma pose en el penúltimo golpe y el golpe final de la ligera (cuadros 88 y 116), cuando las otras dos ya están quietas. [MEDIDO] [Huella de los cuadros decodificados](examen.json)

## Prueba a ciegas

**Gemma 4 acertó 1 de 5 órdenes completos.** En la segunda consulta eligió centro, derecha, izquierda y coincidió con la clave. En las otras cuatro dijo que la gráfica de altura no bastaba para determinar el peso y no devolvió un orden. Dos de esas respuestas se cortaron al alcanzar el límite de generación. Las cinco consultas usaron solo la hoja de su intento y el mismo texto, en sesiones independientes. El criterio pedía medir los aciertos, sin umbral para esta parte. [MEDIDO] [Respuestas literales y aciertos](a_ciegas/respuestas.json) · [Clave de las cinco hojas](a_ciegas/clave.json)

Las dos primeras cargas se detuvieron por falta de memoria disponible en Windows. Una prueba con un contexto de 1 024 falló en el tamaño mínimo de la imagen. Las cinco respuestas se obtuvieron con contexto de 2 048, 18 capas en GPU y el resto en CPU. Dos interrupciones de memoria durante esa serie requirieron continuar desde las respuestas guardadas. El vigilante confirmó el tope configurado de 120 W antes de lanzar Gemma. El registro periódico muestra un pico puntual de 153,28 W y un máximo de 50 °C. La salida del vigilante reportó 51 °C como máximo entre sus comprobaciones más frecuentes. Gemma quedó descargado al terminar. [MEDIDO] [Registro de la GPU](a_ciegas/gpu.csv) · [Registro de los cortes por memoria](../../bucle/bucle.log)

## Fuentes sobre tiempo y peso

- Richard Williams, *The Animator’s Survival Kit*, ISBN 978-0-86547-897-8. El catálogo de California College of the Arts registra el capítulo dedicado al tiempo y al espaciado. [Ficha editorial](https://us.macmillan.com/books/9780865478978/theanimatorssurvivalkit/) · [Índice en el catálogo de CCA](https://library.cca.edu/bib/61978).
- Frank Thomas y Ollie Johnston, *The Illusion of Life: Disney Animation*, ISBN 978-0-7868-6070-8. La ficha editorial identifica el libro. La guía de Disney para *Dreams Come True* resume el principio de tiempo en la p. 13, apartado 9, con ejemplos de acción física y expresión. [Ficha de Disney Books](https://books.disney.com/book/the-illusion-of-life/) · [Guía de Disney, p. 13](http://a.dolimg.com/media/en-US/disneyeducationalproductions/noma/pdf/DE1775_NOMA_TG.pdf#page=13).
- John Lasseter, «Principles of Traditional Animation Applied to 3D Computer Animation», §2.2, p. 37. Su comparación entre una bola de cañón y un globo ilustra cómo el tiempo de reacción y la resistencia del aire contribuyen al peso aparente. En T29 la aceleración efectiva y el freno de la ligera son parámetros del ejercicio. [Artículo](https://users.cs.northwestern.edu/~animation/Lasseter_1987.pdf#page=3) · [DOI](https://doi.org/10.1145/37402.37407)

## Regenerar desde la raíz del estudio

```powershell
python -I -B proyectos/02_trazo_natural/nivel_5_movimiento/pesos/comprobar.py
python -I -B proyectos/02_trazo_natural/nivel_5_movimiento/pesos/dibujar.py
python -I -B -X utf8 herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_5_movimiento/pesos/a_ciegas/gpu.csv --intervalo 5 -- python -I -B -u -X utf8 proyectos/02_trazo_natural/nivel_5_movimiento/pesos/probar_gemma.py
```

El último comando continúa desde las respuestas guardadas. Para repetir las cinco consultas en una sesión nueva, conserva el archivo original en la carpeta y cambia el nombre de `respuestas.json` antes de correr el comando.
